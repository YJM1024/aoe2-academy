package intake

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/alignment"
	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/jobs"
	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/replayport"
)

const help = `帝国学院 · 接入 V0.2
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

脚本可将 -json 置于命令前，输出单行 JSON。请核对退出码及完整性。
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
	case r.Help != "":
		b.WriteString(r.Help)
	case r.Token != "":
		fmt.Fprintln(&b, r.Token)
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
