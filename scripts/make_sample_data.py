import csv
import random
from pathlib import Path

ROLES = {
    "Backend Developer": [
        "python",
        "java",
        "sql",
        "postgresql",
        "docker",
        "rest",
        "git",
        "spring",
        "django",
        "kafka",
    ],
    "Frontend Developer": [
        "javascript",
        "typescript",
        "react",
        "angular",
        "css",
        "html",
        "git",
        "rest",
    ],
    "Data Analyst": ["python", "sql", "pandas", "excel", "power bi", "statistics", "numpy"],
    "Data Engineer": ["python", "sql", "spark", "airflow", "aws", "docker", "kafka", "pandas"],
    "DevOps Engineer": [
        "docker",
        "kubernetes",
        "aws",
        "linux",
        "terraform",
        "ci/cd",
        "python",
        "git",
    ],
    "ML Engineer": ["python", "numpy", "pandas", "scikit-learn", "pytorch", "docker", "sql"],
}
CITIES = ["Riga", "Vilnius", "Tallinn", "Warsaw", "Berlin", "Remote"]
LEVELS = ["junior", "mid", "senior"]


def main(rows: int = 300, seed: int = 7) -> None:
    random.seed(seed)
    out = Path(__file__).resolve().parent.parent / "data" / "job_postings.csv"
    with out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "title", "level", "city", "salary_eur", "skills"])
        for i in range(1, rows + 1):
            title = random.choice(list(ROLES))
            level = random.choices(LEVELS, weights=[3, 4, 2])[0]
            skills = random.sample(ROLES[title], k=random.randint(3, min(6, len(ROLES[title]))))
            base = {"junior": 1400, "mid": 2600, "senior": 4000}[level]
            salary = int(random.gauss(base, base * 0.15) // 50 * 50)
            writer.writerow([i, title, level, random.choice(CITIES), salary, ";".join(skills)])
    print(f"wrote {rows} rows to {out}")


if __name__ == "__main__":
    main()
