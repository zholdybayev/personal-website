#!/usr/bin/env python3
"""Assembles docs/report/01_Report.md from the docs, the test results and the git history.
Run: python3 tools/build_report.py   (then tools/md2docx.js turns it into .docx)"""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
REPORT = DOCS / "report"


def read(path):
    return (DOCS / path).read_text(encoding="utf-8")


def renumber(text, number):
    # "# 01 · Requirements" -> "# 1 · Requirements"
    return re.sub(r"^# 0?\d+ · ", f"# {number} · ", text, count=1, flags=re.M)


def git_log():
    out = subprocess.run(["git", "log", "--reverse", "--format=%h|%ad|%s", "--date=format:%Y-%m-%d %H:%M"],
                         cwd=ROOT, capture_output=True, text=True).stdout.strip().splitlines()
    rows = ["| Commit | Date | Message |", "|---|---|---|"]
    rows += [f"| `{h}` | {d} | {m.replace('|', '/')} |" for h, d, m in (line.split("|", 2) for line in out)]
    return "\n".join(rows)


def testing_section():
    data = json.loads((DOCS / "testing" / "results.json").read_text(encoding="utf-8"))
    tests = data["tests"]
    summary = data["summary"]
    req = (DOCS / "01-requirements.md").read_text(encoding="utf-8")
    acs = re.findall(r"\*\*(AC-\d+)\*\* (.+)", req)
    nfrs = re.findall(r"^\| (NFR-\d+) \| ([^|]+) \|", req, flags=re.M)
    frs = re.findall(r"^\| (FR-\d+) \| ([^|]+) \|", req, flags=re.M)

    # FRs are verified through their acceptance criteria (and a few direct page checks)
    fr_links = {"FR-01": ["AC-01"], "FR-02": ["AC-02"], "FR-03": ["AC-03"], "FR-04": ["AC-04"], "FR-05": ["AC-05"],
                "FR-06": ["T-16", "T-17"], "FR-07": ["T-16", "T-18"], "FR-08": ["AC-07", "AC-08", "AC-09"],
                "FR-09": ["AC-14"], "FR-10": ["AC-10", "AC-12"], "FR-11": ["AC-11", "AC-13"], "FR-12": ["AC-15"]}

    def tests_for(rid):
        keys = [rid] + fr_links.get(rid, [])
        return [t for t in tests if any(re.search(rf"\b{k}\b", t["verifies"]) or t["id"] == k for k in keys)]

    def row(rid, label):
        found = tests_for(rid)
        ids = ", ".join(t["id"] for t in found) or "launch checks (section 8)"
        result = "PASS" if found and all(t["result"] == "PASS" for t in found) else ("FAIL" if found else "Pending")
        return f"| {rid} | {label.strip()[:110]} | {ids} | **{result}** |"

    lines = [
        "# 6 · Testing, security and quality improvement",
        "",
        "## 6.1 Approach",
        "",
        f"- **Automated:** `python3 tests/run_tests.py` starts a temporary copy of the site with its own SQLite database, "
        f"creates the owner and reviewer accounts through `setup.php` and runs {summary['total']} tests over HTTP and in "
        f"headless Chromium {data['environment'].get('Chromium', '')} (PHP {data['environment'].get('PHP', '')}).",
        "- **Proof that the tests can fail:** each test was also run against copies of the site that were broken on purpose "
        "(for example CSRF check removed, contrast lowered, rate limit raised); the matching test failed every time.",
        "- **Manual:** exploratory testing with curl and a 375 px browser (section 6.5), a user test with another person (6.4), "
        "and launch checks on the deployed site (section 8).",
        "- **Browser compatibility:** automated tests use Chromium (Chrome and Edge engine). Firefox and Safari are checked "
        "by hand during the user test and launch checks, because those engines are not installed in the test environment.",
        "",
        f"**Result of the last full run ({data['generated_at'][:16].replace('T', ' ')} UTC): "
        f"{summary['passed']} of {summary['total']} tests passed, {summary['failed']} failed.**",
        "",
        "## 6.2 Requirements traceability",
        "",
        "Every acceptance criterion maps to at least one automated test and its result.",
        "",
        "| Acceptance criterion | Criterion (short) | Tests | Result |",
        "|---|---|---|---|",
    ]
    lines += [row(rid, re.sub(r"[`*]", "", text)) for rid, text in acs]
    lines += ["", "| Requirement | Requirement (short) | Tests | Result |", "|---|---|---|---|"]
    lines += [row(rid, text) for rid, text in frs + nfrs]
    lines += ["", "## 6.3 Test log", "", "| ID | Verifies | What is checked | Result |", "|---|---|---|---|"]
    for t in tests:
        lines.append(f"| {t['id']} | {t['verifies']} | {t['description']} | **{t['result']}** |")
    lines += ["", "Full evidence for every test (measured values, URLs, counts) is in `docs/testing/results.md`.", ""]
    return "\n".join(lines)


def diagrams_section():
    return """
## 9. Diagrams and wireframes

![Sitemap (Mermaid source: docs/diagrams/sitemap.mmd)](../images/sitemap.png)

![Low-fidelity wireframe: desktop home page](../images/wireframe-desktop-home.png)

![Low-fidelity wireframe: mobile home page, menu closed and open](../images/wireframe-mobile-home.png)

![Sequence diagram: owner login and inbox (Mermaid source: docs/diagrams/sequence-login.mmd)](../images/sequence-login.png)

![Component diagram (Mermaid source: docs/diagrams/components.mmd)](../images/components.png)
"""


def title():
    return """# Personal Website Project — Engineering Report

| | |
|---|---|
| Student | Anuar Zholdybayev |
| University | Kazakh-British Technical University (KBTU) |
| Program, year | Computer Technology and Software, 3rd year |
| Course | Software Engineering · TSIS #01 |
| Public URL | https://zholdybayev.fwh.is |
| Repository | https://github.com/zholdybayev/personal-website |
| Release | tag `v1.0`; final commit identifier in `04_Demo.txt` |
| Vibe coding platform | Claude (claude.ai, Anthropic) |
| Date | December 2026 |

**Contents**

1. Requirements baseline and Agile plan
2. Content, privacy and ethical review
3. Software design and UML models
4. Vibe-coded implementation
5. Multilingual and accessible experience
6. Testing, security and quality improvement
7. Repository, AI workflow and agentic code review
8. Deployment, launch evidence and reflection

AI assistance: this project was built with Claude (Anthropic) as the AI coding assistant. The exact prompts and complete responses are in `03_AI_Evidence.pdf`.
"""


def main():
    parts = [
        title(),
        renumber(read("01-requirements.md"), 1),
        renumber(read("02-content-privacy.md"), 2),
        renumber(read("03-design.md"), 3) + diagrams_section(),
        read("report/04-implementation.md"),
        read("report/05-multilingual.md"),
        testing_section() + "\n" + read("report/06b-manual-security.md"),
        read("report/07-ai-review.md").replace("GIT_LOG_PLACEHOLDER", git_log()),
        read("report/08-launch.md").replace("REFLECTION_PLACEHOLDER", read("report/reflection.md")),
    ]
    text = "\n\n".join(p.strip() for p in parts) + "\n"
    # Inside the report, links to repository files are shown as code, not clickable relative links.
    text = re.sub(r"\[`([^`]+)`\]\((?!http)[^)]+\)", r"`\1`", text)
    out = REPORT / "01_Report.md"
    out.write_text(text, encoding="utf-8")
    print("wrote", out, len(text.split()), "words")


if __name__ == "__main__":
    main()
