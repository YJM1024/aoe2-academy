"""从同版浏览器记录选取每一页族的业务操作。开发验收仍须读真实动作和领域判据。"""
from pathlib import Path
import csv,json,hashlib
N=Path(__file__).resolve().parent
def read(path):
    with path.open(newline='',encoding='utf8') as stream:return list(csv.DictReader(stream))
picks="""M01 study 017 018 筛选、清空、翻页和批次变化 真实比赛接入及游标服务
M02 study 020 定位原席、样本资格和系列上下文 真实队伍索引与跨局身份
M03 match 021 023 分辨同刻木账与设施、结算缺件回看 正式经济事件采集
M04 match 024 025 034 镜头与成员、分视角查时点、双差及撤证 真实坐标与连续回放
M05 report 026 028 029 分层查证、时间交集和撤回 多模态自动归因
M06 report 027 029 030 报告句和子句证据、章句失效及异版拒配 生成报告及真实追问服务
M07 study 048 049 050 051 样本成员、按窗与按局、反例回查 服务端全量研究
W01 wiki 065 004 同名消歧、构建选择及原筛选恢复 全量资料索引
W02 wiki 004 065 066 实体原值、同名选中和独立来源 权威包实际装载
W03 wiki 069 070 072 先修、文明、槽位、生效时刻及边界 真实规则引擎
W04 wiki 004 073 构建差异、谱系依据及撤回 真实勘误发布
K01 learn 076 077 分类查找、边的角色及撤回 知识源发布及持续同步
K02 learn 035 041 042 时限、独立否决、缺证与行动条件 实战可用性及模型回答质量
K03 learn 079 开局支付、首差与变体 全开局库及训练效果
K04 lesson 080 081 083 个人提交、反馈缺失、讲评与终态 真实画像、迁移及长期记忆
K05 lesson 082 083 双房揭晓、放弃、投屏与重开 真实多端同步及申诉裁决
B01 series 006 098 预案选择、同版复查及实收依据 真实预案库和消息分发
B02 plan 036 038 087 088 拟启与时限、原局查证、预算与方案重开 持久化与实战推演
B03 team 090 091 093 094 多线占用、支付、接力与联签 真实并发占用及签收
B04 series 097 098 099 100 赛制变更、开赛停用及赛后复核 真实赛务授权、强停及审计
S01 common 002 本域搜索、结果与关闭复位 全域检索权限服务
S02 common 002 本人位置、续查及关闭复位 跨设备学习档案
S03 common 002 指定接收者公开范围预览及关闭复位 签发分发及跨端撤销
S04 common 002 当前字段依据及关闭复位 真实裁决、独立复核与发布"""
def rows():
    names={r['历史页号']:r['任务'] for r in read(N/'ownership-pages.csv')}
    cases={r['id'] for r in read(N/'acceptance.csv') if r['level']=='操作'}
    seen=set()
    cache={}
    for line in picks.splitlines():
        page,who,*ids,topic,note=line.split()
        assert page in names and page not in seen
        seen.add(page)
        origins=['M01','W01','K01','B01'] if page[0]=='S' else [page]
        for w in (1440,390):
            log='visits/'+who+'-'+str(w)+'.json'
            if log not in cache:
                raw=(N/log).read_bytes()
                cache[log]=(json.loads(raw),hashlib.sha256(raw).hexdigest())
            item,h=cache[log]
            assert item['status']==0 and item['role']==who and item['width']==w
            for src in origins:
                for num in ids:
                    ac='AC'+num
                    assert ac in cases
                    hits=[]
                    for i,t in enumerate(item['results'],1):
                        if t['kind']!='check' or t['id']!=ac or t['route']!='#'+src:continue
                        if page[0]=='S' and not t['label'].startswith(src+' → '+page+' '):continue
                        hits.append((i,t))
                    assert hits,(page,src,ac,who,w)
                    if page[0]=='S':
                        assert len(hits)>=2 and '退出还原' in hits[-1][1]['label']
                    start,t=hits[0]
                    yield {'页面':page,'任务':names[page],'操作范围':topic,'所处模块页':src,'验例':ac,'宽度':str(w),
                           '证据':log,'比较序号':' '.join(str(i) for i,_ in hits),'首条比较':t['label'],
                           '首条实读':json.dumps(t['actual'],ensure_ascii=False,separators=(',',':')),
                           '仍待工程核实举例':note,'记录摘要':h,'原型摘要':item['version']}
    assert seen==set(names) and len(seen)==24
if __name__=='__main__':
    actual=list(rows())
    assert actual==read(N/'13C1-pages.csv')
    print('各核 1440、390。20 页业务动作，四入口分别唤起 4 项公共任务。证据索引',len(actual),'行')
