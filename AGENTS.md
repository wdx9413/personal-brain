# Personal Brain：个人知识库

本仓库公开，只收本人确认可以分享的个人判断、来源、反例和复查方法。不记录任务状态，不替代项目文档、研发验收或 `craft-context` 的项目经验反馈。

## 查旧文，再决定写不写

在本仓根目录使用 Python 3.11+。以下用 `python -X utf8`，macOS/Linux 可换成 `python3 -X utf8`。

- 正式笔记查重：`python -X utf8 -I notes.py library 复盘`。换成实际关键词。结果不含到期项和待验证的试验，另查 `python -X utf8 -I notes.py --root notes due`。
- 准备复查：`python -X utf8 -I notes.py --root notes review-queue`。先核对到期项的来源，再看哪些试验具备验证条件。到期判断和待验证的假设都不能当作结论。
- 从阅读、反例或已授权的工作中[提炼下次检验](GUIDE.md#请-ai-设计下一次检验)时，先给可推翻的预测和检查步骤。本人确认前不改正文、状态或复查日期。
- 只有明确需要且获准时才查本机草稿：`python -X utf8 -I notes.py search 复盘`。默认 `search`、`due` 和 `audit` 都查 `local/`，空结果不能说明正式库里没有。
- 同一问题优先补充证据，保留判断变化及原因。方法有用时，回到[个人流程](https://github.com/wdx9413/personal-agent-kit) 中的 `workflows/ai-native.md` 设计下次验证，不自动修改技能、全局规则或项目记忆。

## 从草稿到公开

1. [按指南](GUIDE.md)将可保留的草稿写到 `local/`，默认不入 Git。不存工作材料、聊天原文、他人隐私、凭据、私有链接或项目日志。不自动导入队列或记忆库。Craft Context 可检索正式笔记，只有经本人筛选和独立改写的通用判断可走 curate 草稿流程。
2. 逐篇核对来源和公开授权。本人同意后，单独改写到 `notes/`，更新首页和相关专题索引。接受模型草稿不等于同意公开。
3. `python -X utf8 -I notes.py --root notes audit` 检查笔记间引用；另查首页与专题链接，再跑 `python -X utf8 -m unittest`。审阅完整差异，提交和公开推送分别核对授权。
