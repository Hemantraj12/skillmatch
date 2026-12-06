import argparse
from pathlib import Path

from skillmatch.data import load_postings, salary_by_level, skill_counts
from skillmatch.matrix import build_skill_matrix, cooccurrence, match_jobs
from skillmatch.report import plot_cooccurrence, plot_salaries, plot_top_skills


def analyze(csv_path: Path, out_dir: Path) -> None:
    postings = load_postings(csv_path)
    matrix, vocabulary = build_skill_matrix(postings)
    out_dir.mkdir(parents=True, exist_ok=True)

    counts = skill_counts(postings)
    plot_top_skills(counts, out_dir / "top_skills.png")
    plot_cooccurrence(cooccurrence(matrix, vocabulary), out_dir / "skill_pairs.png")
    if {"level", "salary_eur"} <= set(postings.columns):
        salaries = salary_by_level(postings)
        salaries.round(0).to_csv(out_dir / "salary_by_level.csv")
        plot_salaries(salaries, out_dir / "salary_by_level.png")

    density = matrix.nnz / (matrix.shape[0] * matrix.shape[1])
    print(f"{len(postings)} postings, {len(vocabulary)} skills, matrix density {density:.1%}")
    print("top skills:", ", ".join(counts.head(5).index))
    print(f"charts saved to {out_dir}")


def match(csv_path: Path, skills: str, top: int) -> None:
    postings = load_postings(csv_path)
    matrix, vocabulary = build_skill_matrix(postings)
    best = match_jobs(postings, matrix, vocabulary, skills.split(","), top)
    for row in best.itertuples():
        missing = ", ".join(row.missing) or "-"
        print(
            f"{row.score:.2f}  #{row.id} {row.title} ({row.level}, {row.city})  missing: {missing}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(prog="skillmatch")
    sub = parser.add_subparsers(dest="command", required=True)

    analyze_cmd = sub.add_parser("analyze", help="charts and stats for a postings file")
    analyze_cmd.add_argument("csv", type=Path)
    analyze_cmd.add_argument("--out", type=Path, default=Path("reports"))

    match_cmd = sub.add_parser("match", help="find postings that fit your skills")
    match_cmd.add_argument("csv", type=Path)
    match_cmd.add_argument(
        "--skills", required=True, help="comma separated, e.g. python,sql,docker"
    )
    match_cmd.add_argument("--top", type=int, default=5)

    args = parser.parse_args()
    if args.command == "analyze":
        analyze(args.csv, args.out)
    else:
        match(args.csv, args.skills, args.top)


if __name__ == "__main__":
    main()
