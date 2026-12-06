# AGENTS.md — 《足行巡录》剧本工程

MC 动画短片剧集剧本。8 集 × 15 分钟。正文在 `v10/`。

## 先读什么

1. `Design.md` —— 用户的全部创作要求与修改建议（不可遗漏）。
2. `.agents/rules/本剧写作约束.md` —— 体量、正文格式、世界观、人物底线、自检方式。
3. `v10/01-前置页.md` —— 创作原则、分集节拍表、技能纲要与审稿清单。

## 可用的技能

技能位于 `.agents/skills/`，按需加载，不要一次全读。

| 技能 | 什么时候用 |
|---|---|
| `screenwriting-master` | 主引擎。麦基《故事》为最高优先级，六书融合；含正文格式规范、剧本自检、EPUB 导出脚本 |
| `编剧理论书籍` | 理论原文（《故事》最优先按 Design.md 指定路径）。要引原文、对照理论时读 |
| `sw-workflow` | 项目阶段调度、story bible 存档 |
| `sw-dialogue` / `writer-dialogue` | 改台词、设计潜台词、做角色语言档案 |
| `writer-improv` | 某场戏台词太假、太书面，先跑即兴再生料 |
| `sw-character-conflict` | 反派太弱、人物降智、弧光乏力 |
| `sw-scene-craft` | 单场戏不成立、场景切换硬凑、道具没有回收 |
| `sw-chinese-series-practice` | 单集体量与集内节拍、集末悬念、中文剧本格式 |
| `novel-script-writer` | 去 AI 味（含 `scripts/deai-check.py` 确定性扫描）、文风蒸馏 |

## 工作习惯

- 改正文前先读该集当前全文；一次只改一集，改完立刻跑一遍扫描，别批量覆盖。
- 不删用户已有的场次编号；新增场次按 `X-N` 顺延。
- 输出 EPUB 用 `py .agents/skills/screenwriting-master/scripts/md_to_epub.py --dir v10 -o <输出>.epub`。
- 版本目录（`v8/`、`v9/`、`v10/`、`查无篇/`）是历史快照，只读不写；新稿写进 `v10/` 或新建 `v11/`。
