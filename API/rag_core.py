import os
from typing import List, Dict

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

# Caminhos
# Por padrão, a API espera encontrar o índice vetorial em API/vectorstore/,
# mas você pode sobrescrever o caminho via variável de ambiente VECTORSTORE_PATH.
DEFAULT_VECTORSTORE_PATH = "vectorstore"
VECTORSTORE_PATH = os.getenv("VECTORSTORE_PATH", DEFAULT_VECTORSTORE_PATH)

# Inicializa embeddings e tenta carregar o vetorstore na importação do módulo.
# Caso o diretório ainda não exista, a API continua subindo e os endpoints
# relacionados ao RAG retornam um erro explicativo.
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
)

vectorstore = None
VECTORSTORE_LOAD_ERROR = None

try:
    vectorstore = FAISS.load_local(
        VECTORSTORE_PATH,
        embeddings,
        allow_dangerous_deserialization=True,
    )
except Exception as e:  # noqa: BLE001
    VECTORSTORE_LOAD_ERROR = e


def buscar_e_reordenar_chunks(consulta: str, k: int = 15) -> List[Document]:
    """
    Busca os chunks por similaridade e retorna os k mais relevantes ordenados pela similaridade.
    """
    docs_and_scores = vectorstore.similarity_search_with_score(query=consulta, k=k)
    
    # Ordena os documentos pela pontuação de similaridade de forma decrescente
    docs_ordenados = sorted(docs_and_scores, key=lambda x: x[1], reverse=True)
    docs = [doc for doc, _ in docs_ordenados]
    return docs

def inferir_categorias(docs: List[Document]) -> Dict[str, List[str]]:
    """
    Inferir categorias a partir dos metadados dos documentos.
    Caso as categorias não existam, pode-se inferir ou usar valores padrões.
    """
    categorias = {
        "complication_type": [],
        "cause_or_trigger": [],
        "patient_context": [],
        "diagnostic_method": [],
        "clinical_response": [],
        "outcome": [],
    }
    
    for doc in docs:
        # Inferindo categorias com base nos metadados do documento
        if "complication_type" in doc.metadata:
            categorias["complication_type"].append(doc.metadata["complication_type"])
        if "cause_or_trigger" in doc.metadata:
            categorias["cause_or_trigger"].append(doc.metadata["cause_or_trigger"])
        if "patient_context" in doc.metadata:
            categorias["patient_context"].append(doc.metadata["patient_context"])
        if "diagnostic_method" in doc.metadata:
            categorias["diagnostic_method"].append(doc.metadata["diagnostic_method"])
        if "clinical_response" in doc.metadata:
            categorias["clinical_response"].append(doc.metadata["clinical_response"])
        if "outcome" in doc.metadata:
            categorias["outcome"].append(doc.metadata["outcome"])
    
    return categorias

def montar_prompt_com_categorias(consulta: str, docs: List[Document], categorias: Dict[str, List[str]]) -> str:
    """
    Gera o prompt para ser enviado à LLM com os chunks e categorias como contexto.
    """
    conteudo_contextual = ""
    for doc in docs:
        assunto = doc.metadata.get("assunto", "sem categoria")
        if isinstance(assunto, list):
            assunto = ", ".join(assunto)
        conteudo_contextual += f"[Assunto: {assunto}]\n{doc.page_content}\n\n"

    categorias_txt = "\n".join([
        f"- {chave}: {', '.join(valores)}"
        for chave, valores in categorias.items()
    ]) or "Não identificado"

    prompt = f"""
    Contexto esperado com base na pergunta:
    {categorias_txt}

    Abaixo estão os trechos normativos relevantes extraídos da base de normas:

    {conteudo_contextual}

    Pergunta: {consulta}
    Resposta:
    """.strip()

    return prompt

