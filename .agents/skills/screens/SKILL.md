---
name: screens
description: >-
  《足行巡录》本工作区的技能索引：列出已装入的剧本技能（screenwriting-master 主引擎、编剧理论书籍原文、sw-* 与 writer-* 辅助技能、novel-script-writer 去 AI 味），
  并登记尚未装入但可随时启用的补充技能来源（screenplay-engine、writer、humanizer）。当用户问「有哪些技能可用」「怎么装某个技能」「用哪个技能写/改剧本」时使用。
---

# screens — 本项目可用的技能索引

Antigravity 在本工作区发现的本地技能包都在 `.agents/skills/` 下：

- `screenwriting-master/` —— 主引擎（程序化工程版，六书融合，麦基《故事》优先）。含正文格式规范、`references/` 各书引擎、`scripts/md_to_epub.py` 与 `优秀电影剧本/` 参照本。**写正文、改正文、导 EPUB 都以它为准。**
- `taste/` —— 个人剧本审美、说人话红线与去 AI 味偏好库（支持随时增量学习与口吻学习开关）。
- `编剧理论书籍/` —— 理论原文（AAA《故事》最优先），不是技能包，按目录直接读取。
- `sw-dialogue` / `writer-dialogue` / `writer-improv` / `sw-character-conflict` / `sw-scene-craft` / `sw-chinese-series-practice` / `sw-workflow` / `novel-script-writer` —— 从全局 `~/.dsh/skills` 目录联接进来的辅助技能，改一处全局同步。

工作约束见 `.agents/rules/本剧写作约束.md`，项目总则见仓库根 `AGENTS.md`。

## 补充技能来源（尚未装入本工作区，需要时再装）

- 剧本引擎 screenplay-engine（SPL 标记语言、剧本医生十维诊断、21 部经典剧本逐拍拆解）：
  源目录 `%USERPROFILE%\WritenSkill\screenplay-engine`。
- 四体系剧本大师 writer（麦基＋菲尔德＋斯奈德＋亚里士多德）：
  源目录 `%USERPROFILE%\WritenSkill\剧本界标杆skills\writer`。
- humanizer（blader/humanizer v2.11.2，去 AI 味改写）：
  源目录 `%USERPROFILE%\WritenSkill\剧本界标杆skills\humanizer`。

装法：把整个目录拷贝到 `.agents/skills/<name>/`（或用 junction 联接），并确保 `SKILL.md` 的 frontmatter 里同时有 `name` 与 `description`——缺任一项 Antigravity 不会发现它。
