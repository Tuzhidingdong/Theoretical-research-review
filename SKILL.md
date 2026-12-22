# Hard-QC v1 — 投稿前硬质检 Skill

## 红线

本 Skill **仅做投稿前硬质检**：格式卫生、图件文件/排版质量、交叉引用与前后数值一致性。**严禁评价论文的科学性、创新性、重要性或研究价值**；不得把启发式候选冲突表述为已证实错误。

## 三步执行

1. **运行确定性检查**：
   ```bash
   python scripts/run_qc.py --main <main.docx> [--si <si.docx>] [--cover-letter <cl.docx>] [--journal generic|angew|jacs|pnas|nature|est] [--min-dpi 300] [--out-dir <dir>]
   ```
   先检查 `qc_summary.json`，修正 FAIL、核验 WARN、留档 INFO。抽取的 Markdown、图像 manifest 和 `consistency_ledger` 是可追溯证据。
2. **逐张视觉核查**：若 Agent 支持看图，按 `references/figure_visual_checklist.md` 检查 `figures/`。每次只看 **1 张图 + 对应图注**，核对标签、坐标轴/单位、重叠、裁切、配色、底色和缩印可读性。DPI/比例自动检查不能替代视觉核验。
3. **逐组二元对账**：按 `references/consistency_checklist.md` 核验 `consistency_ledger.md`。每组标记 `true_conflict`、`not_a_conflict` 或 `unresolved`，说明对象、条件、单位、统计口径/舍入依据。最终清单每条必须包含 `[位置]`、`[严重度]`、`[具体改法]`。

## 严重度

- `FAIL`：OOXML/文件结构或明确门槛可直接确认的硬伤，如残留修订/批注/占位符、SI 图表缺失/孤儿项、低于用户设定 DPI、图像变形率超过 2%、超过配置的摘要上限。
- `WARN`：启发式/需人工确认，如缩写定义、单位写法混用、潜在数值冲突、图宽偏大、参考文献可能残缺、期刊词数边界。
- `INFO`：结构性提示，如 SI Section 孤儿项、图像头部无法读取、可选的白边背景信息。

## 约束

- 仅接受 `.docx`，不修改原稿；所有产物写入独立 `--out-dir`。
- Profile 是可编辑筛查默认值。必须根据期刊、稿件类型和当期作者指南复核；未配置的正文上限不猜测。
- 数值冲突候选须人工确认同一参数、条件、单位与口径；不可自动改稿或替作者决定正确值。
- 标准库解析常见 PNG/JPEG/GIF/TIFF/BMP 头部；Pillow 可选增强，缺失时平稳降级。
- 只报告格式/图件/一致性层面。对科学论断、创新性和研究价值不作判断。
