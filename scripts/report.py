#!/usr/bin/env python3
"""
Turns `geo-optimizer analyze --json` output into:
  - a GitHub Step Summary table
  - ::warning / ::error annotations per issue
  - score/grade outputs
  - optional job failure if score < min-score

Usage: report.py <json_file> <url> <min_score>
"""
import json
import os
import sys

CATEGORY_LABELS = {
    "robots_txt": ("robots.txt", 20),
    "schema_org": ("Schema.org", 25),
    "faq_schema": ("FAQ Schema", 20),
    "content_depth": ("Content", 15),
    "brand_signals": ("Brand / NAP", 10),
    "freshness": ("Freshness", 10),
}

ANNOTATION_LEVEL = {"critical": "error", "warning": "warning", "info": "notice"}


def main() -> int:
    json_path, url, min_score_raw = sys.argv[1], sys.argv[2], sys.argv[3]
    min_score = int(min_score_raw or "0")

    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)

    total = data["total"]
    grade = data["grade"]
    breakdown = data["breakdown"]
    issues = data["issues"]

    # --- outputs ---
    gh_output = os.environ.get("GITHUB_OUTPUT")
    if gh_output:
        with open(gh_output, "a", encoding="utf-8") as f:
            f.write(f"score={total}\n")
            f.write(f"grade={grade}\n")

    # --- step summary ---
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        lines = [
            "## Causabi GEO Optimizer",
            "",
            f"**{url}** — AI Readiness Score: **{total}/100** (Grade {grade})",
            "",
            "| Category | Score | Max |",
            "|---|---|---|",
        ]
        for key, (label, max_val) in CATEGORY_LABELS.items():
            lines.append(f"| {label} | {breakdown.get(key, 0)} | {max_val} |")

        if issues:
            lines += ["", "### Issues", ""]
            for issue in issues:
                lines.append(f"- **[{issue['severity']}]** {issue['message']}")
                lines.append(f"  - fix: {issue['fix']}")
        else:
            lines += ["", "No issues found."]

        lines += [
            "",
            "_Score measures AI-crawler readiness (robots.txt, Schema.org, FAQ schema, "
            "content depth, brand signals, freshness). It does not guarantee AI citations — "
            "no tool can. Free CLI: [causabi-geo on PyPI](https://pypi.org/project/causabi-geo/). "
            "Continuous monitoring across ChatGPT/Claude/Gemini/Grok: [causabi.com](https://causabi.com)._",
            "",
        ]
        with open(summary_path, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    # --- annotations ---
    for issue in issues:
        level = ANNOTATION_LEVEL.get(issue["severity"], "notice")
        title = f"Causabi GEO: {issue['category']}"
        print(f"::{level} title={title}::{issue['message']} — {issue['fix']}")

    print(f"AI Readiness Score: {total}/100 (Grade {grade})")

    # --- pass/fail ---
    if min_score > 0 and total < min_score:
        print(f"::error title=Causabi GEO Optimizer::Score {total} is below min-score {min_score}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
