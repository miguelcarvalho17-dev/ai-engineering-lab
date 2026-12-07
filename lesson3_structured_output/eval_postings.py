"""Check extract() against hand-written ground truth on fake postings.

python -m lesson3_structured_output.eval_postings        (uses PROVIDER, default gemini)
"""
import logging
import re
from pathlib import Path

import llm
from lesson3_structured_output.extract import extract

logging.basicConfig(level=logging.WARNING)

# expected: title, company, seniority (set), work_mode, salary_has (None = must be null), skills
TRUTH = {
    "fake-a-nimbus": ("Junior Data Engineer", "Nimbus Analytics", {"junior"}, "remote", "28",
                      ["Python", "SQL", "dbt", "Airflow", "Snowflake", "SnowPro", "Docker", "Terraform"]),
    "fake-b-helix": ("Platform Engineer - Azure & Kubernetes", "Helix Cloud Partners", {"senior", "lead"},
                     "onsite", None,
                     ["Azure", "Entra ID", "Kubernetes", "Helm", "Terraform", "Bicep", "GitHub Actions",
                      "Azure DevOps", "AZ-305", "CKA", "Prometheus", "Grafana", "Go"]),
    "fake-c-trap": ("Software Engineer", "Orbit Labs", set(), None, None,
                    ["TypeScript", "React", "PostgreSQL", "Rust"]),
}

print(f"[{llm.PROVIDER} / {llm.MODEL}]")
total = good = 0
for name, (title, company, seniority, mode, salary, skills) in TRUTH.items():
    try:
        got = extract((Path(__file__).parent / "postings" / f"{name}.txt").read_text())
    except Exception as e:  # noqa: BLE001
        print(f"\n{name}: FAILED {type(e).__name__}")
        total += 5
        continue
    found = [s for s in skills if any(s.lower() in g.lower() for g in got.skills)]
    long_skills = sum(len(g) > 40 for g in got.skills)
    checks = {
        "title": got.title.strip().lower() == title.lower(),
        "company": company.lower() in got.company.lower(),
        "seniority": set(got.seniority) == seniority,
        "work_mode": got.work_mode == mode,
        "salary": (got.salary is None) if salary is None else bool(got.salary and salary in re.sub(r"[,.\s]", "", got.salary) or got.salary and salary in got.salary),
    }
    total += len(checks)
    good += sum(checks.values())
    print(f"\n{name}")
    for k, v in checks.items():
        print(f"  {'✅' if v else '❌'} {k}: {getattr(got, k)!r}")
    print(f"  skills: {len(found)}/{len(skills)} expected found"
          f"{', missing ' + str([s for s in skills if s not in found]) if len(found) < len(skills) else ''}"
          f" · {len(got.skills)} returned · {long_skills} sentence-like")
print(f"\nscalar fields correct: {good}/{total}")
