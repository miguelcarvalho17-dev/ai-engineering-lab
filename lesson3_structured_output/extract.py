"""Lesson 3: turn a job posting into typed data instead of prose."""
import sys
from typing import Literal

from pydantic import BaseModel, Field

from llm import complete_structured


class JobPosting(BaseModel):
    title: str = Field(description="The role name only, without company, location or page header")
    company: str
    seniority: list[Literal["junior", "mid", "senior", "lead"]] = Field(
        description="All levels the posting names, e.g. 'Medior/Senior' -> ['mid', 'senior']. "
                    "Empty list if no level is stated")
    work_mode: Literal["remote", "hybrid", "onsite"] | None  # None = not stated
    skills: list[str] = Field(
        description="Short names of technologies, tools and certifications, "
                    "not sentences. Include every one mentioned")
    salary: str | None           # None = not stated, so nothing to invent


SYSTEM = ("Extract the job posting's details as JSON. "
          "Use only information stated in the posting. "
          "If something is not stated, use null (or 'unknown' for seniority).")


def extract(posting: str) -> JobPosting:
    return complete_structured(SYSTEM, posting, JobPosting)


SAMPLE = """Senior Backend Engineer at Northwind Labs (fully remote, EU).
We're looking for an engineer with 5+ years of Python, experience with
PostgreSQL and AWS, and an interest in LLM-powered products.
Salary: €70k–€90k depending on experience."""

if __name__ == "__main__":
    # python -m lesson3_structured_output.extract [posting.txt ...]  — no args runs the sample
    for path in sys.argv[1:] or [None]:
        text = SAMPLE if path is None else open(path).read()
        print(extract(text).model_dump_json(indent=2))
