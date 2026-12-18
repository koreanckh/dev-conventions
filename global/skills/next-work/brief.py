#!/usr/bin/env python3
"""다음 할 일을 고르기 전에 볼 상태를 한 번에 모은다 — next-work skill.

원격을 통째로 fetch해 `docs-branch`(기본 main) 기준으로 읽는다. 공용 clone의 체크아웃·스테이징을 믿지 않는다.
브랜치까지 받는 것은 다른 PC가 push한 작업 브랜치도 「잡고 있음」 신호로 보이게 하려는 것이다.
저장하지 않고 매번 뽑는다. 읽기만 하고 아무것도 쓰지 않는다.

  python3 brief.py                 지금 폴더의 저장소
  python3 brief.py --repo <경로>   다른 저장소
  --no-fetch  fetch하지 않는다 · --now 'YYYY-MM-DD HH:MM'  기준 시각(테스트용) · --days N  「곧」 범위(기본 14)
  --all  대기 to-do를 우선순위 하까지 모두

파라미터는 대상 저장소 AGENTS.md의 `- 키: 값` 줄에서 읽는다: todo · handoff · handoff-unit · docs-branch.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

DEFAULTS = {"todo": "docs/to-do/", "handoff": "docs/handoff/", "handoff-unit": "branch", "docs-branch": "main"}
PARAM = re.compile(r"^\s*-\s*([a-z][a-z-]*):\s*`?([^\s`]+)`?")
TODO_FILE = re.compile(r"^(\d+)-.+\.md$")
CHECK = re.compile(r"^\s*- \[ \] \*\*확인 (\d{4}-\d{2}-\d{2})\*\*\s*(.*)$")
OPEN = re.compile(r"^\s*- \[ \] (.+)$")
HUMAN = re.compile(r"^[*~\s]*\(사람\)")  # 에이전트가 할 수 없는 항목
DECIDE = re.compile(r"^[*~\s]*\(결정(\s*·\s*선택)?\)[*~\s]*")  # 사용자가 정해야 이어갈 수 있는 항목 · `(결정 · 선택)`은 안 정해도 끝난다
HANDOFF_DECIDE = re.compile(r"^\s*-\s*\**결정 대기\s*:\**\s*(.+)$")  # to-do가 없는 결정 — 색인의 「결정 대기: …」 줄
TITLE = re.compile(r"^#\s+TODO\s+#?\d+\s*:\s*(.+)$")
STATUS = re.compile(r"^\s*-\s*\*\*상태:\*\*\s*(\S+)")
MERGE_WAIT = re.compile(r"PR\s*\[?(#\d+)\]?(?:\([^)]*\))?\s*병합 대기")  # merge-pr이 가져갈 PR
BUNDLE = re.compile(r"묶음\s*#(\d+)")  # /kickoff로 묶인 to-do — 대표 번호의 브랜치·워크트리가 이 to-do의 신호다
PRIORITY = re.compile(r"^\s*-\s*\*\*우선순위:\*\*\s*(상|중|하)")
HOLD = re.compile(
    r"잡음 (\d{1,2})/(\d{1,2}) (\d{1,2}):(\d{2})\s*·\s*([^·|]+?)\s*"
    r"(?:·\s*~(?:(\d{1,2})/(\d{1,2})\s+)?(\d{1,2}):(\d{2}))?\s*(?=·|\||$)"
)
NUM = re.compile(r"#(\d+)")
BRANCH_NUM = re.compile(r"(?:^|/)(?:todo/)?(\d{3,})(?:-|$)")
HANDOFF_NUM = re.compile(r"(?:handoff-|todo-)(\d+)(?:[-.])")
WEEKDAY = "월화수목금토일"
RECENT_DAYS = 2  # 마지막 커밋이 이 날수 안인 브랜치·워크트리만 「잡고 있음」 신호로 센다(오래된 건 버려졌거나 squash 병합분)


def parse_params(agents_md: str) -> dict[str, str]:
    """AGENTS.md에서 이 스크립트가 쓰는 키만 읽는다. 없으면 기본값."""
    found: dict[str, str] = {}
    for line in agents_md.splitlines():
        m = PARAM.match(line)
        if m and m.group(1) in DEFAULTS and m.group(1) not in found:
            found[m.group(1)] = m.group(2)
    params = {**DEFAULTS, **found}
    for key in ("todo", "handoff"):
        params[key] = params[key].rstrip("/") + "/"
    return params


@dataclass
class Hold:
    num: str
    who: str
    start: datetime
    end: datetime | None

    def expired(self, now: datetime) -> bool:
        if self.end is not None:
            return now > self.end
        return self.start.date() != now.date()

    def label(self) -> str:
        s = f"{self.start:%m/%d %H:%M} · {self.who}"
        return s + (f" · ~{self.end:%m/%d %H:%M}" if self.end else "")


def _md(now: datetime, month: int, day: int, hour: int, minute: int) -> datetime:
    """연도 없는 MM/DD를 기준 시각에 가장 가까운 해로 읽는다(연말·연초)."""
    cands = [datetime(now.year + d, month, day, hour, minute) for d in (-1, 0, 1)]
    return min(cands, key=lambda t: abs((t - now).total_seconds()))


def parse_holds(index_md: str, now: datetime) -> list[Hold]:
    """색인 표의 줄마다 첫 칸의 to-do 번호와 잡음 표시를 읽는다(handoff-unit: todo)."""
    holds = []
    for line in index_md.splitlines():
        if not line.startswith("|"):
            continue
        cells = line.split("|")
        num = NUM.search(cells[1]) if len(cells) > 1 else None
        m = HOLD.search(line)
        if not (num and m):
            continue
        mo, d, h, mi = (int(x) for x in m.group(1, 2, 3, 4))
        start = _md(now, mo, d, h, mi)
        end = None
        if m.group(8):
            emo, ed = (int(m.group(6)), int(m.group(7))) if m.group(6) else (start.month, start.day)
            end = _md(now, emo, ed, int(m.group(8)), int(m.group(9)))
            if end < start:  # 「~03:00」처럼 날짜 없이 자정을 넘긴 끝 시각
                end += timedelta(days=1)
        holds.append(Hold(num.group(1).lstrip("0").zfill(3), m.group(5).strip(), start, end))
    return holds


def handoff_decisions(md: str) -> list[str]:
    """색인(또는 handoff 파일)에서 표 밖의 「결정 대기: …」 줄. 표 칸 안의 글은 갈래 상태라 읽지 않는다."""
    return [m.group(1).strip() for line in md.splitlines()
            if not line.startswith("|") and (m := HANDOFF_DECIDE.match(line))]


def norm(num: str) -> str:
    return num.lstrip("0").zfill(3)


@dataclass
class Todo:
    num: str
    path: str
    title: str = ""
    status: str = ""
    priority: str = ""
    checks: list[tuple[str, int, str]] = field(default_factory=list)  # (날짜, 줄, 설명)
    open_items: list[str] = field(default_factory=list)  # 지금 할 일 — 날짜 걸린 확인과 (사람)·(결정) 항목을 뺀 미완 항목
    decisions: list[str] = field(default_factory=list)  # (결정) 미완 항목 — 사용자가 정하면 이어서 할 수 있다
    optional: list[str] = field(default_factory=list)  # (결정 · 선택) 미완 항목 — 정하지 않아도 그 to-do는 끝난다
    merge_wait: list[str] = field(default_factory=list)  # 병합 대기 중인 PR
    bundle: str = ""  # 상태 줄의 `묶음 #NNN` — 대표 to-do 번호

    @property
    def watch(self) -> bool:
        return self.title.startswith("[관찰]")


def parse_todo(num: str, path: str, text: str) -> Todo:
    t = Todo(norm(num), path)
    for i, line in enumerate(text.splitlines(), 1):
        if not t.title and (m := TITLE.match(line)):
            t.title = m.group(1).strip()
        elif not t.status and (m := STATUS.match(line)):
            t.status = m.group(1)
            if "병합 대기" in line:
                t.merge_wait = MERGE_WAIT.findall(line) or ["PR 번호 없음"]
            if b := BUNDLE.search(line):
                t.bundle = norm(b.group(1))
        elif not t.priority and (m := PRIORITY.match(line)):
            t.priority = m.group(1)
        elif m := CHECK.match(line):
            t.checks.append((m.group(1), i, m.group(2).strip()))
        elif m := OPEN.match(line):
            item = m.group(1)
            if d := DECIDE.match(item):
                (t.optional if d.group(1) else t.decisions).append(item[d.end():].replace("**", "").strip())
            elif not HUMAN.match(item):
                t.open_items.append(item.replace("**", "").strip())
    return t


class Git:
    def __init__(self, repo: Path):
        self.repo = repo

    def __call__(self, *args: str, check: bool = True, timeout: int = 60) -> str:
        r = subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True, text=True, timeout=timeout)
        if check and r.returncode != 0:
            raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
        return r.stdout

    def show(self, ref: str, path: str) -> str | None:
        r = subprocess.run(["git", "-C", str(self.repo), "show", f"{ref}:{path}"], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None


def read_todos(git: Git, ref: str, todo_dir: str) -> list[Todo]:
    names = git("ls-tree", "--name-only", ref, todo_dir).split()
    files = [n for n in names if TODO_FILE.match(Path(n).name)]
    if not files:
        return []
    # 한 번의 cat-file로 전부 읽는다(파일마다 git show를 부르면 수백 번이다)
    req = "".join(f"{ref}:{f}\n" for f in files)
    out = subprocess.run(["git", "-C", str(git.repo), "cat-file", "--batch"], input=req.encode(),
                         capture_output=True, check=True).stdout
    todos, pos = [], 0
    for f in files:
        header_end = out.index(b"\n", pos)
        size = int(out[pos:header_end].split()[2])
        body = out[header_end + 1: header_end + 1 + size].decode("utf-8", "replace")
        pos = header_end + 1 + size + 1
        todos.append(parse_todo(TODO_FILE.match(Path(f).name).group(1), f, body))
    return todos


def todays_doc_commits(git: Git, ref: str, now: datetime, todo_dir: str, handoff_dir: str) -> dict[str, list[str]]:
    """오늘 0시 이후 그 to-do의 문서(to-do 파일·갈래/브랜치 handoff)를 고친 커밋."""
    since = now.strftime("%Y-%m-%d 00:00")
    log = git("log", f"--since={since}", f"--until={now:%Y-%m-%d %H:%M}", "--date=format:%H:%M",
              "--format=@@%ad %h %s", "--name-only", ref, "--", todo_dir, handoff_dir)
    found: dict[str, list[str]] = {}
    head = ""
    for line in log.splitlines():
        if line.startswith("@@"):
            head = line[2:]
            continue
        if "/done/" in line:  # 닫힌 to-do는 후보가 아니다
            continue
        name = Path(line.strip()).name
        m = TODO_FILE.match(name) or HANDOFF_NUM.search(name)
        if m and head:
            lst = found.setdefault(norm(m.group(1)), [])
            if head not in lst:
                lst.append(head)
    return found


@dataclass
class Work:
    """병합 안 된 원격 브랜치나 이 PC 워크트리 하나. last = 그 브랜치의 마지막 커밋 날짜."""
    label: str
    last: date

    def recent(self, today: date) -> bool:
        return (today - self.last).days <= RECENT_DAYS


def unmerged_branches(git: Git, ref: str) -> dict[str, list[Work]]:
    out = git("for-each-ref", "--format=%(refname:short) %(committerdate:short)", f"--no-merged={ref}",
              "refs/remotes/origin", check=False)
    found: dict[str, list[Work]] = {}
    for line in out.splitlines():
        name, _, when = line.partition(" ")
        if name.endswith("/HEAD") or not when:
            continue
        m = BRANCH_NUM.search(name.removeprefix("origin/"))
        if m:
            found.setdefault(norm(m.group(1)), []).append(Work(name, date.fromisoformat(when)))
    return found


def worktrees(git: Git) -> dict[str, list[Work]]:
    found: dict[str, list[Work]] = {}
    path = ""
    for line in git("worktree", "list", "--porcelain", check=False).splitlines():
        if line.startswith("worktree "):
            path = line[9:]
        elif line.startswith("branch "):
            br = line[7:].removeprefix("refs/heads/")
            m = BRANCH_NUM.search(br)
            when = git("log", "-1", "--format=%cs", br, check=False).strip()
            if m and when:
                found.setdefault(norm(m.group(1)), []).append(Work(f"{path} [{br}]", date.fromisoformat(when)))
    return found


def handoff_files(git: Git, ref: str, handoff_dir: str) -> list[str]:
    return [n for n in git("ls-tree", "--name-only", ref, handoff_dir).split() if n.endswith(".md")]


def branch_handoffs(git: Git, ref: str, handoff_dir: str) -> list[tuple[str, str, str]]:
    """브랜치 단위 handoff 파일마다 (파일, 갱신, 다음 한 수)."""
    rows = []
    for name in handoff_files(git, ref, handoff_dir):
        text = git.show(ref, name) or ""
        upd = next((ln.split(":**", 1)[-1].strip() for ln in text.splitlines() if "**갱신:**" in ln), "")
        nxt = ""
        lines = text.splitlines()
        for i, ln in enumerate(lines):
            if ln.strip() == "## 다음 한 수":
                nxt = next((x.strip() for x in lines[i + 1:] if x.strip()), "")
                break
        rows.append((name, upd, nxt))
    return rows


def short(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def build(repo: Path, now: datetime, fetch: bool, days: int, show_all: bool) -> str:
    git = Git(repo)
    local_agents = repo / "AGENTS.md"
    params = parse_params(local_agents.read_text("utf-8") if local_agents.exists() else "")
    base = params["docs-branch"]
    ref = f"origin/{base}"
    notes = []
    if fetch:
        try:
            git("fetch", "-q", "--prune", "origin", timeout=60)  # 작업 브랜치 신호도 원격 최신이어야 한다
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            notes.append(f"fetch 실패 — 마지막으로 받은 {ref}로 본다 ({short(str(e), 80)})")
    # AGENTS.md도 원격 기준이 정본이다(로컬이 뒤처졌을 수 있다)
    remote_agents = git.show(ref, "AGENTS.md")
    if remote_agents:
        params = parse_params(remote_agents)
    tip = git("rev-parse", "--short", ref).strip()
    behind = git("rev-list", "--count", f"{base}..{ref}", check=False).strip()
    if behind and behind != "0":
        notes.append(f"로컬 `{base}` 브랜치는 {ref}보다 {behind}커밋 뒤다 — 이 출력은 {ref} 기준이다")

    todos = read_todos(git, ref, params["todo"])
    by_num = {t.num: t for t in todos}
    today = now.date()
    index_md = (git.show(ref, params["handoff"] + "handoff.md") or "") if params["handoff-unit"] == "todo" else ""
    holds = parse_holds(index_md, now) if index_md else []
    live: dict[str, list[Hold]] = {}
    for h in holds:
        if not h.expired(now):
            live.setdefault(h.num, []).append(h)  # 하위 갈래는 줄마다 따로 찍는다
    stale = [h for h in holds if h.expired(now)]
    commits = todays_doc_commits(git, ref, now, params["todo"], params["handoff"])
    branches = unmerged_branches(git, ref)
    trees = worktrees(git)

    def name(num: str) -> str:
        t = by_num.get(num)
        return f"#{num} : {short(t.title, 48)}" if t else f"#{num}"

    def own_signals(num: str) -> str:
        sig = []
        if num in live:
            sig.append("잡음 " + " / ".join(h.label() for h in live[num]))
        if num in commits:
            sig.append(f"오늘 커밋 {len(commits[num])}")
        fresh = [w for w in branches.get(num, []) if w.recent(today)]
        if fresh:
            sig.append(f"브랜치 {len(fresh)}")
        if any(w.recent(today) for w in trees.get(num, [])):
            sig.append("이 PC 워크트리")
        return " · ".join(sig)

    def signals(num: str) -> str:
        """묶인 to-do는 브랜치명에 번호가 없다 — 대표 to-do의 신호를 같이 낸다."""
        sig = own_signals(num)
        t = by_num.get(num)
        lead = t.bundle if t else ""
        if lead and lead != num and (ls := own_signals(lead)):
            sig = " · ".join(x for x in (sig, f"묶음 #{lead}: {ls}") if x)
        return sig

    def todo_now(t: Todo) -> str:
        """확인일만 보이면 할 일이 남은 갈래도 기다리는 것처럼 읽힌다 — 수와 첫 항목을 함께 낸다."""
        return (f" · 지금 할 일 {len(t.open_items)}" + (f": {short(t.open_items[0], 60)}" if t.open_items else "")
                + (f" · 결정 {len(t.decisions)}" if t.decisions else "")
                + (f" · 선택 결정 {len(t.optional)}" if t.optional else ""))

    out = [f"기준: {now:%Y-%m-%d}({WEEKDAY[now.weekday()]}) {now:%H:%M} · {ref} {tip}",
           f"설정: todo={params['todo']} · handoff={params['handoff']} ({params['handoff-unit']} 단위) · docs-branch={base}"]
    out += [f"주의: {n}" for n in notes]

    checks = sorted((c[0], t.num, c[1], c[2], t.path) for t in todos for c in t.checks)
    due = [c for c in checks if c[0] <= today.isoformat()]
    until = (today + timedelta(days=days)).isoformat()
    soon = [c for c in checks if today.isoformat() < c[0] <= until]
    out.append(f"\n[확인 — 지남·오늘] {len(due)}건")
    for d, num, line, text, path in due:
        tag = "오늘" if d == today.isoformat() else f"{(today - date.fromisoformat(d)).days}일 지남"
        held = f"  ← {signals(num)}" if signals(num) else ""
        out.append(f"  {name(num)} · {d} {tag}{held}\n    {short(text, 110)} ({path}:{line})")
    out.append(f"[확인 — {days}일 안] {len(soon)}건")
    for d, num, line, text, path in soon:
        out.append(f"  {d[5:]} #{num} {short(text, 90)}")
    later = [c for c in checks if c[0] > until]
    if later:
        out.append(f"  (그 뒤 {len(later)}건 — 가장 가까운 {later[0][0]})")

    # 결정 대기는 확인 다음 자리다 — 정해지면 이어서 개발할 수 있어 새 to-do 착수보다 앞선다
    decided = [(t, d) for t in todos for d in t.decisions]
    loose = [("색인", d) for d in handoff_decisions(index_md)] if params["handoff-unit"] == "todo" else [
        (Path(f).name, d) for f in handoff_files(git, ref, params["handoff"])
        for d in handoff_decisions(git.show(ref, f) or "")]
    # 선택 결정은 맨 뒤다 — 정하지 않아도 끝나는 결정을 1순위로 올리면 개발할 것 없는 to-do를 잡는다(nowhere #083)
    optional = [(t, d) for t in todos for d in t.optional]
    out.append(f"\n[결정 대기] {len(decided) + len(loose) + len(optional)}건 — 사용자가 정하면 이어서 할 수 있다. 결정마다 추천안을 붙여 낸다"
               + (f" · (선택) {len(optional)}건은 안 정해도 끝난다 — 추천 1순위로 올리지 않는다" if optional else ""))
    for t, d in sorted(decided, key=lambda x: x[0].num):
        sig = signals(t.num)
        out.append(f"  {name(t.num)} · {short(d, 90)}" + (f"  ← {sig}" if sig else ""))
    out += [f"  ({src}) {short(d, 110)}" for src, d in loose]
    for t, d in sorted(optional, key=lambda x: x[0].num):
        out.append(f"  {name(t.num)} · (선택) {short(d, 85)}")

    if params["handoff-unit"] == "todo":
        out.append(f"\n[잡음 — 유효] {sum(map(len, live.values()))}건")
        out += [f"  {name(h.num)} · {h.label()}" for hs in live.values() for h in hs]
    if stale:
        out.append(f"[잡음 — 만료] {len(stale)}건 (만료된 표시는 신호가 아니다 — 커밋·브랜치로 본다)")
        out += [f"  #{h.num} · {h.label()}" for h in stale]

    if params["handoff-unit"] != "todo":
        rows = branch_handoffs(git, ref, params["handoff"])
        out.append(f"\n[열린 handoff] {len(rows)}건")
        out += [f"  {Path(f).name} · 갱신 {u or '?'}\n    다음: {short(n, 100)}" for f, u, n in rows]

    active = [t for t in todos if t.status.startswith("진행") and not t.merge_wait]
    out.append(f"\n[진행 to-do] {len(active)}건 — 신호: 잡음·오늘 커밋·병합 안 된 브랜치·이 PC 워크트리")
    for t in sorted(active, key=lambda t: t.num):
        nxt = next((c[0] for c in sorted(t.checks)), "")
        sig = signals(t.num)
        out.append(f"  {name(t.num)}" + (f" · 다음 확인 {nxt}" if nxt else "") + todo_now(t)
                   + (f"  ← {sig}" if sig else ""))

    handed = [t for t in todos if t.merge_wait]
    if handed:
        out.append(f"\n[병합 대기] {len(handed)}건 — 병합 세션 몫이다(merge-pr). 병합과 상관없이 할 항목이 남았는지만 본다")
        # PR을 올린 뒤에도 남은 항목을 이어 가는 세션이 있을 수 있다 — 신호를 같이 낸다
        out += [f"  {name(t.num)} · " + " · ".join(p if p.startswith("PR") else f"PR {p}" for p in t.merge_wait)
                + todo_now(t) + (f"  ← {sig}" if (sig := signals(t.num)) else "")
                for t in sorted(handed, key=lambda t: t.num)]

    waiting = [t for t in todos if t.status.startswith("대기") and not t.watch]
    shown = [t for t in waiting if show_all or t.priority in ("상", "중")]
    out.append(f"\n[대기 to-do] {len(waiting)}건 · 상 {sum(t.priority == '상' for t in waiting)} · "
               f"중 {sum(t.priority == '중' for t in waiting)}" + ("" if show_all else " (상·중만 보인다 · 전부는 --all)"))
    for t in sorted(shown, key=lambda t: ("상중하".find(t.priority or "하"), t.num)):
        sig = signals(t.num)
        out.append(f"  {name(t.num)} · {t.priority or '?'}" + (f"  ← {sig}" if sig else ""))

    extra = {n: v for n, v in commits.items() if n not in {t.num for t in active + handed}}
    if extra:
        out.append("\n[진행이 아닌 to-do의 오늘 커밋]")
        out += [f"  {name(n)} · {v[0]}" for n, v in sorted(extra.items())]
    works = [(n, kind, w) for kind, src in (("브랜치", branches), ("워크트리", trees))
             for n, ws in src.items() for w in ws]
    fresh = sorted((x for x in works if x[2].recent(today)), key=lambda x: (x[0], x[1]))
    if fresh:
        out.append(f"\n[최근 {RECENT_DAYS}일 안에 커밋된 병합 안 된 브랜치 · 이 PC 워크트리]")
        out += [f"  #{n} {kind} {w.label} ({w.last:%m/%d})" for n, kind, w in fresh]
    if len(works) > len(fresh):
        out.append(f"(그보다 오래된 브랜치·워크트리 {len(works) - len(fresh)}개는 신호로 세지 않는다 — 버려졌거나 squash 병합분일 수 있다)")
    out.append("\n다른 PC 세션은 위 신호에만 나타난다. 같은 PC 세션 목록은 따로 본다(Claude Code면 ListAgents).")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--now")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args(argv)
    now = datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else datetime.now()
    repo = Path(Git(Path(a.repo))("rev-parse", "--show-toplevel").strip())
    print(build(repo, now, not a.no_fetch, a.days, a.all))
    return 0


if __name__ == "__main__":
    sys.exit(main())
