from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402


def plot_top_skills(counts: pd.Series, path: Path, top: int = 15) -> None:
    data = counts.head(top)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=data.values, y=data.index, color="#3b6ea5", ax=ax)
    ax.set_xlabel("Number of postings")
    ax.set_ylabel("")
    ax.set_title("Most requested skills")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_cooccurrence(table: pd.DataFrame, path: Path, top: int = 10) -> None:
    order = table.sum(axis=1).sort_values(ascending=False).index[:top]
    fig, ax = plt.subplots(figsize=(8, 6.5))
    sns.heatmap(table.loc[order, order], annot=True, fmt=".0f", cmap="Blues", cbar=False, ax=ax)
    ax.set_title("How often skills appear in the same posting")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_salaries(table: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    table.plot(kind="bar", ax=ax, color=["#9ecae1", "#4292c6", "#08519c"])
    ax.set_ylabel("Median monthly salary, EUR")
    ax.set_xlabel("")
    ax.set_title("Median salary by role and level")
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
