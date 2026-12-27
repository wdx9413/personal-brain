# 写笔记和查旧文

[回到书架](README.md) · [看一篇完整复盘](notes/review-conflict.md)

输入 `python3 -I notes.py library` 浏览正式笔记，末尾可加关键词，如 `library 复盘`。默认的 `search` 只查本机草稿。两者都跳过已到期的内容。

个人阅读、练习和复盘的 Markdown 笔记库。用 Python 3.11 以上即可记录、搜索、查反向链接和安排复习。默认目录 local 已被 Git 忽略。不会同步聊天、任务记录或其他笔记库。

## 选一种写法

| 现在想记什么 | 从哪里写起 |
| --- | --- |
| [阅读笔记](templates/reading.md) | 先把书合上，写下记得最清楚的一点 |
| [一次决定](templates/decision.md) | 为什么这次选它，什么时候会改主意 |
| [一次尝试](templates/experiment.md) | 动手前先定好比较办法，做完再填结果 |
| [一次排查](templates/reflection.md) | 下次再碰到同样的现象，先看哪里 |

模板里的引文都是虚构示范。生成草稿后保留用得上的小标题，把说明和示范换成自己的经历。

## 开始记录

在仓库根目录运行。正文从标准输入读取，避免把长文放进命令参数。

```sh
python3 -I notes.py new book '阅读方法' --tag 阅读 --source '个人阅读练习' < templates/reading.md
printf '下周试着向朋友讲清楚一个概念。参考 [[book]]。' | python3 -I notes.py new practice '复述练习'
python3 -I notes.py search 阅读
python3 -I notes.py links book
python3 -I notes.py audit
```

可选参数 `--source` 在文末附一行来源，填书名章节、公开链接或自己的实验条件。阅读笔记保存在 local/book.md。直接编辑正文，保留文件首行的元数据。笔记名用小写英文、数字、短横线或下划线，首字符为英文或数字，最长 64 个字符。创建命令拒绝覆盖同名文件。

## 每周回顾

1. `python3 -I notes.py due` 找到今天或此前到期的笔记。创建时可以加 --due 和日期。日期按本机日历计算。
2. 回到来源检查旧判断，把变化和原因写在正文里。确认后运行 `python3 -I notes.py review book 2030-01-01`，把示例日期换成下次要检查的未来日期。复核期间会临时创建 .review.lock 目录，若发现并发修改则停止替换。请先保存并关闭编辑器。操作异常中断时，先确认没有复核在运行，再检查空锁目录。
3. `python3 -I notes.py list` 列出全部笔记。search 匹配名称、标题、标签和正文，排除到期笔记。links 返回引用指定笔记的名称。audit 检查形如 [[book]] 或 `[书名](book.md)` 的引用是否有对应目标，发现断链返回非零退出码。
4. 用 [复盘模板](templates/reflection.md) 记录一项具体改变。需要长期保留的判断可用 [决策模板](templates/decision.md)。

## 保存边界

使用独立目录分开管理草稿和确认可存到个人账号的笔记。目录之间不互查，目录及其上层不能是软链接。工具只处理指定目录第一层、由 new 创建的 Markdown 文件。手工核对内容和来源后，才考虑将单条笔记放进 notes 并用 `python3 -I notes.py --root notes audit` 检查。检查通过后在首页补上链接，再运行测试。真实本地笔记需自行做好私人备份。

不要存工作记录、受限制资料、他人私密信息、密钥或含授权参数的链接。提交前逐一查看文件和完整差异。私人仓库并不保证所有内容都适合上传。用 `python3 -m unittest` 运行临时目录中的测试。

## 从本机草稿到正式笔记

以一次试讲为例。任务簿保留谁在何时验收、为什么退回。笔记只解释下次怎样写出没有歧义的练习题，配上改写前后各一句和一次独立试答的结果。没有实际试答就标为待验证。

1. 先用 `library` 找同一问题。已有正式页就补证据，保留被纠正的判断。
2. 新问题在本机整理。删去不应分享的原文，核对引用目标也存在于正式目录。可用 `python3 -I notes.py --root notes new` 加笔记名、标题和来源，从标准输入创建新文章。不要把草稿目录整体加入 Git。
3. 在首页加一条入口，检查 `python3 -I notes.py --root notes audit` 和 `python3 -m unittest`。审阅完整差异，再按授权决定是否提交。

## 接收本人核过的草稿

`python3 -I notes.py digest` 仅输出有效笔记数、到期数、含今天在内七天新增数和断链数，不输出笔记名或正文。所有统计都在本地完成。笔记库不会调用模型。

如果同时安装了 Personal Agent Kit，可以手动将一条已确认的个人草稿写入本地笔记。把示例编号换成本人看过且已接受的那条，再决定是否保存。管道只从队列读，笔记不会回传。

```sh
python3 -I ../personal-agent-kit/worker.py export 1 | python3 -I notes.py new workshop '读书会草稿' --tag 练习
```

空内容、未通过的草稿和已有同名文件不会覆盖原笔记。保存后仍需核对事实和正文中的链接。请勿使用任何来自工作系统的材料。
