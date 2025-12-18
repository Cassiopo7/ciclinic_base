import os
import json
import hashlib
import re


def approx_token_count(text: str) -> int:
    return max(1, len(text) // 4)


def generate_hash(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def extract_metadata_from_name(filename: str) -> dict:
    pmcid_match = re.search(r"PMC\d+", filename)
    year_match = re.search(r"20\d{2}", filename)
    return {
        "pmcid": pmcid_match.group() if pmcid_match else "",
        "year": year_match.group() if year_match else "",
    }


def split_into_chunks(text: str, max_tokens: int = 800, margin: int = 200) -> list[str]:
    words = text.split()
    chunks: list[str] = []
    current_chunk: list[str] = []

    for word in words:
        current_chunk.append(word)
        if approx_token_count(" ".join(current_chunk)) >= max_tokens + margin:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


def process_markdown_folder(folder: str) -> list[dict]:
    output: list[dict] = []
    for filename in os.listdir(folder):
        if filename.endswith(".md"):
            path = os.path.join(folder, filename)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

            meta = extract_metadata_from_name(filename)
            chunks = split_into_chunks(content)

            for idx, chunk in enumerate(chunks):
                output.append(
                    {
                        "id": f"{filename}_{idx}",
                        "page_content": chunk,
                        "metadata": {
                            "source": filename,
                            "order": idx,
                            "hash": generate_hash(chunk),
                            "token_estimate": approx_token_count(chunk),
                            "pmcid": meta["pmcid"],
                            "year": meta["year"],
                        },
                    }
                )
    return output


if __name__ == "__main__":
    # Generic project/topic name (can be overridden via TEMA env var)
    TEMA = os.getenv("TEMA", "projeto_base")
    md_folder = f"{TEMA}/relatos_md"
    os.makedirs(f"{TEMA}/processed", exist_ok=True)

    chunked_documents = process_markdown_folder(md_folder)

    with open(
        f"{TEMA}/processed/chunks_por_documento.json", "w", encoding="utf-8"
    ) as f:
        json.dump(chunked_documents, f, ensure_ascii=False, indent=2)

    print(f"✅ {len(chunked_documents)} chunks generated successfully.")


