from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from skillmatch.cli import analyze
from skillmatch.data import load_postings, parse_skills, skill_counts
from skillmatch.matrix import build_skill_matrix, cooccurrence, match_jobs


@pytest.fixture
def postings(tmp_path):
    path = tmp_path / "postings.csv"
    pd.DataFrame(
        {
            "id": [1, 2, 3, 4],
            "title": ["Backend", "Data", "Backend", "Frontend"],
            "level": ["junior", "mid", "junior", "junior"],
            "city": ["Riga", "Riga", "Remote", "Riga"],
            "salary_eur": [1500, 2600, 1400, 1300],
            "skills": ["Python; SQL; Docker", "python;pandas;sql", "java;sql;docker", "react;css"],
        }
    ).to_csv(path, index=False)
    return load_postings(path)


def test_parse_skills_cleans_and_dedupes():
    assert parse_skills(" Python ;SQL;python;; ") == ["python", "sql"]


def test_load_postings_requires_columns(tmp_path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"id": [1], "skills": ["python"]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="title"):
        load_postings(path)


def test_skill_counts(postings):
    counts = skill_counts(postings)
    assert counts["sql"] == 3
    assert counts["python"] == 2


def test_matrix_is_sparse_and_correct(postings):
    matrix, vocabulary = build_skill_matrix(postings)
    assert matrix.shape == (4, 7)
    assert matrix.nnz == 11
    assert matrix[0, vocabulary.index("docker")] == 1
    assert matrix[3, vocabulary.index("python")] == 0


def test_cooccurrence_is_symmetric_with_empty_diagonal(postings):
    matrix, vocabulary = build_skill_matrix(postings)
    table = cooccurrence(matrix, vocabulary)
    assert table.loc["sql", "docker"] == 2
    assert table.loc["docker", "sql"] == 2
    assert np.all(np.diag(table.values) == 0)


def test_match_ranks_best_fit_first(postings):
    matrix, vocabulary = build_skill_matrix(postings)
    best = match_jobs(postings, matrix, vocabulary, ["python", "sql", "docker"], top=2)
    assert best["id"].tolist() == [1, 2]
    assert best.iloc[0]["score"] == pytest.approx(1.0)
    assert best.iloc[0]["missing"] == []


def test_match_unknown_skills(postings):
    matrix, vocabulary = build_skill_matrix(postings)
    with pytest.raises(ValueError):
        match_jobs(postings, matrix, vocabulary, ["cobol"])


def test_analyze_writes_charts(postings, tmp_path):
    csv = tmp_path / "in.csv"
    postings.assign(skills=postings["skills"].str.join(";")).to_csv(csv, index=False)
    out = tmp_path / "reports"
    analyze(csv, out)
    for name in ["top_skills.png", "skill_pairs.png", "salary_by_level.png", "salary_by_level.csv"]:
        assert (out / name).exists()


def test_sample_data_loads():
    postings = load_postings(Path(__file__).parent.parent / "data" / "job_postings.csv")
    assert len(postings) == 300
