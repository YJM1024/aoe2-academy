package intake

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/alignment"
	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/compat"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/jobs"
	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/playclock"
	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/replayport"
	"github.com/YJM1024/aoe2-academy/internal/synctime"
)

const help = `帝国学院 · 接入 V0.3
用法  intake [-home DIR] [-json] COMMAND [选项] 参数

由受信操作员选择私有目录和获准的输入。默认使用系统用户配置目录。
首次运行 register NAME 注册，再执行 export INTAKE_TOKEN="$(intake login NAME)"。
两次均从标准输入读取一行口令，至少 12 个字符，最多 1024 字节。
whoami 查看当前账户。logout 使会话失效，再执行 unset INTAKE_TOKEN。

导入与进度
  import [-queue] [-timeout 120s] PATH   普通录像、单件录像 ZIP、状态表目录或平铺 ZIP
  run JOB                              领取已排队任务
  status JOB                           查看尝试、解析进度、可回看范围及待分析状态
  cancel JOB                           取消排队或正在运行的任务
  retry [-queue] [-timeout 120s] JOB    原材料新尝试，更换输入须重新 import
默认立即运行。可用 -queue 先登记，另一终端登录同一账户后查看或取消。

核对与分享
  list                                 列出本账户材料
  inspect MATERIAL                     查看来源、版本、轨道、缺口及降级原因
  support [-build 188329 -save 0x44e666] MATERIAL
    可另指定 -rules -mod -mode -view -source -platform -format -protocol，按实测值精确匹配
  row MATERIAL TABLE N                 按原序查询第 N 行，从 1 开始
    录像用 commands。状态表用 world players commands events entities map fow
  replay MATERIAL                      查询原件重演。无获准引擎时仅保留实读指令
  align MATERIAL [REFERENCE]            独立读取同清单的原表，对照状态表转录及首差
  share MATERIAL NAME                  授予指定账户只读链接
  open LINK                            读取获准材料，以上只读命令也可用链接
  revoke MATERIAL NAME                 撤销该账户的链接
  delete MATERIAL                      删除库内材料、受控副本和关联任务

历史、校时与归档
  history [同 support 的过滤条件] MATERIAL [REFERENCE]  同一原件复读或导出与归档首差
  sync MATERIAL [REFERENCE]              复核同局施工与实体创建时钟
  pack MATERIAL                          所有者建立受控归档
  verify MATERIAL                        逐块校验
  events MATERIAL FROM_MS TO_MS          查询事件，含起点，不含终点
  seek MATERIAL AT_MS                    定位至不晚于指定毫秒的实读窗
  play REF SCRIPT                        持续逐步操作，SCRIPT 为 JSON 数组或 - 逐行输入
  share-view -player N -until MS MATERIAL NAME  授予玩家 1 或 2 在截止内的双证观测
  view LINK AT_MS                        查最后可见位置，失视保留旧值
  revoke-view MATERIAL NAME              撤销受限链接
  export MATERIAL FILE                   所有者导出独立副本，不覆盖已有文件
  offline FILE [AT_MS]                   脱离资料库校验或定位，也支持 events 和 play
  migrate -sha256 OLD_FILE_SHA256 OLD NEW  按独立清单迁移，不改旧包
播放示例  play REF '[{"op":"seek","ms":1008202},{"op":"next"},{"op":"prev"}]'
可用 play、pause、speed 配 rate、tick 配 ms。支持 0.25、0.5、1、2、4、8 倍。
脚本可将 -json 置于命令前，播放时每步一行 JSON。请核对退出码及完整性。
无连续观测时不推算轨迹。用户已取得的外部副本无法远程收回。
`

type problem struct {
	Code    string             `json:"code"`
	Message string             `json:"message"`
	Issue   *observation.Issue `json:"issue,omitempty"`
}

func describe(err error) *problem {
	var issue *observation.Issue
	if errors.As(err, &issue) {
		return &problem{"observation", "状态表校验失败，请核对原表缺列、行序与时钟。" + issue.Error(), issue}
	}
	for _, p := range []struct {
		err        error
		code, text string
	}{
		{errMissingTrack, "missing_track", "旧包没有事件轨，无法逐条查询或判断有无事件。请按时刻定位。"},
		{errUnpacked, "unpacked", "尚无受控归档，请所有者先运行 pack。"},
		{errDestination, "destination", "请在库外同一卷选择新文件，避免链接及已存在的路径。"},
		{errOutput, "limit", "响应或脚本过大，请缩短区间或分批播放。"},
		{compat.ErrIdentity, "identity", "参考必须来自同一份获准的材料。"},
		{synctime.ErrIdentity, "identity", "校时需要同一份导出。"},
		{synctime.ErrClock, "clock", "同局锚点不一致，拒绝对齐。"},
		{synctime.ErrSource, "reference", "无法核对校时来源。"},
		{synctime.ErrInsufficient, "unverified", "有效校时锚点不足。"},
		{playclock.ErrCommand, "usage", "播放命令、参数或倍率无效。"},
		{playclock.ErrRange, "range", "播放时刻超出可用范围。"},
		{playclock.ErrLimit, "limit", "事件过多，请缩短播放区间。"},
		{playclock.ErrSource, "integrity", "播放来源不一致。"},
		{playclock.ErrSuperseded, "stale", "已取消旧的播放请求。"},
		{replaypack.ErrInvalid, "integrity", "归档损坏或版本不支持，请核对来源并重新建包。"},
		{replaypack.ErrRange, "range", "归档时刻或区间无效。"},
		{replaypack.ErrStale, "stale", "旧跳转已经失效。"},
		{replaypack.ErrIdentity, "identity", "归档来源与原始材料不一致。"},
		{io.EOF, "end", "当前方向没有更多事件。"},
		{errUsage, "usage", "命令或参数有误。运行 intake help 查看用法。"},
		{errHome, "library", "无法安全打开资料库。请指定受信操作员的私有目录，目录权限须为 0700。"},
		{errCleanup, "cleanup", "授权已失效，清理尚未完成。请核对库目录权限后重新打开。"},
		{access.ErrName, "name", access.ErrName.Error()},
		{access.ErrPassword, "password", access.ErrPassword.Error()},
		{access.ErrTaken, "taken", access.ErrTaken.Error()},
		{access.ErrDenied, "denied", "凭据无效或资源不可用。请重新登录并核对授权。"},
		{jobs.ErrNotFound, "denied", "任务不可用。请核对当前账户及任务编号。"},
		{jobs.ErrInvalidState, "state", "当前任务状态不允许此操作。请用 status 核对后再试。"},
		{jobs.ErrInputChanged, "input_changed", "材料已变更。请用 import 重新登记。"},
		{jobs.ErrLimit, "limit", "材料或任务数超过上限。请检查大小、包内条目及活动任务。"},
		{ingest.ErrLimit, "limit", "材料超限。请检查文件大小与包内条目。"},
		{context.Canceled, "canceled", "任务已取消。可用 retry 重新尝试。"},
		{context.DeadlineExceeded, "timed_out", "任务已超时。请调整 -timeout 后重试。"},
		{jobs.ErrInterrupted, "interrupted", "任务已中断。请查看 status 并用 retry 重试。"},
		{jobs.ErrWorker, "worker", "处理异常，已隔离该次导入。请检查原件后重试。"},
		{errIntegrity, "integrity", "资料库内容校验失败。请从获准原件恢复后重试。"},
		{ingest.ErrIntegrity, "integrity", "原件快照校验失败。请核对来源和库内副本。"},
		{ingest.ErrFormat, "format", "文件路径、格式或内容无效。请核对普通录像、平铺 ZIP 或状态表。"},
		{capability.ErrMismatch, "mismatch", capability.ErrMismatch.Error()},
		{capability.ErrUntrusted, "integrity", capability.ErrUntrusted.Error()},
		{replayport.ErrIdentity, "identity", "该材料无法作为普通录像重演。请核对原件来源。"},
		{alignment.ErrIdentity, "identity", "对照需要同一状态表清单。请核对两份已授权的导出。"},
		{alignment.ErrOrder, "order", "对照记录乱序。请检查原表。"},
		{alignment.ErrReference, "reference", "参考表不合格。请检查对照材料。"},
		{errRow, "row", "没有可核对的记录。请检查表名和从 1 开始的行号。"},
	} {
		if errors.Is(err, p.err) {
			return &problem{p.code, p.text, nil}
		}
	}
	return &problem{"failed", "操作失败。请核对输入、权限与存储空间后重试。", nil}
}

func render(c request, r response) ([]byte, error) {
	var b bytes.Buffer
	if c.json {
		err := json.NewEncoder(&b).Encode(r)
		return b.Bytes(), err
	}
	if r.Error != nil {
		fmt.Fprintf(&b, "失败 [%s] %s\n", r.Error.Code, r.Error.Message)
	}
	switch {
	case r.Job != nil:
		jobText(&b, r.Job)
	case r.Error != nil:
		if r.Block != nil {
			fmt.Fprintf(&b, "损坏块 %d，影响 %d 至 %d ms，原因 %s。\n", r.Block.ID, r.Block.FirstMS, r.Block.LastMS, r.Block.Reason)
		}
		if r.Sync != nil {
			fmt.Fprintln(&b, r.Sync.Status, r.Sync.Reason)
		}
	case r.Help != "":
		b.WriteString(r.Help)
	case r.Token != "":
		fmt.Fprintln(&b, r.Token)
	case r.Link != "" && c.name == "share-view":
		fmt.Fprintf(&b, "受限分享已生效。收件人可运行 intake view %s AT_MS\n", r.Link)
	case r.Link != "":
		fmt.Fprintf(&b, "已分享。收件人可运行 intake open %s\n", r.Link)
	case r.Name != "":
		fmt.Fprintln(&b, "账户", r.Name)
	case r.Materials != nil:
		fmt.Fprintf(&b, "本账户材料共 %d 份\n", len(*r.Materials))
		for _, m := range *r.Materials {
			fmt.Fprintln(&b, m.ID, m.Kind, m.Parser)
		}
	case r.Material != nil:
		m := r.Material
		fmt.Fprintln(&b, "材料", m.ID, m.Kind, "解析修订", m.Parser)
		fmt.Fprintln(&b, "清单 SHA256", m.Manifest)
		if m.Recording != nil {
			fmt.Fprintln(&b, "原件 SHA256", m.RecordingSHA)
			fmt.Fprintf(&b, "指令包 %d 个。仅记录下令，目标位置不证明到达。\n", len(m.Recording.Timeline))
		}
		for _, v := range m.Transports {
			fmt.Fprintln(&b, "封装 SHA256", v)
		}
		supportText(&b, m.Support)
		fmt.Fprintln(&b, "用 row 查询原表行。带 -json 查看全部原件指令和缺口。")
	case isNew(c.name):
		archiveText(&b, c, r)
	case r.Support != nil:
		supportText(&b, *r.Support)
	case r.Replay != nil:
		fmt.Fprintf(&b, "重演不支持 [%s] 缺少获准引擎。保留 %d 个实读指令包，可用 inspect 核对缺轨。\n", r.Replay.Status, r.Replay.Commands)
	case r.Alignment != nil:
		a := r.Alignment
		fmt.Fprintf(&b, "同份导出表转录对照 %s，%s。不能证明原件重演。\n", a.Status, a.Reason)
		for _, tr := range a.Tracks {
			fmt.Fprintf(&b, "%s 参考 %d 匹配 %d 遗漏 %d 多出 %d 偏差 %d 未知值 %d\n", tr.Name, tr.Expected, tr.Matched, tr.Missing, tr.Extra, tr.Wrong, tr.UnknownValues)
		}
		if a.First != nil {
			fmt.Fprintln(&b, "首差")
			json.NewEncoder(&b).Encode(a.First)
		}
	case r.Record != nil:
		fmt.Fprintln(&b, "原始记录", c.args[1], "行", c.args[2])
		if err := json.NewEncoder(&b).Encode(r.Record); err != nil {
			return nil, err
		}
	default:
		fmt.Fprintln(&b, c.name, "已完成")
	}
	return b.Bytes(), nil
}

func stage(name string) string {
	names := map[string]string{"queued": "排队", "pinning": "核对排队材料", "snapshot": "读取材料", "running": "运行中", "parsing": "正在解析", "waiting_duplicate": "等待同内容任务", "validating": "校验", "archiving": "归档", "publishing": "提交", "playable": "可回看", "waiting_analysis": "待分析", "succeeded": "成功", "failed": "失败", "canceled": "已取消", "timed_out": "已超时", "interrupted": "已中断"}
	if v := names[name]; v != "" {
		return v
	}
	return name
}

func jobText(b *bytes.Buffer, j *jobs.Job) {
	fmt.Fprintf(b, "任务 %s 第 %d 次尝试  %s  阶段 %s\n", j.ID, j.Attempt, stage(j.State), stage(j.Stage))
	if j.Total > 0 {
		fmt.Fprintf(b, "进度 %d / %d\n", j.Done, j.Total)
	}
	for _, ev := range j.Events {
		fmt.Fprintf(b, "  第 %d 次  %s  %s\n", ev.Attempt, stage(ev.State), ev.Error)
	}
	if j.MaterialID != "" {
		fmt.Fprintln(b, "材料", j.MaterialID)
		if j.Reused {
			fmt.Fprintln(b, "已复用同一材料版本。")
		}
		fmt.Fprintln(b, "可回看", yn(j.Playable), "轨道", j.Track, "待分析", yn(j.PendingAnalysis))
		fmt.Fprintln(b, "用 intake inspect", j.MaterialID, "核对实读范围与缺轨。")
	} else if j.Error != "" {
		fmt.Fprintln(b, "未发布", j.Error, "。核对后运行 intake retry", j.ID)
	} else if j.State == "queued" {
		fmt.Fprintln(b, "运行 intake run", j.ID, "开始解析。")
	}
}

func yn(v bool) string {
	if v {
		return "是"
	}
	return "否"
}

func supportText(b *bytes.Buffer, r capability.Report) {
	k := r.Key
	fmt.Fprintf(b, "构建 %d  存档码 %s  来源 %s  格式 %s  协议 %s\n", k.Build, r.SaveCodeHex, k.Source, k.Format, k.Protocol)
	fmt.Fprintln(b, "规则", k.Rules, "模组", k.Mod, "模式", k.Mode, "视角", k.View, "平台", k.Platform)
	fmt.Fprintln(b, "可读", yn(r.Readable), "可重演", yn(r.Replayable), "可续演", yn(r.Resumable))
	for _, reason := range r.Reasons {
		fmt.Fprintln(b, reason)
	}
	for _, track := range r.Tracks {
		label := "缺轨"
		if track.Readable {
			label = "可读"
		}
		fmt.Fprintf(b, "%s  %s (%s)  %s / %s  %s\n", label, track.Label, track.Name, track.Source, track.Provider, track.Precision)
		if track.Readable {
			fmt.Fprintf(b, "  %d 点，首末实读 %d 至 %d ms，正间隔 %d 至 %d ms，共 %d 段\n", track.Samples, track.FirstMS, track.LastMS, track.MinIntervalMS, track.MaxIntervalMS, len(track.Segments))
		}
		for _, reason := range track.Reasons {
			fmt.Fprintln(b, " ", reason)
		}
		if len(track.Gaps) > 0 {
			g := track.Gaps[0]
			fmt.Fprintf(b, "  缺口 %d 处。首处 %s，时间 %d 至 %d ms，窗口 %d，行 %d，字节 [%d,%d)\n", len(track.Gaps), g.Reason, g.FirstMS, g.LastMS, g.Window, g.Row, g.ByteStart, g.ByteEnd)
		}
	}
	fmt.Fprintln(b, "用 intake -json support 加材料编号查看逐段时间和所有缺口。")
}

func archiveText(b *bytes.Buffer, c request, r response) {
	if len(r.Missing) > 0 || r.Migrate != nil {
		fmt.Fprintln(b, "旧包迁移仅保留筛选后实体与地形。事件、玩家、动作、代次和视野缺测。")
	}
	switch {
	case r.History != nil:
		if r.Support != nil {
			supportText(b, *r.Support)
		}
		fmt.Fprintln(b, "同源历史比对。真实引擎重演未核验。首差及适用范围如下。")
		json.NewEncoder(b).Encode(r.History)
		if r.Alignment != nil {
			fmt.Fprintln(b, "独立转录核对", r.Alignment.Status, r.Alignment.Reason)
		}
	case r.Sync != nil:
		s := r.Sync
		fmt.Fprintf(b, "校时 %s，匹配 %d 对，%d 个不同时点，首末 %d 至 %d ms，最大偏差 %d ms。\n", s.Status, s.Matched, s.DistinctMS, s.FirstMS, s.LastMS, s.MaxErrorMS)
	case r.View != nil:
		fmt.Fprintf(b, "玩家观测 窗 %d，实读 %d ms。记忆位置只代表最后所见。\n", r.View.Window, r.View.AtMS)
		for _, v := range r.View.Entities {
			if v.X != nil && v.Y != nil && v.LastSeenMS != nil {
				fmt.Fprintf(b, "对象 %d 第 %d 代 坐标 (%g, %g) 最后所见 %d ms 失视 %s\n", v.ID, v.Generation, *v.X, *v.Y, *v.LastSeenMS, yn(v.Remembered))
			}
		}
	case r.Play != nil:
		fmt.Fprintln(b, "播放步骤，时刻单位为游戏毫秒。")
		json.NewEncoder(b).Encode(r.Play)
	default:
		frame, events := r.Seek, r.Events
		if r.Offline != nil {
			frame, events = r.Offline.Frame, r.Offline.Events
		}
		if frame != nil {
			fmt.Fprintf(b, "目标 %d ms，窗口 %d，实读 %d ms，实体记录 %d 条。\n", *r.Requested, frame.Window, frame.AtMS, len(frame.Entities))
			if frame.Window < 0 || frame.AtMS != *r.Requested {
				fmt.Fprintln(b, "目标时刻缺少实读窗，未推算中间状态。")
			}
		} else if events != nil {
			fmt.Fprintf(b, "区间内事件 %d 条\n", len(*events))
			for _, v := range *events {
				fmt.Fprintf(b, "%d ms %s 原行 %d %s\n", v.AtMS, v.Source, v.Row, v.Kind)
			}
		} else {
			m := r.Pack
			switch {
			case r.Offline != nil:
				m = &r.Offline.Manifest
			case r.Migrate != nil:
				m = r.Migrate
			case r.Export != nil:
				m = r.Export
			case r.Verify != nil:
				m = r.Verify
			}
			if m != nil {
				fmt.Fprintf(b, "归档 %s 完成，来源 %s，%d 块，%d 至 %d ms，%d 字节。\n根摘要 %s\n", c.name, m.Origin, len(m.Blocks), m.FirstMS, m.LastMS, m.Size, m.RootSHA256)
			}
		}
		fmt.Fprintln(b, "离散观测，不能证明原件重演。用 -json 查看明细。")
	}
}
