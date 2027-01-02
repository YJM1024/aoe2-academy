# take20back · takeover

review-962aa73facb5 · review-477e4aa81ecc · 2026-12-27T11:36:31.816Z · gpt-6.3-astra / xhigh

归档对应 b45e2cb9d5b4ca3c0b3908de7ed1bc9d532638eea4681ca61cc20977a4ce5765

---

**T036 · take20 后端与服务岗｜第二轮通过**

首尾核包均为第 10 阶段 204 项，完整摘要 `b45e2cb9d5b4ca3c0b3908de7ed1bc9d532638eea4681ca61cc20977a4ce5765`。额度首尾均 58%，同周期。仅查同版清单内材料，执行离线演算，未修改文件。

**裁决**　独立后端团队可以仅凭此包拆分开发、编制接口契约和验收用例。首轮待核的关键行为均有对应依据，未发现阻止本岗开始开发的设计缺口。结论限课堂合成设计。

### 1. 从研究检索到效果出站

实跑 `10A-index.py` 的 `wire_exercise`，十份材料归九局，分页 4/4/1，撤 FG-05 后 4/4。游标按授权查询域、全体选择摘要、原页长和末局号生成。`af` 返回 200 PARTIAL，六局七窗，FG-08 目标未知。`10A.md` §4 补足首轮假设，search 与 freeze 仅绑定前缀权限，不能为方便重放额外要求后轨权。selection、成员 fingerprint 和冻结摘要各有用途，须分别验证。

`10AD-check.py` 的 `check_blind`、`check_effect_order`、`check_stage_consistency` 通过。实际全案取件顺序为 q1、q1、q2、q1、q2、q8、q1、q2、q8，另核适用 C5。资格冻结可在后轨全部不可读时完成。七窗选择全部封存前不得取结果，封存错误时结果字段读取次数为零。交接处更换原件的停止、末次核对、权限、投递和隔离检查分别覆盖 110、21、16、24、7 项。

`receipts.effect` 的 d1 实测 200 PARTIAL，采用 4/6、按局出现 3/5、按期 3/6、共同可判五窗，差值 1/6，补全范围 −1/10 至 5/12。默认汇总票无明细权，另签审计票且换键才可取 detail。`receipts.py` 全部演算通过，含失权、同代换体、复授及错窗 1555 改 1556 两次公开投影相同但内部修订变化，旧键仍返回 410。EC-01 前缀同键改读 EC-02 为 409，交回前撤权为 403，原账不变。编辑缺 FG-05 即使旧包已退役仍为 403，有定位权的新键取退役件才为 410。

### 2. 逐字报文及执行顺序

首轮自拟 u1 成功 data 有误。实测应返回准许类别，expected 仅在请求里。

```json
{"wire":"study/1","key":"u1","op":"evolve.review","study":"R-EARLY","rev":"V2","snapshot":"Early-2","body":{"expected":"r7","evaluation":"v68","verdict":"limited"}}
{"wire":"study/1","key":"u1","status":200,"code":"OK","snapshot":"Early-2","data":{"decision":"d8","verdict":"limited","families":["BLOCK","EARLY"]}}
```

同状态同键重取逐字相同、状态不变。撤权后重放同一请求实返

```json
{"wire":"study/1","key":"u1","status":403,"code":"DENIED","snapshot":null,"data":null}
```

同一 u2 在 u1 前或租约开界 6000 提交均为 409，已知未提交的本地故障为 503。审批通过后在 5003 生效。以下是本轮期末实测。

```json
{"wire":"study/1","key":"u3","op":"evolve.observe","study":"R-EARLY","rev":"V2","snapshot":"Early-3","body":{"expected":"r8","period":"p1"}}
{"wire":"study/1","key":"u3","status":200,"code":"OK","snapshot":"Early-3","data":{"finding":"N26/p1","state":"fenced","pointer":"r8","observed_ms":86405003,"first_stop_ms":86405003,"net":92,"p95_ms":251,"breaches":["latency"],"gaps":[]}}
```

### 3. 演化、补件与回退

`10E.py` 的 exercise 实得 P/Q 各三组、合计 36 窗，扫描 36/36、初始凭据 30/30、已核与交付各 17/17。基线和影子费分别 274、240 edu，最近秩 p95 为 190、240 毫秒。两独立问题组可提前复核，严重事项即时触发，不能等待周期结束。

期末纯时延告警后 u2 回查 410，u4 以 b68 另批 d9，仅准 BLOCK。旧件无效时 u5 为 409，有效时产生 r9，内容修订 7，历史两事件、两投递意图保持一致。五步逐次立即重放均无重复副作用。另从 5003 启用，偏移 7 实结 401，5012 首查 u2 即停用、回 410，u3 记 5010 首停，p95 空，u4/u5 均 409。首轮笼统回退条件须收紧，超费不能走本题纯时延恢复。

`10EF-check.py` 实跑五份合法卷及二十次异卷接错、十一处分批结算、期末前后八例和连续补件。`10E.py` 的 `intake_regression` 另验十八个时点边界、七次改件、八个端点等。须分别持久保存业务发生、实际收件、首停、发现和受理时刻，公开读数相同也不能互换前序。

### 4. 重算与未验边界

`10F.py` 的 messages、wire_walk、accounts、revoke 通过。F 独立用 R-FERRY/V1/Ferry-1，八局预算 46，已含本地失败与续跑。Q 七成一败，S 同键续跑、异键复用 c1 拒绝。T 实结 16，缺 O0:26-C 和独立留出，仍为 PARTIAL，不得用于切换。外账未明保留占用查原单，账例冲正后实结 72、占用 25、余额 3。十一旧句柄复授后仍拒。

工程须另验实际许可签发、原件可信存储、并发事务与分区切换、时间来源、外账及撤权传播。F 的 wire_walk 是固定报文转录，E 使用内存状态，未验证真实持久化和网络故障，未整跑全部专业套件。以上均已在 `10A.md` §4、`10D.md` §5、`10E.md` §5–7、`10F.md` §4–7 与 `contract.md` 明确边界，不影响本岗设计接手。
