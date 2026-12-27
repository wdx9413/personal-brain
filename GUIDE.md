# 写笔记和查旧文

[回到书架](README.md) · [看一篇完整复盘](notes/review-conflict.md)

在本仓根目录运行，目录参数相对当前工作目录解释。需要 Python 3.11+。下面以 Windows PowerShell 的 `python -X utf8` 为例；macOS/Linux 可用 `python3 -X utf8`。

| 想查什么 | 命令 |
| --- | --- |
| 正式笔记，包括正文里的关键词 | `python -X utf8 -I notes.py library 复盘` |
| 需要重新核实的正式笔记 | `python -X utf8 -I notes.py --root notes due` |
| 本机草稿 | `python -X utf8 -I notes.py search 复盘` |

`library` 和 `search` 都跳过到期项。`library` 默认查 `notes/`，其余命令默认查 `local/`；换库时把 `--root` 放在子命令前。`local/` 被 Git 忽略，不是加密保险箱。

## 选一种写法

| 现在想记什么 | 从哪里写起 |
| --- | --- |
| [阅读笔记](templates/reading.md) | 先把书合上，写下记得最清楚的一点 |
| [一次决定](templates/decision.md) | 为什么这次选它，什么时候会改主意 |
| [一次尝试](templates/experiment.md) | 动手前先定好比较办法，做完再填结果 |
| [一次排查](templates/reflection.md) | 下次再碰到同样的现象，先看哪里 |

模板里的引文都是虚构示范。生成草稿后保留用得上的小标题，把说明和示范换成自己的经历。

## 开始记录

正文从 UTF-8 标准输入读取。以下示例二选一，创建 `local/book.md`，不会覆盖同名文件。PowerShell 不支持 `<`，可让 `cmd` 转交文件，避免旧版 PowerShell 管道转码。

```powershell
cmd /d /c "python -X utf8 -I notes.py new book 阅读方法 --tag 阅读 --source 个人阅读练习 < templates\reading.md"
```

```sh
python3 -X utf8 -I notes.py new book '阅读方法' --tag 阅读 --source '个人阅读练习' < templates/reading.md
```

用 `python -X utf8 -I notes.py search 阅读` 核对草稿，再用 `python -X utf8 -I notes.py audit` 检查引用。

可选参数 `--source` 在文末附一行来源，填书名章节、公开链接或自己的实验条件。阅读笔记保存在 local/book.md。直接编辑正文，保留文件首行的元数据。笔记名用小写英文、数字、短横线或下划线，首字符为英文或数字，最长 64 个字符。创建命令拒绝覆盖同名文件。

## 每周回顾

1. `python -X utf8 -I notes.py due` 查到期草稿；`python -X utf8 -I notes.py --root notes due` 查到期正式笔记。创建时可加 `--due` 和日期，按本机日历计算。
2. 回到来源检查旧判断，把变化和原因写在正文里。确认后运行 `python -X utf8 -I notes.py review book 2030-01-01` 更新本机草稿；获准更新正式笔记时在 `review` 前加 `--root notes`。换成实际笔记名和下次要检查的未来日期。复核期间会临时创建 .review.lock 目录，若发现并发修改则停止替换。请先保存并关闭编辑器。操作异常中断时，先确认没有复核在运行，再检查空锁目录。
3. `python -X utf8 -I notes.py list` 列出本机全部草稿。`links book` 返回引用该笔记的名称。`audit` 检查 `[[book]]` 或 `[书名](book.md)` 引用是否有对应目标，发现断链返回非零退出码。
4. 用 [复盘模板](templates/reflection.md) 记录一项具体改变。需要长期保留的判断可用 [决策模板](templates/decision.md)。

## 保存边界

本仓库公开。`local/` 是本机草稿，`notes/` 是可对外分享的正式内容。两者不互查；使用真实目录，不要经过软链接。草稿备份由本人负责，不强制添加到 Git。

任务进度留在原任务或任务簿。项目内验证过的经验留在原项目和 `craft-context`，不能直接复制到这里。工作材料、原始对话、他人隐私、密钥、私有地址和带授权参数的链接都不要写。即使某条经验验证通过，也不代表有权公开。

## 从本机草稿到正式笔记

以一次试讲为例。任务簿保留谁在何时验收、为什么退回。笔记只解释下次怎样写出没有歧义的练习题，配上改写前后各一句和一次独立试答的结果。没有实际试答就标为待验证。

1. 用 `library` 查同一问题，再看 `--root notes due`。已有正式页就复核证据，保留被纠正的判断。
2. 新问题先在 `local/` 整理，写清结论、来源、反例和复查条件。本人逐篇确认可以公开后，再单独改写到 `notes/`。引用目标也必须在正式目录可用。
3. 更新首页和相关专题索引。`python -X utf8 -I notes.py --root notes audit` 检查目录第一层和 `craft/` 子树中的笔记引用。草稿同样支持 `local/craft/`，同一层级库中笔记名须全局唯一。另行打开首页和专题页核对链接，运行 `python -X utf8 -m unittest`。审阅完整差异，分别确认提交和推送授权。
4. 再遇到相似问题，把判断变成[下一次任务的验收反例](https://github.com/wdx9413/personal-agent-kit/blob/main/templates/task.md)，回原项目核实。若事实相反，记录哪条证据改变了结论。

## 接收本人核过的草稿

`python -X utf8 -I notes.py digest` 仅输出有效笔记数、到期数、含今天在内七天新增数和断链数，不输出笔记名或正文。所有统计都在本地完成。笔记库不会调用模型。

可选步骤：只在本人要求时，从 [Personal Agent Kit 的队列](https://github.com/wdx9413/personal-agent-kit/blob/main/WORKER.md) 选择已接受的个人草稿。先确认来源、内容和保留范围，再把有用的判断改写到本地 `local/`。不要自动导入整份结果。草稿审核、任务验收和同意公开是三个决定。
