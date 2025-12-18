import os
import re
import tarfile
import requests
import pandas as pd
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Configuration
CSV_URL = "https://ftp.ncbi.nlm.nih.gov/pub/pmc/oa_file_list.csv"
CSV_LOCAL = "oa_file_list.csv"

# Generic project/topic name (can be overridden via TEMA env var)
TEMA = os.getenv("TEMA", "projeto_base")

OUTPUT_DIR = f"{TEMA}/tarballs"
EXTRACT_DIR = f"{TEMA}/extraidos"

KEYWORDS = [
    # Main terms and variations (example: aortic stenosis)
    "aortic stenosis",
    "severe aortic stenosis",
    "moderate aortic stenosis",
    "mild aortic stenosis",
    "aortic valve stenosis",
    "calcific aortic stenosis",
    "degenerative aortic stenosis",
    "bicuspid aortic valve stenosis",
]
YEARS_BACK = 10


def search_europe_pmc(query: str, max_results: int = 1000) -> set[str]:
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    params = {
        "query": query,
        "format": "json",
        "resultType": "lite",
        "pageSize": max_results,
    }
    print(f"🌍 Querying Europe PMC with: {query}")
    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    results = [
        r.get("pmcid")
        for r in data.get("resultList", {}).get("result", [])
        if r.get("pmcid")
    ]
    print(f"🔗 {len(results)} PMCIDs found via Europe PMC API.")
    return set(results)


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


def filter_csv_by_pmcids(csv_path: str, pmcids: set[str], years: int) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df.columns = df.columns.str.strip()

    col_pmcid = "Accession ID"
    col_date = "Last Updated (YYYY-MM-DD HH:MM:SS)"
    required_cols = [col_pmcid, col_date]

    if not all(col in df.columns for col in required_cols):
        print("❌ Required columns missing in CSV.")
        print("📌 Available columns:", df.columns.tolist())
        raise KeyError("Required columns missing in CSV")

    df = df.dropna(subset=required_cols).copy()
    df[col_pmcid] = df[col_pmcid].astype(str)

    # Filter only PMCIDs present in the API response
    df = df[df[col_pmcid].isin(pmcids)]

    # Filter by last update date
    df[col_date] = pd.to_datetime(df[col_date], errors="coerce")
    cutoff_date = datetime.today() - timedelta(days=years * 365)
    df = df[df[col_date] >= cutoff_date]

    return df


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


def extract_tarballs(tarball_dir: str, extract_root: str) -> None:
    os.makedirs(extract_root, exist_ok=True)
    for filename in os.listdir(tarball_dir):
        if filename.endswith(".tar.gz"):
            tar_path = os.path.join(tarball_dir, filename)
            target_dir = os.path.join(extract_root, filename.replace(".tar.gz", ""))
            if not os.path.exists(target_dir):
                os.makedirs(target_dir, exist_ok=True)
                try:
                    with tarfile.open(tar_path, "r:gz") as tar:
                        tar.extractall(path=target_dir)
                    print(f"📂 Extracted: {filename}")
                except Exception as e:
                    print(f"❌ Error extracting {filename}: {e}")


def semantic_filter_nxml(
    extract_dir: str, keywords, similarity_threshold: float = 0.6
) -> pd.DataFrame:
    model = SentenceTransformer("all-MiniLM-L6-v2")
    reference_text = " ".join(keywords)
    emb_keywords = model.encode([reference_text])[0]

    results = []

    for article_dir in os.listdir(extract_dir):
        folder = os.path.join(extract_dir, article_dir)
        if not os.path.isdir(folder):
            continue

        for filename in os.listdir(folder):
            if filename.endswith(".nxml"):
                path = os.path.join(folder, filename)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        soup = BeautifulSoup(f, "lxml-xml")
                        text = soup.get_text(separator=" ", strip=True)
                        if not text.strip():
                            continue

                        emb_text = model.encode([text])[0]
                        score = cosine_similarity([emb_keywords], [emb_text])[0][0]

                        if score >= similarity_threshold:
                            results.append(
                                {
                                    "folder": article_dir,
                                    "xml": filename,
                                    "similarity": round(score, 4),
                                }
                            )

                except Exception as e:
                    print(f"⚠️ Error reading {path}: {e}")

    return pd.DataFrame(results)


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Step 1 – Download CSV
    download_csv_if_needed(CSV_LOCAL, CSV_URL)

    # Step 2 – Search PMCIDs via Europe PMC
    query_keywords = " OR ".join([f'"{kw}"' for kw in KEYWORDS])
    query = f"({query_keywords}) AND OPEN_ACCESS:Y"
    pmcids_api = search_europe_pmc(query)

    # Step 3 – Filter CSV using those PMCIDs
    print("🧪 Filtering local CSV based on Europe PMC results...")
    df_filtered = filter_csv_by_pmcids(CSV_LOCAL, pmcids_api, YEARS_BACK)
    print(f"🔍 {len(df_filtered)} files found to download.")

    df_filtered.to_csv(f"{TEMA}/artigos_filtrados.csv", index=False)

    # Step 4 – Download tarballs
    print("📦 Downloading tarballs...")
    download_tarballs(df_filtered, OUTPUT_DIR, len(df_filtered))

    # Step 5 – Extract tarballs
    print("📂 Extracting tarballs...")
    extract_tarballs(OUTPUT_DIR, EXTRACT_DIR)

    # Step 6 – Semantic analysis on full text
    print("🔍 Running semantic similarity analysis on NXML files...")
    df_result = semantic_filter_nxml(EXTRACT_DIR, KEYWORDS, similarity_threshold=0.6)

    if not df_result.empty:
        df_result.to_csv(f"{TEMA}/match_texto_completo.csv", index=False)
        print(
            f"✅ {len(df_result)} articles have high semantic similarity with the given terms."
        )
    else:
        print("❌ No article reached the similarity threshold.")

    print("🏁 Europe PMC semantic pipeline finished.")


