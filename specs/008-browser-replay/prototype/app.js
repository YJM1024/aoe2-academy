// SG-02 and FG-01 are public, synthetic review fixtures. This offline demonstrator
// models the visible projection. A protected session must project BEFORE delivery.
(() => {
'use strict';
// Exact logical copies for file: URLs, copied from contracts/{world,cases}.json.
const world = {"match":"SG-02","facts":"S1","rules":"D1","build":"demo-1","source":"studio","revision":1,"scope":"原创离散合成局。整包是供方内部样例。全图、玩家视角均须另行获准，投影后再交付。","coverage":{"tracks":["objects","players","views","events","signals","media"],"complete_half_open_ms":[[0,4000],[5000,6000]],"terminal_ms":6000,"gap_half_open_ms":[[4000,5000]],"independent_bases_ms":[0,5000],"precision":{"time_ms":1,"position_tiles":0.5,"heading_deg":1,"progress_pct":1,"order":"source"},"semantics":"全轨同钟，整数游戏毫秒。区间内变化仅发生在事件前缀，下一变化前值保持。帧含该刻全部事件，末点可查。缺窗无状态与事件证据，恢复基帧无前驱。"},"map":{"id":"marsh","width":12,"height":8,"coordinates":"西北角为 [0,0]，x 向东、y 向南。xy 是中心，所属格逐轴向下取整，格域左闭右开。朝向北 0 度，顺时针递增。","legend":{".":"草甸","r":"芦苇","=":"浅滩","~":"深水"},"rows":[".....r~~r...","..r..r~~r...",".....r==....",".....===....",".....r==r...","..r...~~r...",".....r~~r...",".....r~~r..."],"height_tiles":["000000000000","011000000000","011000000000","000000000000","000000000000","000000000110","000000000110","000000000000"],"walkable_terrain":[".","r","="],"nodes":[{"cell":[2,1],"resource":"reed","remaining":30},{"cell":[8,4],"resource":"reed","remaining":0}],"cell_rule":"行按 y、列按 x 从 0 起。高度每个数字为格高，地表通行另扣工坊、烽台的中心所在一格。行人占中心所在格，不由地形推出实际路径。两处芦苇资源是固定教学读数，单位束，其他格无资源点。当前可见才读余量，末见只保留获准快照。","sight":{"west":{"visible_x":[0,6],"explored_x":[0,7]},"east":{"visible_x":[4,12],"explored_x":[3,12]}},"sight_rule":"每行共用左闭右开列区间。现见格可看地形，已探非现见格仅保留静态地形及获准的末见。未探格未知。对象现见取 views 中的清单。"},"roster":{"A":{"side":"west"},"B":{"side":"east"}},"observers":{"U":"A","V":"B","all":"world"},"projection":{"enemy_fields":["owner","kind","xy","heading_deg","hp","action.kind"],"player":"仅本方资源、己方对象、本观察轨及现见敌方白名单。末见仅用 last_seen 内有时标的历史值。现见与信号不证明注意。玩家名册两方公开，敌方总数及隐蔽变化不公开。","events":"audience 限定可获事件提示的视角，绝不下发原始 set、其他视角或全局序号。signals 为单独的观察提示，不额外占前缀。media.event 引用事件 id，投影时再核对视角、当前授权和截止。","lifecycle":"按原号#代次识别。对象表列出本刻所有在场对象，末见不计入现见数。null 表示明确无当前命令。缺证用 unknown，零是实值。","time":"末见取离开视野前最后一次对象观测的时标，持值不刷新时标。reuse.last_confirmed_ms 仅指全图可证明旧代在场的最后一个整数毫秒。"},"reuse":{"old":"7#1","last_confirmed_ms":3999,"end_ms":"unknown","end_reason":"unknown","new":"7#2","first_confirmed_ms":5000,"birth_ms":"unknown"},"queue_rule":"工坊受理 cart-1 时扣 30 木，启动才开始生产。本例取消时全退。order 是当前指令，改令实际生效前 action 仍可引用原指令。","frames":[{"at_ms":0,"prefix":0,"objects":{"1#1":{"owner":"A","kind":"worker","xy":[2.5,3.5],"heading_deg":0,"hp":10,"action":{"kind":"build","target":"2#1"}},"2#1":{"owner":"A","kind":"workshop","xy":[2.5,2.5],"heading_deg":180,"hp":20,"action":{"kind":"building"},"progress_pct":25,"queue":[],"order":null},"7#1":{"owner":"B","kind":"scout","xy":[4.5,3.5],"heading_deg":90,"hp":12,"action":{"kind":"move","order":"east"},"order":{"id":"east","state":"active","to":[7.5,3.5]}},"9#1":{"owner":"B","kind":"beacon","xy":[9.5,2.5],"heading_deg":270,"hp":50,"action":{"kind":"idle"}}},"players":{"A":{"resources":{"wood":120,"food":0}},"B":{"resources":{"wood":55,"food":20}}},"views":{"U":{"sight":"west","visible":["1#1","2#1","7#1"],"last_seen":{}},"V":{"sight":"east","visible":["7#1","9#1"],"last_seen":{}}}},{"at_ms":1000,"prefix":1,"objects":{"1#1":{"owner":"A","kind":"worker","xy":[2.5,3.5],"heading_deg":0,"hp":10,"action":{"kind":"build","target":"2#1"}},"2#1":{"owner":"A","kind":"workshop","xy":[2.5,2.5],"heading_deg":180,"hp":60,"action":{"kind":"building"},"progress_pct":75,"queue":[],"order":null},"7#1":{"owner":"B","kind":"scout","xy":[5.5,3.5],"heading_deg":90,"hp":12,"action":{"kind":"move","order":"east"},"order":{"id":"east","state":"active","to":[7.5,3.5]}},"9#1":{"owner":"B","kind":"beacon","xy":[9.5,2.5],"heading_deg":270,"hp":50,"action":{"kind":"idle"}}},"players":{"A":{"resources":{"wood":120,"food":0}},"B":{"resources":{"wood":55,"food":20}}},"views":{"U":{"sight":"west","visible":["1#1","2#1","7#1"],"last_seen":{}},"V":{"sight":"east","visible":["7#1","9#1"],"last_seen":{}}}},{"at_ms":2000,"prefix":1,"objects":{"1#1":{"owner":"A","kind":"worker","xy":[2.5,3.5],"heading_deg":0,"hp":10,"action":{"kind":"idle"}},"2#1":{"owner":"A","kind":"workshop","xy":[2.5,2.5],"heading_deg":180,"hp":80,"action":{"kind":"idle"},"progress_pct":100,"queue":[],"order":null},"7#1":{"owner":"B","kind":"scout","xy":[6,3],"heading_deg":0,"hp":12,"action":{"kind":"move","order":"north"},"order":{"id":"north","state":"active","to":[6,2.5]}},"9#1":{"owner":"B","kind":"beacon","xy":[9.5,2.5],"heading_deg":270,"hp":50,"action":{"kind":"idle"}}},"players":{"A":{"resources":{"wood":120,"food":0}},"B":{"resources":{"wood":55,"food":20}}},"views":{"U":{"sight":"west","visible":["1#1","2#1"],"last_seen":{"7#1":{"at_ms":1000,"prefix":1,"owner":"B","kind":"scout","xy":[5.5,3.5],"heading_deg":90,"hp":12,"action":{"kind":"move"}}}},"V":{"sight":"east","visible":["7#1","9#1"],"last_seen":{}}}},{"at_ms":3000,"prefix":0,"objects":{"1#1":{"owner":"A","kind":"worker","xy":[2.5,3.5],"heading_deg":0,"hp":10,"action":{"kind":"idle"}},"2#1":{"owner":"A","kind":"workshop","xy":[2.5,2.5],"heading_deg":180,"hp":80,"action":{"kind":"idle"},"progress_pct":100,"queue":[],"order":null},"7#1":{"owner":"B","kind":"scout","xy":[6,2.5],"heading_deg":0,"hp":12,"action":{"kind":"idle"},"order":null},"9#1":{"owner":"B","kind":"beacon","xy":[9.5,2.5],"heading_deg":270,"hp":50,"action":{"kind":"idle"}}},"players":{"A":{"resources":{"wood":120,"food":0}},"B":{"resources":{"wood":55,"food":20}}},"views":{"U":{"sight":"west","visible":["1#1","2#1"],"last_seen":{"7#1":{"at_ms":1000,"prefix":1,"owner":"B","kind":"scout","xy":[5.5,3.5],"heading_deg":90,"hp":12,"action":{"kind":"move"}}}},"V":{"sight":"east","visible":["7#1","9#1"],"last_seen":{}}}},{"at_ms":5000,"prefix":0,"objects":{"1#1":{"owner":"A","kind":"worker","xy":[2.5,3.5],"heading_deg":0,"hp":10,"action":{"kind":"idle"}},"2#1":{"owner":"A","kind":"workshop","xy":[2.5,2.5],"heading_deg":180,"hp":80,"action":{"kind":"idle"},"progress_pct":100,"queue":[],"order":null},"7#2":{"owner":"B","kind":"scout","xy":[4.5,3.5],"heading_deg":270,"hp":12,"action":{"kind":"idle"},"order":null},"9#1":{"owner":"B","kind":"beacon","xy":[9.5,2.5],"heading_deg":270,"hp":50,"action":{"kind":"idle"}}},"players":{"A":{"resources":{"wood":120,"food":0}},"B":{"resources":{"wood":55,"food":20}}},"views":{"U":{"sight":"west","visible":["1#1","2#1","7#2"],"last_seen":{}},"V":{"sight":"east","visible":["7#2","9#1"],"last_seen":{}}}},{"at_ms":6000,"prefix":0,"objects":{"1#1":{"owner":"A","kind":"worker","xy":[2.5,3.5],"heading_deg":0,"hp":10,"action":{"kind":"idle"}},"2#1":{"owner":"A","kind":"workshop","xy":[2.5,2.5],"heading_deg":180,"hp":80,"action":{"kind":"idle"},"progress_pct":100,"queue":[],"order":null},"7#2":{"owner":"B","kind":"scout","xy":[4.5,3.5],"heading_deg":270,"hp":12,"action":{"kind":"idle"},"order":null},"9#1":{"owner":"B","kind":"beacon","xy":[9.5,2.5],"heading_deg":270,"hp":50,"action":{"kind":"idle"}}},"players":{"A":{"resources":{"wood":120,"food":0}},"B":{"resources":{"wood":55,"food":20}}},"views":{"U":{"sight":"west","visible":["1#1","2#1","7#2"],"last_seen":{}},"V":{"sight":"east","visible":["7#2","9#1"],"last_seen":{}}}}],"events":[{"id":"build-1","at_ms":400,"prefix":1,"kind":"progress","actor":"2#1","audience":["U","all"],"set":{"objects.2#1.progress_pct":50,"objects.2#1.hp":40}},{"id":"step-1","at_ms":500,"prefix":1,"kind":"move","actor":"7#1","audience":["U","V","all"],"set":{"objects.7#1.xy":[5,3.5]}},{"id":"build-2","at_ms":900,"prefix":1,"kind":"progress","actor":"2#1","audience":["U","all"],"set":{"objects.2#1.progress_pct":75,"objects.2#1.hp":60}},{"id":"step-2","at_ms":1000,"prefix":1,"kind":"move","actor":"7#1","audience":["U","V","all"],"set":{"objects.7#1.xy":[5.5,3.5]}},{"id":"built","at_ms":1450,"prefix":1,"kind":"complete","actor":"2#1","audience":["U","all"],"set":{"objects.2#1.progress_pct":100,"objects.2#1.hp":80,"objects.2#1.action":{"kind":"idle"},"objects.1#1.action":{"kind":"idle"}}},{"id":"step-3","at_ms":1500,"prefix":1,"kind":"move","actor":"7#1","audience":["V","all"],"set":{"objects.7#1.xy":[6,3.5],"views.U.visible":["1#1","2#1"],"views.U.last_seen":{"7#1":{"at_ms":1000,"prefix":1,"owner":"B","kind":"scout","xy":[5.5,3.5],"heading_deg":90,"hp":12,"action":{"kind":"move"}}}}},{"id":"turn-issue","at_ms":1750,"prefix":1,"kind":"issue","actor":"7#1","audience":["V","all"],"set":{"objects.7#1.order":{"id":"north","state":"issued","to":[6,2.5]}}},{"id":"turn-accept","at_ms":1750,"prefix":2,"kind":"accept","actor":"7#1","audience":["V","all"],"set":{"objects.7#1.order":{"id":"north","state":"accepted","to":[6,2.5]}}},{"id":"turn-start","at_ms":1750,"prefix":3,"kind":"start","actor":"7#1","audience":["V","all"],"set":{"objects.7#1.order":{"id":"north","state":"active","to":[6,2.5]},"objects.7#1.action":{"kind":"move","order":"north"},"objects.7#1.heading_deg":0}},{"id":"step-4","at_ms":2000,"prefix":1,"kind":"move","actor":"7#1","audience":["V","all"],"set":{"objects.7#1.xy":[6,3]}},{"id":"queue-issue","at_ms":2100,"prefix":1,"kind":"issue","actor":"2#1","audience":["U","all"],"set":{"objects.2#1.order":{"id":"cart-1","state":"issued","item":"cart"}}},{"id":"queue-accept","at_ms":2100,"prefix":2,"kind":"accept","actor":"2#1","audience":["U","all"],"set":{"objects.2#1.order":{"id":"cart-1","state":"accepted","item":"cart"},"objects.2#1.queue":[{"id":"cart-1","item":"cart","state":"waiting","progress_pct":0}],"players.A.resources.wood":90}},{"id":"queue-start","at_ms":2100,"prefix":3,"kind":"start","actor":"2#1","audience":["U","all"],"set":{"objects.2#1.order":{"id":"cart-1","state":"active","item":"cart"},"objects.2#1.queue":[{"id":"cart-1","item":"cart","state":"active","progress_pct":0}],"objects.2#1.action":{"kind":"produce","order":"cart-1"}}},{"id":"queue-progress","at_ms":2400,"prefix":1,"kind":"progress","actor":"2#1","audience":["U","all"],"set":{"objects.2#1.queue":[{"id":"cart-1","item":"cart","state":"active","progress_pct":50}]}},{"id":"arrive","at_ms":2500,"prefix":1,"kind":"arrive","actor":"7#1","audience":["V","all"],"set":{"objects.7#1.xy":[6,2.5],"objects.7#1.action":{"kind":"idle"},"objects.7#1.order":null}},{"id":"queue-cancel","at_ms":2650,"prefix":1,"kind":"cancel","actor":"2#1","audience":["U","all"],"set":{"objects.2#1.order":null,"objects.2#1.queue":[],"objects.2#1.action":{"kind":"idle"},"players.A.resources.wood":120}}],"signals":[{"observer":"U","at_ms":1500,"prefix":1,"kind":"lost","subject":"7#1"}],"media":[{"id":"m-step","event":"step-2","cue":"splash","caption":"斥候在浅滩踏水","audience":["U","V","all"]},{"id":"m-built","event":"built","cue":"hammer","caption":"工坊完工","audience":["U","all"]},{"id":"m-turn","event":"turn-start","cue":"pivot","caption":"斥候转向北方","audience":["V","all"]},{"id":"m-stop","event":"arrive","cue":"halt","caption":"斥候停步","audience":["V","all"]}]};
const cases = {"edition":"008-r1/A","match":"FG-01","facts":"F1","build":"G1","rules":"G1","source":"ferry","revision":1,"nature":"教学摘录，仅供离线设计核算。以下全表属于获准核卷者，受限消费需另行投影。","clock":{"unit":"s","scale_ms":1000,"origin":[0,0],"offset_ms":0,"drift":0,"error_ms":[0,0],"precision":"题设秒点精确，段左闭右开，终点事件另列"},"map":{"id":"ferry-relations","name":"双汊渡口","kind":"relations","nodes":{"W":"西坡","F":"渡口","S":"南外路","G":"东门","I":"内侧"},"routes":{"short":["W","F","G"],"outer":["W","S","G"]},"assembly":"东门内侧","coordinates":"unavailable"},"seats":{"A":{"observer":"U","side":"蓝","civ":"法兰克"},"B":{"observer":"V","side":"红","civ":"不列颠"}},"groups":{"reserve":["a9","a10","a11","a12"],"detachment":["b4","b5","b6"],"attack":["r3","r4","h"]},"tracks":{"brief":"A 的训练计划、可动条件与路线表","intel":"侦察单位观测与 A 的收报是不同事件","action":"A 整队回援根 m1","opponent":"B 自身调动","world":"获准复核的全局过程","result":"获准揭晓的独立结算记录"},"coverage":{"default":"只认所列瞬时正证。未列不能判无，未收报不能当作已知。","exhaustive":[{"track":"action","root":"m1","query":"整队回援下令","from":[1512000,1],"through":[1540000,3],"proof":"E08"},{"track":"action","root":"m1","query":"行军中断","from":[1540000,3],"through":[1582000,1],"hits":0,"proof":"E08"}],"intervals":[{"track":"world","quality":"continuous","fact":"F被B控制且阻断近路","start":"block","end":"release","audience":["all"],"proof":"E07"},{"track":"world","quality":"continuous","fact":"attack持续压门","start":"pressure","end":"breach","audience":["all"],"proof":"E09"}],"missing":["全量帧","实测位置与朝向","连续视野","本时段库存和生产队列","声画原轨"]},"events":[{"id":"plan","at_ms":1488000,"prefix":1,"track":"brief","kind":"goal","group":"reserve","due_ms":1560000,"allow_equal":true,"target":"东门内侧","audience":["U","all"],"proof":"E06.a"},{"id":"split","at_ms":1496000,"prefix":1,"track":"opponent","kind":"dispatch","group":"detachment","target":"F","audience":["V","all"],"proof":"E07"},{"id":"spot","at_ms":1510000,"prefix":1,"track":"intel","kind":"scoutObservation","report":"敌方三骑向渡口移动","audience":["all"],"proof":"E06.d"},{"id":"receipt","at_ms":1512000,"prefix":1,"track":"intel","kind":"delivered","observed_ms":1510000,"report":"敌方三骑向渡口移动","valid_on_receipt":true,"audience":["U","all"],"proof":"E06.d"},{"id":"ready","at_ms":1512000,"prefix":1,"track":"brief","kind":"available","group":"reserve","duty":"W警戒","hard_lock":false,"audience":["U","all"],"proof":"E06.c"},{"id":"route","at_ms":1512000,"prefix":1,"track":"brief","kind":"routeTable","outer_u":84,"short_u":36,"speed_u_s":2,"prep_ms":0,"outer_guaranteed_to_due":true,"short_open_now":true,"short_requires_clear":true,"audience":["U","all"],"proof":"E06.b + layout.G1"},{"id":"block","at_ms":1534000,"prefix":1,"track":"world","kind":"control","zone":"F","owner":"B","short_blocked":true,"audience":["all"],"proof":"E07"},{"id":"confirm","at_ms":1536000,"prefix":1,"track":"intel","kind":"delivered","report":"渡口近路已阻断","audience":["U","all"],"proof":"E07"},{"id":"order","at_ms":1540000,"prefix":1,"track":"action","root":"m1","kind":"command","group":"reserve","route":"outer","to":"东门内侧","audience":["U","all"],"proof":"E08"},{"id":"accept","at_ms":1540000,"prefix":2,"track":"action","root":"m1","kind":"accepted","of":"order","audience":["U","all"],"proof":"E08"},{"id":"start","at_ms":1540000,"prefix":3,"track":"action","root":"m1","kind":"started","of":"accept","route":"outer","audience":["U","all"],"proof":"E08"},{"id":"pressure","at_ms":1550000,"prefix":1,"track":"world","kind":"contact","group":"attack","zone":"G","audience":["all"],"proof":"E09"},{"id":"breach","at_ms":1570000,"prefix":1,"track":"world","kind":"breached","zone":"G","audience":["all"],"proof":"E09"},{"id":"arrive","at_ms":1582000,"prefix":1,"track":"action","root":"m1","kind":"completed","of":"start","group":"reserve","where":"东门内侧","audience":["U","all"],"proof":"E08"},{"id":"release","at_ms":1590000,"prefix":1,"track":"world","kind":"controlIntervalEnded","zone":"F","audience":["all"],"proof":"E07"},{"id":"resign","at_ms":1680000,"prefix":1,"track":"result","kind":"resign","actor":"A","audience":["all"],"proof":"E11"},{"id":"end","at_ms":1680000,"prefix":2,"track":"result","kind":"settled","winner":"B","audience":["all"],"proof":"E11"}],"checks":[{"id":"F01","observer":"U","at":[1512000,1],"cutoff":[1512000,1],"expect":{"age_ms":2000,"travel_ms":42000,"latest_ms":1518000,"slack_ms":6000,"hidden":["split","spot","block","confirm","start","end"]}},{"id":"F02","observer":"all","at":[1534000,1],"expect":{"blocked":true}},{"id":"F03","observer":"U","at_ms":1534000,"expect":{"blocked":"unknown","report_age_ms":24000,"last_receipt":"receipt"}},{"id":"F04","observer":"U","at":[1536000,1],"expect":{"last_receipt":"confirm","since_latest_ms":18000,"global_start_disclosed":false}},{"id":"F05","observer":"U","at":[1540000,3],"walk":[0,1,2,3,2,1,0],"expect":{"stages":["未下令","下令","受理","实启","受理","下令","未下令"],"roots_at_start":1}},{"id":"F06","observer":"all","at":[1582000,1],"expect":{"actual_ms":42000,"late_goal_ms":22000,"late_breach_ms":12000}},{"id":"F07","observer":"all","at":[1582000,1],"remove":["breach"],"expect":{"late_goal_ms":22000,"late_breach_ms":"unknown","pressure_end":"unknown"}},{"id":"F08","observer":"V","at":[1496000,1],"expect":{"visible":["split"],"hidden":["plan"]}},{"id":"F09","observer":"U","at":[1540000,3],"cutoff":[1540000,2],"expect":{"status":"outside","retry":[1540000,2],"stage_after_retry":"受理"}},{"id":"F10","observer":"U","at":[1540000,3],"arrival_order":["start","order","accept","order"],"expect":{"consecutive_prefixes":[0,1,3,3],"roots":1}},{"id":"F11","observer":"U","at":[1540000,3],"conflict":{"copy":"order","route":"short"},"expect":{"root":"conflict","last_clean_prefix":0}},{"id":"F12","observer":"U","at":[1512000,1],"cutoff":[1512000,1],"error_override":{"receipt":[1511900,1512100]},"expect":{"receipt":"withheld","slack_ms":"unknown"}},{"id":"F13","observer":"all","at":[1582000,1],"clock_unaligned":["world"],"expect":{"late_goal_ms":22000,"late_breach_ms":"unknown"}},{"id":"F14","observer":"all","at":[1582000,1],"return_with":{"facts":"F2"},"expect":{"status":"revisionMismatch","old_selection":"cleared"}},{"id":"F15","observer":"U","at":[1512000,1],"try_split_group":["receipt","ready","route"],"expect":{"prefixes":[0,1],"internal_order":"unknown"}},{"id":"F16","observer":"U","at":[1540000,3],"remove":["accept"],"expect":{"accepted":"unknown","last_clean_prefix":1,"start":"isolatedRecord"}},{"id":"F17","observer":"U","at":[1582000,1],"expect":{"late_goal_ms":22000,"late_breach_ms":"unavailable"}},{"id":"F18","observer":"all","at":[1680000,1],"expect":{"winner":"unknown","resign":"A"}},{"id":"F19","observer":"all","at":[1680000,2],"expect":{"winner":"B","duration_ms":1680000}},{"id":"S01","match":"SG-02","observer":"U","at_ms":1000,"expect":{"visible":"7#1","xy":[5.5,3.5]}},{"id":"S02","match":"SG-02","observer":"U","at_ms":1500,"expect":{"hidden":"7#1","remembered_ms":1000,"follow":"stopped"}},{"id":"S03","match":"SG-02","observer":"U","at_ms":4000,"expect":{"status":"gap","live_objects":"unknown"}},{"id":"S04","match":"SG-02","observer":"U","at_ms":5000,"expect":{"visible":"7#2","xy":[4.5,3.5],"follow":"off","old_end_ms":"unknown"}},{"id":"S05","match":"SG-02","observer":"U","at_ms":6000,"expect":{"status":"lastPoint","next":"none"}}]};

const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const html = (selector, content) => {
  const el = $(selector);
  if (el.innerHTML !== content) el.innerHTML = content;
};
const put = (selector, content) => { $(selector).textContent = content; };
const action = name => '[data-action="' + name + '"]';
const button = (name, label, value='', style='', options='') =>
  '<button type="button" data-action="'+name+'" data-value="'+value+'" class="'+style+'" '+options+'>'+label+'</button>';
const icon = id => '<svg class="icon" aria-hidden="true"><use href="#i-'+id+'"></use></svg>';
const card = content => '<section class="card stack">'+content+'</section>';
const row = (...items) => '<div class="row">'+items.join('')+'</div>';
const pressed = on => 'aria-pressed="'+!!on+'"';
const narrow = matchMedia('(max-width:759px)');
const scene = window.ReplayScene;
const dialog = $('#dialog');
const names = {worker:'工人',workshop:'工坊',scout:'斥候',beacon:'烽台'};
const activities = {build:'正在建造工坊',building:'建造中',idle:'静止',move:'移动',produce:'生产中'};
const activity=o=>o.action.kind==='build' && !o.action.target?'施工中':activities[o.action.kind];
const direction = {0:'北',45:'东北',90:'东',135:'东南',180:'南',225:'西南',270:'西',315:'西北'};
const seats = {all:'全图核卷', U:'玩家 U', V:'玩家 V'};
const titles = {
  'build-1':'工坊建造 50%', 'build-2':'工坊建造 75%',
  built:'工坊建造 100%', lost:'失去视野', 'turn-issue':'转向 · 下令',
  'turn-accept':'转向 · 受理', 'turn-start':'转向 · 实启',arrive:'斥候到达',
  'queue-issue':'工坊 · 下令','queue-accept':'工坊 · 受理','queue-start':'工坊 · 实启',
  'queue-progress':'工坊生产 50%', 'queue-cancel':'取消生产 · 退回 30 木',
  route:'路线条件',block:'渡口近路阻断',confirm:'收到阻断确认',
  order:'回援 · 下令',accept:'回援 · 受理',start:'回援 · 实启',pressure:'开始压门',
  breach:'东门破口',release:'阻断记录结束'
};
const formatTime = (ms, precise) => [Math.floor(ms/60000),Math.floor(ms/1000)%60].map(v=>String(v).padStart(2,'0')).join(':')
  + (precise ? '.' + String(ms%1000).padStart(3,'0') : '');
const sg = () => state.sample === 'SG';
const asOf = () => state.mode==='ai' && !state.q;
const clock = t => formatTime(t,sg() || t%1000!==0);
function label(id) {
  if (asOf() && !has(id)) return '';
  if (sg()) {
    if (!accepted(id)) return '';
    const input=submissions.get(groups);
    return input.media.find(m=>m.event===id)?.caption || input.motion.get(id) || titles[id];
  } else {
    const e=accepted(id);
    if (!e) return '';
    if (e && !exactAt(e)) return recordNames[id]+'记录 · '+recordStamp(e);
    if (id==='arrive') return formation(e)+'到场';
    if (id==='ready') return formation(e)+'可动';
    if (id==='split') return 'B 派'+formation(e)+'前往'+(submissions.get(groups).map?.nodes[e.target]||e.target);
    // A report describes what was observed, independently of either roster.
    if (id==='spot' || id==='receipt') {
      const subject=e.report.replace(/^敌方|向渡口移动$/g,'');
      return id==='spot'?'侦察发现'+subject:'收到'+subject+'动向';
    }
  }
  if (id==='plan') return has('plan')?'约定 '+dueStamp(accepted('plan'))+' 交接':'交接计划';
  // Navigation can advertise a record without asserting its result.
  if (id==='resign') return has(id)?accepted(id).actor+' 认输':'认输记录';
  if (id==='end') return has(id)?'结算 · '+accepted(id).winner+' 胜':'结算记录';
  return titles[id];
}
const compare = (a,b) => a.at_ms-b.at_ms || a.prefix-b.prefix;
const at = () => ({at_ms:state.ms, prefix:state.prefix});
const title = group => group.events.map(e=>label(e.id)).filter(Boolean).join(' · ') || '记录锚';
// This reader supports the two S1 segments only. Check the supplied bounds
// before use, including when the coverage declaration itself is absent.
const gapStart=4000, gapEnd=5000;
const gap = ms => ms>=gapStart && ms<gapEnd;
const atBreak = () => sg() && state.ms===gapStart-1;
const forwardEnd = () => atBreak() || state.ms===world.coverage.terminal_ms;
// Keep the review fixture separate from the permission surface. Reopening a
// view never adds the missing record back to the same synthetic material.
let omitBreach=false, breachOffer=null, editSerial=0;
let state, groups, view, reset=0, tab='objects', expanded=false, drawerReturn, modalReturn;
let playing=false, playback=null, muted=true, audio, recent;
const voices = new Map();
const notify = text => put('#live',text);
const activeGroup = () => groups.find(g=>!compare(g,at()));
const prefixAt = t => groups.filter(g=>g.at_ms===t).at(-1)?.prefix || 0;
const has = id => groups.some(g=>compare(g,at())<=0 && g.events.some(e=>e.id===id)) &&
  knownByNow(accepted(id));
const visibleEvents=g=>asOf()?g.events.filter(e=>has(e.id)):g.events;
// Raw fixture accessor for the isolated mutation checks in proof/check.md.
const record = id => cases.events.find(e=>e.id===id);
const groupFor=id=>groups.find(g=>g.events.some(e=>e.id===id));
// Resolve the current seat's rows before selecting by key. Only the mock
// supplier sees the source, including copies for other audiences. Conflicting
// authorized copies never win by arrival order or by passing validation first.
const submissions=new WeakMap();
// JSON serialization drops named properties on arrays. Inspect containers
// before reading their entries, including any attached authorization.
const plainList=a=>Array.isArray(a) && Object.keys(a).length===a.length &&
  Object.keys(a).every((key,i)=>key===String(i));
const permits=(row,observer)=>plainList(row?.audience) && row.audience.includes(observer);
function uniqueRows(input,key=row=>row.id) {
  const rows=new Map(), conflicts=new Set();
  for (const row of input) {
    const id=key(row);
    if (!id || conflicts.has(id)) continue;
    if (!rows.has(id)) { rows.set(id,row); continue; }
    if (!equalData(rows.get(id),row)) {
      rows.delete(id);
      conflicts.add(id);
    }
  }
  return {rows,conflicts};
}
// A short key inherits this fixture's source. A repair row from another
// revision cannot fill a gap or create a same-key dispute in this one.
function equalData(a,b) {
  if (a===b) return true;
  if (!a || !b || typeof a!=='object' || typeof b!=='object' || Array.isArray(a)!==Array.isArray(b) ||
      (Array.isArray(a) && a.length!==b.length)) return false;
  const fields=Object.keys(a);
  return fields.length===Object.keys(b).length && fields.every(k=>Object.hasOwn(b,k) && equalData(a[k],b[k]));
}
const inScope=(scope,row,inherit=true)=>row && typeof row==='object' && Object.entries(scope).every(([k,v])=>
  (inherit && !Object.hasOwn(row,k)) || row[k]===v);
// Once the fixture and the row agree, an explicit copy of an inherited
// source field is redundant. Keep the grant, business data, and any unknown
// fields so a real conflict cannot be repaired by dropping evidence.
const sourceContent=(row,scope)=>Object.fromEntries(Object.entries(row).filter(([key])=>
  !Object.hasOwn(scope,key) && key!=='clock' && key!=='map'));
const declaredTo=(row,observer)=>!Object.hasOwn(row,'audience') || permits(row,observer);
const grantedTo=(e,observer)=>declaredTo(e,observer) && (!Object.hasOwn(e,'observer') || e.observer===observer);
const ferryScope={edition:'008-r1/A',match:'FG-01',facts:'F1',build:'G1',rules:'G1',source:'ferry',revision:1};
const ferryOrigin=e=>inScope(ferryScope,e) &&
  (e===cases || !Object.hasOwn(e,'map') || e.map==='ferry-relations');
// Compare only F1 clock declarations, never arbitrary business objects.
// An explicit table or vector clock must resolve to the same master clock.
function ferryClockData(source,links) {
  const identity=r=>ferryOrigin(r) &&
    (!Object.hasOwn(r,'audience') || plainList(r.audience) && r.audience.every(v=>typeof v==='string')) &&
    (!Object.hasOwn(r,'observer') || typeof r.observer==='string');
  if (!identity(source) || Array.isArray(source) || Object.hasOwn(source,'clock') ||
      !ferryKeys(source,clockFields)) return null;
  const data=sourceContent(source,ferryScope);
  const child=r=>{
    if (Object.hasOwn(r,'clock')) links.push(r.clock);
    return sourceContent(r,ferryScope);
  };
  const vector=(obj,key)=>{
    const list=obj[key];
    if (!identity(list) || !Array.isArray(list) || !ferryListKeys(list) ||
        !list.every(v=>typeof v==='number' || typeof v==='string')) return false;
    obj[key]=Object.assign([],child(list));
    return true;
  };
  for (const key of Object.keys(data)) {
    if (['origin','error_ms','clock_unaligned'].includes(key)) {
      if (!vector(data,key)) return null;
    } else if (['error_override','observed_error_override','due_error_override'].includes(key)) {
      const table=data[key];
      if (!identity(table) || Array.isArray(table) || !ferryKeys(table,Object.keys(recordNames))) return null;
      const entries=child(table);
      data[key]=entries;
      for (const id of Object.keys(entries))
        if (Object.hasOwn(recordNames,id) && !vector(entries,id)) return null;
    } else if (key!=='audience' && typeof data[key]==='object') return null;
  }
  return data;
}
function sameFerryClock(clock) {
  const pending=[{clock},{clock:cases.clock}], active=new Set(), checked=new Set();
  let reference;
  while (pending.length) {
    const {clock:c,done}=pending.pop();
    if (done) { active.delete(c); checked.add(c); continue; }
    if (checked.has(c)) continue;
    if (active.has(c)) return false;
    const links=[], data=ferryClockData(c,links);
    if (!data || reference && !equalData(data,reference)) return false;
    reference ||= data;
    active.add(c);
    pending.push({clock:c,done:true});
    for (const nested of links) pending.push({clock:nested});
  }
  return true;
}
const sameFerry=e=>inScope(ferryScope,cases,false) && ferryOrigin(e) &&
  (e===cases || !Object.hasOwn(e,'clock') || sameFerryClock(e.clock));
const ferryProof=(e,observer=state.observer)=>sameFerry(e) && grantedTo(e,observer);
// Only the declared G1 relation diagram can supply a path. Independent
// event records still name their own zones when the layout is unavailable.
function ferryLayout(observer) {
  const m=cases.map;
  if (!sameFerry(m) || !grantedTo(m,observer) || m.id!=='ferry-relations' || m.kind!=='relations' ||
      !ferryKeys(m,['id','kind','name','nodes','routes','assembly','coordinates']) ||
      m.name!=='双汊渡口' || m.assembly!=='东门内侧' || m.coordinates!=='unavailable' ||
      !equalData(m.nodes,{W:'西坡',F:'渡口',S:'南外路',G:'东门',I:'内侧'}) ||
      !m.routes || Array.isArray(m.routes) || !equalData(Object.keys(m.routes).sort(),['outer','short']) ||
      ![m.routes.short,m.routes.outer].every(path=>ferryList(path,observer,3)) ||
      !equalData([...m.routes.short],['W','F','G']) || !equalData([...m.routes.outer],['W','S','G'])) return null;
  return {id:m.id,nodes:{...m.nodes},routes:{short:[...m.routes.short],outer:[...m.routes.outer]}};
}
const ferryKeys=(r,allowed)=>Object.keys(r).every(k=>Object.hasOwn(ferryScope,k) ||
  ['clock','audience','observer','map'].includes(k) || allowed.includes(k));
function ferryList(list,observer,limit=Infinity) {
  return Array.isArray(list) && list.length<=limit && ferryProof(list,observer) && ferryListKeys(list);
}
function ferryListKeys(list) {
  if (plainList(list)) return true;
  if (Object.keys(list).length<list.length) return false;
  const indices=Array.from({length:list.length},(_,i)=>String(i));
  return indices.every(k=>Object.hasOwn(list,k)) && ferryKeys(list,indices);
}
// FG-01 F1 only. E06–E09 bind these specific identities to the teaching
// roles. A roster names a group in a record, never an observed headcount,
// a set of visible units, or a trajectory. No ID crosses the projection.
const ferryGroups={
  reserve:{alias:'回援编队',members:['a9','a10','a11','a12'],unit:'骑'},
  detachment:{alias:'分遣队',members:['b4','b5','b6'],unit:'骑'},
  attack:{alias:'进攻组',members:['r3','r4','h']}
};
function groupLabels(observer,rows) {
  const source=cases.groups, labels={};
  const allowed=sameFerry(source) && !Array.isArray(source) && grantedTo(source,observer) &&
    ferryKeys(source,Object.keys(ferryGroups));
  for (const event of ['plan','ready','order','arrive','split','pressure']) {
    const name=rows.get(event)?.group;
    if (!name || Object.hasOwn(labels,name) || !Object.hasOwn(ferryGroups,name)) continue;
    const role=ferryGroups[name];
    labels[name]=role.alias;
    if (!allowed || !Object.hasOwn(source,name)) continue;
    const list=source[name];
    if (!ferryList(list,observer,role.members.length) || !list.length || new Set(list).size!==list.length ||
        !list.every(id=>role.members.includes(id))) continue;
    // The attack group mixes siege engines and a separate escort.
    if (role.unit) labels[name]='一两三四'[list.length-1]+role.unit;
  }
  return labels;
}
const formation=e=>submissions.get(groups).labels[e.group];
// Q1 is a single inclusive source group. Clock errors are offsets, whereas
// the F12 override gives absolute bounds. Check both before deduplication:
// an out-of-scope copy cannot disclose an event or create a visible conflict.
const questionPoint={at_ms:1512000,prefix:1};
function inQuestion(e,observer) {
  return observer==='U' && exactClock(observer) && e.at_ms===questionPoint.at_ms &&
    e.prefix===questionPoint.prefix && ['receipt','ready','route'].includes(e.id) && exactAt(e,'at_ms',observer) &&
    (e.id!=='receipt' || !!observation(e,observer));
}
const trackKeys=['brief','intel','action','opponent','world','result'];
const readableTracks=observer=>ferryProof(cases.tracks,observer) && ferryKeys(cases.tracks,trackKeys) &&
  ferryList(cases.events,observer);
// The in-memory range lists can declare their own source. Only these
// authorized lists inherit it. Retain any narrower audience or observer.
function ferryRecord(row,observer) {
  const copy=sourceContent(row,ferryScope);
  for (const key of ['error_ms','observed_error_ms','due_error_ms','error_override',
    'observed_error_override','due_error_override','clock_unaligned']) {
    const list=row[key];
    if (Array.isArray(list) && !plainList(list) && ferryList(list,observer))
      copy[key]=Object.assign([],sourceContent(list,ferryScope));
  }
  return copy;
}
function ferryInput(observer,q=state.q) {
  const granted=sameFerry(cases) && grantedTo(cases,observer) && (!q || observer==='U');
  const map=granted?ferryLayout(observer):null, civs={};
  if (granted && !q && sameFerry(cases.seats) && grantedTo(cases.seats,observer) &&
      ferryKeys(cases.seats,['A','B'])) {
    for (const id of ['A','B']) {
      const s=cases.seats[id];
      if (sameFerry(s) && declaredTo(s,observer) && ferryKeys(s,['observer','side','civ']) &&
          s.observer===(id==='A'?'U':'V') && s.side===(id==='A'?'蓝':'红') &&
          s.civ===(id==='A'?'法兰克':'不列颠')) civs[id]=s.civ;
    }
  }
  const accessible=granted && readableTracks(observer);
  const eligible=accessible?cases.events.filter(e=>permits(e,observer) && ferryProof(e,observer) &&
    trackKeys.includes(e.track) && typeof cases.tracks[e.track]==='string' && cases.tracks[e.track].trim() &&
    (e.id!=='route' || map) && (!q || inQuestion(e,observer))):[];
  const {rows,conflicts}=uniqueRows(eligible.map(e=>ferryRecord(e,observer)));
  for (const [id,e] of rows) if (!readable(e,observer,q)) rows.delete(id);
  // E11 settlement is independent evidence. A valid settlement can stand
  // alone, but the same side cannot resign and win this two-side fixture.
  const resign=rows.get('resign'), end=rows.get('end');
  if (resign && end) {
    const first=timeBounds(resign,'at_ms',observer), last=timeBounds(end,'at_ms',observer);
    if (resign.actor===end.winner || compare(resign,end)>=0 || first && last && first[0]>last[1]) {
      rows.delete('end');
      conflicts.add('end');
    }
  }
  const chain=['order','accept','start','arrive'];
  const stop=chain.findIndex(id=>conflicts.has(id));
  if (stop>=0) for (const id of chain.slice(stop)) rows.delete(id);
  // Only the first three m1 entries form a same-tick sequence. A missing
  // predecessor breaks the sequence, not the independent arrival record.
  const isolated=[];
  for (const [i,id] of chain.slice(0,3).entries()) {
    const e=rows.get(id);
    if (!e) continue;
    const prior=rows.get(e.of);
    if (i && (!prior || prior.at_ms!==e.at_ms || (id==='start' && rows.get('order').route!==e.route))) {
      isolated.push(e);
      rows.delete(id);
    }
  }
  const disputed=new Set(eligible.filter(e=>conflicts.has(e.id) && msValue(e.at_ms) &&
    !(omitBreach && e.id==='breach')).map(e=>e.at_ms));
  return {rows,disputed,isolated,map,civs,labels:accessible?groupLabels(observer,rows):{},granted,accessible};
}
const disputedAt=t=>submissions.get(groups)?.disputed?.has(t);
const lastTime=list=>Math.max(list.at(-1)?.at_ms ?? 0,...(submissions.get(list)?.disputed || []));
const accepted=id=>submissions.get(groups)?.rows.get(id);
const currentRow=id=>!sg() && has(id)?accepted(id):null;
// This is the S1 teaching pack's small acceptance table, not a generic
// replay loader. In particular the 2.1 s debit and its refund both lie
// between checkpoints: frame equality alone would miss either lost stage.
const fieldScope={match:'SG-02',facts:'S1',rules:'D1',build:'demo-1',source:'studio',revision:1};
const fieldTime={time_ms:1,position_tiles:.5,heading_deg:1,progress_pct:1,order:'source'};
const sameField=e=>inScope(fieldScope,e) && !Object.hasOwn(e,'edition') &&
  (!Object.hasOwn(e,'clock') || equalData(e.clock,fieldTime));
const fieldOrigin=e=>sameField(e) && (!Object.hasOwn(e,'map') || e.map==='marsh');
const fieldShape=(e,keys)=>fieldOrigin(e) &&
  Object.keys(e).every(k=>Object.hasOwn(fieldScope,k) ||
    ['clock','observer','audience','map'].includes(k) || keys.includes(k));
const fieldFields=(e,observer,keys)=>fieldShape(e,keys) && grantedTo(e,observer);

// Resource quantities in S1 are static, unlike state frames and timed cues.
// A dated entry is not an unconditional reading for this teaching pack.
function fieldMap(observer) {
  const m=world.map, sight=observer==='all'?{visible_x:[0,12],explored_x:[0,12]}:
    m.sight[observer==='U'?'west':'east'];
  const inside=(x,[lo,hi])=>x>=lo && x<hi;
  const mask=lines=>lines.map(line=>[...line].map((v,x)=>inside(x,sight.explored_x)?v:'?').join(''));
  const eligible=(plainList(m.nodes)?m.nodes:[]).filter(n=>
    fieldFields(n,observer,['cell','resource','remaining']) && plainList(n.cell) && n.cell.length===2 &&
    n.cell.every((v,i)=>msValue(v) && v<(i?8:12)) && inside(n.cell[0],sight.visible_x) &&
    n.resource==='reed' && m.rows[n.cell[1]][n.cell[0]]==='r');
  const {rows}=uniqueRows(eligible.map(n=>({cell:[...n.cell],resource:n.resource,remaining:n.remaining})),
    n=>n.cell.join(','));
  const nodes=[...rows.values()].filter(n=>msValue(n.remaining)).sort((a,b)=>a.cell[1]-b.cell[1] || a.cell[0]-b.cell[0]);
  return {id:m.id,width:m.width,height:m.height,legend:{...m.legend},visible_x:[...sight.visible_x],
    explored_x:[...sight.explored_x],rows:mask(m.rows),height_tiles:mask(m.height_tiles),nodes};
}
const fieldSteps=[
  ['build-1',400,1,'progress','2#1',['progress_pct','hp']],
  ['step-1',500,1,'move','7#1',['xy']],
  ['build-2',900,1,'progress','2#1',['progress_pct','hp']],
  ['step-2',1000,1,'move','7#1',['xy']],
  ['built',1450,1,'complete','2#1',['progress_pct','hp','action','objects.1#1.action']],
  ['step-3',1500,1,'move','7#1',['xy','views.U.visible','views.U.last_seen']],
  ['turn-issue',1750,1,'issue','7#1',['order']],
  ['turn-accept',1750,2,'accept','7#1',['order']],
  ['turn-start',1750,3,'start','7#1',['order','action','heading_deg']],
  ['step-4',2000,1,'move','7#1',['xy']],
  ['queue-issue',2100,1,'issue','2#1',['order']],
  ['queue-accept',2100,2,'accept','2#1',['order','queue','players.A.resources.wood']],
  ['queue-start',2100,3,'start','2#1',['order','queue','action']],
  ['queue-progress',2400,1,'progress','2#1',['queue']],
  ['arrive',2500,1,'arrive','7#1',['xy','action','order']],
  ['queue-cancel',2650,1,'cancel','2#1',['order','queue','action','players.A.resources.wood']]
];
function fieldEnvelope() {
  const c=world.coverage, map=world.map;
  return inScope(fieldScope,world,false) && sameField(world) &&
    Object.keys(world).every(k=>Object.hasOwn(fieldScope,k) ||
      ['clock','observer','audience','scope','coverage','map','roster','observers','projection',
       'reuse','queue_rule','frames','events','signals','media'].includes(k)) &&
    fieldShape(c,['tracks','complete_half_open_ms','terminal_ms','gap_half_open_ms','independent_bases_ms','precision','semantics']) &&
    fieldShape(world.projection,['enemy_fields','player','events','lifecycle','time']) &&
    fieldShape(world.reuse,['old','last_confirmed_ms','end_ms','end_reason','new','first_confirmed_ms','birth_ms']) &&
    equalData(c.precision,fieldTime) && c.terminal_ms===6000 &&
    equalData(c.complete_half_open_ms,[[0,gapStart],[gapEnd,6000]]) &&
    equalData(c.gap_half_open_ms,[[gapStart,gapEnd]]) && equalData(c.independent_bases_ms,[0,gapEnd]) &&
    plainList(c.tracks) && ['objects','players','views','events'].every(k=>c.tracks.includes(k)) &&
    equalData(world.observers,{U:'A',V:'B',all:'world'}) &&
    equalData(world.roster,{A:{side:'west'},B:{side:'east'}}) &&
    equalData(world.projection?.enemy_fields,['owner','kind','xy','heading_deg','hp','action.kind']) &&
    sameField(map) && map.id==='marsh' && map.width===12 && map.height===8 &&
    equalData(map.sight,{west:{visible_x:[0,6],explored_x:[0,7]},east:{visible_x:[4,12],explored_x:[3,12]}}) &&
    equalData(map.legend,{'.':'草甸',r:'芦苇','=':'浅滩','~':'深水'}) &&
    [map.rows,map.height_tiles].every((a,i)=>plainList(a) && a.length===8 &&
      [...a].every(s=>typeof s==='string' && (i?/^[01]{12}$/:/^[.r=~]{12}$/).test(s))) &&
    world.reuse?.old==='7#1' && world.reuse.new==='7#2' && world.reuse.last_confirmed_ms===gapStart-1 &&
    world.reuse.first_confirmed_ms===gapEnd;
}
function applyDelta(data,e) {
  for (const [path,value] of Object.entries(e.set)) {
    const keys=path.split('.'), key=keys.pop();
    keys.reduce((v,k)=>v[k],data)[key]=JSON.parse(JSON.stringify(value));
  }
}
function fieldActors(data,scout,last) {
  const objects=data.objects;
  const kinds={'1#1':'worker','2#1':'workshop',[scout]:'scout','9#1':'beacon'};
  if (!objects || Object.keys(objects).length!==4) return false;
  for (const [id,kind] of Object.entries(kinds)) {
    const o=objects[id], xy=o?.xy;
    if (o?.kind!==kind || !Object.hasOwn(activities,o.action?.kind) ||
        o.owner!==(['worker','workshop'].includes(kind)?'A':'B') ||
        !Number.isSafeInteger(o.hp) || o.hp<=0 || !msValue(o.heading_deg) || o.heading_deg>=360 ||
        !plainList(xy) || xy.length!==2 || !xy.every((v,i)=>Number.isFinite(v) && msValue(2*v) && v<(i?8:12))) return false;
  }
  for (const [seat,side] of [['U','west'],['V','east']]) {
    const [lo,hi]=world.map.sight[side].visible_x, v=data.views?.[seat];
    const ids=Object.keys(objects).filter(k=>objects[k].xy[0]>=lo && objects[k].xy[0]<hi);
    if (v?.sight!==side || !plainList(v.visible) || !equalData([...v.visible].sort(),ids.sort()) ||
        !equalData(v.last_seen,seat==='U' && last?{'7#1':last}:{})) return false;
  }
  return true;
}
function validBase(frame) {
  const second=frame.at_ms===gapEnd, id=second?'7#2':'7#1';
  if (!fieldActors(frame,id,null)) return false;
  const worker=frame.objects['1#1'],shop=frame.objects['2#1'],scout=frame.objects[id];
  return equalData(frame.players,{A:{resources:{wood:120,food:0}},B:{resources:{wood:55,food:20}}}) &&
    equalData(worker.action,second?{kind:'idle'}:{kind:'build',target:'2#1'}) &&
    equalData(shop.action,{kind:second?'idle':'building'}) && shop.progress_pct===(second?100:25) &&
    shop.hp===(second?80:20) && equalData(shop.queue,[]) && shop.order===null &&
    equalData(scout.action,second?{kind:'idle'}:{kind:'move',order:'east'}) &&
    equalData(scout.order,second?null:{id:'east',state:'active',to:[7.5,3.5]}) &&
    equalData(frame.objects['9#1'].action,{kind:'idle'});
}
function validTransition(data,e) {
  const o=data.objects[e.actor], wood=data.players.A.resources.wood;
  if (e.id.startsWith('build-') || e.id==='built') {
    const target={'build-1':50,'build-2':75,built:100}[e.id];
    return o.progress_pct===target && o.hp===target*.8 && (e.id!=='built' ||
      equalData(o.action,{kind:'idle'}) && equalData(data.objects['1#1'].action,{kind:'idle'}));
  }
  const stage={issue:'issued',accept:'accepted',start:'active',progress:'active'}[e.kind];
  if (e.id.startsWith('turn-')) return equalData(o.order,{id:'north',state:stage,to:[6,2.5]}) &&
    (e.kind!=='start' || o.heading_deg===0 && equalData(o.action,{kind:'move',order:'north'}));
  if (e.id==='arrive') return o.order===null && equalData(o.xy,[6,2.5]) && equalData(o.action,{kind:'idle'});
  if (!e.id.startsWith('queue-')) return true;
  if (e.kind==='cancel') return wood===120 && o.order===null && equalData(o.queue,[]) && equalData(o.action,{kind:'idle'});
  const issued=e.kind==='issue', active=stage==='active';
  return wood===(issued?120:90) && equalData(o.order,{id:'cart-1',state:stage,item:'cart'}) &&
    equalData(o.queue,issued?[]:[{id:'cart-1',item:'cart',state:active?'active':'waiting',progress_pct:e.kind==='progress'?50:0}]) &&
    equalData(o.action,active?{kind:'produce',order:'cart-1'}:{kind:'idle'});
}
// A cue needs both the event grant and the transition it describes. S1
// supplies four fixed text alternatives. An incompatible optional cue
// cannot change an independently established object, event or map cell.
const fieldCues={
  'step-2':['m-step','splash','斥候在浅滩踏水'],
  built:['m-built','hammer','工坊完工'],
  'turn-start':['m-turn','pivot','斥候转向北方'],
  arrive:['m-stop','halt','斥候停步']
};
function cueTransition(data,e,before,observer) {
  if (observer!=='all' && !data.views[observer].visible.includes(e.actor)) return false;
  const after=data.objects[e.actor];
  if (e.id==='built') return before.kind==='workshop' && before.action.kind==='building' &&
    before.progress_pct<100 && after.progress_pct===100 && after.action.kind==='idle';
  if (before.kind!=='scout' || before.action.kind!=='move') return false;
  if (e.id==='arrive') return after.action.kind==='idle' && equalData(before.order?.to,after.xy);
  if (after.action.kind!=='move') return false;
  if (e.id==='turn-start') return before.heading_deg!==after.heading_deg && after.heading_deg===0;
  const [x,y]=after.xy.map(Math.floor);
  return e.id==='step-2' && !equalData(before.xy,after.xy) && world.map.rows[y][x]==='=';
}
// Heading describes facing, not displacement. Compare the two visible
// poses at this source change, independent of how the cursor got here.
function moveLabel(before,after,visible) {
  const who=names[after.kind];
  if (!visible) return who+'移动记录';
  const dx=after.xy[0]-before.xy[0], dy=after.xy[1]-before.xy[1];
  const course=(dx<0?'西':dx>0?'东':'')+(dy<0?'北':dy>0?'南':'');
  if (!course) return who+'位置未变';
  return who+(course.length===1?course+'行':'向'+course+'移动');
}
function auditField(changes,frames,observer,triggers,motion) {
  const anchors=[[0,0],[1000,1],[2000,1],[3000,0],[5000,0],[6000,0]];
  if (changes.length!==fieldSteps.length || frames.length!==anchors.length ||
      !frames.every((f,i)=>sameField(f) && equalData([f.at_ms,f.prefix],anchors[i])) ||
      !validBase(frames[0]) || !validBase(frames[4])) return false;
  let data, last, i=0;
  for (const frame of frames) {
    if (frame.at_ms===0 || frame.at_ms===gapEnd) {
      data=JSON.parse(JSON.stringify(frame));
      last=null;
    }
    while (i<changes.length && compare(changes[i],frame)<=0) {
      const e=changes[i], [id,time,prefix,kind,actor,fields]=fieldSteps[i++];
      const paths=fields.map(k=>k.includes('.')?k:'objects.'+actor+'.'+k);
      if (!fieldShape(e,['id','at_ms','prefix','kind','actor','set']) ||
          e.id!==id || e.at_ms!==time || e.prefix!==prefix || e.kind!==kind ||
          e.actor!==actor || !Array.isArray(e.audience) || !e.set ||
          !equalData(Object.keys(e.set).sort(),paths.sort()) || paths.some(k=>e.set[k]===undefined)) return false;
      const seats=actor==='2#1'?['all','U']:time<1500?['all','U','V']:['all','V'];
      if (e.audience.some(a=>!seats.includes(a))) return false;
      if (id==='step-3') {
        const {owner,kind,xy,heading_deg,hp,action}=data.objects[actor];
        last={at_ms:1000,prefix:1,owner,kind,xy,heading_deg,hp,action:{kind:action.kind}};
      }
      const before=grantedTo(e,observer) && {...data.objects[actor]};
      const visible=()=>observer==='all' || data.views[observer].visible.includes(actor);
      const wasVisible=visible();
      applyDelta(data,e);
      if (!fieldActors(data,'7#1',last) || !validTransition(data,e)) return false;
      if (before && kind==='move') motion.set(id,moveLabel(before,data.objects[actor],wasVisible && visible()));
      if (before && Object.hasOwn(fieldCues,id) && cueTransition(data,e,before,observer)) triggers.add(id);
    }
    for (const key of ['objects','players','views']) if (!equalData(frame[key],data[key])) return false;
  }
  return i===changes.length;
}
// Incomplete world state is not safe to project. An omitted audio cue or a
// narrowed hint grant, however, does not erase a verified world change.
function actorFields(o) {
  const core=['owner','kind','xy','heading_deg','hp','action'];
  if (o?.kind==='workshop') return [...core,'order','progress_pct','queue'];
  return o?.kind==='scout'?[...core,'order']:core;
}
const publicActor=o=>Object.fromEntries(actorFields(o).map(k=>[k,o[k]]));
// S1 does not define independent scope declarations on atomic vectors.
// Check them before cloning a frame or a patch could erase such metadata.
function fieldVectors(value) {
  if (!value || typeof value!=='object') return true;
  return (!Array.isArray(value) || plainList(value)) && Object.values(value).every(fieldVectors);
}
// Only the frame, individual actors, view table and seat views accept
// inherited source fields. A foreign declaration excludes this copy.
// Missing or malformed content still goes through the mandatory audit.
function fieldFrameOrigin(f) {
  return fieldOrigin(f) && [f.views,f.views?.U,f.views?.V,...Object.values(f.objects||{})]
    .every(item=>!item || typeof item!=='object' || fieldOrigin(item));
}
function fieldFrame(f) {
  const content=item=>sourceContent(item,fieldScope);
  const frame=content(f);
  frame.objects=Object.fromEntries(Object.entries(f.objects||{}).map(([id,o])=>[id,content(o)]));
  frame.views=content(f.views);
  for (const seat of ['U','V']) frame.views[seat]=content(f.views[seat]);
  return frame;
}
function fieldInput(observer) {
  const rejected={rows:new Map(),changes:[],frames:[],media:[],invalid:true};
  if (!fieldEnvelope() || !['U','V','all'].includes(observer) ||
      ![world.events,world.frames].every(plainList) ||
      [world,world.coverage,world.projection,world.reuse].some(e=>!grantedTo(e,observer)) ||
      !fieldFields(world.map,observer,['id','width','height','coordinates','legend','rows','height_tiles',
        'walkable_terrain','nodes','cell_rule','sight','sight_rule'])) return rejected;
  // These are mandatory state rows. A foreign copy cannot complete this
  // pack or invalidate its own version. Audience limits event disclosure,
  // not reconstruction of the provider's state.
  const events=world.events.filter(fieldOrigin), framesIn=world.frames.filter(fieldFrameOrigin);
  if (!events.every(fieldVectors) || !framesIn.every(fieldVectors) ||
      framesIn.some(f=>!fieldFields(f,observer,['at_ms','prefix','objects','players','views']) ||
        !fieldFields(f.views,observer,['U','V']) ||
        Object.values(f.objects||{}).some(o=>!fieldFields(o,observer,actorFields(o))) ||
        ['U','V'].some(seat=>!fieldShape(f.views[seat],['sight','visible','last_seen']) ||
          seat===observer && !grantedTo(f.views[seat],observer)))) return rejected;
  const changes=uniqueRows(events.map(e=>sourceContent(e,fieldScope)));
  const bases=uniqueRows(framesIn.map(fieldFrame),f=>f.at_ms+'/'+f.prefix);
  const source=[...changes.rows.values()].sort(compare), frames=[...bases.rows.values()].sort(compare);
  const triggers=new Set(), motion=new Map();
  if (changes.conflicts.size || bases.conflicts.size || !auditField(source,frames,observer,triggers,motion)) return rejected;
  const rows=new Map([...changes.rows].filter(([,e])=>grantedTo(e,observer)));
  const track=(key)=>world.coverage.tracks.includes(key) && plainList(world[key]) ? world[key]:[];
  // Optional cues do not supply state. Resolve grants and source first,
  // then compare only the authorized payload for this seat and key.
  const scoped=e=>fieldOrigin(e) && grantedTo(e,observer);
  const signals=track('signals').filter(s=>observer==='U' && s?.observer===observer &&
    s.kind==='lost' && scoped(s)).map(s=>fieldShape(s,['at_ms','prefix','kind','subject'])?
      {id:s.kind,kind:s.kind,at_ms:s.at_ms,prefix:s.prefix,subject:s.subject}:{id:s.kind});
  const loss=uniqueRows(signals).rows.get('lost');
  if (loss?.subject==='7#1' && loss.at_ms===1500 && loss.prefix===1) rows.set('lost',loss);
  const media=uniqueRows(track('media').filter(m=>{
    const anchor=rows.get(m?.event);
    return anchor && permits(m,observer) && scoped(m) &&
      (!Object.hasOwn(m,'at_ms') || m.at_ms===anchor.at_ms) &&
      (!Object.hasOwn(m,'prefix') || m.prefix===anchor.prefix);
  }).map(m=>fieldShape(m,['id','event','cue','caption','at_ms','prefix'])?
    {id:m.id,event:m.event,cue:m.cue,caption:m.caption}:{id:m.id})).rows;
  const cues=[...media.values()].filter(m=>triggers.has(m.event) &&
    equalData(fieldCues[m.event],[m.id,m.cue,m.caption])).sort((a,b)=>compare(rows.get(a.event),rows.get(b.event)));
  return {rows,changes:source,frames,media:cues,motion,map:fieldMap(observer),invalid:false};
}
const reserveRecord=()=>currentRow('arrive') || currentRow('order');
const reserveAvailable=()=>!state.q && reserveRecord()?.group==='reserve';
// Preserve the decimal values supplied by F1. Using a floating quotient
// here can push a valid whole-millisecond boundary into the next tick.
function decimalParts(value) {
  const [digits,exponent='0']=String(value).split('e');
  const [whole,fraction='']=digits.split('.');
  return {units:BigInt(whole+fraction),power:Number(exponent)-fraction.length};
}
function secondsValue(ms) {
  const n=Math.abs(ms), fraction=String(n%1000).padStart(3,'0').replace(/0+$/,'');
  return (ms<0?'-':'')+Math.floor(n/1000)+(fraction?'.'+fraction:'');
}
// Distance and speed alone do not establish a trip including preparation.
function trip(path) {
  const r=currentRow('route');
  if (!r || !msValue(r.prep_ms)) return null;
  const length=r[path+'_u'];
  if (!positive(length) || !positive(r.speed_u_s)) return null;
  const distance=decimalParts(length), speed=decimalParts(r.speed_u_s);
  const scale=distance.power-speed.power+3;
  const divisor=speed.units*10n**BigInt(Math.max(0,-scale));
  const units=distance.units*10n**BigInt(Math.max(0,scale))+BigInt(r.prep_ms)*divisor;
  const exact=units%divisor===0n;
  const ms=Number((units+divisor-1n)/divisor);
  if (!msValue(ms)) return null;
  const formula=length+' ÷ '+r.speed_u_s+(r.prep_ms?' + '+secondsValue(r.prep_ms):'')+
    (exact?' = ':'，按整毫秒保守计 ')+secondsValue(ms)+' 秒';
  return {ms,seconds:exact?ms/1000:null,formula};
}
const travel=path=>trip(path)?.seconds;
const dueTime=()=>state.q?1560000:currentRow('plan')?.due_ms;
// F1 supplies closed millisecond bounds. Keep integers through the entire
// calculation. A record's nominal position is still its navigation anchor.
const validRange=r=>Array.isArray(r) && r.length===2 && Number.isSafeInteger(r[0]) &&
  Number.isSafeInteger(r[1]) && r[0]<=r[1];
const exactValue=(r,n)=>validRange(r) && r[0]===n && r[1]===n;
const clockFields=['unit','scale_ms','origin','offset_ms','drift','error_ms','precision',
  'error_override','observed_error_override','due_error_override','clock_unaligned'];
const readableRange=(r,observer)=>ferryList(r,observer,2) && validRange(r);
function alignedTrack(track,observer,event) {
  if (!readableTracks(observer) || !trackKeys.includes(track) ||
      typeof cases.tracks[track]!=='string' || !cases.tracks[track].trim()) return false;
  return [cases,cases.clock,event].every(s=>!s || !Object.hasOwn(s,'clock_unaligned') ||
    ferryList(s.clock_unaligned,observer) && s.clock_unaligned.every(k=>trackKeys.includes(k)) &&
    !s.clock_unaligned.includes(track));
}
function alignedClock(event,observer=state.observer) {
  const t=cases.clock;
  if (!ferryProof(cases,observer) || !ferryProof(t,observer) || Array.isArray(t) ||
      Object.hasOwn(t,'clock') || !ferryKeys(t,clockFields) ||
      t.unit!=='s' || t.scale_ms!==1000 || !readableRange(t.origin,observer) || !exactValue(t.origin,0) ||
      t.offset_ms!==0 || t.drift!==0 || !readableRange(t.error_ms,observer)) return false;
  if (!event) return true;
  return ferryProof(event,observer) && permits(event,observer) && alignedTrack(event.track,observer,event);
}
const exactClock=(observer=state.observer)=>alignedClock(null,observer) && exactValue(cases.clock.error_ms,0);
function timeBounds(e,field='at_ms',observer=state.observer) {
  if (!e || !alignedClock(e,observer) || !msValue(e[field])) return null;
  const stem=field==='at_ms'?'':field.slice(0,-2);
  const key=stem+'error_ms', override=stem+'error_override';
  if (Object.hasOwn(cases,key)) return null; // root corrections use absolute tables only
  const offsets=Object.hasOwn(e,key)?e[key]:[0,0];
  if (!readableRange(offsets,observer)) return null;
  // F12 overrides are absolute endpoints. Reject inconsistent copies
  // instead of choosing one or silently falling back to the anchor.
  const supplied=Object.hasOwn(e,override)?[e[override]]:[];
  for (const source of [cases,cases.clock]) {
    if (!Object.hasOwn(source,override)) continue;
    const all=source[override];
    if (!all || typeof all!=='object' || Array.isArray(all)) return null;
    // A correction is indexed by event. Only its own row depends on the
    // table's grant. Never read a rejected endpoint or reuse nominal time.
    if (!Object.hasOwn(all,e.id)) continue;
    if (!ferryProof(all,observer) || !ferryKeys(all,Object.keys(recordNames))) return null;
    supplied.push(all[e.id]);
  }
  const nominal=[...offsets].map(n=>e[field]+n);
  if (supplied.some(r=>!readableRange(r,observer))) return null;
  const sameEndpoints=(a,b)=>a[0]===b[0] && a[1]===b[1];
  if (supplied.some(r=>!sameEndpoints(r,supplied[0]) ||
      Object.hasOwn(e,key) && !sameEndpoints(r,nominal))) return null;
  const local=supplied[0] || nominal;
  if (!validRange(local) || local[0]<0) return null;
  const bounds=[...local].map((n,i)=>n+cases.clock.error_ms[i]);
  return validRange(bounds) && bounds[0]>=0?bounds:null;
}
const exactAt=(e,field='at_ms',observer=state.observer)=>!!e && exactValue(timeBounds(e,field,observer),e[field]);
// A navigation anchor does not release a corrected fact early. A plan's
// deadline is a term known at issue, not the time the plan was received.
function knownByNow(e) {
  if (!asOf() || sg()) return true;
  const when=timeBounds(e);
  if (!when || when[1]>state.ms) return false;
  if (when[1]<state.ms || e.at_ms===state.ms) return true;
  // A correction from a different tick has no comparable local ordinal.
  // At equality wait for the last delivered group, or a later millisecond
  // if the current tick has no group to establish that boundary.
  if (!state.prefix || state.prefix!==prefixAt(state.ms) || disputedAt(state.ms) ||
      submissions.get(groups).isolated.some(row=>row.at_ms===state.ms)) return false;
  return groups.filter(g=>g.at_ms===state.ms).every(g=>g.events.every(({id})=>{
    const current=timeBounds(accepted(id));
    return current && current[1]<=state.ms;
  }));
}
// A position in the record list is not a timestamp assertion. An uncertain
// record can support a bounded comparison, never an instantaneous state.
const recordNames={
  plan:'交接计划',split:'分兵',spot:'侦察',receipt:'消息送达',ready:'警戒队',
  route:'路线表',block:'渡口控制',confirm:'渡口消息',order:'回援指令',accept:'受理',
  start:'实启',pressure:'压门',breach:'破口',arrive:'到场',release:'控制期末',
  resign:'认输',end:'结算'
};
const stampTime=ms=>formatTime(ms,ms%1000!==0);
function timeLabel(range) {
  if (!range) return '时界未知';
  return stampTime(range[0])+(range[0]===range[1]?'':' 至 '+stampTime(range[1]));
}
const recordStamp=e=>exactAt(e)?stampTime(e.at_ms):
  '记录锚 '+stampTime(e.at_ms)+'，'+(timeBounds(e)?'时界 '+timeLabel(timeBounds(e)):'时界未知');
const dueStamp=e=>timeLabel(timeBounds(e,'due_ms'));
const certainRow=id=>exactAt(currentRow(id))?currentRow(id):null;
// The observation belongs to the delivered message. A separate scout row
// cannot repair it. Its entire time range must precede the earliest receipt.
function observation(receipt,observer=state.observer) {
  const sent=timeBounds(receipt,'observed_ms',observer), received=timeBounds(receipt,'at_ms',observer);
  return sent && received && sent[1]<received[0]?sent:null;
}
function difference(left,right) {
  if (!validRange(left) || !validRange(right)) return null;
  const delta=[left[0]-right[1],left[1]-right[0]];
  return validRange(delta)?delta:null;
}
function orderedMarch() {
  const steps=['order','accept','start','arrive'].map(currentRow);
  return steps.every((row,i)=>{
    const bound=timeBounds(row);
    if (!bound || row.root!=='m1') return false;
    if (!i) return true;
    const prior=steps[i-1], end=timeBounds(prior)[1];
    return row.of===prior.id && (end<bound[0] ||
      end===bound[0] && prior.at_ms===row.at_ms && prior.prefix<row.prefix);
  });
}
function arrivalGap(id) {
  const arrival=currentRow('arrive'), reference=currentRow(id);
  const left=timeBounds(arrival);
  // Issue and deadline are distinct. Never shift the deadline by a change
  // to the plan's issue time or infer a deadline from the comparison result.
  const plan=id==='plan', right=timeBounds(reference,plan?'due_ms':'at_ms');
  const issued=plan && timeBounds(reference);
  const reason=plan && !issued?'计划签发时界未知':
    !left?'到场时界未知':!right?(plan?'交接期限未知':'参照时界未知'):
    plan && issued[1]>Math.min(left[0],right[0])?'计划签发先后未知':
    id==='start' && !orderedMarch()?'行动时序待核':'';
  return {left,right,reason,delta:reason?null:difference(left,right)};
}
const secondsText=([lo,hi])=>lo===hi?secondsValue(lo):secondsValue(lo)+' 至 '+secondsValue(hi);
function deltaLabel(range) {
  if (!range) return '差值未知';
  const [lo,hi]=range;
  if (lo>0) return '晚 '+secondsText(range)+' 秒';
  if (hi<0) return '早 '+secondsText([-hi,-lo])+' 秒';
  return lo===hi?'同时':secondsText(range)+' 秒，先后未知';
}
function ageOf(e) {
  const age=exactAt(e) && difference([state.ms,state.ms],observation(e));
  return age && age[0]>=0?'距今 '+secondsText(age)+' 秒':'消息年龄未知';
}

// The two global intervals have independent point records. A point remains
// readable when a separate grant for sustained coverage is absent.
const worldFacts={
  block:{kind:'control',zone:'F',owner:'B',short_blocked:true,proof:'E07'},
  release:{kind:'controlIntervalEnded',zone:'F',proof:'E07'},
  pressure:{kind:'contact',zone:'G',group:'attack',proof:'E09'},
  breach:{kind:'breached',zone:'G',proof:'E09'}
};
const spansByStart={
  block:{end:'release',fact:'F被B控制且阻断近路'},
  pressure:{end:'breach',fact:'attack持续压门'}
};
// This fixture has 17 named facts. A readable identity is necessary but not
// sufficient: each assertion needs the fields on its own row.
const positive=n=>Number.isFinite(n) && n>0;
const msValue=n=>Number.isSafeInteger(n) && n>=0;
function readable(e,observer,q) {
  if (!permits(e,observer) || !ferryProof(e,observer) || !msValue(e.at_ms)) return false;
  // Validate F1 source order before assigning public seat-local ordinals.
  // Only the action chain and result track have a second or third group.
  const sourceGroup=e.id==='start'?3:['accept','end'].includes(e.id)?2:1;
  if (e.prefix!==sourceGroup) return false;
  if (q && !inQuestion(e,observer)) return false;
  const source=(track,kind,proof)=>e.track===track && e.kind===kind && e.proof===proof;
  const action=(kind,prior)=>source('action',kind,'E08') && e.root==='m1' && (!prior || e.of===prior);
  const point=worldFacts[e.id];
  if (point) return observer==='all' && e.track==='world' && Object.entries(point).every(([k,v])=>e[k]===v);
  switch (e.id) {
    case 'plan': return source('brief','goal','E06.a') && e.group==='reserve' && e.target==='东门内侧' && msValue(e.due_ms);
    case 'split': return source('opponent','dispatch','E07') && e.group==='detachment' && e.target==='F';
    case 'spot': return source('intel','scoutObservation','E06.d') && e.report==='敌方三骑向渡口移动';
    case 'receipt': return source('intel','delivered','E06.d') && e.report==='敌方三骑向渡口移动' &&
      !!observation(e,observer);
    case 'ready': return source('brief','available','E06.c') && e.group==='reserve' && e.duty==='W警戒' && e.hard_lock===false;
    case 'route': return source('brief','routeTable','E06.b + layout.G1') && positive(e.speed_u_s) &&
      positive(e.short_u) && positive(e.outer_u);
    case 'confirm': return source('intel','delivered','E07') && e.report==='渡口近路已阻断';
    case 'order': return action('command') && e.group==='reserve' && e.to==='东门内侧' && ['short','outer'].includes(e.route);
    case 'accept': return action('accepted','order');
    case 'start': return action('started','accept') && ['short','outer'].includes(e.route);
    case 'arrive': return action('completed','start') && e.group==='reserve' && e.where==='东门内侧';
    case 'resign': return source('result','resign','E11') && ['A','B'].includes(e.actor);
    case 'end': return source('result','settled','E11') && ['A','B'].includes(e.winner);
    default: return false;
  }
}
function continuous(start) {
  const spec=spansByStart[start], intervals=cases.coverage?.intervals;
  if (state.q || state.denied || state.observer!=='all' || !spec || !exactClock() ||
      !coverageSource(intervals)) return false;
  const endpoint=id=>{
    const e=accepted(id), g=groupFor(id);
    return exactAt(e) && g && g.at_ms===e.at_ms && g.source===e.prefix ? e:null;
  };
  const first=endpoint(start), last=endpoint(spec.end);
  const point={at_ms:state.ms,prefix:state.readPrefix};
  if (!first || !last || !has(start) || has(spec.end) || compare(first,last)>=0 ||
      compare(first,point)>0 || compare(point,last)>=0) return false;
  return intervals.some(c=>ferryProof(c) && ferryKeys(c,['track','quality','start','end','fact','proof']) &&
    c.track==='world' && c.quality==='continuous' && c.start===first.id &&
    c.end===last.id && c.fact===spec.fact && c.proof===first.proof && c.proof===last.proof &&
    Array.isArray(c.audience) && c.audience.includes(state.observer));
}
function coverageSource(list) {
  return ferryProof(cases.coverage) && ferryKeys(cases.coverage,['default','exhaustive','intervals','missing']) &&
    ferryList(list,state.observer);
}

// A negative claim needs coverage of the entire question, not just its final
// point. Derive its start from the disclosed events, never from the certificate.
function actionCoverage(query) {
  const march=query==='行军中断';
  if (sg() || state.q || state.denied || !['all','U'].includes(state.observer) ||
      (!march && query!=='整队回援下令')) return null;
  const ranges=cases.coverage?.exhaustive;
  if (!exactClock() || !coverageSource(ranges) || !alignedTrack('action',state.observer)) return null;
  const disclosed=e=>e && accepted(e.id)===e && groups.some(g=>
    g.at_ms===e.at_ms && g.source===e.prefix && g.events.some(row=>row.id===e.id && row.proof===e.proof));
  const action=e=>disclosed(e) && e.track==='action' && e.root==='m1' && e.proof==='E08';
  const order=accepted('order');
  const listed=action(order) && order.kind==='command';
  let start;
  if (march) {
    if (has('arrive') && !exactAt(accepted('arrive'))) return null;
    const accept=accepted('accept');
    start=accepted('start');
    if (!listed || !exactAt(order) || !action(start) || !exactAt(start) || !has('start') ||
        start.kind!=='started' || start.of!=='accept' || !action(accept) || !exactAt(accept) ||
        accept.kind!=='accepted' || accept.of!=='order' ||
        compare(order,accept)>=0 || compare(accept,start)>=0) return null;
  } else {
    start=accepted('ready');
    const anchors=[['ready','available','E06.c'],['receipt','delivered','E06.d'],['route','routeTable','E06.b + layout.G1']];
    if (!anchors.every(([id,kind,proof])=>{
      const e=accepted(id);
      return disclosed(e) && exactAt(e) && has(id) && e.at_ms===1512000 && e.prefix===1 && e.kind===kind && e.proof===proof;
    })) return null;
  }
  const from=[start.at_ms,start.prefix], through=[state.ms,state.readPrefix];
  const cmp=(a,b)=>a[0]-b[0] || a[1]-b[1];
  const valid=p=>ferryList(p,state.observer,2) && p.length===2 && p.every(n=>Number.isSafeInteger(n) && n>=0);
  if (!valid(from) || !valid(through) || cmp(from,through)>0) return null;
  // An m1 acceptance, start or completion also rules out "not issued".
  // A later correction cannot undo a committed source prefix to prove
  // absence. An earlier one can intersect the query before that prefix.
  if (!march && cases.events.some(e=>{
    if (!permits(e,state.observer) || !ferryProof(e) || e.track!=='action' ||
        e.root!=='m1' || !['command','accepted','started','completed'].includes(e.kind)) return false;
    if (compare(e,start)>=0 && cmp([e.at_ms,e.prefix],through)<=0) return true;
    const range=timeBounds(e);
    if (!range) return true;
    if (exactValue(range,e.at_ms) && msValue(e.prefix)) return false;
    return range[0]<=through[0] && range[1]>=from[0];
  })) return null;
  const spans=ranges.filter(c=>ferryProof(c) && ferryKeys(c,['track','root','query','proof','from','through','hits']) &&
    c.track==='action' && c.root==='m1' && c.query===query && c.proof==='E08' &&
    valid(c.from) && valid(c.through) && cmp(c.from,c.through)<=0 &&
    cmp(c.from,through)<=0 && cmp(c.through,from)>=0).sort((a,b)=>cmp(a.from,b.from));
  // An explicit zero can stand alone. An enumeration without a count
  // requires the granted m1 record. Check coverage again after exclusions.
  if (spans.some(c=>(march || 'hits' in c) && c.hits!==0)) return null;
  let end;
  for (const span of spans) {
    if (!listed && span.hits!==0) continue;
    if (!end && cmp(span.from,from)>0) return null;
    if (end && cmp(span.from,end)>0) {
      const [ms,n]=span.from;
      const consecutive=ms===end[0] && n===end[1]+1;
      const nextMs=ms===end[0]+1 && n===0 && !groups.some(g=>g.at_ms===end[0] && g.source>end[1]);
      if (!consecutive && !nextMs) return null;
    }
    if (!end || cmp(span.through,end)>0) end=span.through;
    if (cmp(end,through)>=0) return {root:span.root,proof:span.proof,from,hits:0};
  }
  return null;
}
const notIssued=()=>!['order','accept','start','arrive'].some(has) && actionCoverage('整队回援下令');

// A group's local ordinal only counts disclosed changes. The loss signal takes
// the place of a change in the U projection, without exposing its cause.
function eventGroups(observer=state.observer,sample=state.sample,q=state.q) {
  const input=sample==='SG'?fieldInput(observer):ferryInput(observer,q);
  const events=[...input.rows.values()].filter(e=>!(omitBreach && e.id==='breach'));
  const out=[];
  // Stable display order within the one unordered group, including retries.
  const parallel=['receipt','ready','route'];
  for (const {at_ms,prefix,id,proof} of events.sort((a,b)=>compare(a,b) || parallel.indexOf(a.id)-parallel.indexOf(b.id))) {
    const prev=out.at(-1);
    if (!prev || prev.at_ms!==at_ms || prev.source!==prefix)
      out.push({at_ms, prefix:prev?.at_ms===at_ms?prev.prefix+1:1, source:prefix, events:[]});
    out.at(-1).events.push({id,proof});
  }
  submissions.set(out,input);
  return out;
}

// readPrefix is this projection's reconstruction point. sourcePrefix keeps
// the original bound across seat changes. null means a time-only entry
// without a source ordinal; the target resolves it from its own grants.
function commitBoundary(ms,prefix,returnAnchor) {
  state.ms=ms;
  const input=submissions.get(groups);
  if (input?.invalid || !sg() && !input?.accessible) {
    state.prefix=state.readPrefix=state.sourcePrefix=0; return;
  }
  const local=groups.filter(g=>g.at_ms===ms);
  state.prefix=Math.min(prefix,local.at(-1)?.prefix || 0);
  // With visible groups, zero precedes the first. S1's state track may
  // change without an event grant. A resume still stops at the old bound.
  // F1 has only granted point records. Never consult hidden rows to choose
  // a state or decide whether an exhaustive window reaches the cursor.
  const isolated=input.isolated?.some(e=>e.at_ms===ms);
  const timeOnly=!state.q && !local.length && !disputedAt(ms) && !isolated;
  state.readPrefix=local.find(g=>g.prefix===state.prefix)?.source ?? 0;
  if (sg() && timeOnly) {
    const end=input.changes.filter(e=>e.at_ms===ms).at(-1)?.prefix ?? 0;
    state.readPrefix=Math.min(end,returnAnchor ?? end);
  }
  state.sourcePrefix=returnAnchor!==undefined?returnAnchor:timeOnly?null:state.readPrefix;
}
// An observed pose may outlive the event permission at its time. Only the
// seat's committed groups define an ordinal, including for historical rows.
const localPrefix=(ms,source)=>groups.filter(g=>g.at_ms===ms && (source===null || g.source<=source)).at(-1)?.prefix || 0;
function reprojectBoundary() {
  groups=eventGroups();
  commitBoundary(state.ms,localPrefix(state.ms,state.sourcePrefix),state.sourcePrefix);
}

// The route table describes one group only. Neither value establishes
// continuous control, which requires the separate E07 interval.
const pointPassage={open:'此刻可通',closedNow:'此刻受阻'};
function project() {
  if (!renew() || !usableEntry(groups))
    return {denied:true,gap:true,reset,objects:{},players:{},lastSeen:{},selected:null,cell:null,map:null,dual:false,route:false};
  const {ms,observer,selected}=state;
  if (inputUnchanged) submissions.get(groups).delivery=deliveryKey();
  // Changing layout can revoke the table at an unchanged cursor. Clear
  // the switch itself before sending anything to the lenses or inspector.
  state.route=!!state.route && !!currentRow('route');
  const base={sample:state.sample, observer, ms, prefix:state.prefix, reset, clock:clock(ms), q:state.q, dual:state.dual,
    route:state.route, gap:sg()&&gap(ms), denied:false, selected, cell:state.cell,
    objects:{}, players:{}, lastSeen:{}, map:sg() && gap(ms)?null:submissions.get(groups).map};
  if (base.gap) return base;
  if (!sg()) {
    if (selected==='reserve'?!reserveAvailable():!Object.hasOwn(base.map?.nodes || {},selected)) base.selected=null;
    if (state.route) {
      const short=travel('short'), outer=travel('outer');
      if (positive(short) && positive(outer)) base.travel={short,outer};
    }
    const released=certainRow('release'), reported=certainRow('confirm');
    const route=activeGroup()?.events.some(e=>e.id==='route') ? certainRow('route') : null;
    base.blocked=continuous('block')?'blocked':released?'released':
      reported && observer==='U'?'reported':route?.short_open_now===true?'open':
      route?.short_open_now===false?'closedNow':'unknown';
    base.routeNote=!base.route || state.q?'':base.blocked==='blocked'?'近路阻断 · '+recordStamp(currentRow('block'))+' 起':
      base.blocked==='reported'?recordStamp(reported)+' 收报 · 近路已阻断':
      base.blocked==='released'?recordStamp(released)+' · 阻断记录结束':
      base.blocked==='closedNow'?recordStamp(route)+' · '+pointPassage.closedNow:
      base.blocked==='open'?recordStamp(route)+' · 通行':'';
    return base;
  }
  // Resolve the visible boundary in the source first. A prefix-zero target
  // at a visible event must not take the inclusive frame of that very tick.
  const boundary={at_ms:ms,prefix:state.readPrefix};
  const input=submissions.get(groups);
  const frame=input.frames.filter(f=>compare(f,boundary)<=0).at(-1);
  const data=JSON.parse(JSON.stringify(frame));
  for (const e of input.changes) {
    if (compare(e,frame)<=0 || compare(e,boundary)>0) continue;
    applyDelta(data,e);
  }
  if (observer==='all') return {...base,players:data.players,
    objects:Object.fromEntries(Object.entries(data.objects).map(([id,o])=>[id,publicActor(o)]))};
  const owner=world.observers[observer], pov=data.views[observer];
  base.players[owner]=data.players[owner];
  for (const [id,row] of Object.entries(pov.last_seen))
    base.lastSeen[id]={...row,prefix:localPrefix(row.at_ms,row.prefix)};
  for (const id of pov.visible) {
    const o=data.objects[id];
    const {owner:seat,kind,xy,heading_deg,hp,action:{kind:activity}}=o;
    base.objects[id]=seat===owner ? publicActor(o) : {owner:seat,kind,xy,heading_deg,hp,action:{kind:activity}};
  }
  return base;
}

// Discovery returns only usable choices. Opening any of them, including
// a retry, obtains a fresh projection for that exact seat and purpose.
const materialNames={SG:'SG-02 · 芦苇浅滩',FG:'FG-01 · 双汊渡口'};
function usableEntry(list,sample=state.sample,observer=state.observer,q=state.q) {
  const input=submissions.get(list);
  if (!input || !Object.hasOwn(seats,observer)) return false;
  if (sample==='SG') return !q && !input.invalid && !!input.frames?.length;
  if (sample!=='FG' || observer==='V' || !input.granted || !input.accessible || !list.length) return false;
  return !q || observer==='U' && list.length===1 && list[0].at_ms===questionPoint.at_ms &&
    list[0].source===questionPoint.prefix;
}
function discover() {
  const {sample,observer,q}=state;
  const can=(s,o,question=false)=>usableEntry(eventGroups(o,s,question),s,o,question);
  state.samples=q?[sample]:Object.keys(materialNames).filter(s=>s===sample || can(s,'all'));
  state.seats=q?[observer]:Object.keys(seats).filter(o=>o===observer || (sg() || o!=='V') && can(sample,o));
  state.question=!q && can('FG','U',true);
  inputUnchanged=watchInputs();
}
// The offline supplier has no push channel. Check the same inputs at each
// handoff, including named grants on lists (lost by JSON serialization)
// and shared clock references. This check never grants access by itself.
function watchInputs() {
  const seen=new Set(), entries=[];
  function visit(obj) {
    if (!obj || typeof obj!=='object' || seen.has(obj)) return;
    seen.add(obj);
    const keys=Object.keys(obj), values=keys.map(k=>obj[k]);
    entries.push({obj,keys,values,length:Array.isArray(obj)?obj.length:null});
    values.forEach(visit);
  }
  visit(world);
  visit(cases);
  return ()=>{
    for (const {obj,keys,values,length} of entries) {
      if (length!==null && obj.length!==length || Object.keys(obj).length!==keys.length) return false;
      for (let i=0;i<keys.length;i++)
        if (!Object.hasOwn(obj,keys[i]) || !Object.is(obj[keys[i]],values[i])) return false;
    }
    return true;
  };
}
let inputUnchanged, renewing=false, drawing=false, replacing=null, refreshDialog=null;
// A supplier edit can concern a different sample, seat or track. Only
// compare values offered to this seat. In particular, changes to someone
// else's grants must not dismiss a dialog or cancel a pending selection.
function deliveryKey() {
  const data=submissions.get(groups);
  // The supplier can edit ranges and clocks in place. Freeze effective
  // anchors at delivery, rather than recomputing old times on a new clock.
  data.targets ??= new Map([...data.rows].map(([id,e])=>[id,JSON.stringify(
    [id,e.track,e.kind,e.proof,e.at_ms,e.prefix,sg()?null:timeBounds(e)])]));
  if (sg()) return JSON.stringify([groups,data.media,[...data.motion]]);
  const row=e=>{
    const fields=Object.keys(e).filter(k=>k!=='observer' && typeof e[k]!=='object').sort();
    return [fields.map(k=>[k,e[k]]),timeBounds(e),
      e.id==='plan'?timeBounds(e,'due_ms'):null,e.id==='receipt'?observation(e):null];
  };
  const rows=groups.flatMap(g=>visibleEvents(g).map(e=>row(accepted(e.id))));
  return JSON.stringify([groups,rows,data.civs,data.labels,[...data.disputed].sort(),
    data.isolated.filter(e=>e.at_ms<state.ms && knownByNow(e)).map(row),
    notIssued(),has('start') && actionCoverage('行军中断'),continuous('pressure')]);
}
// A withdrawn E09 stays off the timeline. Only its review controls can
// offer it for restoration, and only while the source grant still exists.
function breachTarget(list=groups) {
  return !sg() && !state.q && !asOf() && state.observer==='all' ?
    submissions.get(list)?.targets?.get('breach') : null;
}
function renew() {
  if (state.denied) return false;
  if (drawing || renewing || !inputUnchanged || inputUnchanged()) return true;
  renewing=true;
  try {
    const next=eventGroups();
    if (!usableEntry(next) || !sg() && (state.ms<next[0].at_ms || state.ms>lastTime(next)))
      return rejectEntry();
    const prior=groups, choices=[state.samples,state.seats,state.question];
    groups=next;
    commitBoundary(state.ms,localPrefix(state.ms,state.sourcePrefix),state.sourcePrefix);
    discover();
    const updated=project();
    // A pending handoff is a separate, target-seat grant. Its choices can
    // expire even if the current seat still sees exactly the same material.
    if (offeredAnchors && !equalData(offeredAnchors.anchors,seatAnchors(offeredAnchors.observer)))
      closeDialog();
    if (!updated.denied && submissions.get(prior).delivery===submissions.get(next).delivery &&
        ['objects','players','lastSeen','map','blocked'].every(k=>equalData(view[k],updated[k]))) {
      // Keep marker identities and local interaction state. Future points
      // must still read the newly verified state track, even if this point
      // and all its legal evidence are indistinguishable.
      const refreshEdit=omitBreach && breachTarget(prior)!==breachTarget(next);
      submissions.set(prior,submissions.get(next));
      groups=prior;
      if (refreshEdit) {
        // Keep unrelated dialogs and the user's current location intact.
        if (state.editNotice && state.notice) {
          if ($('#live').textContent===state.notice) notify('');
          state.notice='';
          supplemental();
        }
        if (tab==='evidence') inspector();
        if (dialog.open && refreshDialog===more) more();
      }
      if (!equalData(choices,[state.samples,state.seats,state.question])) {
        renderChoices();
        if (sg() && tab==='layers') inspector();
        if (state.mode==='teaching') supplemental();
        if (!equalData(choices[0],state.samples) && dialog.open && $('#dialogTitle').textContent==='来源与范围') source();
      }
      return true;
    }
    // Preserve the bounded source cursor and legal local camera positions.
    // A pending gesture, old tooltip or spoken claim cannot be replayed.
    const rebuild=dialog.open && refreshDialog;
    const restore=dialog.open && !offeredAnchors && !rebuild, previous=modalReturn;
    replacing=prior;
    if (restore) closeDialog(false);
    discardDrag(false);
    state.notice='';
    recent=null;
    hush();
    notify('');
    if (sg() && !submissions.get(groups).media.length) muted=true;
    render();
    if (state.denied) return false;
    if (rebuild) rebuild();
    if (restore) refocus(previous,$('#inspector [aria-selected=true]'),$('#title'));
    return true;
  } finally { replacing=null; renewing=false; }
}
function renderChoices() {
  html('#sample',(state.samples || [state.sample]).map(s=>'<option value="'+s+'">'+materialNames[s]+'</option>').join(''));
  $('#sample').value=state.sample;
  const options=(state.seats || [state.observer]).map(id=>'<option value="'+id+'">'+seats[id]+'</option>').join('');
  html('#observer',options);
  $('#observer').value=state.observer;
  $('#sample').disabled=$('#observer').disabled=state.q;
}
// Locations picked in an old chart and scene must be picked again after
// a replacement. A named action can instead be resolved in the new grant.
function sameSnapshot() {
  const before=groups;
  return renew() && groups===before;
}
let retryEntry, offeredAnchors, offerSerial=0;
function rejectEntry() {
  disconnect(false,true);
  return false;
}
function fieldAnchor() {
  const group=sg() && groupFor('step-2');
  if (!group || asOf() && !has('step-2')) return null;
  const actor=accepted('step-2').actor;
  return {group,actor,caption:title(group).replace(/^斥候在/,'')+' · '+clock(group.at_ms)};
}
function open(sample, q=false,requested) {
  clearContext();
  const field=sample==='SG';
  const old=state?.denied?retryEntry:state;
  const observer=q?'U':requested ?? (old?.sample===sample && !old.q?old.observer:'all');
  state={sample,q,observer,mode:q?'teaching':'pro',
    prefix:0,dual:!q&&!field,selected:null,cell:null,route:false};
  groups=eventGroups();
  if (!usableEntry(groups)) return rejectEntry();
  discover();
  retryEntry=null;
  delayed=null;
  const anchor=fieldAnchor(), arrival=!field && groupFor('arrive');
  const entry=field?anchor?.group || submissions.get(groups).frames[0]:arrival || groups[0];
  state.selected=anchor?.actor || (arrival?'reserve':null);
  commitBoundary(entry.at_ms,entry.prefix);
  tab=field?'objects':'evidence';
  expanded=!narrow.matches;
  $('#blocked').hidden=true;
  html('#blocked','');
  $('#app').hidden=false;
  $('#speed').value='1';
  render();
  if (!field) announce();
  return true;
}

function clearContext() {
  discardDrag(false);
  inputUnchanged=null;
  pause(false);
  reset++;
  muted=true;
  recent=null;
  if (dialog.open) closeDialog(false);
  notify('');
  if (state) state.notice='';
  drawerReturn=null;
  offeredAnchors=null;
}

function seatAnchors(observer,target=eventGroups(observer)) {
  if (sg() || state.q || !usableEntry(target,state.sample,observer) ||
      state.ms>=target[0].at_ms && state.ms<=lastTime(target)) return [];
  const first=target.find(g=>g.events.some(e=>e.id==='ready')) || target[0];
  return [...new Set([first,target.at(-1)])];
}
function switchSeat(observer,choice) {
  const wasOffered=state.seats?.includes(observer);
  if (!renew() || state.q || !Object.hasOwn(seats,observer) || (!sg() && observer==='V')) return;
  if (wasOffered && !state.seats.includes(observer)) return;
  const target=eventGroups(observer);
  const anchors=seatAnchors(observer,target);
  if (choice && (!dialog.open || offeredAnchors?.observer!==observer ||
      !offeredAnchors.anchors.includes(choice) || !equalData(anchors,offeredAnchors.anchors))) return;
  if (!usableEntry(target,state.sample,observer)) {
    state.observer=observer;
    return rejectEntry();
  }
  if (!choice && anchors.length) {
    $('#observer').value=state.observer;
    const serial=++offerSerial, keys=anchors.map((_,i)=>serial+'|'+i);
    modal('重选时刻','<p>当前时刻无法映射到'+seats[observer]+'。可重选获准时刻，或关闭以保留原视角。</p>'+
      row(...anchors.map((g,i)=>button('reselect',clock(g.at_ms)+' 记录',keys[i]))),{observer,anchors,keys});
    return;
  }
  clearContext();
  Object.assign(state,{observer,selected:null,cell:null,route:false});
  groups=target;
  if (choice) commitBoundary(choice.at_ms,choice.prefix);
  else commitBoundary(state.ms,localPrefix(state.ms,state.sourcePrefix),state.sourcePrefix);
  discover();
  render();
  announce();
}

function announce() {
  notify([seats[state.observer],view.clock,phase(),caption()].join('，'));
}
function available(el) {
  return el && el!==document.body && el.isConnected && !el.matches(':disabled') &&
    !el.closest('[hidden],[inert]') && el.getClientRects().length>0;
}
function refocus(...targets) {
  if (dialog.open) targets=[...targets.filter(el=>el && dialog.contains(el)),$('#dialogTitle')];
  else if (expanded && narrow.matches) {
    targets=targets.filter(el=>el && $('#inspector').contains(el));
    targets.push($('#inspector [aria-selected=true]'));
  }
  const next=[...targets,$('#mode'),$('#blocked')].find(available);
  if (next) { next.focus(); revealFocus(); }
}
function revealFocus() {
  const el=document.activeElement;
  if (!el || el===document.body || !el.matches(':focus-visible')) return;
  el.scrollIntoView({block:'nearest',inline:'nearest'});
}

function seek(ms, prefix, live=false) {
  if (!renew() || state.q) return;
  if (prefix===undefined) prefix=prefixAt(ms);
  if (!live) {
    // Every explicit navigation consumes the chooser, including the text-only
    // actions "before first group" and "return to the selected event".
    closeDialog();
    pause();
    recent=null;
  }
  const loss=live && groups.find(g=>g.events.some(e=>e.id==='lost'));
  const signal=loss && compare(at(),loss)<0 && compare(loss,{at_ms:ms,prefix})<=0;
  state.notice='';
  const crossed=sg() && (gap(ms)!==gap(state.ms) || (ms>=gapEnd)!==(state.ms>=gapEnd));
  // A dropped animation frame may span an observed move and then a loss.
  // Only forward playback traverses that interval. A seek consumes no cues.
  const forward=live && sg() && !crossed && !gap(ms) && compare({at_ms:ms,prefix},at())>0;
  if (crossed) {
    reset++;
    state.selected=null;
    state.cell=null;
    recent=null;
  }
  commitBoundary(ms,prefix);
  render(forward);
  // Camera teardown reports the actual stop even without an event grant.
  // Only an independently authorized signal can name the reason for it.
  if (signal) notify('失去视野');
  if (crossed && view.gap && document.activeElement===document.body) refocus($(action('recover')));
  if (!live) { revealFocus(); announce(); }
}

function neighbour(dir) {
  if (state.q || view.gap) return null;
  const adjacent=dir===1 ? groups.find(g=>compare(g,at())>0) : groups.filter(g=>compare(g,at())<0).at(-1);
  if (sg() && adjacent && (state.ms>=5000)!==(adjacent.at_ms>=5000)) return null;
  return adjacent;
}
function step(dir) {
  if (!renew()) return;
  discardDrag();
  const g=neighbour(dir);
  if (g) seek(g.at_ms,g.prefix);
}

function phase() {
  if (view.denied) return '当前内容不可用';
  if (atBreak()) return '已暂停 · 断口前';
  const status=state.q?'仅此刻':view.gap?'缺窗':playing?'播放中':sg()?'已暂停':
    activeGroup()?.events.some(e=>!exactAt(accepted(e.id)))?'记录锚':'离散记录';
  return status+' · '+(view.gap?'状态未知':state.prefix?'第 '+state.prefix+' 组':(prefixAt(state.ms)||disputedAt(state.ms))?'首组前':'本刻无获准事件记录');
}
function caption() {
  if (view.denied) return '当前内容不可用';
  if (atBreak()) return '断口前的最后可证时刻';
  if (view.gap) return '缺窗 · 00:04.000 至 00:05.000 前无状态记录';
  if (!sg() && !activeGroup() && disputedAt(state.ms)) return '记录冲突，当前情况待核';
  if (state.q) return ['receipt','ready','route'].every(has)?'收报、可动与路线同组，组内先后未知':'仅查题内获准记录，其他条件未知';
  const g=activeGroup();
  if (g && sg()) {
    const anchor=fieldAnchor();
    if (anchor?.group===g) return anchor.caption;
  }
  if (g) return title(g)+(!sg() && has('resign') && !has('end')?' · 胜方未知':'');
  if (playing && recent && state.ms-recent.at_ms<=2000 && view.objects[recent.actor] &&
      has(recent.event) && submissions.get(groups).media?.some(m=>m.id===recent.id && m.caption===recent.caption))
    return '最近提示 · '+clock(recent.at_ms)+'　'+recent.caption;
  if (sg()) return state.ms===5000?'独立基帧 · 请重新选择对象':state.ms===6000?'已到末点':'按已证变化保持状态';
  if (view.blocked==='unknown' && certainRow('receipt') && !certainRow('confirm'))
    return '通行待核 · 历史动向'+ageOf(accepted('receipt'));
  return notIssued()?'回援尚未下令':'本刻无获准记录，实际情况未知';
}

function stats(id) {
  if (state.q) return id==='A'?'<b class="team-a">A　玩家 U</b>':'<span>单题受限</span>';
  const first=id==='A', resources=view.players[id]?.resources;
  const tag='<b class="team-'+id.toLowerCase()+'">'+id+'　'+(sg()?(first?'西侧':'东侧'):(submissions.get(groups).civs[id] || ''))+'</b>';
  const values=resources ? '<span>'+icon('wood')+' 木 '+resources.wood+'</span> <span>'+icon('food')+' 食物 '+resources.food+'</span>' :
    view.gap?'<span>— 缺窗</span>':'';
  return first ? tag+values : values+tag;
}
function details(pairs) {
  return '<dl>'+pairs.map(([k,v])=>'<dt>'+k+'</dt><dd>'+v+'</dd>').join('')+'</dl>';
}
function queue(o) {
  if (!Array.isArray(o?.queue)) return '未知';
  if (!o.queue.length) return '空';
  const item=o.queue[0];
  return item.state==='waiting'?'等待 · 0%':item.state==='active'?'在产 · '+item.progress_pct+'%':'未知';
}
function lastSeen() {
  const item=view.lastSeen['7#1'];
  return item ? card('<h3>斥候 · 末见</h3><p>'+clock(item.at_ms)+'　('+item.xy.join(', ')+')<br>距今 '+(state.ms-item.at_ms)+' 毫秒，当前位置未知。</p>'):'';
}
function cellEvidence() {
  const terrain=view.map;
  if (!sg() || !state.cell || !terrain || view.gap || view.denied) return '';
  const [x,y]=state.cell;
  if (!msValue(x) || !msValue(y) || x>=terrain.width || y>=terrain.height) return '';
  const inside=([lo,hi])=>x>=lo && x<hi;
  const known=inside(terrain.explored_x), visible=inside(terrain.visible_x);
  const resource=terrain.nodes.find(n=>n.cell[0]===x && n.cell[1]===y);
  return '<h2>地格 ['+x+', '+y+']</h2>'+(known?details([
    ['地表',terrain.legend[terrain.rows[y][x]]],['高度',terrain.height_tiles[y][x]],
    ['视野',visible?'现见':'已探未见'],...(visible && resource?[['芦苇',resource.remaining+' 束']]:[])
  ]):'<p>未探索</p>');
}
function selection() {
  if (!renew() || view.denied) return '';
  if (!sg()) {
    const chosen=reserveAvailable() && state.selected==='reserve';
    const reserve=reserveAvailable()?button('select','回援编队','reserve','',pressed(chosen)):'';
    return '<h2>'+(chosen?'回援编队':view.map?.nodes[state.selected]||'区域与记录')+'</h2>'+
      '<p class="subtle">'+(chosen?'A · '+formation(reserveRecord())+'　仅作本次回援记录的别名，未逐员测位。':'仅有区域关系，未提供实测位置。')+'</p>'+
      row(reserve,...Object.entries(view.map?.nodes||{}).map(([id,name])=>button('select',name,id,'',pressed(state.selected===id))))+
      (Object.hasOwn(view.map?.nodes||{},state.selected)?button('center','居中'):'');
  }
  const selected=state.selected, o=view.objects[selected];
  const list='<h3>现见对象</h3>'+row(...Object.entries(view.objects).map(([key,obj])=>
    button('select','<span class="team-'+obj.owner.toLowerCase()+'">'+names[obj.kind]+' '+key+'</span>',key,'',pressed(key===selected))));
  if (state.cell) return cellEvidence()+list+lastSeen();
  if (!o) return '<h2>选择一个现见对象</h2>'+lastSeen()+list;
  const angle=o.heading_deg+'°', facing=direction[o.heading_deg];
  const facts=[['生命',o.hp],['位置','('+o.xy.join(', ')+')'],['朝向',facing?facing+' · '+angle:angle]];
  if (o.kind==='workshop') {
    if (Number.isFinite(o.progress_pct)) facts.push(['建造',o.progress_pct+'%']);
    if (Array.isArray(o.queue)) facts.push(['队列',queue(o)]);
  }
  if (o.order) facts.push(['指令',(({issued:'已下令',accepted:'已受理',active:'已实启'})[o.order.state]||'状态待核')+
    (o.order.to?' → ('+o.order.to.join(', ')+')':' · 车')]);
  const tracking=scene.following()===selected;
  const place=view.map.legend[view.map.rows[Math.floor(o.xy[1])][Math.floor(o.xy[0])]];
  return '<div class="spread"><h2>'+icon(o.kind)+names[o.kind]+' <span class="subtle">'+selected+'</span></h2><b class="team-'+o.owner.toLowerCase()+'">'+o.owner+'</b></div>'+
    '<p class="accent">'+place+' · '+activity(o)+'</p>'+
    details(facts)+row(button('follow',icon('follow')+(tracking?'停止跟随':'跟随'),'','',pressed(tracking)),button('center','居中'),button('proof','查看依据'))+
    (selected==='7#2'?'<p class="warn">同号新代，旧代终点与原因未知。</p>':'')+lastSeen()+list;
}

function eventButton(g, id=g.events[0].id) {
  if (asOf()) {
    const first=visibleEvents(g)[0];
    if (!first) return button('time',clock(g.at_ms)+' · 记录锚',g.at_ms,'entry');
    id=first.id;
  }
  const suffix=prefixAt(g.at_ms)>1?' · '+g.prefix+' 组':'';
  return button('event','<span class="number">'+clock(g.at_ms)+suffix+'</span><span>'+title(g)+'</span>',id,'entry',
    'aria-current="'+(!compare(g,at()))+'"');
}
function eventPanel() {
  if (!renew()) return '';
  if (state.q) return evidence();
  return '<h3>按事件定位</h3>'+row(button('before','首组前','','',!prefixAt(state.ms)?'disabled':''),
    ...(!sg() && !asOf() && groupFor('arrive')?[button('home','回到所选事件')]:[]))+
    groups.filter(g=>visibleEvents(g).length).map(g=>eventButton(g)).join('');
}
function departureHint() {
  if (!renew()) return '';
  // 26:00 is an independently granted question condition. Never query the
  // pre-cutoff planning record from inside the restricted problem.
  if (state.ms!==questionPoint.at_ms) return '';
  const due=dueTime(), route=currentRow('route'), outer=trip('outer');
  const equal=state.q || currentRow('plan')?.allow_equal===true;
  if (!equal || !msValue(due) || !outer || !exactClock() ||
      !state.q && (!exactAt(currentRow('plan')) || !exactAt(currentRow('plan'),'due_ms')) ||
      route.outer_guaranteed_to_due!==true ||
      currentRow('receipt')?.valid_on_receipt!==true || !observation(currentRow('receipt')) ||
      !['receipt','ready','route'].every(id=>{
        const e=currentRow(id);
        return exactAt(e) && e.at_ms===1512000 && e.prefix===1;
      })) return '';
  const latest=due-outer.ms, margin=latest-state.ms;
  if (latest<0) return '外路 '+outer.formula+'。开局即出发也无法按时到达。';
  return '外路 '+outer.formula+'。最晚 '+stampTime(latest)+' 出发，'+
    (margin<0?'已过 '+secondsValue(-margin)+' 秒，当前无可行出发时刻。':'余 '+secondsValue(margin)+' 秒。');
}
function routeCopy() {
  if (!renew()) return '';
  const route=currentRow('route');
  if (!route) return '';
  const due=dueTime(), block=certainRow('block'), confirm=certainRow('confirm'), release=certainRow('release');
  let notice='近路通行待核';
  if (pointPassage[view.blocked]) notice=recordStamp(route)+'　近路'+pointPassage[view.blocked];
  else if (view.blocked==='blocked') notice=recordStamp(block)+' 起渡口近路阻断，至此刻持续（'+block.proof+'）。';
  else if (release) notice=recordStamp(release)+' 阻断记录结束（'+release.proof+'）。当前通行待核。';
  else if (block && activeGroup()?.events.some(e=>e.id==='block'))
    notice=recordStamp(block)+' 此刻渡口近路阻断（'+block.proof+'），持续情况未知。';
  else if (confirm) notice=recordStamp(confirm)+' 收报 · 近路已阻断（'+confirm.proof+'）。当前通行待核。';
  else if (block) notice=recordStamp(block)+' 曾记录近路阻断（'+block.proof+'）。当前通行待核。';
  const guarantee=exactAt(route) && route.outer_guaranteed_to_due===true && msValue(due) &&
    (state.q || certainRow('plan') && exactAt(currentRow('plan'),'due_ms'))?'，仅保证至 '+stampTime(due):'';
  const clear=route.short_requires_clear===true?'，须全程可通':'';
  const duration=key=>trip(key)?.formula || '总耗时未知';
  return '<h3>通行依据</h3><p>'+notice+'</p>'+(exactAt(route)?'':'<p>路线表 · '+recordStamp(route)+'，仅列条件耗时。</p>')+details([
    ['近路',duration('short')+clear],['外路',duration('outer')+guarantee]])+
    '<p class="subtle">'+(state.q?'题内条件 · 已授推导':'路线表 E06.b · 布局 G1')+'</p>';
}
function layerPanel() {
  if (!renew() || view.denied) return '';
  if (sg()) return '<h2>基础图层</h2><p>地形与现见对象随观察者更新。</p>'+
    (state.samples?.includes('FG')?'<p class="subtle">路线增强适用于 FG-01 双汊渡口。</p>'+button('sampleFG','打开 FG-01'):'');
  if (!has('route')) return '<h2>路线待核</h2><p>此刻无获准路线表。</p>';
  return '<h2>路线增强</h2><p>在关系图上标出条件、耗时与已知通行记录。</p>'+
    button('route',icon('layers')+' AR 路线 · '+(view.route?'已开启':'已关闭'),'','entry',pressed(view.route))+
    (view.route?button('routeProof','查路线依据','','primary')+
    (!state.q?card('<h3>扩展演练</h3>'+row(button('conflict','测试冲突'),button('fault','模拟故障'))):''):'');
}
function arrivalPanel() {
  if (!renew()) return '';
  const arrival=currentRow('arrive');
  if (!arrival || state.q) return '';
  const historical=state.ms!==arrival.at_ms;
  const delta=(name,text)=>{
    const {delta:range}=arrivalGap(name);
    const style=range && range[0]===range[1]?'metric':'number';
    return button(name,'<span>'+text+'</span><strong class="'+style+'">'+deltaLabel(range)+'</strong> '+icon('chevron'),'','entry');
  };
  return '<section class="card stack" data-evidence="arrival">'+
    (historical?'<h3>'+(exactAt(arrival)?'历史到场':'到场记录')+' · '+recordStamp(arrival)+' · '+arrival.proof+'</h3>'+
      (exactAt(arrival)?'<p>'+formation(arrival)+'抵达'+arrival.where+'。</p>':''):'')+
    (has('plan')?delta('plan','计划交接'):'')+
    (has('breach')?delta('breach','东门破口'):omitBreach && breachTarget()?'<p class="warn">破口差值 — 缺少原记录</p>':'')+'</section>';
}

// Read only events in the committed, projected group. Historical comparisons
// and navigation have their own labels and must not inherit this group's proof.
function ferryFact(id) {
  const e=currentRow(id);
  if (!e) return '';
  const anchored=exactAt(e);
  const recorded=recordNames[id]+'记录 · '+recordStamp(e)+'。';
  if (!anchored && id!=='arrive') {
    // The time of this message cannot overturn separate control evidence.
    if (id==='confirm') return recorded+'本条消息的收报时刻待核。'+
      (view.blocked==='unknown'?'当前通行待核。':'');
    if (['route','block','release'].includes(id)) return recorded+'本条记录不能判定该刻的通行状态。';
    if (id==='plan') return recorded+'交接期限 · '+dueStamp(e)+'。';
    return recorded+'本条记录不能证明该刻的状态。';
  }
  switch (id) {
    case 'plan': return (exactAt(e,'due_ms')?'A 计划让'+formation(e)+'在 '+dueStamp(e)+' 前抵达'+e.target:
      'A 计划让'+formation(e)+'抵达'+e.target+'，交接期限 · '+dueStamp(e))+
      (e.allow_equal===true?'，允许等时。':e.allow_equal===false?'，须提前到达。':'，等时条件未知。');
    case 'split': return 'B 分出'+formation(e)+'，前往'+(view.map?.nodes[e.target]||e.target)+'。';
    case 'spot': return '侦察单位观测到'+e.report+'。这条观测不能证明 A 已收报。';
    case 'receipt': return 'A 收报 · '+e.report+'。观测于 '+timeLabel(observation(e))+'，'+ageOf(e)+'。'+
      (e.valid_on_receipt===true?'':e.valid_on_receipt===false?'收报时已失效。':'收报时效待核。');
    case 'ready': return (view.map?.nodes.W||'W')+'警戒的'+formation(e)+'可动，无硬性锁定。';
    case 'route': {
      const pass=pointPassage[view.blocked] || '通行待核';
      const prep=!msValue(e.prep_ms)?'准备时间未知':e.prep_ms===0?'准备已含':'另需准备 '+secondsValue(e.prep_ms)+' 秒';
      return '近路 '+e.short_u+'，'+pass+'。外路 '+e.outer_u+'，速度 '+e.speed_u_s+'，'+prep+'。';
    }
    case 'block': return e.owner+' 控制'+(view.map?.nodes[e.zone]||e.zone)+'，近路阻断。';
    case 'confirm': return 'A 收到确认 · '+e.report+'。仅凭收报无法推知阻断的起始时刻。';
    case 'order': case 'accept': case 'start': {
      const stages={order:'下令',accept:'受理',start:'实启'};
      const steps=[stages[id]];
      let first=e;
      for (const key of id==='start'?['accept','order']:id==='accept'?['order']:[]) {
        const prior=certainRow(key);
        if (!prior || prior.root!==e.root || first.of!==key || compare(prior,first)>=0) break;
        steps.unshift(stages[key]);
        first=prior;
      }
      if (first.id!=='order') return '回援 '+e.root+' · '+stages[id]+'。本条记录独立可查，行动先后待核。';
      const path=view.map?.nodes[view.map.routes[first.route]?.[1]];
      return '回援 '+e.root+' · '+steps.join(' → ')+'。A 令'+formation(first)+(path?'经'+path:'')+'回援'+first.to+'。';
    }
    case 'pressure': return formation(e)+'开始压向'+(view.map?.nodes[e.zone]||e.zone)+'。';
    case 'breach': return (view.map?.nodes[e.zone]||e.zone)+'出现破口。';
    case 'arrive': {
      const duration=arrivalGap(e.of).delta;
      return (anchored?formation(e)+'抵达'+e.where:recorded+'当前到场状态未知')+(duration && duration[0]>0?'，实启至到场相隔 '+secondsText(duration)+' 秒。':
        has(e.of)?'。实启至到场时长未知。':'。');
    }
    case 'release': return (view.map?.nodes[e.zone]||e.zone)+'近路阻断记录结束。此后通行待核。';
    case 'resign': return '本组仅确认 '+e.actor+' 认输。'+(has('end')?'胜方和局长见独立结算。':'尚无已提交的结算依据，胜方和局长均未知。');
    case 'end': {
      const prior=certainRow('resign');
      const history=prior?(prior.at_ms===e.at_ms?'':recordStamp(prior)+' ')+'第 '+groupFor('resign').prefix+' 组 · '+label('resign')+'。':'';
      return history+'第 '+groupFor('end').prefix+' 组 · 独立结算确认 '+e.winner+' 胜，局长 '+secondsText(timeBounds(e))+' 秒。';
    }
  }
}
function ferryCurrent() {
  if (!renew()) return '';
  const g=activeGroup(), rows=g?visibleEvents(g):[];
  const together=rows.length>1;
  const position=state.prefix?'第 '+state.prefix+' 组':(prefixAt(state.ms)||disputedAt(state.ms))?'首组前':'本刻无获准事件记录';
  const stamp=together?' · 同组并列，先后未知':rows.length?' · '+rows[0].proof:'';
  const contents=rows.map(e=>'<p>'+(together?'<b>'+e.proof+'</b>　':'')+ferryFact(e.id)+'</p>');
  const cover=notIssued(), summary=caption();
  let coverage='';
  if (cover) coverage=cover.proof+' · '+cover.root+'　从 '+clock(cover.from[0])+' 第 '+cover.from[1]+
    ' 组至此，整队回援下令记录完整。'+(summary==='回援尚未下令'?'':'回援尚未下令。');
  const march=has('start') && actionCoverage('行军中断');
  if (march && march.hits===0) coverage=march.proof+' · '+march.root+'　从实启至此，无行军中断。';
  if (coverage) contents.push('<aside data-evidence="coverage"><h3>回援核对</h3><p class="subtle">'+coverage+'</p></aside>');
  const anchor=rows.some(e=>!exactAt(accepted(e.id)))?'记录锚 ':'';
  return '<section class="stack" data-evidence="current"><h2>'+summary+'</h2><p class="subtle">'+
    anchor+view.clock+' · '+position+stamp+'</p>'+contents.join('')+'</section>';
}

function isolatedHistory() {
  if (state.q || state.denied || sg()) return '';
  // A committed earlier prefix cannot disclose a later orphan at this tick.
  const records=submissions.get(groups).isolated.filter(e=>e.at_ms<state.ms && knownByNow(e));
  if (!records.length) return '';
  return '<aside class="card stack" data-evidence="isolated"><h3>孤立记录</h3>'+
    records.map(e=>'<p>'+recordStamp(e)+' · '+e.root+' · '+(exactAt(e)?titles[e.id]:recordNames[e.id])+' · '+e.proof+'</p>').join('')+
    '<p class="subtle">连续过程未知，不计入事件组或行军时长。</p></aside>';
}

function ferryHistory() {
  const notes=[];
  const receipt=certainRow('receipt'), ready=certainRow('ready');
  if (receipt && !certainRow('confirm') && state.ms>receipt.at_ms)
    notes.push('<p>'+recordStamp(receipt)+' 收报 · '+receipt.report+'。观测于 '+timeLabel(observation(receipt))+
      '，'+ageOf(receipt)+'（'+receipt.proof+'）。</p>');
  if (ready && !certainRow('confirm') && state.ms>ready.at_ms)
    notes.push('<p>'+recordStamp(ready)+' 记录 · '+(view.map?.nodes.W||'W')+formation(ready)+'当时可动，无硬性锁定（'+ready.proof+'）。当前可动性未知。</p>');
  if (has('pressure') && !has('breach') && state.ms>accepted('pressure').at_ms) {
    const e=accepted('pressure');
    const known=continuous('pressure');
    notes.push('<p>'+recordStamp(e)+(exactAt(e)?' 压门开始':' 压门记录')+'（'+e.proof+'），'+(known?'至此仍在持续。':'持续情况未知。')+'</p>');
  }
  return notes.length?card('<h3>既往记录</h3>'+notes.join('')):'';
}
function evidence() {
  if (!renew() || view.denied) return '';
  if (sg()) {
    // Seeing a workshop grants neither its owner's ledger nor its queue.
    const workshop=view.objects['2#1'], wood=view.players.A?.resources?.wood, items=[];
    if (Number.isFinite(wood)) items.push(['A 库存',wood+' 木']);
    if (Array.isArray(workshop?.queue)) items.push(['工坊队列',queue(workshop)]);
    else if (workshop) items.push(['工坊行动',activity(workshop)]);
    return '<h2>'+caption()+'</h2><p>S1 · '+seats[state.observer]+' · '+view.clock+'</p>'+
      (activeGroup()?'<p>事件 '+activeGroup().events[0].id+' · 本域第 '+state.prefix+' 组</p>':'')+
      (items.length?details(items):'')+
      '<p class="subtle">从本段已证基帧依次应用变化。无变化时保持原值。</p>'+lastSeen()+button('objects','查看现见对象');
  }
  if (state.q) return '<h2>同组依据</h2>'+['receipt','ready','route'].filter(has)
    .map(id=>'<p>'+(id==='receipt'?view.clock+' ':id==='route'?'路线表 · ':'')+ferryFact(id)+'</p>').join('')+
    '<p class="subtle">'+caption()+'。</p>';
  const links=[];
  if (groupFor('order') && (!asOf() || has('order'))) links.push(button('event',exactAt(accepted('order'))?recordStamp(accepted('order'))+' 下令':'查看回援指令记录','order'));
  if (groupFor('start') && (!asOf() || has('start'))) links.push(button('event',exactAt(accepted('start'))?'查看实际启动':'查看实启记录','start'));
  if (!asOf() && groupFor('arrive') && !has('arrive')) links.push(button('home','回到所选事件'));
  const hint=currentRow('route')?.at_ms===state.ms?departureHint():'';
  return ferryCurrent()+arrivalPanel()+isolatedHistory()+ferryHistory()+
    (hint?'<p>'+hint+'</p>':'')+
    (links.length?card('<h3>另选时刻</h3>'+row(...links)):'')+
    (has('route')?card(routeCopy()):'');
}

// A native click or Space press belongs to the node that received the
// press. Refocusing a replacement loses that gesture. Within one session,
// keep buttons only while they address the same action and target. The
// timeline is positional, so it always belongs to one exact snapshot.
const mounted=new WeakMap();
function keepFocus(element, content, shape='') {
  const old=document.activeElement, inside=element.contains(old), range=element.scrollTop;
  const domain=element.id==='timeline'?groups:state;
  if (!mounted.has(domain)) mounted.set(domain,new WeakMap());
  const roots=mounted.get(domain);
  const scope=reset+'|'+(element.id==='panel'?tab:'')+'|'+shape;
  const same=roots.get(element)===scope;
  if (same && !replacing && element._last===content) return;
  if (same && element.id!=='timeline' && element.ownerDocument) {
    const next=document.createElement('template');
    next.innerHTML=content;
    updateChildren(element,next.content);
  } else element.innerHTML=content;
  roots.set(element,scope);
  element._last=content;
  if (inside && !element.contains(old)) {
    const replacement=!replacing && [...element.querySelectorAll('[data-action]')].find(el=>
      el.dataset.action===old.dataset.action && el.dataset.value===old.dataset.value && available(el));
    const fallback=element.id==='dialogBody'?$('#dialogTitle'):element.id==='panel' ? $('#inspector [aria-selected=true]') : element.id==='timeline' ? element : $('#mode');
    (replacement || fallback).focus({preventScroll:true});
  }
  element.scrollTop=range;
}
// Reuse a command only in its own surface and for the same semantic
// target. A coordinate or index never names a target on a new snapshot.
function boundAction(name,value) {
  const anchored=id=>{
    const before=submissions.get(replacing).targets?.get(id);
    return before && before===submissions.get(groups).targets?.get(id);
  };
  switch (name) {
    case 'time': case 'before': case 'center': case 'follow': case 'mark': return false;
    case 'event': return anchored(value);
    case 'home': return anchored('arrive');
    case 'plan': case 'breach': return anchored('arrive') && anchored(name);
    case 'route': case 'routeProof': case 'conflict': case 'fault': return anchored('route');
    case 'remove': return anchored('breach');
    default: return true;
  }
}
function controlKey(node) {
  if (node.nodeType!==1) return node.nodeName;
  if (replacing && node.isConnected && !boundAction(node.dataset.action,node.dataset.value)) return Symbol();
  const rowAction=node.classList.contains('row') && node.querySelector('button')?.dataset.action;
  return [node.localName,node.getAttribute('class'),rowAction,node.dataset.action,node.dataset.value].join('|');
}
function updateChildren(parent,next) {
  const byKey=new Map();
  for (const node of parent.childNodes) {
    const key=controlKey(node);
    if (!byKey.has(key)) byKey.set(key,[]);
    byKey.get(key).push(node);
  }
  const order=[...next.childNodes].map(child=>{
    const node=byKey.get(controlKey(child))?.shift();
    if (!node) return child;
    if (!replacing && node.isEqualNode(child)) return node;
    if (node.nodeType!==1) node.nodeValue=child.nodeValue;
    else {
      for (const name of node.getAttributeNames()) if (!child.hasAttribute(name)) node.removeAttribute(name);
      for (const {name,value} of child.attributes)
        if (node.getAttribute(name)!==value) node.setAttribute(name,value);
      updateChildren(node,child);
    }
    return node;
  });
  // Remove expired siblings first, so an unchanged button never has to be
  // detached just because an earlier row disappeared.
  for (const nodes of byKey.values()) for (const node of nodes) node.remove();
  let cursor=parent.firstChild;
  for (const node of order) {
    if (node===cursor) cursor=cursor.nextSibling;
    else parent.insertBefore(node,cursor);
  }
}
function inspector() {
  if (!sameSnapshot()) return;
  const drawer=expanded && narrow.matches;
  $('#inspector').hidden=!expanded;
  document.body.classList.toggle('drawer-open',drawer);
  $('#scrim').hidden=!drawer;
  $('#inspector').setAttribute('role',drawer?'dialog':'complementary');
  if (drawer) $('#inspector').setAttribute('aria-modal','true');
  else $('#inspector').removeAttribute('aria-modal');
  $$(action('inspect')).forEach(el=>el.setAttribute('aria-expanded',expanded));
  put('#inspectSummary',(sg()?'SG-02 · S1':'FG-01 · F1')+'　'+seats[state.observer]+' · '+view.clock+(state.q?' · 单题受限':''));
  $$('#inspector [role=tab]').forEach(el=>{
    el.tabIndex=el.dataset.value===tab?0:-1;
    el.setAttribute('aria-selected',el.tabIndex===0);
    if (!el.id) el.id='tab-'+el.dataset.value;
    if (!el.tabIndex) $('#panel').setAttribute('aria-labelledby',el.id);
  });
  const content=view.gap?'<h2>该时刻缺证</h2><p>当前对象、队列与库存均未知。可从独立基帧重开。</p>'+button('restart','返回起点'):
    ({objects:selection,events:eventPanel,evidence,layers:layerPanel})[tab]();
  keepFocus($('#panel'),'<div class="stack">'+content+'</div>');
}
function showTab(name,focus=false) {
  if (!renew()) return;
  if (!expanded) drawerReturn=document.activeElement;
  if (narrow.matches) pause();
  const changed=name!==tab;
  tab=name;
  expanded=true;
  inspector();
  if (changed) $('#panel').scrollTop=0;
  if (focus) $('#inspector [aria-selected=true]').focus();
}
function collapse() {
  if (!renew()) return;
  expanded=false;
  inspector();
  refocus(drawerReturn,$('.inspect-tools [data-action=inspect]'));
  drawerReturn=null;
}

// The data layout has a separate, disclosed full-window statistic for A.
// The two polylines never bridge a missing interval. The dot uses the exact
// selected prefix, including the zero-duration steps at 2.100 seconds.
function inventoryCurve() {
  if (!Number.isFinite(view.players.A?.resources?.wood)) return '';
  const x=ms=>48+ms*0.082, y=wood=>24+(120-wood)*1.3;
  const changes=[...submissions.get(groups).rows.values()].filter(e=>e.set && 'players.A.resources.wood' in e.set).sort(compare);
  const paths=world.coverage.complete_half_open_ms.map(([left,right])=>{
    const start=submissions.get(groups).frames.find(f=>f.at_ms===left).players.A.resources.wood;
    const steps=changes.filter(e=>e.at_ms>=left && e.at_ms<right);
    return 'M'+x(left)+' '+y(start)+steps.map(e=>'H'+x(e.at_ms)+'V'+y(e.set['players.A.resources.wood'])).join('')+'H'+x(right);
  });
  return '<svg class="spark" viewBox="0 0 560 100" aria-hidden="true">'+
    '<path d="M48 24H540 M48 63H540" stroke="#526f7d" stroke-dasharray="3 5"/>'+
    '<rect x="376" y="6" width="82" height="73" fill="#473c2a"/>'+
    '<path d="'+paths.join(' ')+'" stroke="#66e5c2" fill="none" stroke-width="3"/>'+
    '<g font-size="16" fill="#cedcea"><text x="7" y="30">120</text><text x="15" y="68">90</text>'+
    '<text x="400" y="44" fill="#ffd289">缺窗</text><text x="45" y="97">0</text><text x="207" y="97">2</text>'+
    '<text x="371" y="97">4</text><text x="454" y="97">5</text><text x="521" y="97">6 秒</text></g>'+
    '<circle cx="'+x(state.ms)+'" cy="'+y(view.players.A.resources.wood)+'" r="5" fill="white" stroke="#0a2631" stroke-width="2"/></svg>';
}
function supplemental() {
  if (!sameSnapshot() || view.denied) return;
  const context=[], extra=[];
  if (state.notice) context.push('<p class="warn" role="status">'+state.notice+'</p>');
  if (state.q) {
    if (!submissions.get(groups).granted) context.push(row('题内材料不可用。',button('leave','退出题面')));
    else context.push(row('<strong>Q1 · 玩家 U · 限 25:12 第 1 组</strong>','从西坡走外路，能否在 26:00 前交接？允许等时。',
      button('hint','提示'),button('reveal','申请揭晓'),button('leave','退出题面')));
    if (state.hint) {
      const hint=departureHint();
      extra.push(card('<h3>题内推导 · 已辅助</h3><p>'+(hint?hint+'计算值不可定位。':'题内条件不足，无法推导。')+'</p>'));
    }
  } else if (state.mode==='teaching' && state.question) {
    context.push(row('<strong>练习 · 双汊渡口</strong>','进入题目将清空当前画面，锁定玩家 U 的 25:12。',button('question','进入单题 Q1','','primary')));
  }
  if (state.mode==='ai')
    context.push(row('<strong>决策依据 · '+seats[state.observer]+' · '+view.clock+'</strong>','仅核对当时可见资料，未提供兼容解释或反证。',button('proof','当时依据')));
  if (atBreak())
    context.push(row('<strong class="warn">前方断口 · 已停在 00:03.999</strong>',
      button('time','查看缺窗',gapStart),button('recover','从 00:05.000 恢复','','primary')));
  if (view.gap) {
    context.push(row('<strong class="warn">缺窗 · 当前状态未知</strong>',button('recover','从 00:05.000 恢复','','primary')));
  } else if (state.mode==='data') {
    const stock=view.players.A?.resources, other=view.players.B?.resources, workshop=view.objects['2#1'];
    const queued=Array.isArray(workshop?.queue);
    if (sg() && stock) extra.push(card('<h3>A · '+(queued?'工坊与木材库存':'库存')+'</h3>'+row('<strong class="metric">'+stock.wood+' 木</strong>',
      queued?'<span>当前队列 · '+queue(workshop)+'</span>':'')+
      row(...groups.filter(g=>g.events[0].id.startsWith('queue-')).map(g=>button('event',label(g.events[0].id),g.events[0].id)))+
      (['queue-issue','queue-accept','queue-start','queue-progress','queue-cancel'].every(groupFor)?
        '<p class="subtle">[2, 3) 秒 · 在产 550 毫秒，平均库存 103.5 木。4 至 5 秒缺测。</p>'+inventoryCurve():
        '<p class="subtle">当前资料不足以核对生产过程和库存均值。</p>')));
    else if (sg()) extra.push(card('<h3>B · 库存</h3><p>'+(other?'木 '+other.wood+' · 食物 '+other.food:'未提供')+'</p>'));
    else extra.push(card('<h3>离散记录 · 无连续曲线</h3>'+(!state.q?row(...groups.filter(g=>g.events.some(e=>['order','accept','start','arrive'].includes(e.id)))
      .map(g=>button('event',clock(g.at_ms)+' '+title(g),g.events[0].id))):'<p>仅可查题面同组依据。</p>')));
  } else if (state.mode==='tactical') {
    extra.push(row('<strong>证据图例</strong>','● 观测　◇ 条件　— 未知',button('layers','管理图层')));
  }
  keepFocus($('#context'),context.join(''));
  keepFocus($('#extras'),extra.join(''));
}

let clusters=[];
function timeline() {
  if (!sameSnapshot()) return;
  const el=$('#timeline');
  if (state.q || !groups.length) {
    const scope=state.q?'单题范围 · 仅 25:12 第 1 组':'无获准记录';
    keepFocus(el,'<p class="subtle">'+scope+'</p>');
    el.setAttribute('aria-label',scope);
    clusters=[];
    return;
  }
  el.setAttribute('aria-label','事件时间轨，按左右方向键逐事件切换');
  const min=sg()?0:groups[0].at_ms,max=sg()?6000:lastTime(groups);
  const pos=ms=>max===min?50:(ms-min)/(max-min)*100;
  const width=el.clientWidth-2*parseFloat(getComputedStyle(el).paddingInlineStart);
  const ticks=sg()?(width<560?[0,2000,4000,6000]:[0,1000,2000,3000,4000,5000,6000]):
    [...new Set([min,...[1512000,1540000,1582000,1620000].filter(t=>t>min+20000 && t<max-20000 && width>560 && prefixAt(t)),max])];
  clusters=[];
  for (const g of groups) {
    const prev=clusters.at(-1);
    if (!prev || (pos(g.at_ms)-pos(prev[0].at_ms))*width/100>=48) clusters.push([g]);
    else prev.push(g);
  }
  const marks=clusters.map((set,i)=>button('mark','',i,'mark'+(set.length>1?' cluster':''),
    'style="left:'+pos(set[0].at_ms)+'%"'));
  const ticksHtml=ticks.map((t,i)=>'<span class="tick '+(!i?'start':t===max?'end':'')+'" style="left:'+pos(t)+'%">'+stampTime(t)+'</span>');
  keepFocus(el,'<div class="rail"><div class="fill"></div>'+
    (sg()?'<div class="gap" style="left:66.667%;width:16.667%">缺窗</div>':'')+
    ticksHtml.join('')+marks.join('')+'<i class="cursor"></i></div>',clusters.map(c=>c.length).join(','));
  const current=Math.max(0,Math.min(100,pos(state.ms)))+'%';
  el.querySelector('.fill').style.width=current;
  el.querySelector('.cursor').style.left=current;
  const active=activeGroup();
  el.querySelectorAll('.mark').forEach((mark,i)=>{
    const set=clusters[i], selected=set.includes(active);
    const label=set.length>1?clock(set[0].at_ms)+' 起 · '+set.length+' 组事件'+(selected?'，含当前组':''):clock(set[0].at_ms)+' '+title(set[0]);
    if (mark.title!==label) {
      mark.title=label;
      mark.setAttribute('aria-label',label);
    }
    const exact=String(set.length===1 && selected);
    if (mark.getAttribute('aria-current')!==exact) mark.setAttribute('aria-current',exact);
    mark.classList.toggle('flag',set.some(g=>visibleEvents(g).some(e=>/issue|^order$/.test(e.id))));
  });
}
function controls() {
  if (!sameSnapshot()) return;
  put('#clock',view.clock);
  put('#phase',phase());
  put('#caption',caption());
  put('#mobileCaption',caption());
  for (const [key,dir] of [['prev',-1],['next',1]]) {
    $$(action(key)).forEach(el=>{
      el.disabled=!neighbour(dir);
      el.hidden=state.q;
      el.classList.toggle('primary',!sg() && dir===1);
    });
  }
  const play=$(action('play')), mute=$(action('mute'));
  play.hidden=$('#speed').closest('label').hidden=!sg();
  mute.hidden=!sg() || !submissions.get(groups).media.length;
  $('#speed').hidden=!sg();
  play.setAttribute('aria-pressed',playing);
  play.disabled=view.gap || forwardEnd();
  play.querySelector('span').textContent=playing?'暂停':'播放';
  mute.setAttribute('aria-pressed',muted);
  mute.querySelector('span').textContent=muted?'静音':'有声';
  mute.title=muted?'启用合成提示':'关闭合成提示';
  $(action('seek')).hidden=state.q || !groups.length;
  $(action('dual')).setAttribute('aria-pressed',state.dual);
  $(action('dual')).disabled=view.gap;
}

function render(forward=false) {
  if (drawing || !sameSnapshot()) return;
  drawing=true;
  try { draw(forward); }
  finally { drawing=false; }
}
function draw(forward) {
  const before=document.activeElement;
  view=project();
  if (view.denied) return rejectEntry();
  view.forward=forward;
  if (recent && !view.objects[recent.actor]) recent=null;
  if (forward && state.selected && !view.objects[state.selected]) notify('选择已解除');
  if (sg() && !view.objects[state.selected] || !sg() && !view.selected) state.selected=view.selected=null;
  document.body.dataset.mode=state.mode;
  document.body.dataset.sample=state.sample;
  renderChoices();
  $('#mode').value=state.mode;
  html('#leftStats',stats('A'));
  html('#rightStats',stats('B'));
  controls();
  supplemental();
  $('#inspector').hidden=!expanded;
  scene.render(!sg() && !view.map ? {...view,denied:true} : view,{
    select:id=>select(id,true),
    tile:({x,y})=>select(null,true,[x,y]),
    check:sameSnapshot, notify, pause, camera:inspector,
    layer:routeProof
  });
  inspector();
  timeline();
  // Endpoint controls become disabled before the next paint. Retain the
  // operation in the same visible strip, even if the UA has already blurred it.
  if (before && before!==document.body && !available(before)) {
    const key=before.dataset.action;
    if (key==='prev' || key==='next')
      refocus(before.parentElement?.querySelector(action(key==='prev'?'next':'prev')), $(action('recover')), $(action('seek')));
    else if (!available(document.activeElement))
      refocus($(action('recover')),before.closest('#inspector')?$('.inspect-tools [data-action=inspect]'):null,$(action('seek')));
  }
}
function select(id,fromMap=false,cell=null) {
  if (!renew() || view.gap || (sg() && id && !view.objects[id])) return;
  if (!sg() && (id==='reserve'?!reserveAvailable():!Object.hasOwn(view.map?.nodes || {},id))) return;
  state.selected=id;
  state.cell=cell;
  tab='objects';
  render();
  if (fromMap && !expanded && !narrow.matches) showTab(tab);
  notify(id?('已选 '+(sg()?names[view.objects[id].kind]:view.map?.nodes[id]||'回援编队')):'已选地格');
}

// Short non-musical noise impulses. No audio device is opened until requested.
function hush() {
  for (const voice of voices.keys()) voice.stop();
  voices.clear();
}
async function toggleSound() {
  if (!renew() || !sg() || !submissions.get(groups).media.length) return;
  if (!muted) { muted=true; hush(); controls(); return; }
  const generation=reset, requested=groups;
  try {
    if (!audio) audio=new AudioContext();
    await audio.resume();
    if (generation!==reset || !renew() || requested!==groups) return;
    // Finish any muted interval before enabling future prompts.
    if (playback && muted) advancePlayback(playback);
    muted=audio.state!=='running';
  } catch {
    if (generation!==reset || !renew() || requested!==groups) return;
    muted=true;
  }
  if (generation!==reset || !renew() || requested!==groups) return;
  if (muted) notice('声音未启用，可重试。');
  else { controls(); notify('已开启合成提示'); }
}
function cue(media,event,age) {
  const actor=event.actor;
  if (muted || audio?.state!=='running' || !view.objects[actor]) return;
  const [length,softness]=({splash:[110,.46],hammer:[90,.86],pivot:[75,.31],halt:[65,.88]})[media.cue];
  // Use the real duration of each non-musical cue as its audible window.
  // A late draw can show an authorized historical caption but cannot replay
  // an expired sound or catch up an old sound after visibility has ended.
  if (age>=length) return;
  const buffer=audio.createBuffer(1,Math.round(audio.sampleRate*length/1000),audio.sampleRate);
  const data=buffer.getChannelData(0);
  let filtered=0;
  for (let i=0;i<data.length;i++) {
    const t=i/data.length;
    filtered=filtered*softness+(Math.random()*2-1)*(1-softness);
    const env=media.cue==='pivot'?4*t*(1-t):Math.min(t*60,1)*(1-t)**(media.cue==='hammer'?4:2);
    data[i]=filtered*env*.5;
  }
  const voice=audio.createBufferSource();
  voice.buffer=buffer;
  voice.connect(audio.destination);
  voice.onended=()=>voices.delete(voice);
  voices.set(voice,actor);
  voice.start(0,age/1000);
}
// One monotonic clock for frame delivery and rate changes. Round absolute
// wall readings to microseconds, never individual elapsed intervals. Each
// microsecond contributes 1, 2 or 4 half-microseconds of game time.
const gameUnitsPerMs=2000;
const wallMicros=()=>Math.round(performance.now()*1000);
const rateUnits=()=>Number($('#speed').value)*2;
function pause(refresh=true,drag=null) {
  if (gesture!==drag) discardDrag();
  if (playback) cancelAnimationFrame(playback.frame);
  playback=null;
  hush();
  if (!playing) return;
  playing=false;
  recent=null;
  if (!refresh || !renew()) return;
  controls();
  if (tab==='evidence') inspector();
}
function advancePlayback(run) {
  if (run!==playback || !renew()) return;
  const now=Math.max(run.wall,wallMicros());
  run.game+=(now-run.wall)*run.rate;
  run.wall=now;
  const ms=Math.min(run.limit,Math.floor(run.game/gameUnitsPerMs));
  const before=at(), prefix=prefixAt(ms);
  const cues=submissions.get(groups).media.map(m=>[m,accepted(m.event)])
    .filter(([,e])=>e && compare(groupFor(e.id),before)>0 && compare(groupFor(e.id),{at_ms:ms,prefix})<=0);
  if (cues.length) {
    const [m,e]=cues.at(-1);
    recent={...m,actor:e.actor,at_ms:e.at_ms};
  }
  if (ms!==state.ms || prefix!==state.prefix) seek(ms,prefix,true);
  for (const [voice,actor] of voices) if (!view.objects[actor]) { voice.stop(); voices.delete(voice); }
  if (ms===run.limit) { pause(); announce(); return; }
  // This interval was consumed at a single rate. Unrounded time since the
  // trigger is in real milliseconds, including the part after the last draw.
  for (const [m,e] of cues) cue(m,e,(run.game-e.at_ms*gameUnitsPerMs)/(run.rate*1000));
}
function queueFrame(run) {
  run.frame=requestAnimationFrame(()=>{
    if (run!==playback) return;
    advancePlayback(run);
    if (run===playback) queueFrame(run);
  });
}
function changeRate() {
  if (!renew()) return;
  discardDrag();
  const run=playback;
  if (!run) return;
  // Commit the old-rate interval up to this input. Its pending frame stays
  // the sole scheduled draw, unless this settlement already stopped the run.
  advancePlayback(run);
  if (run===playback) run.rate=rateUnits();
}
function togglePlay() {
  if (!renew()) return;
  discardDrag();
  if (playing) { pause(); announce(); return; }
  if (!sg() || view.gap || forwardEnd()) return;
  playing=true;
  playback={wall:wallMicros(),game:state.ms*gameUnitsPerMs,rate:rateUnits(),
    limit:state.ms<gapStart?gapStart-1:world.coverage.terminal_ms};
  controls();
  queueFrame(playback);
}

function notice(text,edit=false) {
  state.editNotice=edit;
  state.notice=text;
  supplemental();
  revealFocus();
  notify(text);
}
function modal(name,body,offer=null,rebuild=null) {
  pause();
  const updating=renewing && dialog.open && rebuild && refreshDialog===rebuild;
  if (rebuild!==more) breachOffer=null;
  refreshDialog=rebuild;
  offeredAnchors=offer;
  if (!dialog.open) modalReturn=document.activeElement;
  put('#dialogTitle',name);
  const content='<div class="stack">'+body+'</div>';
  if (rebuild && $('#dialogBody').ownerDocument) keepFocus($('#dialogBody'),content,name);
  else html('#dialogBody',content);
  if (!dialog.open) dialog.showModal();
  if (!updating) $('#dialogTitle').focus();
}
function closeDialog(restore=true) {
  if (restore && !renew()) return;
  offeredAnchors=null;
  breachOffer=null;
  refreshDialog=null;
  if (!dialog.open) return;
  dialog.close();
  delete $('#dialogBody')._last;
  html('#dialogBody','');
  put('#dialogTitle','');
  if (restore) refocus(modalReturn,$('#inspector [aria-selected=true]'));
  modalReturn=null;
}
function routeProof() {
  if (!renew()) return;
  const route=currentRow('route');
  if (!view.route || !route) return;
  const hint=state.ms===route.at_ms?departureHint():'';
  modal('路线 · 查依据',routeCopy()+(hint?'<p>交接 '+clock(dueTime())+'。'+hint+'</p>':'')+button('back','返回图层'));
}
function explain(which) {
  if (!renew()) return;
  const arrival=currentRow('arrive'), reference=currentRow(which);
  if (state.q || !arrival || !reference || !['plan','breach'].includes(which)) return;
  const plan=which==='plan';
  const {left,right,reason,delta}=arrivalGap(which);
  const term=range=>range[0]===range[1]?secondsText(range):'['+range.map(secondsValue).join(', ')+']';
  const formula=delta?term(left)+' − '+term(right)+' = '+secondsText(delta)+' 秒':(reason||'时钟或时界未核')+'，无法相减。';
  const comparison=plan?'交接期限 · '+timeLabel(right)+' · 计划签发 · '+recordStamp(reference):
    recordStamp(reference)+' · 东门破口';
  modal('M05 · '+(plan?'计划交接':'东门破口'),'<p>FG-01 · F1 · '+seats[state.observer]+'　同局事实</p>'+
    '<strong class="'+(delta && delta[0]===delta[1]?'metric':'number')+'">'+deltaLabel(delta)+'</strong>'+
    details([['到场',recordStamp(arrival)+' · '+formation(arrival)+' · '+arrival.where+' · '+arrival.proof],
      ['对照',comparison+' · '+reference.proof],
      ['复算',formula]])+
    (delta?'<p class="subtle">'+(plan?'按本条交接计划核算到场时间。':'按本次破口记录核算到场时间。')+'</p>':'')+
    button('back','返回所选事件','','primary'));
}
function locate() {
  if (!renew() || state.q || !groups.length) return;
  const shortcuts=sg()?[0,...['step-2','lost','step-3','queue-issue','queue-accept','queue-start']
    .map(groupFor).filter(Boolean).map(g=>g.at_ms),gapStart,gapEnd,world.coverage.terminal_ms]:
    [1512000,1534000,1536000,1540000,1582000].filter(prefixAt);
  modal('定位到时刻','<form id="locator" class="stack"><label for="timeInput">游戏时间 · 分:秒或秒数，可含毫秒</label>'+
    '<input id="timeInput" autocomplete="off" value="'+view.clock+'" aria-describedby="timeError">'+
    '<p id="timeError" class="warn" role="alert"></p><button type="submit" class="primary">确认定位</button></form>'+
    '<p class="subtle">同刻取最后一组，也可在事件中逐组选择。</p>'+
    row(...[...new Set(shortcuts)].map(t=>button('time',clock(t),t))));
  $('#timeInput').select();
}
function submitTime(e) {
  if (e.target.id!=='locator') return;
  e.preventDefault();
  if (!sameSnapshot()) return;
  const raw=$('#timeInput').value.trim();
  const parts=raw.split(':');
  const ms=Math.round(1000*parts.reverse().reduce((sum,item,i)=>sum+Number(item)*60**i,0));
  const ok=/^(?:(?:\d+:)?\d+:[0-5]\d|\d+)(?:\.\d{1,3})?$/.test(raw) &&
    msValue(ms) && (sg()?ms<=6000:ms>=groups[0].at_ms && ms<=lastTime(groups));
  if (!ok) {
    put('#timeError',sg()?'请输入 0 至 6 秒之间的有效时间。':'请输入 '+clock(groups[0].at_ms)+' 至 '+clock(lastTime(groups))+' 的有效时间。');
    $('#timeInput').focus();
    return;
  }
  closeDialog();
  seek(ms);
}

function source() {
  if (!renew() || view.denied) return;
  const anchor=fieldAnchor();
  const info=state.q?'<h3>Exercise/Q1 · FG-01 · F1</h3><p>本题仅授玩家 U 的定点资料、题面条件和独立推导。已曝光，按辅助复习演示。</p>':
    sg()?'<h3>SG-02 · 芦苇浅滩</h3><p>状态包 S1 · 规则 D1 · 构建 demo-1</p>'+
      (anchor?'<p>预选锚　'+anchor.caption+'</p>':'')+
      '<p>0 至 4 秒前、5 至 6 秒有记录。4 至 5 秒前缺窗，6 秒只读。可播放连续段。'+
      (submissions.get(groups).media.length?'提示音为原创合成。':'')+'</p>':
    '<h3>FG-01 · 双汊渡口</h3><p>教学摘录 F1 · 规则与构建 G1</p><p>区域关系与离散事件。未提供实测兵位、连续播放或原始声画。</p>';
  modal('来源与范围',info+'<p class="subtle">公开合成材料 · 离线核卷演示。视角与许可均为本地模拟，不接入真实鉴权。</p>'+
    (state.q?'':row(...(state.samples||[state.sample]).map(key=>button('sample'+key,materialNames[key])))),null,source);
}
function textVersion() {
  if (!renew() || view.denied) return;
  const objects=Object.entries(view.objects).map(([id,o])=>
    button('select',o.owner+' · '+names[o.kind]+' '+id+'　('+o.xy.join(', ')+')　'+activity(o),id,'entry'));
  const map=sg()?cellEvidence()+objects.join('')+lastSeen():(view.map?'<p>西坡经渡口或南外路至东门，另记内侧。</p>':'<p>区域关系资料不可用。</p>')+selection()+(view.route?routeCopy():'');
  const current=sg() || state.q?'':ferryCurrent()+isolatedHistory();
  modal('文字版 · '+view.clock,view.gap?'<p>缺窗，当前资料未知。</p>':current+map+eventPanel(),null,textVersion);
}
function more() {
  if (!renew() || view.denied) return;
  const target=breachTarget();
  if (!target) breachOffer=null;
  else if (target!==breachOffer?.target || omitBreach!==breachOffer.omitted)
    breachOffer={target,omitted:omitBreach,key:String(++editSerial)};
  modal('更多 · 合成演练','<p>本地模拟请求与授权边界，可从安全入口重开。</p>'+button('deny','模拟局部拒绝')+
    (breachOffer?button('remove',omitBreach?'恢复破口记录':'撤下破口记录',breachOffer.key):'')+
    button('disconnect','模拟受控失联')+'<p class="subtle">'+(state.q?'仅可查看题内时刻。':'在时间轨用左右键逐事件。')+'按 Esc 关闭弹层或窄屏检视。</p>',null,more);
}
let delayed;
function disconnect(exit=false,rejected=false) {
  const generation=reset;
  // Keep only a private retry intent, not a reusable view, anchor or grant.
  if (!state.denied) retryEntry={sample:state.sample,observer:state.observer,q:state.q};
  // The request only carries its generation. Its payload must not be read
  // before checking whether this is still the live, approved session.
  delayed=function response(){
    if (generation!==reset || state.denied) {
      if (state.denied && delayed===response) put('#blockedStatus','旧响应已丢弃。当前内容不可用。');
      return;
    }
    render();
  };
  clearContext();
  $('#app').hidden=true;
  state={denied:true};
  groups=[];
  clusters=[];
  view={denied:true,gap:true,reset,objects:{},lastSeen:{}};
  scene.render(view,{});
  for (const id of ['sample','observer','panel','scene','cameraHint','leftStats','rightStats','caption','mobileCaption','timeline','phase','clock','context','extras','inspectSummary','dialogTitle','dialogBody','live']) {
    const el=$('#'+id);
    el.replaceChildren();
    delete el._last;
  }
  // These persistent controls survive replaceChildren(). Remove names and
  // selections tied to the old grant before exposing the retry screen.
  $('#timeline').removeAttribute('aria-label');
  $('#panel').removeAttribute('aria-labelledby');
  $('#inspector').removeAttribute('aria-modal');
  $('#inspector').removeAttribute('role');
  $('#scrim').hidden=$('#inspector').hidden=true;
  expanded=false;
  tab='objects';
  $('#mode').value='pro';
  $('#speed').value='1';
  $('#sample').disabled=$('#observer').disabled=false;
  $$('#inspector [role=tab]').forEach(el=>{ el.tabIndex=-1; el.removeAttribute('aria-selected'); });
  $$(action('inspect')).forEach(el=>el.removeAttribute('aria-expanded'));
  for (const key of ['prev','next','play','mute','seek','dual']) {
    $$(action(key)).forEach(el=>{
      el.hidden=key!=='dual';
      el.disabled=false;
      el.removeAttribute('aria-pressed');
      if (key==='next') el.classList.remove('primary');
      if (key==='play') el.querySelector('span').textContent='播放';
      if (key==='mute') { el.removeAttribute('title'); el.querySelector('span').textContent='静音'; }
    });
  }
  $$('#speed').forEach(el=>{ el.hidden=el.closest('label').hidden=true; });
  delete document.body.dataset.sample;
  delete document.body.dataset.mode;
  document.body.classList.remove('drawer-open');
  $('#blocked').hidden=false;
  html('#blocked','<h2>当前内容不可用</h2><p id="blockedStatus" role="status">'+(rejected?'请重新核验。':'授权连接已中断。')+'</p>'+
    row(button('late','模拟迟到响应'),button('reopen','重新核验并打开','','primary')));
  if (exit) html('#blocked','<h2>已退出</h2><p>内容和在途请求已清除。</p>'+
    row(button('restartDemo','打开合成演示','','primary'),button('reopen','重新核验并打开')));
  $('#blocked').focus();
}
function chooseMode(mode) {
  if (!renew()) return;
  discardDrag();
  if (dialog.open) closeDialog(false);
  pause();
  state.mode=mode;
  state.notice='';
  expanded=mode!=='immersive' && !narrow.matches;
  if (mode==='tactical') { state.dual=true; tab='layers'; }
  if (mode==='ai'||mode==='teaching') tab='evidence';
  render();
  if (!state.q) announce();
}
function activate(el) {
  if (el.isConnected===false) return;
  const {action:name,value}=el.dataset;
  if (state.denied) {
    if (name==='restartDemo') { if (open('SG')) $('#title').focus(); return; }
    if (name==='late') delayed?.();
    if (name==='reopen' && retryEntry && open(retryEntry.sample,retryEntry.q,retryEntry.observer))
      $('#title').focus();
    return;
  }
  if (name==='disconnect' || name==='leave' && state.q) return disconnect(name==='leave');
  const before=groups;
  if (!renew() || el.isConnected===false || before!==groups && ['mark','time','before','center','follow'].includes(name)) return;
  discardDrag();
  switch(name) {
    case 'source': source(); break;
    case 'sampleSG': case 'sampleFG':
      if (!state.q && open(name.slice(-2))) $('#sample').focus();
      break;
    case 'text': textVersion(); break;
    case 'more': more(); break;
    case 'close': case 'back': closeDialog(); break;
    case 'prev': step(-1); break;
    case 'next': step(1); break;
    case 'before': seek(state.ms,0); break;
    case 'home': {
      const g=!sg() && groupFor('arrive');
      if (g) seek(g.at_ms,g.prefix);
      break;
    }
    case 'restart': seek(0,0); break;
    case 'recover': seek(5000,0); refocus($(action('seek'))); break;
    case 'play': togglePlay(); break;
    case 'mute': toggleSound(); break;
    case 'seek': locate(); break;
    case 'time': closeDialog(); seek(Number(value)); break;
    case 'reselect': {
      const offer=offeredAnchors;
      if (!dialog.open || !offer) break;
      const g=offer.anchors[offer.keys.indexOf(value)];
      if (g) switchSeat(offer.observer,g);
      break;
    }
    case 'event': {
      const g=groups.find(g=>g.events.some(e=>e.id===value));
      if (g) { closeDialog(); seek(g.at_ms,g.prefix); }
      break;
    }
    case 'mark': {
      const set=clusters[Number(value)];
      if (!set?.length) break;
      if (set.length>1) modal('选取事件',set.map(g=>eventButton(g)).join(''));
      else seek(set[0].at_ms,set[0].prefix);
      break;
    }
    case 'tab': showTab(value,true); break;
    case 'inspect': if (expanded) collapse(); else showTab(tab,true); break;
    case 'dual': state.dual=!state.dual; render(); break;
    case 'select': closeDialog(); select(value); break;
    case 'center':
      if (sg()?view.objects[state.selected]:Object.hasOwn(view.map?.nodes||{},state.selected)) {
        closeDialog();
        scene.center(state.selected);
      }
      break;
    case 'follow': scene.follow(state.selected); inspector(); break;
    case 'proof': showTab('evidence',true); break;
    case 'objects': showTab('objects',true); break;
    case 'layers': showTab('layers',true); break;
    case 'plan': case 'breach': explain(name); break;
    case 'route':
      if (!has('route')) break;
      state.notice='';
      state.route=!state.route;
      render();
      notify(state.route?'路线增强已开启':'路线增强已关闭');
      break;
    case 'routeProof': routeProof(); break;
    case 'conflict':
      if (view.route && !state.q) notice('路线标注冲突，已保留原项。请先关闭路线再试。');
      break;
    case 'fault':
      if (!view.route || state.q) break;
      state.route=false; render(); notice('扩展故障，已关闭增强。基础关系仍可用，可重新开启。'); break;
    case 'remove': {
      if (!dialog.open || refreshDialog!==more || !breachOffer || value!==breachOffer.key ||
          breachOffer.omitted!==omitBreach || breachOffer.target!==breachTarget()) return;
      closeDialog();
      omitBreach=!omitBreach;
      reprojectBoundary();
      if (!usableEntry(groups)) return rejectEntry();
      render();
      notice(omitBreach?'已撤下破口记录，与之相关的判断待核。':'破口记录已恢复。',true);
      if (state.ms===accepted('breach').at_ms) announce();
      break;
    }
    case 'question': if (!state.q && state.question && open('FG',true)) $(action('hint')).focus(); break;
    case 'hint':
      if (!state.q) break;
      state.hint=true; supplemental(); notify(departureHint()?'已显示题内推导':'题内条件不足，无法推导。'); break;
    case 'reveal': if (state.q) notice('当前内容不可用。请继续查看题面依据。'); break;
    case 'deny': closeDialog(); notice('当前内容不可用。可继续查看原有记录。'); break;
  }
}
// Local marker picking only. The time label, viewport, evidence and media
// stay at the committed cursor until a single released anchor is accepted.
const track=$('#timeline');
let gesture=null, markerTap=null;
// Abandoning a drag for a newer action never consults its resume grant.
// Clear it before releasing capture, which can itself send another event.
function discardDrag(restore=true) {
  const drag=gesture;
  gesture=null;
  markerTap=null;
  if (!drag) return;
  if (track.hasPointerCapture(drag.id)) track.releasePointerCapture(drag.id);
  if (drag.target) drag.target.style.outline='';
  if (restore && drag.moved && !state.denied) {
    put('#caption',caption());
    put('#mobileCaption',caption());
    announce();
  }
}
function candidateAt(event) {
  return $$('#timeline .mark').find(mark=>{
    const b=mark.getBoundingClientRect();
    return event.clientX>=b.left && event.clientX<b.right && event.clientY>=b.top-8 && event.clientY<b.bottom+8;
  });
}
function validDrag() {
  const drag=gesture;
  if (!drag || !sameSnapshot() || drag!==gesture) return false;
  const b=track.getBoundingClientRect();
  if (document.hidden || dialog.open || drag.reset!==reset || drag.groups!==groups ||
      drag.mode!==state.mode || drag.rate!==rateUnits() ||
      ['x','y','width','height'].some(k=>drag.box[k]!==b[k]) ||
      drag.moved && (playing || drag.point!==view || drag.ms!==state.ms || drag.prefix!==state.sourcePrefix)) {
    discardDrag();
    return false;
  }
  return true;
}
function finishDrag(release=null) {
  if (!validDrag()) return;
  const drag=gesture;
  const hit=release && candidateAt(release);
  discardDrag();
  if (!drag.moved) {
    if (release && drag.button && drag.button===release.target?.closest?.('.mark'))
      markerTap={id:drag.id,button:drag.button};
    return;
  }
  if (hit && hit===drag.target && hit.isConnected) activate(hit);
  else if (!hit && drag.resume) togglePlay();
}
track.style.touchAction='pan-y';
document.addEventListener('pointerdown',()=>discardDrag(),true);
track.addEventListener('pointerdown',e=>{
  if (e.button!==0 || !e.isPrimary || !sameSnapshot() || state.q || document.hidden) return;
  gesture={id:e.pointerId,x:e.clientX,y:e.clientY,button:e.target.closest('.mark'),
    reset,groups,mode:state.mode,rate:rateUnits(),box:track.getBoundingClientRect(),moved:false};
});
track.addEventListener('pointermove',e=>{
  if (gesture?.id!==e.pointerId || !validDrag()) return;
  if (!gesture.moved) {
    if (Math.hypot(e.clientX-gesture.x,e.clientY-gesture.y)<5) return;
    const drag=gesture, resume=playing;
    pause(true,drag);
    if (gesture!==drag || playing) return;
    Object.assign(drag,{moved:true,resume,point:view,ms:state.ms,prefix:state.sourcePrefix});
    if (e.isTrusted) track.setPointerCapture(e.pointerId);
  }
  const target=candidateAt(e);
  if (target===gesture.target && gesture.entered) return;
  gesture.entered=true;
  if (gesture.target) gesture.target.style.outline='';
  gesture.target=target;
  if (target) target.style.outline='2px solid currentColor';
  const text=target?'候选 · '+target.title:'移至事件标记，松开以定位';
  put('#caption',text);
  put('#mobileCaption',text);
  notify(text);
});
document.addEventListener('pointerup',e=>{
  if (gesture?.id===e.pointerId) finishDrag(e);
});
for (const type of ['pointercancel','lostpointercapture']) document.addEventListener(type,e=>{
  if (gesture?.id===e.pointerId && (type==='pointercancel' || e.target===track)) finishDrag();
});
document.addEventListener('click',e=>{
  const el=e.target.closest('[data-action]');
  // A browser may synthesize click after pointerup, even after cancellation.
  // Only a fresh, un-dragged press on that marker may emit a pointer click.
  const tap=markerTap;
  markerTap=null;
  if (el?.dataset.action==='mark' && (e.detail>0 || e.pointerId>=0) &&
      (!tap || tap.button!==el || e.pointerId>=0 && tap.id!==e.pointerId)) return;
  if (el && !el.disabled && !el.closest('[hidden]')) activate(el);
});
document.addEventListener('submit',submitTime);
dialog.addEventListener('cancel',e=>{ e.preventDefault(); closeDialog(); });
$('#sample').addEventListener('change',e=>{
  const sample=e.target.value;
  if (renew() && !state.q && state.samples.includes(sample)) open(sample);
});
$('#observer').addEventListener('change',e=>switchSeat(e.target.value));
$('#mode').addEventListener('change',e=>chooseMode(e.target.value));
$('#speed').addEventListener('change',changeRate);
$('a[href="#inspector"]').addEventListener('click',e=>{e.preventDefault(); showTab(tab,true);});
document.addEventListener('keydown',e=>{
  if (!state.denied && !sameSnapshot() &&
      (state.denied || !e.target.isConnected || !e.target.matches('button[data-action]') ||
       e.target.disabled || e.target.closest('[hidden]'))) { e.preventDefault(); return; }
  if (gesture && e.key==='Escape') { e.preventDefault(); finishDrag(); return; }
  if (!['Shift','Control','Alt','Meta'].includes(e.key)) discardDrag();
  if (state.denied || dialog.open || e.isComposing || e.ctrlKey || e.altKey || e.metaKey || e.target.matches('select,input,textarea')) return;
  const key=e.key, drawer=expanded && narrow.matches;
  if (drawer && key==='Escape') { e.preventDefault(); collapse(); return; }
  if (drawer && key==='Tab') {
    const items=$$('#inspector button:not(:disabled),#inspector [tabindex="0"]').filter(el=>el.tabIndex>=0 && el.offsetWidth);
    if (e.shiftKey && e.target===items[0]) {e.preventDefault();items.at(-1).focus();}
    if (!e.shiftKey && e.target===items.at(-1)) {e.preventDefault();items[0].focus();}
    return;
  }
  if (e.target.matches('[role=tab]')) {
    const tabs=$$('#inspector [role=tab]'), i=tabs.indexOf(e.target);
    const next={ArrowLeft:(i+3)%4,ArrowRight:(i+1)%4,Home:0,End:3}[key];
    if (next!==undefined) { e.preventDefault(); tabs[next].focus(); }
  } else if (e.target.closest('#timeline') && ['ArrowLeft','ArrowRight'].includes(key)) {
    e.preventDefault();
    step(key==='ArrowRight'?1:-1);
  } else if (e.target.id==='player' && key===' ') {e.preventDefault(); togglePlay();}
});
narrow.addEventListener('change',()=>{
  if (state.denied) return;
  discardDrag();
  expanded=!narrow.matches && state.mode!=='immersive';
  render();
  if (!expanded && $('#inspector').contains(document.activeElement)) $('.inspect-tools [data-action=inspect]').focus();
});
function checkPosition() { if (gesture) validDrag(); }
new ResizeObserver(()=>{ checkPosition(); if (state && !state.denied) timeline(); }).observe(track);
window.addEventListener('scroll',checkPosition,true);
window.addEventListener('resize',checkPosition);
window.addEventListener('blur',()=>discardDrag());
window.addEventListener('pagehide',()=>pause());
track.addEventListener('focusout',e=>{ if (!e.relatedTarget || !track.contains(e.relatedTarget)) discardDrag(); });
document.addEventListener('visibilitychange',()=>{ if (renew() && document.hidden) pause(); });
window.addEventListener('pageshow',()=>renew());
open('SG');
})();
