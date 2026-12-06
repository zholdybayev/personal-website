#!/usr/bin/env python3
"""Assembles docs/report/03_AI_Evidence.md from the saved prompts and responses in docs/ai/."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AI = ROOT / "docs" / "ai"


def read(name):
    return (AI / name).read_text(encoding="utf-8").strip()


def fenced(text):
    return "~~~~\n" + text + "\n~~~~"


def shift_headings(text, levels=2):
    # The saved responses use #/## headings; inside the evidence they become level 4+.
    out = []
    for line in text.splitlines():
        if line.startswith("#"):
            hashes = len(line) - len(line.lstrip("#"))
            line = "#" * min(hashes + levels, 4) + line[hashes:]
        out.append(line)
    return "\n".join(out)


EXCHANGES = [
    {
        "id": "E1", "purpose": "Planning", "date": "4 Dec 2026, 00:28",
        "tool": "Claude app (claude.ai), agentic workspace", "model": "Claude Opus 5.5",
        "sender": "The student, in the chat", "prompt": None, "response": None,
        "commit": "—",
        "evaluation": [
            "**Useful:** it turned a long assignment into a checklist of pages, files and minimum numbers (8 FR, 6 NFR, 6 stories, 12 tests, 6 exchanges). That checklist later became the structure of the traceability table.",
            "**Wrong, and corrected by me:** it guessed the wrong program (Automation & Control) and suggested course names that are not mine. I gave my real program and course list. From then on every personal fact came from my own answers.",
            "**Changed decision:** it recommended no login and a static site. I chose a real login, which changed the architecture to PHP + MySQL (design decisions DD-2 and DD-3).",
        ],
    },
    {
        "id": "E2", "purpose": "Implementation (first version)", "date": "4 Dec 2026",
        "tool": "Claude sub-agent (general-purpose), started from the main Claude session",
        "model": "Not shown in the interface (sub-agents use the main session's model unless configured otherwise)",
        "sender": "Main Claude session, from the student's requirements and design",
        "prompt": "E2-implementation-prompt.md", "response": "E2-implementation-response.md",
        "commit": "d89e4a6 (first usable output, committed unchanged)",
        "evaluation": [
            "**Useful:** a complete first version (31 files) that followed AGENTS.md: no inline scripts, all text from JSON, prepared statements, CSRF on every form. It also added hardening I had not asked for, such as setup.php refusing a short token and the dev fallback working only under `php -S`.",
            "**Checked by me:** I committed the output unchanged so it can be compared with the release. I took my own screenshots and read `index.php` and `auth.php` before accepting it.",
            "**Limits:** the agent could not test `.htaccess`, because there is no Apache locally, and it said so. Some choices were its own (HTTP 422/429 status codes, logging to `app/data/error.log`); I accepted them after checking that they do not break the requirements.",
        ],
    },
    {
        "id": "E3", "purpose": "Testing", "date": "4 Dec 2026",
        "tool": "Same coding sub-agent (continued conversation)", "model": "Not shown in the interface",
        "sender": "Main Claude session", "prompt": "E3-testing-prompt.md", "response": "E3-testing-response.md",
        "commit": "e29e675",
        "evaluation": [
            "**Useful:** each test is mapped to an acceptance criterion or NFR. Running the suite against 7 deliberately broken copies shows the tests can actually fail.",
            "**Lesson:** all 28 tests passed, yet manual testing then found 5 defects (E4). Tests only check what they are asked to check.",
            "**Checked by me:** the fixtures that empty tables touch only the temporary test database, never a real configuration. I reran the suite myself and got the same result.",
        ],
    },
    {
        "id": "E4", "purpose": "Debugging", "date": "4 Dec 2026",
        "tool": "Same coding sub-agent", "model": "Not shown in the interface",
        "sender": "Main Claude session, with 5 defects from manual exploratory testing",
        "prompt": "E4-debugging-prompt.md", "response": "E4-debugging-response.md", "commit": "6531697",
        "evaluation": [
            "**Useful:** every defect was reproduced first, then given a root cause with file and line, a small fix and a regression test that fails when the fix is removed.",
            "**Checked by me:** the changes to T-07–T-09 only changed the expected URL (`?sent=1` was removed on purpose), not what they verify. I reran the full suite and got 33 of 33.",
            "**Good extra:** the agent pointed out the same pattern in `?deleted=1`. The independent reviewer later found it too (R-05), and it was fixed in E5.",
        ],
    },
    {
        "id": "E5", "purpose": "Refactoring and review fixes", "date": "4 Dec 2026",
        "tool": "Coding sub-agent (stopped by a usage limit), then the main Claude session",
        "model": "Main session: Claude Opus 5.5", "sender": "Main Claude session, with the student's verified review decisions",
        "prompt": "E5-refactoring-prompt.md", "response": "E5-refactoring-response.md", "commit": "cb23abd",
        "evaluation": [
            "**Useful:** the prompt contained my measured verification of each finding, not only the reviewer's opinion. The changes stayed small: one clean-up function instead of three, and one-time messages instead of URL flags.",
            "**Process lesson:** the agent stopped after its first sentence because of a platform usage limit. A tool can fail in the middle of a task, so `git status` was used to confirm nothing was half-changed before continuing.",
            "**Deviation kept on purpose:** `?out=1` after logout stayed, because a one-time message would need a new session cookie right after deleting it.",
        ],
    },
    {
        "id": "E6", "purpose": "Agentic code review", "date": "4 Dec 2026",
        "tool": "A fresh Claude sub-agent that had not seen the code being written", "model": "Not shown in the interface",
        "sender": "Main Claude session", "prompt": "E6-review-prompt.md", "response": "E6-review-response.md",
        "commit": "62c803c (review saved); fixes in cb23abd",
        "evaluation": [
            "**Useful:** it found real issues that 33 passing tests did not: a race condition in the login lock, a privacy statement that promised more than the code did, and screen-reader feedback after a reload.",
            "**Verified by me before deciding:** R-02 reproduced (10 parallel logins → 9 passwords checked). R-05 reproduced. The R-06 fix tested on a copy with a forced memory error. The contact race measured (4/3/3 rows).",
            "**Decisions:** 7 accepted, 1 corrected (R-04: dev mode tied to the local server instead of log warnings), 2 rejected with evidence (contact insert-then-count; `<title>` prefix). See report section 7.4.",
        ],
    },
    {
        "id": "E7", "purpose": "Debugging on the deployed site", "date": "5 Dec 2026, 01:18",
        "tool": "Claude app (claude.ai), agentic workspace", "model": "Claude Opus 5.5",
        "sender": "The student, in the chat (with the server error log)",
        "prompt": "E7-deploy-debug-prompt.md", "response": "E7-deploy-debug-response.md",
        "commit": "— (configuration on the server only; config.php is never committed)",
        "evaluation": [
            "**Useful:** the error log line identified the cause at once: `app_secret` in `config.php` was empty. The fix took one minute.",
            "**Good design confirmed:** the site did not show the error to visitors. It showed the translated 500 page and wrote the details to `app/data/error.log`, which `.htaccess` keeps private.",
            "**Lesson:** the deployment guide asked for the secret, but nothing told me it was missing until login. Next time, setup.php should refuse to run without a valid `app_secret`.",
        ],
    },
]


AI_USE_RECORD = [
    ("E1", "Claude app · 4 Dec 2026", "Assignment text + \"do brief, ask questions\"", "Brief, checklist of minimum numbers, 15 questions", "Guessed the wrong program and courses; recommended no login", "Facts corrected by the student; real login chosen (PHP + MySQL)", "Assignment text; student's own answers"),
    ("E2", "Claude sub-agent · 4 Dec 2026", "Context-engineered prompt: IDs of requirements, design, repository map, hosting limits, file list, definition of done", "First version, 31 files (commit d89e4a6)", ".htaccess could not be tested locally (no Apache)", "None at this stage; committed unchanged for comparison", "php -l; every route requested; screenshots checked by the student"),
    ("E3", "Claude sub-agent · 4 Dec 2026", "Write automated tests mapped to AC/NFR", "28 tests (commit e29e675)", "All passed, yet 5 defects were found manually afterwards", "Regression tests T-29–T-40 added later", "Suite run against 7 deliberately broken copies; rerun by the student"),
    ("E4", "Claude sub-agent · 4 Dec 2026", "5 defects from manual testing: reproduce, root cause, fix, regression test", "Fixes and tests T-29–T-33 (commit 6531697)", "Same URL-flag pattern also in ?deleted=1", "index.php, bootstrap.php, layout, CSS, JS, JSON changed", "Each new test fails when its fix is removed; full suite 33/33"),
    ("E5", "Claude sub-agent → main session · 4 Dec 2026", "Apply the student's verified review decisions", "Refactoring and fixes (commit cb23abd)", "Agent stopped by a usage limit after one sentence", "Single clean-up function, record-then-count lock, focus on messages, one-time notices, safer config", "Tests T-34–T-40; full suite 40/40; git status checked"),
    ("E6", "Fresh Claude sub-agent · 4 Dec 2026", "Read-only review against requirements, security, privacy, accessibility, maintainability", "8 findings (3 Medium, 5 Low)", "Login race, privacy text promising more than the code", "7 accepted, 1 corrected, 2 rejected", "Local reproduction: 10 parallel logins → 9 checked; ?deleted=1; fatal-error test; contact race 4/3/3"),
    ("E7", "Claude app · 5 Dec 2026", "Login on the deployed site gives a 500 page; server error log attached", "Cause and fix: empty app_secret in config.php", "Secret missing in the server configuration", "app_secret set on the server (not in Git)", "Server error log; login retried on https://zholdybayev.fwh.is"),
]


def main():
    out = [
        "# AI Evidence — Personal Website Project",
        "",
        "Software Engineering · TSIS #01 · Zholdybayev Anuar",
        "",
        "| | |", "|---|---|",
        "| Student | Anuar Zholdybayev, KBTU, Computer Technology and Software, 3rd year |",
        "| Vibe coding platform | **Claude** (claude.ai, Anthropic): the Claude app with an agentic workspace; sub-agents for coding and review |",
        "| Model names | Main session: Claude Opus 5.5 (`claude-opus-5-5`). Sub-agent model names are not shown in the interface |",
        "| Source files | `docs/ai/` in the repository; every prompt and response below is copied from there without changes |",
        "",
        "**How to read this document.** Each exchange shows the exact prompt (in a box, character for character), the "
        "complete response, the commit that contains the result and an evaluation. Exchange E1 happened directly between "
        "the student and Claude in the chat. E7 was also sent directly by the student, from the deployed site. For E2–E6 the student worked through the main Claude session, which wrote the "
        "context-engineered prompts from the student's requirements and decisions and sent them to sub-agents. This is "
        "stated for every exchange so it is clear who wrote what.",
        "",
        "## AI-use record", "",
        "| ID | Tool and date | Prompt summary | Output used | Problems found | Changes made | Verification sources |",
        "|---|---|---|---|---|---|---|",
    ]
    out += ["| " + " | ".join(row) + " |" for row in AI_USE_RECORD]
    out += ["", "| ID | Purpose | Sent by | Result commit |", "|---|---|---|---|"]
    out += [f"| {e['id']} | {e['purpose']} | {e['sender']} | `{e['commit']}` |" for e in EXCHANGES]
    for e in EXCHANGES:
        out += ["", "<!-- pagebreak -->", "", f"## {e['id']} · {e['purpose']}", "",
                "| | |", "|---|---|",
                f"| Date | {e['date']} |", f"| Tool | {e['tool']} |", f"| Model | {e['model']} |",
                f"| Sent by | {e['sender']} |", f"| Result in repository | `{e['commit']}` |", ""]
        if e["id"] == "E1":
            out += ["### Exact prompt", "",
                    "The full assignment text pasted by the student (Appendix A), ending with the line:", "",
                    fenced("Do brief, ask questions to me"), "", "### Complete response", ""]
            e1 = read("E1-planning.md")
            body = e1[e1.index("### Part 1"):e1.index("## Student's evaluation")]
            out += [shift_headings(body, 1)]
        else:
            out += ["### Exact prompt", "", fenced(read(e["prompt"])), "", "### Complete response", "",
                    shift_headings(read(e["response"]), 2)]
        out += ["", "### Evaluation", ""] + [f"- {line}" for line in e["evaluation"]]
    out += ["", "<!-- pagebreak -->", "", "## Appendix A · Exact first prompt (E1): the assignment text", "",
            fenced(read("E1-prompt-assignment.txt"))]
    path = ROOT / "docs" / "report" / "03_AI_Evidence.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote", path, len("\n".join(out).split()), "words")


if __name__ == "__main__":
    main()
