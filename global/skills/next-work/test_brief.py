"""brief.py 테스트 — `python3 -m unittest discover -s global/skills/next-work -p 'test_*.py'`."""
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import brief  # noqa: E402


class ParseParams(unittest.TestCase):
    def test_reads_keys_and_keeps_defaults(self):
        p = brief.parse_params(
            "## 프로젝트 파라미터\n\n- todo: `docs/todo` — 상태 SSOT\n- handoff-unit: todo — 갈래 단위\n- verify: ./x\n")
        self.assertEqual(p["todo"], "docs/todo/")
        self.assertEqual(p["handoff-unit"], "todo")
        self.assertEqual(p["handoff"], "docs/handoff/")
        self.assertEqual(p["docs-branch"], "main")

    def test_first_line_wins(self):
        p = brief.parse_params("- docs-branch: dev — 통합\n- docs-branch: main\n")
        self.assertEqual(p["docs-branch"], "dev")


class ParseHolds(unittest.TestCase):
    INDEX = (
        "| 갈래 | 상태 | 다음 한 수 | 문서 |\n|---|---|---|---|\n"
        "| #202 점검 | 잡음 12/14 10:30 · Claude s1 · 2차 점검 | 승인 | to-do |\n"
        "| #188 수집 | 잡음 12/13 22:10 · s2 · ~12/14 03:00 · 측정 대기 | 판정 | to-do |\n"
        "| #143 표 | 잡음 12/13 23:40 · s3 · 밤 대기 | 확인 | to-do |\n"
        "| #176 앱 | 멈춤(잡음 풀림) | 사람 | to-do |\n"
    )

    def holds(self, now):
        return {h.num: h for h in brief.parse_holds(self.INDEX, now)}

    def test_today_marker_is_live_and_yesterday_without_end_expires(self):
        now = datetime(2026, 12, 14, 11, 0)
        h = self.holds(now)
        self.assertEqual(sorted(h), ["143", "188", "202"])  # 「잡음 풀림」은 표시가 아니다
        self.assertEqual(h["202"].who, "Claude s1")
        self.assertFalse(h["202"].expired(now))
        self.assertTrue(h["143"].expired(now))

    def test_end_time_rules_over_date(self):
        self.assertFalse(self.holds(datetime(2026, 12, 14, 2, 59))["188"].expired(datetime(2026, 12, 14, 2, 59)))
        self.assertTrue(self.holds(datetime(2026, 12, 14, 3, 1))["188"].expired(datetime(2026, 12, 14, 3, 1)))

    def test_end_time_without_date_crosses_midnight(self):
        idx = "| #099 감시 | 잡음 12/31 23:00 · s4 · ~02:00 | 대기 | to-do |\n"
        now = datetime(2027, 1, 1, 1, 0)
        [h] = brief.parse_holds(idx, now)
        self.assertEqual(h.start, datetime(2026, 12, 31, 23, 0))  # 연말 표시를 연초에 읽는다
        self.assertEqual(h.end, datetime(2027, 1, 1, 2, 0))
        self.assertFalse(h.expired(now))


class ParseTodo(unittest.TestCase):
    def test_fields_and_checks(self):
        text = (
            "# TODO #007: [관찰] 외부 API\n\n- **번호:** #007\n- **상태:** 진행\n- **우선순위:** 상 — 근거\n\n"
            "## 손봐야 할 곳\n- [x] **확인 2026-12-01** 끝난 것 — 결과\n- [ ] **확인 2026-12-15** 첫 밤 — 쿼리\n"
            "- [ ] 일반 할 일 12/20\n"
        )
        t = brief.parse_todo("7", "docs/to-do/007-x.md", text)
        self.assertEqual((t.num, t.title, t.status, t.priority), ("007", "[관찰] 외부 API", "진행", "상"))
        self.assertTrue(t.watch)
        self.assertEqual(t.checks, [("2026-12-15", 9, "첫 밤 — 쿼리")])


    def test_open_items_skip_dated_checks_and_human_work(self):
        text = (
            "# TODO #143: a\n- **상태:** 진행\n"
            "- [x] 끝난 일\n- [ ] **대항력 판정 규칙:** 전입일 비교\n  - [ ] **확인 2026-12-31** 첫 건 — 방법\n"
            "- [ ] (사람) 버튼 누르기\n- [ ] **(사람)** 승인\n- [ ] **확인 2026-12-15** (사람) 화면 확인\n"
            "  - [ ] 하위 할 일\n- 체크박스 아닌 줄\n"
        )
        t = brief.parse_todo("143", "x", text)
        self.assertEqual(t.open_items, ["대항력 판정 규칙: 전입일 비교", "하위 할 일"])
        self.assertEqual([c[0] for c in t.checks], ["2026-12-31", "2026-12-15"])

    def test_decisions_are_not_work_to_do_now(self):
        text = (
            "# TODO #199: a\n- **상태:** 진행\n"
            "- [ ] (결정) 단지 화면 배치 — 추천: 배지 안\n- [ ] **(결정)** 연락처 도메인\n"
            "- [ ] 결정에 따라 화면 만들기\n- [x] (결정) 정한 것 — 안 A\n"
        )
        t = brief.parse_todo("199", "x", text)
        self.assertEqual(t.decisions, ["단지 화면 배치 — 추천: 배지 안", "연락처 도메인"])
        self.assertEqual(t.open_items, ["결정에 따라 화면 만들기"])

    def test_optional_decisions_are_kept_apart(self):
        # 안 정해도 끝나는 결정 — 결정 대기에 남기되 본류 결정과 섞지 않는다(nowhere #083 2026-12-18)
        text = (
            "# TODO #083: a\n- **상태:** 진행\n"
            "- [ ] (결정 · 선택) 운영자 신원 — 추천: 밝히지 않는다\n- [ ] **(결정·선택)** 연락처 도메인\n"
            "- [ ] (결정) 본류 결정\n- [ ] **확인 2026-12-31** 판정 — 방법\n"
        )
        t = brief.parse_todo("083", "x", text)
        self.assertEqual(t.optional, ["운영자 신원 — 추천: 밝히지 않는다", "연락처 도메인"])
        self.assertEqual(t.decisions, ["본류 결정"])
        self.assertEqual(t.open_items, [])

    def test_merge_wait(self):
        def wait(status):
            return brief.parse_todo("8", "x", f"# TODO #008: a\n- **상태:** {status}\n").merge_wait
        self.assertEqual(wait("진행 (12/16 착수 · PR [#477](https://github.com/o/r/pull/477) 병합 대기)"), ["#477"])
        self.assertEqual(wait("진행 (1차 PR #12 병합 대기 · 2차 PR [#13](u) 병합 대기)"), ["#12", "#13"])
        self.assertEqual(wait("진행 (병합 대기)"), ["PR 번호 없음"])
        self.assertEqual(wait("진행 (PR [#9](u) 병합 12/16)"), [])
        self.assertEqual(wait("진행"), [])
        # kickoff는 일부 항목을 「병합 대기」 뒤에 적는다 — 번호와 「병합 대기」 사이에 넣지 않는다
        self.assertEqual(wait("진행 (묶음 #007 · PR [#12](u) 병합 대기 — 항목 2·3)"), ["#12"])

    def test_bundle(self):
        def bundle(status):
            return brief.parse_todo("8", "x", f"# TODO #008: a\n- **상태:** {status}\n").bundle
        self.assertEqual(bundle("진행 (묶음 #7 · 12/18 착수)"), "007")
        self.assertEqual(bundle("진행"), "")


class HandoffDecisions(unittest.TestCase):
    def test_reads_decision_lines_outside_table(self):
        md = (
            "| 갈래 | 상태 |\n|---|---|\n| #199 연결 | 결정 대기: 표 안은 읽지 않는다 |\n\n## 사람 몫\n\n"
            "- #143 정리 SQL\n- 결정 대기: #112 지난 낙찰 붙이기(#091 주소 수위와 충돌).\n"
            "- **결정 대기:** 보안 권고 처리\n- 결정 대기는 이렇게 적는다(쌍점 없음)\n"
        )
        self.assertEqual(brief.handoff_decisions(md),
                         ["#112 지난 낙찰 붙이기(#091 주소 수위와 충돌).", "보안 권고 처리"])


def run(cwd, *args, env=None):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True, env=env)


class EndToEnd(unittest.TestCase):
    """원격(bare) → clone 구성으로 fetch부터 출력까지."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
                    "GIT_AUTHOR_DATE": "2026-12-14T09:00:00", "GIT_COMMITTER_DATE": "2026-12-14T09:00:00"}
        run(root, "git", "init", "-q", "--bare", "-b", "main", "origin.git")
        run(root, "git", "clone", "-q", "origin.git", "work", env=self.env)
        self.work = root / "work"
        files = {
            "AGENTS.md": "## 프로젝트 파라미터\n- todo: docs/to-do/\n- handoff: docs/agent/\n- handoff-unit: todo\n",
            "docs/to-do/010-a.md": "# TODO #010: 갈래 A\n- **상태:** 진행\n- [ ] **확인 2026-12-14** 오늘 볼 것 — 방법\n",
            "docs/to-do/011-b.md": "# TODO #011: 갈래 B\n- **상태:** 진행\n- [ ] **확인 2026-12-20** 나중 — 방법\n",
            "docs/to-do/015-f.md": "# TODO #015: 갈래 F\n- **상태:** 진행\n- [ ] 화면 만들기\n- [ ] 테스트\n"
                                   "- [ ] **확인 2026-12-31** 첫 건 — 방법\n",
            "docs/to-do/012-c.md": "# TODO #012: 갈래 C\n- **상태:** 대기\n- **우선순위:** 상 — 이유\n",
            "docs/to-do/013-d.md": "# TODO #013: [관찰] 갈래 D\n- **상태:** 대기\n- **우선순위:** 상\n",
            "docs/to-do/014-e.md": "# TODO #014: 갈래 E\n- **상태:** 진행 (PR [#70](u) 병합 대기)\n- [ ] 2차 화면\n",
            "docs/to-do/016-g.md": "# TODO #016: 갈래 G\n- **상태:** 진행\n- [ ] (결정) 화면 배치 — 추천: 배지\n"
                                   "- [ ] 배치대로 화면 만들기\n",
            "docs/to-do/017-h.md": "# TODO #017: 갈래 H\n- **상태:** 진행\n- [ ] (결정 · 선택) 연락처 도메인 — 추천: 맞춘다\n"
                                   "- [ ] **확인 2026-12-31** 판정 — 방법\n",
            "docs/to-do/done/009-z.md": "# TODO #009: 끝\n- **상태:** 완료\n- [ ] **확인 2026-12-01** 안 보여야 함\n"
                                        "- [ ] (결정) 안 보여야 할 결정\n",
            "docs/agent/handoff.md": "| 갈래 | 상태 |\n|---|---|\n| #011 B | 잡음 12/14 08:30 · 세션X · 작업 |\n"
                                     "\n## 사람 몫\n\n- 결정 대기: #009 지난 판단을 다시 열지\n",
        }
        for path, text in files.items():
            f = self.work / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, "utf-8")
        run(self.work, "git", "add", ".", env=self.env)
        run(self.work, "git", "commit", "-q", "-m", "docs: 시작", env=self.env)
        run(self.work, "git", "push", "-q", "origin", "main", env=self.env)

    def tearDown(self):
        self.tmp.cleanup()

    def test_brief(self):
        out = brief.build(self.work, datetime(2026, 12, 14, 10, 0), fetch=True, days=14, show_all=False)
        self.assertIn("[확인 — 지남·오늘] 1건", out)
        self.assertIn("#010 : 갈래 A · 2026-12-14 오늘", out)
        self.assertNotIn("안 보여야 함", out)  # done/은 읽지 않는다
        self.assertIn("12-20 #011", out)
        self.assertIn("#011 : 갈래 B · 12/14 08:30 · 세션X", out)  # 유효한 잡음
        self.assertIn("오늘 커밋 1", out)
        self.assertIn("#012 : 갈래 C · 상", out)
        self.assertNotIn("#013 : [관찰] 갈래 D · 상", out)  # 관찰 to-do는 대기 후보가 아니다
        self.assertIn("[병합 대기] 1건", out)
        self.assertIn("  #014 : 갈래 E · PR #70 · 지금 할 일 1: 2차 화면", out)
        active = out.split("[진행 to-do]")[1].split("\n[")[0]
        self.assertNotIn("#014", active)  # PR만 남은 to-do는 할 일 후보 줄에 섞지 않는다
        self.assertIn("#010", active)
        self.assertIn("#010 : 갈래 A · 다음 확인 2026-12-14 · 지금 할 일 0", active)
        # 확인일이 멀어도 지금 할 일이 있으면 보인다 — 날짜만 보이면 기다리는 갈래로 읽힌다
        self.assertIn("#015 : 갈래 F · 다음 확인 2026-12-31 · 지금 할 일 2: 화면 만들기", active)
        self.assertNotIn("#009 :", out)  # done/으로 간 to-do는 커밋 신호에도 없다
        self.assertNotIn("안 보여야 할 결정", out)
        # 결정 대기는 확인 다음, 할 일 후보보다 앞에 모은다 — to-do의 (결정) 항목과 색인의 「결정 대기:」 줄
        self.assertLess(out.index("[결정 대기] 3건"), out.index("[진행 to-do]"))
        self.assertIn("(선택) 1건은 안 정해도 끝난다", out)
        decided = out.split("[결정 대기]")[1].split("\n[")[0]
        self.assertIn("#016 : 갈래 G · 화면 배치 — 추천: 배지", decided)
        self.assertIn("(색인) #009 지난 판단을 다시 열지", decided)
        # 선택 결정은 맨 뒤 — 본류 결정과 색인 줄 다음
        self.assertLess(decided.index("(색인) #009"), decided.index("#017 : 갈래 H · (선택) 연락처 도메인 — 추천: 맞춘다"))
        self.assertIn("#017 : 갈래 H · 다음 확인 2026-12-31 · 지금 할 일 0 · 선택 결정 1", active)
        # 결정에 막힌 항목은 「지금 할 일」 수에 섞지 않고 따로 센다
        self.assertIn("#016 : 갈래 G · 지금 할 일 1: 배치대로 화면 만들기 · 결정 1", active)

    def test_bundled_todo_shows_lead_branch_pushed_elsewhere(self):
        """묶인 to-do는 브랜치명에 번호가 없어도 대표 브랜치 신호로 「잡힘」이 보인다.
        브랜치는 다른 clone(다른 PC)이 push한다 — fetch가 docs-branch만 받으면 안 보인다."""
        files = {"docs/to-do/017-h.md": "# TODO #017: 대표\n- **상태:** 진행 (묶음 #017)\n- [ ] 대표 할 일\n",
                 "docs/to-do/018-i.md": "# TODO #018: 묶인 것\n- **상태:** 진행 (묶음 #017)\n- [ ] 묶인 할 일\n",
                 "docs/to-do/019-j.md": "# TODO #019: DB 먼저 낸 것\n"
                                        "- **상태:** 진행 (묶음 #017 · PR [#80](u) 병합 대기 — DB 먼저)\n- [ ] 화면\n"}
        for path, text in files.items():
            (self.work / path).write_text(text, "utf-8")
        run(self.work, "git", "add", ".", env=self.env)
        run(self.work, "git", "commit", "-q", "-m", "docs: 묶음", env=self.env)
        run(self.work, "git", "push", "-q", "origin", "main", env=self.env)
        root = Path(self.tmp.name)
        run(root, "git", "clone", "-q", "origin.git", "other", env=self.env)
        other = root / "other"
        run(other, "git", "switch", "-q", "-c", "todo/017-bundle", env=self.env)
        (other / "plan.md").write_text("계획 골격\n", "utf-8")
        run(other, "git", "add", "plan.md", env=self.env)
        run(other, "git", "commit", "-q", "-m", "docs: 계획 골격", env=self.env)
        run(other, "git", "push", "-q", "origin", "todo/017-bundle", env=self.env)
        out = brief.build(self.work, datetime(2026, 12, 15, 10, 0), fetch=True, days=14, show_all=False)
        active = out.split("[진행 to-do]")[1].split("\n[")[0]
        self.assertIn("#017 : 대표 · 지금 할 일 1: 대표 할 일  ← 브랜치 1", active)
        self.assertIn("#018 : 묶인 것 · 지금 할 일 1: 묶인 할 일  ← 묶음 #017: 브랜치 1", active)
        handed = out.split("[병합 대기]")[1].split("\n[")[0]
        # PR을 먼저 낸 to-do도 개발이 이어지는 중이면 신호가 보인다
        self.assertIn("#019 : DB 먼저 낸 것 · PR #80 · 지금 할 일 1: 화면  ← 묶음 #017: 브랜치 1", handed)

    def test_next_day_marker_expires(self):
        out = brief.build(self.work, datetime(2026, 12, 15, 10, 0), fetch=False, days=14, show_all=False)
        self.assertIn("[잡음 — 유효] 0건", out)
        self.assertIn("[잡음 — 만료] 1건", out)
        self.assertIn("1일 지남", out)


if __name__ == "__main__":
    unittest.main()
