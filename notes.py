"""Local Markdown notebook. Note text is data and never runs as a command."""

import argparse
import json
import os
import re
import stat
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

KEY = r"[a-z0-9][a-z0-9_-]{0,63}"
LINK = re.compile(r"\[\[(" + KEY + r")\]\]")
MARKDOWN = re.compile(r"(?<!!)\[[^\]\n]+\]\((?:\./)?(" + KEY + r")\.md(?:#[^)]*)?\)")
QUERIES = ("list", "search", "due", "links", "audit")
TRIAL_TAGS = {"实验", "试验"}
TRIAL_STATUS = re.compile(r"^ {0,3}(?:[-+*][ \t]+)?(?:\*\*)?状态(?:\*\*)?[ \t\u3000:：]+[*`]*([^\s*`。；，,;.（(]+)", re.MULTILINE)
MOUNT_POINT_TAG = getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", None)


def require(ok):
    if not ok:
        raise ValueError("请检查目录、笔记名、日期与文件格式")


def reject_link(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    require(not stat.S_ISLNK(info.st_mode))
    if stat.S_ISREG(info.st_mode):
        require(info.st_nlink == 1)
    # Windows junctions are not symlinks. Path.is_junction is absent on Python 3.11.
    require(getattr(info, "st_reparse_tag", 0) != MOUNT_POINT_TAG)


def check_root(root):
    for parent in reversed(root.absolute().parents):
        reject_link(parent)
    reject_link(root)
    require(not root.exists() or root.is_dir())


def validate(key, meta):
    require(re.fullmatch(KEY, key))
    require(isinstance(meta, dict) and set(meta) == {"title", "tags", "created", "due"})
    require(isinstance(meta["tags"], list))
    for label in [meta["title"], *meta["tags"]]:
        require(isinstance(label, str) and label.strip() and label.isprintable())
    for value in [meta["created"], meta["due"] or meta["created"]]:
        require(date.fromisoformat(value).isoformat() == value)
    require(meta["due"] is None or meta["due"] >= meta["created"])


def render(meta, body):
    return "<!-- " + json.dumps(meta, ensure_ascii=False) + " -->\n" + body


# Exclude fenced examples, inline code and escaped opening brackets.
EXAMPLE = re.compile(
    r"^ {0,3}(?P<fence>`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}(?P=fence)[ \t]*$|\Z)"
    r"|(?P<inline>`+)[^\n]*?(?P=inline)|\\\[",
    re.MULTILINE | re.DOTALL,
)


def references(body):
    body = EXAMPLE.sub(" ", body)
    return set(LINK.findall(body)) | set(MARKDOWN.findall(body))


def is_due(meta, today):
    return meta["due"] is not None and meta["due"] <= today.isoformat()


def pending_trial(meta, body):
    if TRIAL_TAGS.isdisjoint(meta["tags"]):
        return False
    status = TRIAL_STATUS.search(EXAMPLE.sub(lambda m: m[0] if m["inline"] else " ", body))
    return bool(status and status[1] == "待验证")


def review_queue(root, today):
    due, trials = [], []
    for key, (meta, body) in read(root).items():
        if is_due(meta, today):
            due.append({"key": key, "reason": "due", "due": meta["due"]})
        elif pending_trial(meta, body):
            trials.append({"key": key, "reason": "trial", "due": meta["due"]})
    return sorted(due, key=lambda item: item["due"]) + trials


def library(root, term, today):
    results = []
    for key, (meta, body) in read(root).items():
        if is_due(meta, today) or pending_trial(meta, body):
            continue
        caption = " · ".join([key, meta["title"], *meta["tags"]])
        if term.casefold() in (caption + " " + body).casefold():
            results.append(caption)
    return results


def note_paths(root):
    # 仅将指定的 craft 子树纳入现有笔记命名空间。
    check_root(root)
    records = {}
    pending = [root]
    while pending:
        current = pending.pop()
        if not current.exists():
            continue
        for file in current.iterdir():
            if current == root and file.name != "craft" and file.suffix != ".md":
                continue
            reject_link(file)
            if file.is_dir():
                require(file.suffix != ".md")
                pending.append(file)
            elif file.suffix == ".md":
                require(file.is_file())
                require(file.stem not in records)
                records[file.stem] = file
    return dict(sorted(records.items()))


def create(root, key, title, tags, due, body, today, source=None):
    check_root(root)
    if key in note_paths(root):
        raise FileExistsError(key)
    meta = {"created": today.isoformat(), "title": title, "tags": tags, "due": due}
    validate(key, meta)
    require(body.strip())
    if source is not None:
        require(source.strip() and source.splitlines() == [source])
        body = body.rstrip() + "\n\n**来源**  " + source.strip() + "\n"
    if not body.lstrip().startswith("# "):
        body = f"# {title}\n\n" + body
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = root / (key + ".md")
    with path.open("x", encoding="utf8") as f:
        f.write(render(meta, body))
    return path


def read(root):
    check_root(root)
    records = {}
    for file in note_paths(root).values():
        header, _, body = file.read_text(encoding="utf8").partition("\n")
        require(header.startswith("<!-- ") and header.endswith(" -->") and body.strip())
        meta = json.loads(header[5:-4])
        validate(file.stem, meta)
        records[file.stem] = (meta, body)
    return records


def query(root, action, term, today):
    require(action in QUERIES and (action not in ("search", "links") or term.strip()))
    records = read(root)
    result = []
    for key, (meta, body) in records.items():
        due = is_due(meta, today)
        links = references(body)
        if action == "audit":
            result.extend(
                f"{key} -> {other}" for other in sorted(links - records.keys())
            )
        elif (
            action == "list"
            or (action == "due" and due)
            or (action == "links" and term in links)
            or (
                action == "search"
                and not due
                and not pending_trial(meta, body)
                and term.casefold()
                in " ".join([key, meta["title"], *meta["tags"], body]).casefold()
            )
        ):
            result.append(key)
    return result


def review(root, key, due, today):
    check_root(root)
    require(re.fullmatch(KEY, key))
    lock = root / ".review.lock"
    lock.mkdir(mode=0o700)
    try:
        paths = note_paths(root)
        require(key in paths)
        path = paths[key]
        require(not path.is_symlink())
        original = path.read_bytes()
        meta, body = read(root)[key]
        require(date.fromisoformat(due) > today)
        meta["due"] = due
        validate(key, meta)
        with TemporaryDirectory(dir=root) as tmp:
            staged = Path(tmp) / "candidate"
            staged.write_text(render(meta, body), encoding="utf8")
            staged.chmod(0o600)
            require(not path.is_symlink() and path.read_bytes() == original)
            os.replace(staged, path)
    finally:
        lock.rmdir()


def digest(root, today):
    records = read(root)
    due = trials = 0
    created = 0
    missing = 0
    for meta, body in records.values():
        due += int(is_due(meta, today))
        trials += int(not is_due(meta, today) and pending_trial(meta, body))
        created += int(
            today - timedelta(days=7) < date.fromisoformat(meta["created"]) <= today
        )
        missing += len(references(body) - records.keys())
    return {
        "active": len(records) - due - trials,
        "trials": trials,
        "due": due,
        "new": created,
        "unresolved": missing,
    }


def review_report(repo, today):
    """Compare formal notes with the advertised main commit, without fetching or checking out."""
    shelf = repo / "notes"
    paths = note_paths(shelf)
    report = {"format": "brain.review", "at": time.time_ns() // 1_000_000,
              **digest(shelf, today), "sync": "unknown", "different": None, "recalled": None}

    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")
    env["GIT_ALLOW_PROTOCOL"] = "https:ssh:file"

    def git(*args):
        return subprocess.run(
            ["git", *args], cwd=repo, capture_output=True, check=True, timeout=15,
            env=env,
        ).stdout

    try:
        require(Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() == repo)
        git("remote", "get-url", "origin")
        ref = "refs/heads/main"
        head, name = git("ls-remote", "--exit-code", "origin", ref).decode().strip().split()
        require(name == ref and re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", head))
        remote = {}
        for row in git("ls-tree", "-rz", head, "--", "notes").split(b"\0"):
            if not row:
                continue
            info, filename = row.decode().split("\t", 1)
            if not filename.endswith(".md") or (filename.count("/") > 1 and not filename.startswith("notes/craft/")):
                continue
            mode, kind, oid = info.split()
            require(kind == "blob" and mode in ("100644", "100755"))
            remote[filename] = oid
        local = {path.relative_to(repo).as_posix(): path for path in paths.values()}
        different = len(remote.keys() ^ local.keys())
        with TemporaryDirectory() as tmp:
            snapshot = Path(tmp).resolve()
            for filename in remote.keys() & local.keys():
                path = local[filename]
                content = git("cat-file", "blob", remote[filename])
                if content != path.read_bytes():
                    different += 1
                    continue
                # Only materialize validated local names, never paths supplied by Git.
                (snapshot / path.name).write_bytes(content)
            recalled = len(library(snapshot, "", today))
            require(different or recalled == report["active"])
        report.update(sync="different" if different else "matched", different=different,
                      recalled=recalled, remoteHead=head)
    except (subprocess.SubprocessError, ValueError, OSError):
        # Missing objects, a missing branch and offline operation cannot prove sync.
        pass
    return report


def cli():  # pragma: no cover
    parser = argparse.ArgumentParser(description="本地 Markdown 笔记")
    parser.add_argument("--root", type=Path, default=None)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("digest")
    sub.add_parser("review-report", help="仅核对正式库与 origin/main，输出复盘统计")
    sub.add_parser("review-queue", help="列出到期项和待验证的试验，默认查正式库")
    sub.add_parser("library").add_argument("term", nargs="?", default="")
    new = sub.add_parser("new")
    new.add_argument("key")
    new.add_argument("title")
    new.add_argument("--tag", action="append", default=[])
    new.add_argument("--source")
    new.add_argument("--due")
    update = sub.add_parser("review")
    update.add_argument("key")
    update.add_argument("due")
    for action in QUERIES:
        cmd = sub.add_parser(action)
        if action in ("search", "links"):
            cmd.add_argument("term")
    a = parser.parse_args()
    today = date.today()
    if a.action == "review-report":
        require(a.root is None)
        print(json.dumps(review_report(Path(__file__).resolve().parent, today)))
        return
    if a.action == "review-queue":
        print(json.dumps(review_queue(a.root or Path("notes"), today)))
        return
    if a.action == "library":
        print(
            "\n".join(library(a.root or Path("notes"), a.term, today))
            or "没有匹配的现行笔记。"
        )
        return
    a.root = a.root or Path("local")
    if a.action == "new":
        print(
            create(
                a.root, a.key, a.title, a.tag, a.due, sys.stdin.read(), today, a.source
            )
        )
    elif a.action == "digest":
        print(json.dumps(digest(a.root, today)))
    elif a.action == "review":
        review(a.root, a.key, a.due, today)
    else:
        hits = query(a.root, a.action, getattr(a, "term", ""), today)
        print(json.dumps(hits, ensure_ascii=False))
        if hits and a.action == "audit":
            sys.exit(1)


if __name__ == "__main__":  # pragma: no cover
    try:
        cli()
    except (TypeError, ValueError, OSError, KeyError) as exc:
        sys.exit(f"操作失败，请检查路径或笔记格式。{type(exc).__name__}")
