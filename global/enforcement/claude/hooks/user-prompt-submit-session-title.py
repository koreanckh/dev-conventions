#!/usr/bin/env python3
"""UserPromptSubmit hook: 세션 이름을 그 세션이 잡은 to-do 번호로 붙인다(`#176 MOLA 통합 앱(Flutter)`).

여러 세션을 동시에 돌릴 때 어느 세션이 어느 갈래인지 터미널 탭·`/resume` 목록에서 바로 보이게 한다.
`hookSpecificOutput.sessionTitle`은 `/rename`과 같은 효과다(Claude Code hooks 문서, 2026-12-10 대조).

번호를 고르는 순서:
  1. 프롬프트가 `#NNN `(뒤는 공백·`:`)으로 시작하고 프롬프트의 to-do 번호가 그것 하나면 항상 그 번호
     (이미 이름이 있어도, 브랜치가 달라도 바꾼다 — 사람이 바꾸는 길).
  2. 아직 이름(`session_title`)이 없을 때만:
     a. 브랜치 이름의 `NNN-`(예: `todo/176-mola-app`)
     b. 프롬프트에 나온 to-do 번호(`#NNN`·`NNN번`·`todo/NNN`)가 딱 하나
     c. 직전 에이전트 답변의 첫 줄이 `#NNN : 제목`(전역 always-on 규칙의 형식)
  번호는 저장소 `AGENTS.md`의 `todo:` 경로(또는 `done/`)에 `NNN-*.md`가 실제로 있을 때만 쓴다.
  `todo:` 파라미터가 없는 저장소에서는 아무것도 하지 않는다.

모든 프롬프트·모든 저장소에서 돌기 때문에 fail-open이다: 오류·판단 불가면 출력 없이 exit 0.
(guard 훅과 반대다 — 이름을 못 붙이는 건 사고가 아니다.)
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

TITLE_MAX = 40
TRANSCRIPT_TAIL_BYTES = 2 * 1024 * 1024

EXPLICIT_PREFIX = re.compile(r"^\s*#(\d{1,3})(?=$|[\s:：.,])")  # `#143도 봐줘`는 지시가 아니라 언급이다
PROMPT_NUMBER = re.compile(r"#(\d{1,3})(?!\d)|(?<!\d)(\d{3})\s?번|\btodo/(\d{3})(?!\d)")
NOISE = [
    re.compile(r"<pasted_content[^>]*>.*?</pasted_content[^>]*>", re.S),  # 붙여넣은 로그·문서
    re.compile(r"```.*?```", re.S),                                       # 코드 블록
    re.compile(r"(?i)\b(?:PR|pull request|issue|이슈)\s*#\d+"),            # PR·이슈 번호
]
BRANCH_NUMBER = re.compile(r"(?:^|/)(\d{3})-")
ANSWER_HEAD = re.compile(r"^#(\d{3})\s*[:：]")
TODO_PARAM = re.compile(r"^-\s*todo:\s*`?([^\s`]+)", re.M)
TODO_HEADING = re.compile(r"^#\s+(.+)$", re.M)
HEADING_PREFIX = re.compile(r"^(?:TODO\s*)?#?\d{1,3}\s*[:：.]\s*", re.I)


def git(cwd, *args):
    out = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, timeout=3)
    return out.stdout.strip() if out.returncode == 0 else ""


def repo_roots(cwd):
    """작업 트리 루트와(워크트리면) 메인 작업 트리 루트. 워크트리의 to-do는 낡았을 수 있어 둘 다 본다."""
    lines = git(cwd, "rev-parse", "--path-format=absolute", "--show-toplevel", "--git-common-dir").splitlines()
    if not lines:
        return [Path(cwd)]
    roots = [Path(lines[0])]
    if len(lines) > 1:
        common = Path(lines[1])
        if common.name == ".git" and common.parent not in roots:
            roots.append(common.parent)
    return roots


def todo_dirs(roots):
    dirs = []
    for root in roots:
        agents = root / "AGENTS.md"
        if not agents.is_file():
            continue
        m = TODO_PARAM.search(agents.read_text(encoding="utf-8", errors="replace"))
        if not m:
            continue
        base = root / m.group(1)
        dirs += [base, base / "done"]
    return [d for d in dict.fromkeys(dirs) if d.is_dir()]


def todo_file(dirs, number):
    for d in dirs:
        hits = sorted(d.glob(f"{number:03d}-*.md"))
        if hits:
            return hits[0]
    return None


def title_for(path, number):
    text = path.read_text(encoding="utf-8", errors="replace")
    m = TODO_HEADING.search(text)
    name = HEADING_PREFIX.sub("", m.group(1).strip()) if m else ""
    if not name:
        name = path.stem.split("-", 1)[-1].replace("-", " ")
    title = f"#{number:03d} {name}"
    return title if len(title) <= TITLE_MAX else title[: TITLE_MAX - 1].rstrip() + "…"


def prompt_numbers(prompt):
    for pat in NOISE:
        prompt = pat.sub(" ", prompt)
    found = []
    for m in PROMPT_NUMBER.finditer(prompt):
        n = int(next(g for g in m.groups() if g))
        if n not in found:
            found.append(n)
    return found


def last_answer_number(transcript_path):
    """직전 답변(마지막 assistant text 블록)의 첫 줄이 `#NNN : 제목`이면 그 번호."""
    if not transcript_path or not os.path.isfile(transcript_path):
        return None
    with open(transcript_path, "rb") as f:
        f.seek(0, os.SEEK_END)
        size = f.tell()
        f.seek(max(0, size - TRANSCRIPT_TAIL_BYTES))
        lines = f.read().split(b"\n")
    if size > TRANSCRIPT_TAIL_BYTES:
        lines = lines[1:]  # 잘린 첫 줄
    for raw in reversed(lines):
        if b'"assistant"' not in raw:
            continue
        try:
            row = json.loads(raw)
        except ValueError:
            continue
        if row.get("type") != "assistant" or row.get("isSidechain"):
            continue
        blocks = (row.get("message") or {}).get("content") or []
        texts = [b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text"]
        if not texts:
            continue
        first = next((ln for ln in texts[-1].splitlines() if ln.strip()), "")
        first = re.sub(r"^#{1,6}\s+", "", first.strip().lstrip(">*_` "))
        m = ANSWER_HEAD.match(first)
        return int(m.group(1)) if m else None
    return None


def choose(payload):
    prompt = payload.get("prompt") or ""
    current = payload.get("session_title") or ""
    cwd = payload.get("cwd") or os.getcwd()

    explicit = EXPLICIT_PREFIX.match(prompt)
    if current and not explicit:
        return None  # 이미 이름이 있다 — 바꾸는 건 `#NNN`으로 시작하는 프롬프트뿐

    dirs = todo_dirs(repo_roots(cwd))
    if not dirs:
        return None

    def resolve(number):
        path = todo_file(dirs, number) if number is not None else None
        return title_for(path, number) if path else None

    existing = [n for n in prompt_numbers(prompt) if todo_file(dirs, n)]
    if explicit and existing == [int(explicit.group(1))]:
        return resolve(existing[0])
    if current:
        return None  # `#NNN`으로 시작했지만 번호가 여럿이거나 없는 번호다 — 이름을 그대로 둔다

    branch = BRANCH_NUMBER.search(git(cwd, "symbolic-ref", "--short", "-q", "HEAD"))
    if branch and (title := resolve(int(branch.group(1)))):
        return title

    if len(existing) == 1:
        return resolve(existing[0])
    if existing:
        return None  # 여럿 — 어느 갈래인지 모른다

    return resolve(last_answer_number(payload.get("transcript_path")))


def main():
    try:
        payload = json.load(sys.stdin)
        title = choose(payload)
        if title and title != (payload.get("session_title") or ""):
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "sessionTitle": title}},
                             ensure_ascii=False))
    except Exception:
        pass
    sys.exit(0)


if __name__ == "__main__":
    main()
