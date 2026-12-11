# 阿原实验总档案

清点日期：2026-12-11（北京时间）。GitHub 主分支基线为 [`20904d2`](https://github.com/RinoPaw/yuan/commit/20904d237a7c49728a8dd7502ad2aa1fdef92cfe)。本档案用于找实验、原件及复现入口。最新结论查[研究地图](https://github.com/RinoPaw/yuan/blob/20904d237a7c49728a8dd7502ad2aa1fdef92cfe/RESEARCH_MAP.md)；实验结论以各自报告和审计为准。

## 按研究线找

| 研究线 | 入口 |
| --- | --- |
| 早期基准与连续具身 | [旧基准](https://github.com/RinoPaw/yuan/blob/20904d237a7c49728a8dd7502ad2aa1fdef92cfe/archive/legacy-baselines/BENCHMARK_ARCHIVE.md) · [历史证据账](https://github.com/RinoPaw/yuan/blob/20904d237a7c49728a8dd7502ad2aa1fdef92cfe/docs/research/EVIDENCE.md) · [Round 7 CI](https://github.com/RinoPaw/yuan/actions/runs/47497489867) |
| Round 8A / 8B / 8C | [闭合报告](https://github.com/RinoPaw/yuan/blob/20904d237a7c49728a8dd7502ad2aa1fdef92cfe/embodied/CLOSURE_REPORT.md) · [8A/8B 原始轨迹清单](https://github.com/RinoPaw/yuan/blob/441043e7ed71271509127ff8791080770be99454/embodied/RESULT_MANIFEST_8AB.json) |
| Round 9、D0–D31、9D 和并行闭环 | [Round 9 总入口](https://github.com/RinoPaw/yuan/blob/20904d237a7c49728a8dd7502ad2aa1fdef92cfe/experiments/round9/README.md) · [原始 Git 历史导览](https://github.com/RinoPaw/yuan/blob/bea17d485e20660a1b7d96a57609ca40fe933d8d/archive/ROUND9_HISTORY.md) · `catalog.jsonl` 中的 `historical_report` 和 `git_ref` |
| 腾讯云独立 D24–D37 | [独立诊断分支](https://github.com/RinoPaw/yuan/tree/1c98857fcdc0190daaab9512d8d6e2702f7e203f/diagnostics)，不与 PC 同编号 D 批次合并 |
| 物质基底 Batch 01–49 | [逐批对应表](BATCHES.md)，覆盖 49 个编号及各自已找到的本地来源 |
| R0-A1、C0、C1、C2／解析夹具 | [研究入口清单](RESEARCH_ENTRIES.md)，另可按 `main:experiments/r0/` 或 `main:docs/research/` 查目录及复现入口 |

## 可机器读取的文件

- [catalog.jsonl](catalog.jsonl)：233 条索引记录，含实验批次、子目录、历史报告与 36 个分支、11 个标签快照。记录按用途分组，有重叠，不能当成独立实验总数。读 `evidence` 中的 `commit/path/kind` 定位固定版本，`storage_ids` 关联所在位置；`tracked_entries` 是路径计数。
- [storage.jsonl](storage.jsonl)：197 条已盘点目录或子目录位置。仅列研究范围内的相对路径、抽查到的名称及目录计数，可能记录了同一实验的多个副本；`located` 只证明盘点时存在。
- [checksums.jsonl](checksums.jsonl)：133 条抽查的文件指纹及字节数，按 `storage_id` 关联。普通 SHA-256 是当时文件指纹；只有显式标注 `byte_equal_to` 才核对过与 Git 归档逐字节一致，`json_value_equal_to` 表示解析后相同，格式不同。

## 原始数据位置别名

| 别名 | 来源及相对根 |
| --- | --- |
| `pc-experiments` | PC 的 `yuan-experiments` |
| `pc-foundations` | PC 用户目录中的 `yuan-foundations` |
| `pc-projects` | PC 的 `Projects/ContinuousLifeLab*` 项目组 |
| `pc-round9` | PC 的 `Projects/ContinuousLifeLab-round9` |
| `tx-foundations` | 腾讯云的 `yuan-foundations` |
| `tx-legacy` | 腾讯云的 `research/ContinuousLifeLab/runs` |

## 重新找到的证据及待补项

- **Batch 09–17**：九批都在腾讯云的 `batchNN/alchemy` 下找到日志、输入或结果。旧的“未定位”只适用于当时已检查的目录。与 Git 历史归档抽查比对，17 份结果摘要字节一致；Batch 12 的 2 份摘要 JSON 内容相同、字节不同。未逐一认定所有原始轨迹完整。
- **Batch 28、29、49 及 9D1 初始导航试跑**：已定位本地记录；本次未确认对应的完整独立报告。9D1 初始试跑与已归档的 r1 分开。8C 保留取消记录。
- [C0 种入构型动力学](https://github.com/RinoPaw/yuan/blob/20904d237a7c49728a8dd7502ad2aa1fdef92cfe/experiments/r0/c0_seeded_motif/EXECUTION.md)：运行记录已发布，事件级独立验收仍待完成。
- [C1 共历史反馈干预](https://github.com/RinoPaw/yuan/blob/20904d237a7c49728a8dd7502ad2aa1fdef92cfe/experiments/r0/c1_feedback/EXECUTION.md)：运行记录已发布，事件级独立验收仍待完成。
- [C2-X 协同催化](https://github.com/RinoPaw/yuan/blob/20904d237a7c49728a8dd7502ad2aa1fdef92cfe/experiments/r0/c2_cooperative/EXECUTION.md)：运行记录已发布，事件级独立验收仍待完成。
- **范围**：扫描 GitHub 的主分支、已公开分支与标签、PC 与腾讯云上述研究目录、已有实验报告。发布的是导航、结构化证据关系和选定清单指纹；无原始大文件、账号信息、私聊逐字稿、密钥或新释放的冻结验证种子。未重跑模拟、未复审全部科学结论，没有把无法看到的副本标成已归档。
