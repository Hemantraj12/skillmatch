import numpy as np
import pandas as pd
from scipy import sparse


def build_skill_matrix(postings: pd.DataFrame) -> tuple[sparse.csr_matrix, list[str]]:
    vocabulary = sorted({skill for skills in postings["skills"] for skill in skills})
    index = {skill: i for i, skill in enumerate(vocabulary)}
    rows, cols = [], []
    for row, skills in enumerate(postings["skills"]):
        for skill in skills:
            rows.append(row)
            cols.append(index[skill])
    data = np.ones(len(rows), dtype=np.float32)
    matrix = sparse.csr_matrix((data, (rows, cols)), shape=(len(postings), len(vocabulary)))
    return matrix, vocabulary


def cooccurrence(matrix: sparse.csr_matrix, vocabulary: list[str]) -> pd.DataFrame:
    counts = (matrix.T @ matrix).toarray()
    np.fill_diagonal(counts, 0)
    return pd.DataFrame(counts, index=vocabulary, columns=vocabulary)


def match_jobs(
    postings: pd.DataFrame,
    matrix: sparse.csr_matrix,
    vocabulary: list[str],
    my_skills: list[str],
    top: int = 5,
) -> pd.DataFrame:
    index = {skill: i for i, skill in enumerate(vocabulary)}
    known = [index[s] for s in {s.strip().lower() for s in my_skills} if s in index]
    if not known:
        raise ValueError("none of your skills appear in the postings")

    me = np.zeros(len(vocabulary), dtype=np.float32)
    me[known] = 1
    row_norms = np.sqrt(np.asarray(matrix.multiply(matrix).sum(axis=1)).ravel())
    scores = (matrix @ me) / (row_norms * np.linalg.norm(me))

    result = postings.assign(score=np.round(scores, 3))
    result["missing"] = [
        sorted(set(skills) - set(vocabulary[i] for i in known)) for skills in result["skills"]
    ]
    return result.sort_values(["score", "id"], ascending=[False, True]).head(top)
