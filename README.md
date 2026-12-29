# 个人知识库

[写一篇笔记](GUIDE.md) · [挑选值得留的内容](notes/keep-or-skip.md) · [个人项目工具](https://github.com/wdx9413/personal-agent-kit)

这里回答的是“下次遇到类似问题，我会怎样判断，什么证据会让我改主意？”想知道项目做到哪一步，回到 [Personal Agent Kit](https://github.com/wdx9413/personal-agent-kit) 中的 `workflows/ai-native.md` 或原项目；想复用项目经验，用 `craft-context` 找线索并核对出处。个人笔记不替代项目事实。

**这是公开仓库。** 草稿先留在本机 `local/`。只把本人筛选、核实且允许公开的内容单独写进 `notes/`。不自动同步任务簿、模型对话、项目记忆或草稿队列。

| 内容 | 放在哪里 | 何时整理 |
| --- | --- | --- |
| 刚读完的摘记、未经核对的想法 | 本机 `local/` | 有具体问题和可靠来源后再筛选 |
| 个人决策、可复现实验、阅读心得 | [notes/](notes/) | 更新旧文时说明哪条证据改变了判断 |
| 以后还会问的问题 | [templates/](templates/) | 多篇文章需要相同提问时才改模板 |
| 搜索、到期复习、反向链接 | [notes.py](notes.py) | 功能变化配套更新[测试](test_notes.py)和[指南](GUIDE.md) |

## 从工作和阅读中提炼

在本仓用 `python3 -I notes.py library 关键词` 检索正式笔记。其他项目已登记知识源时可用 `craft-ctx search 关键词 --source brain`。用 `notes.py --root notes review-queue` 看复查项。公司工作可以借鉴公开方法。反向提炼时先在允许的环境中写成独立的通用判断，保留适用范围、反例和复查方法。未确认可分享的内容留在原环境。

例如，练习时发现重复点击可能创建两条记录，可以提炼为“重试前先查回执”。反例是首次提交没有回执，复查方式是用两次相同的模拟请求检查记录数。不要把真实系统名、内部链接和原始案例复制进本仓。经本人选择后，用 `craft-ctx curate plan --target brain-drafts --file retry.json` 预览私人改写稿。写入草稿、公开和推送分别确认。

## AI Native 工作方法

[从还错一本书开始](topics/ai-native/README.md) · [离线练习与交接步骤](https://github.com/wdx9413/personal-agent-kit) 中的 `workflows/ai-native.md`

在本仓根目录用 `python -X utf8 -I notes.py library 复盘` 查正式笔记，换成你要找的词。它略过到期项和待验证的试验，`search` 默认只查本机草稿。macOS/Linux 可用 `python3`。

想找下一件值得验证的事，运行 `python -X utf8 -I notes.py --root notes review-queue`。先看哪些旧判断到了复查日期，再看哪些试验还缺证据。只查到期项仍用 `python -X utf8 -I notes.py --root notes due`。

例如，读到“先写结论能减少返工”，可以请 AI [设计一个反例](GUIDE.md#请-ai-设计下一次检验)：读者更快说出了下一步，却漏掉了必须先满足的条件，这算改进吗？等真正试过，再由自己决定要不要改写原来的判断。

<details>
<summary>按问题找 16 篇笔记</summary>

- [AI 工程的分水岭：上下文与脚手架](notes/ai-native-harness.md)
- [我把哪些决定留给自己](notes/principles.md)
- [怎样把一句模糊的要求变成能验收的任务](notes/task-design.md)
- [什么时候值得单独设一个角色](notes/agent-design.md)
- [两个人怎样一起做事才不会互相覆盖](notes/collaboration.md)
- [什么时候值得换更强的模型](notes/model-selection.md)
- [新会话需要知道多少前情](notes/context-engineering.md)
- [怎样让第一次接触产品的人读懂需求](notes/product-design.md)
- [小工具什么时候需要更复杂的设计](notes/architecture-design.md)
- [背景、现状和目标怎样写才不重复](notes/writing.md)
- [我怎样把一次代码改动交给 AI](notes/engineering.md)
- [做完一次事情以后，哪些值得记](notes/memory.md)
- [从一次踩坑到一个可复用技能](notes/skill-evolution.md)
- [哪些事可以放心交给定时任务](notes/automation.md)
- [怎么看 AI 做对了，还是只是说得对](notes/evaluation.md)
- [怎样判断一次流程调整值得保留](notes/continuous-improvement.md)

</details>

## 用 AI 做个人项目

**[只有三行回答，为什么用掉了 11,812 个 Token？](notes/short-answer-cost.md)**
一次读书会提纲测试，说明为什么要同时看调用次数和用量，以及为什么设了上限仍可能超出。

| 我遇到的事 | 打开后能查到什么 |
| --- | --- |
| [排了任务，草稿迟迟没来](notes/recover-draft.md) | 从依赖、预算、人工审核和暂停状态逐项排查 |
| [修正稿送审，怎么确认验的是这一份](notes/review-binding.md) | 退回后漏填仓库路径的漏洞，以及四个复验场景 |
| [改了复习日期，正文却回到了昨天](notes/review-conflict.md) | 两个编辑器的写入顺序，以及锁能防住什么 |
| [先写结论会减少返工吗](notes/format-trial.md) | 待验证的试验，什么情况下应该恢复原写法 |

## 读过之后，能改变什么做法

- [交接时要把所有历史都塞进上下文吗？](notes/long-context.md) 从检索实验看信息位置的影响，区分论文结论和个人做法。
- [刚读完觉得很熟，几天后却讲不出来怎么办？](notes/recall-practice.md) 合上原文，试着回答文末的问题，再对照来源纠错。

## 下次怎么记

从一个下次还会问的问题开始。写清答案的依据，留一个能复查的动作。遇到反例就更新原文。

[阅读](templates/reading.md) · [决策](templates/decision.md) · [复盘](templates/reflection.md) · [试验](templates/experiment.md)

草稿默认只在本机。这里收录经过筛选的个人经验和公开资料笔记。工作材料、私人对话和账号信息都留在原处。
