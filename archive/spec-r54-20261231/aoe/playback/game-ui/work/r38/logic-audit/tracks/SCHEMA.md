# 逻辑一致性验收台账行格式（子轨共用）

输出两份文件到本目录：
- `tracks/<track>.tsv`：制表符分隔，表头固定为 7 列：
  `rule_id	statement	status	impl_ref	evidence	gap	note`
  - rule_id：规范编号（如 CAM-03、HUD-F-08-07、COL-02、SP-13、MUS-03、SFX-02、ST-01）
  - statement：规范陈述一句话（≤180 字，可核对）
  - status：只允许 `ALIGNED` | `PARTIAL` | `ABSENT` | `CONFLICT` | `UNPROVEN` | `OPTIN`
    - ALIGNED＝默认路径实现与规范一致（代码位与依据都写得出）
    - PARTIAL＝部分实现/缺条件/缺数据
    - ABSENT＝规范有要求、默认路径没有实现
    - CONFLICT＝当前默认行为与规范明确相反，或默认启用了规范标为"无依据/拟合/不得启用"的东西
    - UNPROVEN＝静态无法判定（或规范本身未解）
    - OPTIN＝实现存在但只在显式开关后生效、默认关
  - impl_ref：`public/app.js:1234` 或 `未找到` 等（file:line 形式，多个用 ; 分隔）
  - evidence：判定依据（规范出处 + 代码事实/数值），≤200 字
  - gap：与规范差距或未解项，≤120 字
  - note：可选
- `tracks/<track>.md`：说明范围、被测版本哈希、覆盖统计（各类计数）、发现的问题清单（按严重度：CONFLICT 优先）、未核对规则列表与原因。

硬性规则：
1. 只读静态核对；不得改 `playback/game-ui/public/` 下任何文件，不得启动浏览器/游戏。
2. 被测版本固定为 `public/app.js` sha256 前缀 b4812c6d6bc71f0c（R37-MERGE2 正式默认）；先 `shasum -a 256` 确认，若与 R38 并发改动不一致要以你读到的实际 sha 记录。
3. 规范以 `work/p1-spec/<track>/SPEC-FINAL.md` 为终版（camera 无 SPEC-FINAL.md，以 SPEC.md 含第四轮补证为准；fog 以 SPEC.md + THIRD/FOURTH 为准；sfx 以 SPEC.md + VARIANT-ARBITRATION.md 为准；voice 以 SPEC.md+THIRD 为准；engine 以 SPEC.md 为准）。
4. 每条规则都要有一行；多条编号被合并陈述的（如 "FX-07～FX-10"）按编号逐条列出或注明合并。
5. 判定要诚实：代码里找不到就写 ABSENT/UNPROVEN，不要推测。
