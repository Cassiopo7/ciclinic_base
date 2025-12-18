from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from chat_rag_refinado import router
import logging

# Configuração do logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="API RAG Refinado",
    description="Serviço de preparação de prompt RAG com categorias semânticas",
    version="1.0.0"
)

# Configuração de CORS (ajuste conforme necessário para produção)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://meusite.com", "https://meuapp.com"],  # URLs específicas
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusão das rotas do arquivo chat_rag_refinado.py
app.include_router(router)

# Endpoint principal para verificar se a API está ativa
@app.get("/", tags=["Status"])
def read_root():
    """
    Este endpoint retorna o status de saúde da API.

    - **status**: Indicará se a API está ativa e funcionando corretamente.
    """
    logger.info("A API foi acessada.")
    return {"status": "API de RAG Refinado ativa"}

# Endpoint de Healthcheck para monitoramento
@app.get("/health", tags=["Monitoramento"])
def health_check():
    try:
        # Aqui você pode incluir verificações adicionais, como banco de dados
        logger.info("Verificação de saúde bem-sucedida.")
        return {"status": "OK"}
    except Exception as e:
        logger.error(f"Falha na verificação de saúde: {e}")
        return {"status": "FAIL", "error": str(e)}
