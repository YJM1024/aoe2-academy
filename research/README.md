# AoE2 Academy 实验与离线手册

从[项目总览](../README.md)查看产品和系统文档。最新[七局缓存实验](CACHE-STUDY.md)比较十种分块与编码设置。每种方法都校验观测记录的完整性，未验证游戏模拟器。

## 逐层知识手册

直接打开 [knowledge_atlas.html](knowledge_atlas.html)。这是独立的离线设计手册，可逐层浏览、检索、展开输入和反向查找引用。数据目录来自[局部层](../KNOWLEDGE-LAYERS.md)和[综合问题](../KNOWLEDGE-COMBINATIONS.md)。在项目根目录执行 `python3 research/build_knowledge_atlas.py` 校验结构和生成物一致性。编辑源表或模板后，用 `python3 research/build_knowledge_atlas.py --write` 重新生成 HTML 和 JSON。维度名称是试标项目，编号在当前版目录内有效。综合输入包含条件依赖，不能直接当作所有条件同时成立的逻辑表达式。

## 原有回放样本

用新版浏览器打开 [demo.html](demo.html)，保留同一目录的 demo.js 与 sample.js。页面读取本地数据，不需要安装游戏或服务器。选“真实对局”可播放、拖动、逐采样前后跳、按时代定位和切换建筑与其他对象。选“压塔练习”可对照两个虚构结果、切视角、关标记和答题。后者是教学设计示意，和公开比赛无关。

## 输入与许可范围

来源为 Siewart van Wingerden、Mariët Theune、Lorenzo Gatti 的 [INLG 2026 论文](https://aclanthology.org/2026.inlg-short.7/) 与 [SAGE 数据集](https://huggingface.co/datasets/Siewart/sage)。采用 [sample-unzipped 的 1000 毫秒导出](https://huggingface.co/datasets/Siewart/sage/tree/main/sample-unzipped/export/1000/Kotd4-GF%20S01G1-Vinchester%20vs%20TheViper)。[数据集声明](https://huggingface.co/datasets/Siewart/sage/blob/main/README.md?code=true)将数值表等列为 CC0，字符串资产和原始录像另有条款。本目录只带数值投影、自绘符号和教学示意，不附游戏资产、源录像或字符串表。

## 复现

从上面目录取得 descriptor.json 和 world、players、entities、commands、events、map、fow 共 7 个 .parquet 文件，放入同一输入目录。输入哈希在 [replay_probe_result.json](replay_probe_result.json)。原型针对该固定样本，测试环境为 Python 3.12、duckdb 2.0.1、mcap 1.7.0。可从项目根目录执行下面的命令，把 INPUT 替换为实际目录。

```sh
uv run --no-project --with duckdb==2.0.1 --with mcap==1.7.0 python research/replay_probe.py INPUT
uv run --no-project --with duckdb==2.0.1 --with mcap==1.7.0 python research/build_demo.py INPUT
python3 research/storage_summary.py
```

第一步在临时目录生成五份 MCAP 再回读检查，向终端打印 JSON。第二步要求输入文件哈希完全匹配，重建本目录的 sample.mcap 和 sample.js。第三步只请求三份公开目录元数据，重新统计文件大小。可按 [storage_summary.json](storage_summary.json) 的 sources 顺序传入三个本地 JSON 路径离线复算。目录更新、压缩库或编码器版本改变可能影响结果。

- [sample.mcap](sample.mcap) 只含一条 aoe2/sample-entities 轨道，时间为从游戏起点算的纳秒。每 15 个窗口为全量替换，其余用 upsert 和 remove 还原选定对象集合。数据只含 id、ownerId、masterId、worldX、worldY、worldZ、hp、state。并未保存完整地图、生产、视野等业务轨道。
- [build_demo.py](build_demo.py) 回读 MCAP 的实体消息，另从源表补上地图、建筑类型映射和玩家数值，打包为供浏览器离线读取的 gzip JSON。页面启动时整体解压，跳转时从最近检查点应用变化。网页未直接解析 MCAP，尚未测远程按需分片或超大文件。
- 每一帧是原公开采样中的对象子集。建筑框为符号，不表示精确占地、已建成或攻击范围。未过滤驻扎对象，移出集合不等同死亡。地图保持源表坐标，未模拟游戏镜头。年龄标记跳到首次采得该值的窗口。界面以整秒显示，核对时以毫秒数为准。
- [replay_probe.py](replay_probe.py) 比较的是样本投影与读回内容，未执行游戏、未解析原始 .aoe2record 或 .caderec，无法验证新录像的提取率、引擎一致性或全套统计准确性。
