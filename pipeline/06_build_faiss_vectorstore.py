import os
import json

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

# Generic project/topic name (can be overridden via TEMA env var)
TEMA = os.getenv("TEMA", "projeto_base")

# Input JSON path
JSON_PATH = f"{TEMA}/processed/chunks_por_documento_enriquecido.json"

# Embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
VECTORSTORE_PATH = f"{TEMA}/vectorstore"

# Initialize embeddings (uses local cache after first download)
embeddings = HuggingFaceEmbeddings(model_name=MODEL_NAME)


def load_documents_from_json(path: str) -> list[Document]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    docs: list[Document] = []
    for item in data:
        metadata = item.get("metadata", {})
        thematics = item.get("tematica", {})

        full_metadata = {
            **metadata,
            **thematics,
            "id": item.get("id"),
        }

        doc = Document(
            page_content=item.get("page_content", ""),
            metadata=full_metadata,
        )
        docs.append(doc)
    return docs


def load_or_build_vectorstore() -> FAISS:
    if not os.path.exists(f"{VECTORSTORE_PATH}/index.faiss"):
        print("🔄 Building new FAISS index from JSON...")
        docs = load_documents_from_json(JSON_PATH)
        vectorstore = FAISS.from_documents(docs, embeddings)
        vectorstore.save_local(VECTORSTORE_PATH)
        print("✅ Vectorstore saved successfully!")
    else:
        print("📦 Existing vectorstore found, loading...")
    return FAISS.load_local(
        VECTORSTORE_PATH,
        embeddings=embeddings,
        allow_dangerous_deserialization=True,
    )


if __name__ == "__main__":
    load_or_build_vectorstore()


