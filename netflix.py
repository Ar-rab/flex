from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR.parent / "visualization" / "data" / "netflix_titles.csv"
OUTPUT_DIR = BASE_DIR / "charts"
OUTPUT_DIR.mkdir(exist_ok=True)

if not DATA_FILE.exists():
    raise FileNotFoundError(
        'Dataset not found. Place "netflix_titles.csv" in the visualization/data/ folder.'
    )

df = pd.read_csv(DATA_FILE)
df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
df["type"] = df["type"].astype(str).str.strip()
df["listed_in"] = df["listed_in"].fillna("Unknown").astype(str)
df["country"] = df["country"].fillna("Unknown").astype(str)
df = df.dropna(subset=["show_id", "title", "release_year"]).drop_duplicates(subset=["show_id"])

print("Rows:", len(df))
print("Total Titles:", df["show_id"].nunique())
print("Movies:", (df["type"] == "Movie").sum())
print("TV Shows:", (df["type"] == "TV Show").sum())

# 1. Monthly content additions trend
monthly = df.dropna(subset=["date_added"]).set_index("date_added").resample("MS")["show_id"].count()
plt.figure(figsize=(11, 5))
monthly.plot(marker="o")
plt.title("Monthly Content Additions")
plt.xlabel("Month")
plt.ylabel("Number of Titles Added")
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "monthly_content_additions.png", dpi=160)
plt.close()

# 2. Titles by content type
type_counts = df.groupby("type")["show_id"].nunique().sort_values()
plt.figure(figsize=(8, 5))
type_counts.plot(kind="barh")
plt.title("Titles by Content Type")
plt.xlabel("Number of Titles")
plt.ylabel("Content Type")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "titles_by_type.png", dpi=160)
plt.close()

# 3. Titles by primary country
df["primary_country"] = df["country"].str.split(",").str[0].str.strip()
country_counts = df[df["primary_country"] != "Unknown"].groupby("primary_country")["show_id"].nunique().nlargest(10).sort_values()
plt.figure(figsize=(8, 5))
country_counts.plot(kind="barh")
plt.title("Top 10 Countries by Titles")
plt.xlabel("Number of Titles")
plt.ylabel("Country")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "titles_by_country.png", dpi=160)
plt.close()

# 4. Titles by primary genre
df["primary_genre"] = df["listed_in"].str.split(",").str[0].str.strip()
genre_counts = df.groupby("primary_genre")["show_id"].nunique().nlargest(10).sort_values()
plt.figure(figsize=(10, 7))
genre_counts.plot(kind="barh")
plt.title("Top 10 Genres by Titles")
plt.xlabel("Number of Titles")
plt.ylabel("Genre")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "titles_by_genre.png", dpi=160)
plt.close()

print(f"Charts saved in: {OUTPUT_DIR}")
