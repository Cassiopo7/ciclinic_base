from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from fastapi.responses import JSONResponse
import json
import requests
from rag_core import (
    buscar_e_reordenar_chunks,
    montar_prompt_com_categorias,
    vectorstore,
    inferir_categorias,
    VECTORSTORE_LOAD_ERROR,
)

router = APIRouter()

# Classe que será utilizada para o corpo da requisição
class RAGRequest(BaseModel):
    mensagem: str

# Configuração do LM Studio - ajuste o URL para o seu servidor LM Studio
LM_STUDIO_URL = "http://localhost:5000/v1/perform_task"  # Altere o endereço para o seu servidor

# Novo endpoint para interagir com o LM Studio e o modelo Mistral
@router.post("/Enviar_Prompt")
def send_prompt_to_mistral(request: RAGRequest):
    """
    Endpoint para enviar o prompt para o modelo Mistral no LM Studio.
    """
    prompt_completo = request.mensagem

    # Cria o payload para enviar para o modelo
    payload = {
        "model": "mistral-nemo-instruct-2407",  # Nome do modelo
        "inputs": prompt_completo,
        "parameters": {
            "temperature": 0.7,  # Você pode ajustar esses parâmetros conforme necessário
            "max_tokens": 150    # Ajuste o limite de tokens de acordo com o seu caso
        }
    }

    try:
        # Envia o prompt para o LM Studio
        response = requests.post(LM_STUDIO_URL, json=payload)

        # Verifica se a resposta foi bem-sucedida
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="Erro ao interagir com o LM Studio")

        # Extrai a resposta do modelo
        model_response = response.json()

        # Retorna a resposta do modelo
        return {"model_response": model_response}

    except requests.exceptions.RequestException as e:
        # Trata exceções de rede ou falha de conexão
        raise HTTPException(status_code=500, detail=f"Erro de conexão com o LM Studio: {e}")


# Endpoint para o chat RAG Refinado
@router.post("/chat")
def chat_rag_refinado(request: RAGRequest):
    consulta = request.mensagem

    if vectorstore is None:
        detalhe_erro = str(VECTORSTORE_LOAD_ERROR) if VECTORSTORE_LOAD_ERROR else "vectorstore não encontrado"
        raise HTTPException(
            status_code=500,
            detail=f"Índice vetorial não está carregado. Rode o pipeline até a etapa de FAISS (06_build_faiss_vectorstore) e copie o diretório vectorstore para API/vectorstore ou configure VECTORSTORE_PATH. Erro original: {detalhe_erro}",
        )

    docs_and_scores = vectorstore.similarity_search_with_score(query=consulta, k=15)
    docs = [doc for doc, _ in docs_and_scores]
    
    # Inferir as categorias com base nos documentos
    categorias = inferir_categorias(docs)  # Inferir ou preencher as categorias de algum modo
    
    # Passa as categorias inferidas para a função montar_prompt_com_categorias
    prompt = montar_prompt_com_categorias(consulta, docs, categorias)

    response_data = {
        "prompt_completo": prompt,
        "value": [
            {
                "@search.score": float(round(1 / (1 + distance), 6)),
                "@search.rerankerScore": float(round(3.0 - distance, 6)),
                "content": doc.page_content,
                "title": json.dumps(doc.metadata, ensure_ascii=False)
            }
            for doc, distance in docs_and_scores
        ]
    }

    return JSONResponse(content=response_data)


