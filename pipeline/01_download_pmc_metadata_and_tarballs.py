import os
import requests
import pandas as pd
from datetime import datetime, timedelta

# Configuration
CSV_URL = "https://ftp.ncbi.nlm.nih.gov/pub/pmc/oa_file_list.csv"
CSV_LOCAL = "oa_file_list.csv"

# Generic project/topic name (can be overridden via TEMA env var)
TEMA = os.getenv("TEMA", "projeto_base")

OUTPUT_DIR = f"{TEMA}/tarballs"
KEYWORDS = [
    "Aortic stenosis",
    "Severe aortic stenosis",
    "TAVR",
    "Valvular heart disease",
]
YEARS_BACK = 10


def download_csv_if_needed(local_path: str, url: str) -> None:
    if os.path.exists(local_path):
        print(f"📄 Metadata CSV already exists: {local_path}")
    else:
        print("⏬ Downloading metadata CSV from PMC...")
        r = requests.get(url)
        r.raise_for_status()
        with open(local_path, "wb") as f:
            f.write(r.content)
        print("✅ CSV downloaded successfully.")


def filter_csv(path: str, keywords, years: int = 5) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.dropna(subset=["Article Citation", "Last Updated (YYYY-MM-DD HH:MM:SS)"])

    # Filter by keywords in article citation
    mask_keywords = df["Article Citation"].str.contains(
        "|".join(keywords), case=False, na=False
    )

    # Filter by last update date (last N years)
    df["Last Updated"] = pd.to_datetime(
        df["Last Updated (YYYY-MM-DD HH:MM:SS)"], errors="coerce"
    )
    cutoff_date = datetime.today() - timedelta(days=years * 365)
    mask_date = df["Last Updated"] >= cutoff_date

    filtered = df[mask_keywords & mask_date]
    return filtered


def download_tarballs(df: pd.DataFrame, output_dir: str, limit: int) -> None:
    os.makedirs(output_dir, exist_ok=True)
    base_url = "https://ftp.ncbi.nlm.nih.gov/pub/pmc/"
    downloaded = 0

    for _, row in df.iterrows():
        file_path = row["File"]
        file_name = os.path.basename(file_path)
        url = base_url + file_path
        local_path = os.path.join(output_dir, file_name)

        try:
            if not os.path.exists(local_path):
                print(f"⬇️  Downloading {file_name}...")
                r = requests.get(url, stream=True, timeout=20)
                r.raise_for_status()
                with open(local_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"✅ Saved: {local_path}")
                downloaded += 1
            else:
                print(f"🔁 Already exists: {file_name}")
            if downloaded >= limit:
                break
        except Exception as e:
            print(f"❌ Error downloading {url}: {e}")


if __name__ == "__main__":
    download_csv_if_needed(CSV_LOCAL, CSV_URL)

    print("🧪 Filtering articles by topic and date...")
    df_filtered = filter_csv(CSV_LOCAL, KEYWORDS, years=YEARS_BACK)
    print(f"🔍 {len(df_filtered)} files found to download.")

    print("📦 Starting tarball downloads...")
    download_tarballs(df_filtered, OUTPUT_DIR, len(df_filtered))
    print("🏁 Download process completed.")


