---
name: Monthly Summary
description: Summarize recent work highlights across all project repos (qai-appbuilder, MyAgent, etc.) into a monthly MEMORY file (yyyyMM.md). Collects git history, key achievements, technical decisions, and lessons learned.
tags: memory, summary, monthly, retrospective
use_for: Generating monthly work summaries, recording project milestones, creating retrospective documents
---

# Monthly Summary Skill

Generate a structured monthly work summary and save it to the QAI AppBuilder `memory/` directory.

## When to Use

- End of month / start of new month retrospective
- User asks "summarize recent work" or "what did we accomplish"
- Recording milestones for long-term memory

## Workflow

1. **Determine the target month**: `yyyyMM` format (e.g. `202608`)
2. **Collect git history** from all relevant repos:
   ```
   git log --oneline --since="YYYY-MM-01" --no-merges --format="%h %ad %s" --date=short
   ```
   Repos to scan:
   - `D:\DiskD\GitHub\qai-appbuilder`
   - `D:\DiskD\GitHub\MyAgent`
   - Any other repos the user mentions
3. **Categorize highlights** into:
   - 🚀 New Features / Capabilities
   - 🐛 Critical Bug Fixes
   - 🏗️ Architecture / Infrastructure
   - 📦 Releases / Milestones
   - 📚 Documentation / Community
   - 💡 Lessons Learned / Decisions
4. **Write the summary** to `D:\DiskD\GitHub\qai-appbuilder\memory\yyyyMM.md`
5. **Update `memory.md`** if any new project knowledge or lessons emerged

## Output Format (yyyyMM.md)

```markdown
# YYYY年MM月 工作亮点总结

> 生成时间: YYYY-MM-DD
> 覆盖仓库: qai-appbuilder, MyAgent, ...

## 🚀 新功能 / 新能力
- ...

## 🐛 关键修复
- ...

## 🏗️ 架构 / 基础设施
- ...

## 📦 发布 / 里程碑
- ...

## 📚 文档 / 社区
- ...

## 💡 经验教训 / 技术决策
- ...

## 📌 下月展望
- ...
```

## ⚠️ Output Location (MANDATORY)

> **唯一合法输出路径**: `D:\DiskD\GitHub\qai-appbuilder\memory\yyyyMM.md`
>
> - 必须使用**绝对路径**写入，不得写入工作区（如 `C:\WoS_AI\`）或任何其他位置。
> - 文件名格式严格为 `yyyyMM.md`（如 `202607.md`、`202608.md`），不得使用中文文件名或其他命名。
> - 如果 `memory/` 目录不存在，先创建再写入。
> - **违反此规则等同于任务失败。**

## Notes

- Keep each bullet concise (one line preferred)
- Include commit hash references for traceability
- Focus on *impact* not just activity
- Write in Chinese (matching the user's language)
