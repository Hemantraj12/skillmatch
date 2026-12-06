# skillmatch

![CI](https://github.com/Hemantraj12/skillmatch/actions/workflows/ci.yml/badge.svg)

A small Python package for looking at job postings as data. It finds which skills are asked for most, which skills usually come together, how salaries change by level, and which postings fit your own skills best.

I started it while looking for my first developer job, because I wanted to see which skills actually show up together instead of guessing. It was also a good way to practise pandas, NumPy and SciPy sparse matrices on something I care about.

## How it works

- **pandas** loads the CSV, cleans the skill lists and does the group-by stats
- **SciPy sparse matrix (CSR)**: every posting is a row, every skill is a column. Most cells are zero (around 15% filled on the sample data), so a sparse matrix saves a lot of memory on bigger files
- **Skill pairs**: `X.T @ X` on the sparse matrix gives how often two skills appear in the same posting
- **Matching**: cosine similarity between your skills vector and every posting, computed with NumPy without turning the matrix dense
- **Matplotlib + seaborn** for the charts

## Install

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -e ".[dev]"
```

or with uv:

```bash
uv venv && uv pip install -e ".[dev]"
```

## Usage

```bash
skillmatch analyze data/job_postings.csv --out reports
```

```
300 postings, 30 skills, matrix density 14.5%
top skills: python, sql, docker, pandas, git
charts saved to reports
```

```bash
skillmatch match data/job_postings.csv --skills python,java,sql,docker,git,rest,spring
```

```
0.85  #10 Backend Developer (senior, Tallinn)  missing: -
0.85  #52 Backend Developer (junior, Warsaw)  missing: -
0.77  #183 Backend Developer (junior, Vilnius)  missing: postgresql
```

Input CSV needs `id`, `title` and `skills` (separated by `;`). `level`, `city` and `salary_eur` are optional and used for the salary chart.

## Charts

![Top skills](docs/top_skills.png)

![Skill pairs](docs/skill_pairs.png)

![Salary by level](docs/salary_by_level.png)

## Data

`data/job_postings.csv` is **generated sample data** (300 rows) made by `scripts/make_sample_data.py` with a fixed seed, so the numbers are not real market data. The tool works the same on a real export, for example postings collected from a job board.

## Tests

```bash
pytest -v
```

GitHub Actions runs Ruff, the tests and builds the wheel on every push.

## Ideas

- weight skills by how rare they are (TF-IDF) so common ones like git count less
- read postings straight from a job board API
