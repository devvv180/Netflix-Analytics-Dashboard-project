#!/usr/bin/env python3
"""
netflix_cleaning.py
Simple script to clean netflix_titles.csv and produce:
 - netflix_clean.csv
 - top_genres.png
 - titles_per_year.png
 - top_countries.png

Usage:
    python netflix_cleaning.py --input "C:\path\to\netflix_titles.csv" --output "netflix_clean.csv"
"""

import argparse
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set(style="whitegrid", rc={"figure.dpi": 120})

def clean_netflix(df: pd.DataFrame) -> pd.DataFrame:
    # Normalize column names
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

    # Parse date_added as datetime
    df['date_added'] = pd.to_datetime(df.get('date_added'), errors='coerce')

    # year_added helper
    df['year_added'] = df['date_added'].dt.year

    # numeric release_year
    df['release_year'] = pd.to_numeric(df.get('release_year'), errors='coerce')

    # Fill common nulls
    df['director'] = df.get('director').fillna('Unknown')
    df['country'] = df.get('country').fillna('Unknown')
    df['listed_in'] = df.get('listed_in').fillna('Unknown')
    df['rating'] = df.get('rating').fillna('Unknown')
    df['type'] = df.get('type').fillna('Unknown')
    df['duration'] = df.get('duration').fillna('Unknown')

    # duration number (extract first integer if exists)
    df['duration_num'] = df['duration'].astype(str).str.extract(r'(\d+)').astype(float)

    # first_genre and first_country (for easy visualizations)
    df['first_genre'] = df['listed_in'].astype(str).str.split(',').str[0].str.strip()
    df['first_country'] = df['country'].astype(str).str.split(',').str[0].str.strip()

    # Drop exact duplicates
    df = df.drop_duplicates().reset_index(drop=True)

    return df

def plot_top_genres(df: pd.DataFrame, out_path: Path, top_n: int = 12):
    counts = df['first_genre'].value_counts().head(top_n)
    plt.figure(figsize=(10,6))
    sns.barplot(x=counts.values, y=counts.index)
    plt.xlabel('Number of titles')
    plt.title(f'Top {top_n} Genres on Netflix')
    plt.tight_layout()
    plt.savefig(out_path / 'top_genres.png')
    plt.close()

def plot_titles_per_year(df: pd.DataFrame, out_path: Path):
    series = df['year_added'].dropna().astype(int).value_counts().sort_index()
    plt.figure(figsize=(10,5))
    sns.lineplot(x=series.index, y=series.values, marker='o')
    plt.xlabel('Year added')
    plt.ylabel('Number of titles added')
    plt.title('Titles added per year')
    plt.tight_layout()
    plt.savefig(out_path / 'titles_per_year.png')
    plt.close()

def plot_top_countries(df: pd.DataFrame, out_path: Path, top_n: int = 10):
    counts = df['first_country'].value_counts().head(top_n).sort_values()
    plt.figure(figsize=(8,5))
    counts.plot(kind='barh')
    plt.xlabel('Number of titles')
    plt.title(f'Top {top_n} Production Countries')
    plt.tight_layout()
    plt.savefig(out_path / 'top_countries.png')
    plt.close()

def main():
    p = argparse.ArgumentParser(description="Clean netflix_titles.csv and export cleaned CSV + plots.")
    p.add_argument('--input', '-i', required=True, help='Path to original netflix_titles.csv')
    p.add_argument('--output', '-o', default='netflix_clean.csv', help='Path for cleaned CSV output')
    p.add_argument('--outdir', '-d', default='outputs', help='Directory to save plots and cleaned CSV (default: outputs)')
    args = p.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    outdir = Path(args.outdir).expanduser().resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    output_path = outdir / Path(args.output).name

    if not input_path.exists():
        print(f"ERROR: input file not found: {input_path}")
        return

    print("Loading:", input_path)
    df = pd.read_csv(input_path, low_memory=False)
    print("Initial shape:", df.shape)

    df_clean = clean_netflix(df)
    print("Clean shape:", df_clean.shape)

    # Save cleaned CSV
    df_clean.to_csv(output_path, index=False)
    print("Saved cleaned CSV to:", output_path)

    # Save some quick plots for dashboard prep
    try:
        plot_top_genres(df_clean, outdir)
        plot_titles_per_year(df_clean, outdir)
        plot_top_countries(df_clean, outdir)
        print("Saved plots in:", outdir)
    except Exception as e:
        print("Warning: plotting failed:", e)

    # Print a few key stats to the console
    total = len(df_clean)
    type_counts = df_clean['type'].value_counts().to_dict()
    top_genres = df_clean['first_genre'].value_counts().head(5).to_dict()
    top_countries = df_clean['first_country'].value_counts().head(5).to_dict()

    print(f"\nSummary:\n - Total titles: {total}\n - Types: {type_counts}\n - Top genres: {top_genres}\n - Top countries: {top_countries}")

if __name__ == '__main__':
    main()
