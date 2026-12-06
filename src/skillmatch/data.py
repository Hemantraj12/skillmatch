from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {"id", "title", "skills"}


def load_postings(path: str | Path) -> pd.DataFrame:
    postings = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(postings.columns)
    if missing:
        raise ValueError(f"missing columns: {', '.join(sorted(missing))}")
    postings = postings.dropna(subset=["skills"]).copy()
    postings["skills"] = postings["skills"].apply(parse_skills)
    return postings[postings["skills"].str.len() > 0].reset_index(drop=True)


def parse_skills(raw: str) -> list[str]:
    seen = []
    for skill in str(raw).split(";"):
        skill = skill.strip().lower()
        if skill and skill not in seen:
            seen.append(skill)
    return seen


def skill_counts(postings: pd.DataFrame) -> pd.Series:
    return postings["skills"].explode().value_counts()


def salary_by_level(postings: pd.DataFrame) -> pd.DataFrame:
    return (
        postings.groupby(["title", "level"])["salary_eur"]
        .median()
        .unstack("level")
        .reindex(columns=["junior", "mid", "senior"])
    )
