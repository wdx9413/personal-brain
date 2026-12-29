# 我怎样用 AI 做完一件小事

假设家里有两本同名书。今天归还的是 B，助手回复“已归还”，但账本里变成在架的却是 A。哪里应该由人定规则，哪里可以让程序自己发现错误？

我把 AI Native 理解为从一开始就考虑人和助手各自能做什么。人决定目标和可承担的后果。助手在明确范围内提出做法、完成操作、交出可检查的结果。把出过的错写成测试，下次做同类事情时先跑一遍。

这组笔记用虚构的家庭书架记录判断、反例和待验证的想法。实际分工与验收看 [Personal Agent Kit 的工作流程](https://github.com/wdx9413/personal-agent-kit) 中的 `workflows/ai-native.md`。如果旧文和当前项目证据冲突，先以当前事实为准，再复核旧判断。

例如，下次整理同名文件时，可以把“归还 B 后 A 不变”改写成“移动第二份后第一份原样保留”。把这个反例交回本次任务验证，而不是把笔记当作执行或覆盖文件的授权。

## 从哪一篇开始

- 只想问一个问题，读第一篇就够。能直接回答就停。
- 第一次交给助手改东西，先读任务设计、产品设计和验收。动手前先说清什么不能改。
- 想长期重复做，从记忆、技能与自动化开始。先把上一次的失败变成能复现的小例子。

## 谁做决定，怎样交接

- [我把哪些决定留给自己](../../notes/principles.md)
- [怎样把一句模糊的要求变成能验收的任务](../../notes/task-design.md)
- [什么时候值得单独设一个角色](../../notes/agent-design.md)
- [两个人怎样一起做事才不会互相覆盖](../../notes/collaboration.md)
- [什么时候值得换更强的模型](../../notes/model-selection.md)
- [新会话需要知道多少前情](../../notes/context-engineering.md)

## 怎样设计、写清楚和实现

- [AI 工程的分水岭：上下文与脚手架](../../notes/ai-native-harness.md)
- [怎样让第一次接触产品的人读懂需求](../../notes/product-design.md)
- [小工具什么时候需要更复杂的设计](../../notes/architecture-design.md)
- [背景、现状和目标怎样写才不重复](../../notes/writing.md)
- [我怎样把一次代码改动交给 AI](../../notes/engineering.md)

## 做完后留下什么

- [做完一次事情以后，哪些值得记](../../notes/memory.md)
- [从一次踩坑到一个可复用技能](../../notes/skill-evolution.md)
- [哪些事可以放心交给定时任务](../../notes/automation.md)
- [怎么看 AI 做对了，还是只是说得对](../../notes/evaluation.md)
- [怎样判断一次流程调整值得保留](../../notes/continuous-improvement.md)

[回到书架](../../README.md) · [个人练习的复盘模板](../../templates/reflection.md)
