FROM python:3.11-slim

# Evitar prompts interativos
ENV DEBIAN_FRONTEND=noninteractive

# Diretório de trabalho
WORKDIR /app

# Copiar requirements e instalar dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Baixar o modelo do Hugging Face no build (opcional, acelera o primeiro uso)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"

# Copiar o código da aplicação (este Dockerfile assume que o contexto é a pasta API/)
COPY . .

# Expor a porta usada pelo FastAPI
EXPOSE 8000

# Iniciar o serviço FastAPI
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
