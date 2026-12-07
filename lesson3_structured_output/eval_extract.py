"""Lesson 3 mini-eval: count reliability over many runs instead of trusting one.

python -m lesson3_structured_output.eval_extract [runs]
"""
import json
import logging
import sys

from pydantic import BaseModel, ValidationError

import llm
from lesson3_structured_output.extract import SAMPLE, SYSTEM, JobPosting, extract

N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
NO_SALARY = SAMPLE.split("\nSalary:")[0]
logging.basicConfig(level=logging.WARNING, format="   %(levelname)s %(message)s")

# 1. Level 1 baseline: ask nicely, no schema.
NAIVE = ("Return ONLY JSON with keys title, company, seniority, work_mode, "
         "skills, salary for this job posting:\n\n")
KEYS = {"title", "company", "seniority", "work_mode", "skills", "salary"}
ok = 0
for _ in range(N):
    reply = llm.complete("You are a helpful assistant.",
                         [{"role": "user", "content": NAIVE + SAMPLE}])
    try:
        ok += set(json.loads(reply)) == KEYS
    except json.JSONDecodeError:
        pass
print(f"[{llm.PROVIDER} / {llm.MODEL}]\nlevel 1   (ask nicely):           {ok}/{N} usable")

# 2. Level 2+3: schema-constrained + validated, no retries, so we count raw failures.
ok = 0
for _ in range(N):
    try:
        llm.complete_structured(SYSTEM, SAMPLE, JobPosting, retries=0)
        ok += 1
    except ValidationError:
        pass
print(f"level 2+3 (schema + validate):    {ok}/{N} usable")

# 3. Truth test: salary line removed.
print("\ntruth test, salary line removed:")
print("  salary: str | None ->", repr(extract(NO_SALARY).salary))


class StrictSalary(JobPosting):
    salary: str  # required: no honest way to say "not stated"


print("  salary: str        ->",
      repr(llm.complete_structured(SYSTEM, NO_SALARY, StrictSalary).salary))
