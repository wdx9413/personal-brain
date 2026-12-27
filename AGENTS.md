# 项目 Agent 规则（Personal Brain）

本仓库是个人知识库：记下做过的选择、改变想法的原因和可以重复做的练习。

## 职责与边界
- 正式笔记放在 `notes/`，被 Git 跟踪；`local/` 是本机草稿目录，已入 gitignore，不会被提交。
- 写笔记前先用 `python notes.py search <关键词>` 查重，避免重复建档；结论变了时补上原来为什么那样判断的证据，不覆盖原文。
- 笔记只保留自己有权保留的内容：禁止写入工作记录、他人隐私、聊天原文、凭据或受限制资料。
- `python notes.py --root notes audit` 用于检查断链；每周用 `python notes.py due` 做到期复习。

## 常用命令（跨平台）
- `python notes.py library` 浏览正式笔记（可加关键词筛选）
- `python notes.py search <词>` 查本机草稿 `local/`；要查正式笔记加 `--root notes`
- `python notes.py new <名> '<标题>' --tag <标签> --source '<来源>' < 模板文件` 创建笔记（正文从标准输入读取）
- `python notes.py review <名> <下次复查日期>` 设置到期复查
- `python notes.py audit` 检查 `[[wiki]]` / `[标题](名.md)` 引用断链
- `python notes.py digest` 输出笔记统计，不输出笔记名和正文

私人备份由本人负责，笔记库不会调用模型，不跨机器同步。
