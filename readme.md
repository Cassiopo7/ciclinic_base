## 🧬 ciclinic_base – PMC RAG Pipeline for Clinical Research (EN / PT-BR)

Project developed by **Cassio Pinheiro** as an open contribution to the community of AI applied to healthcare.  
Projeto desenvolvido por **Cassio Pinheiro** como contribuição aberta para a comunidade de IA aplicada à saúde.

The name `ciclinic_base` is a reference both to **Cecilia** (my daughter) and to **clinical** use cases.  
O nome `ciclinic_base` é uma referência à **Cecilia** (minha filha) e aos cenários **clínicos** que o projeto atende.

### 🏗️ Architecture / Arquitetura

The diagram below summarizes the end‑to‑end flow (data ingestion pipeline + FAISS index + RAG API):  
O diagrama abaixo resume o fluxo fim‑a‑fim (pipeline de ingestão de dados + índice FAISS + API RAG):

![ciclinic_base architecture](infra.png)

---

## 🇬🇧 Overview (EN)

This repository implements an **end-to-end pipeline** to:

- fetch open-access scientific articles from **PubMed Central (PMC)**;
- filter them by **keywords** and date;
- extract full text from articles (PDF or NXML);
- split them into **chunks** with metadata;
- semantically classify each chunk with a **local LLM** (via LM Studio or any OpenAI-compatible endpoint);
- build a **FAISS vector index** from those chunks;
- expose a **FastAPI API** that mounts RAG-style prompts from the vector store.

The project is designed to be **generic**: you choose the clinical (or non-clinical) topic by editing the keywords and setting an environment variable `TEMA`.

---

## 📁 Project Structure (EN)

- `pipeline/01_download_pmc_metadata_and_tarballs.py`: downloads `oa_file_list.csv` from PMC, filters by `KEYWORDS` + date, and downloads `.tar.gz` files for the selected topic.
- `pipeline/01b_download_europe_pmc_semantic_filter.py`: expanded version that:
  - queries the Europe PMC API,
  - cross-references results with `oa_file_list.csv`,
  - downloads `.tar.gz` and
  - performs a semantic similarity filter over `.nxml` files.
- `pipeline/02_extract_pdfs_from_tarballs.py`: extracts PDFs from the `.tar.gz` archives.
- `pipeline/03_extract_text_to_markdown.py`: extracts text from PDFs (PyMuPDF + OCR fallback) and saves `.md` files.
- `pipeline/04_chunk_markdown_documents.py`: splits markdown into chunks with metadata (PMCID, year, hash, token estimate).
- `pipeline/05_classify_chunks_with_llm.py`: calls a LLM (OpenAI-compatible API) to classify each chunk into clinical categories and writes this into JSON.
- `pipeline/06_build_faiss_vectorstore.py`: reads the enriched chunks and builds a FAISS vector index using HuggingFace embeddings.
- `pipeline/07_summarize_chunk_statistics.py`: generates a CSV aggregating thematic fields (e.g. `patient_context`, `diagnostic_method`, `outcome`).
- `API/`: FastAPI app to query the vector index.
  - `main.py`: API startup and CORS.
  - `chat_rag_refinado.py`: `/chat` and `/Enviar_Prompt` endpoints.
  - `rag_core.py`: vector search, category inference, and prompt assembly.
  - `requirements.txt`: minimal dependencies to run the API only.

The file `keys_prompts.md` contains **prompt templates and keyword examples** you can reuse for different medical specialties or domains.

---

## ⚙️ How to Run the Pipeline (EN)

1. (Optional, recommended) Create and activate a virtual environment, then install root `requirements.txt`.
2. Choose a topic name via the environment variable `TEMA` (e.g. `estenose_aortica`, `transplante_figado`, `icu_mechanical_ventilation`).
3. From the project root, run:

```bash
# 1) Fetch and download tarballs
TEMA=my_topic python pipeline/01_download_pmc_metadata_and_tarballs.py
# or the Europe PMC + semantic similarity version
TEMA=my_topic python pipeline/01b_download_europe_pmc_semantic_filter.py

# 2) Extract PDFs
TEMA=my_topic python pipeline/02_extract_pdfs_from_tarballs.py

# 3) Extract text to markdown
TEMA=my_topic python pipeline/03_extract_text_to_markdown.py

# 4) Generate JSON chunks
TEMA=my_topic python pipeline/04_chunk_markdown_documents.py

# 5) Semantically classify chunks with a LLM
TEMA=my_topic python pipeline/05_classify_chunks_with_llm.py

# 6) Build FAISS vector index
TEMA=my_topic python pipeline/06_build_faiss_vectorstore.py

# 7) (Optional) Aggregate thematic fields
TEMA=my_topic python pipeline/07_summarize_chunk_statistics.py
```

This creates a structure like:

```
my_topic/
  ├── tarballs/
  ├── extraidos/              # or pdfs_extraidos/, depending on the chosen flow
  ├── relatos_md/
  ├── processed/
  │   ├── chunks_por_documento.json
  │   └── chunks_por_documento_enriquecido.json
  └── vectorstore/
      ├── index.faiss
      └── index.pkl
```

---

## 🌐 RAG API (FastAPI) – EN

Inside the `API/` folder:

```bash
cd API
pip install -r requirements.txt

# Make sure vectorstore/ contains index.faiss and index.pkl
uvicorn main:app --reload --port 8000
```

The API exposes:

- `GET /` and `GET /health`: status/healthcheck endpoints.
- `POST /chat`: receives `{"mensagem": "your question"}`, returns the full assembled prompt + a list of relevant chunks.
- `POST /Enviar_Prompt`: proxies a raw prompt to a LM Studio server configured in `chat_rag_refinado.py`.

> By default, `rag_core.py` expects a `vectorstore/` directory inside `API/`.  
> You can either:
> - copy the vectorstore built by the pipeline (`my_topic/vectorstore/`) into `API/vectorstore/`, or
> - set the `VECTORSTORE_PATH` environment variable so the API reads directly from your chosen path.

---

## 🧠 Adapting to Other Domains (EN)

- **Keywords**: edit the `KEYWORDS` lists in `pipeline/01_download_pmc_metadata_and_tarballs.py` or `pipeline/01b_download_europe_pmc_semantic_filter.py` to match your domain.
- **Classification prompt**: customize the prompt in `pipeline/05_classify_chunks_with_llm.py` to reflect the categories you care about (not limited to medicine).
- **Downstream analytics**: the enriched chunks JSON can feed dashboards, statistical analyses, or other models.

---

## 🔒 Ethics & Licensing (EN)

- Articles come from **Open Access** collections in PMC; always check the license of each subset.
- When using the texts for research or publications, properly cite the **original authors** and journals.

---

## ✍️ Contributions & Contact (EN)

Contributions are welcome — especially:

- new prompts and classification templates;
- extensions to other domains beyond medicine;
- integrations with other LLM backends and vector search engines.

If this project is useful to you, feel free to open an issue, a PR, or just reach out:

- **Instagram**: `@cassiopo7`  
- **LinkedIn**: [Cassio Pinheiro](https://www.linkedin.com/in/cassio-pinheiro-9baa7939/)  
- **E-mail**: `cassiopo7@gmail.com`

---

## 🇧🇷 Visão Geral (PT-BR)

Este repositório implementa um **pipeline completo** para:

- buscar artigos científicos open access no **PubMed Central (PMC)**;
- filtrar por **palavras‑chave** e data;
- extrair texto completo dos artigos (PDF ou NXML);
- quebrar o texto em **chunks** com metadados;
- classificar semanticamente cada trecho com um **LLM local** (via LM Studio ou outra API compatível com OpenAI);
- construir um **índice vetorial FAISS** a partir desses chunks;
- expor uma **API FastAPI** que monta prompts em estilo RAG a partir do índice vetorial.

O projeto foi pensado para ser **genérico**: você escolhe o tema clínico (ou outro domínio) apenas ajustando as palavras‑chave e a variável de ambiente `TEMA`.

---

## 📁 Estrutura do Projeto (PT-BR)

- `pipeline/01_download_pmc_metadata_and_tarballs.py`: baixa o `oa_file_list.csv` do PMC, filtra por `KEYWORDS` e data e baixa os `.tar.gz` do tema escolhido.
- `pipeline/01b_download_europe_pmc_semantic_filter.py`: versão expandida que:
  - consulta a API Europe PMC,
  - cruza os resultados com o `oa_file_list.csv`,
  - baixa os `.tar.gz` e
  - faz um filtro semântico em arquivos `.nxml`.
- `pipeline/02_extract_pdfs_from_tarballs.py`: extrai PDFs de dentro dos arquivos `.tar.gz`.
- `pipeline/03_extract_text_to_markdown.py`: extrai texto dos PDFs (PyMuPDF + fallback OCR) e salva em arquivos `.md`.
- `pipeline/04_chunk_markdown_documents.py`: quebra o texto em chunks com metadados (PMCID, ano, hash, estimativa de tokens).
- `pipeline/05_classify_chunks_with_llm.py`: chama um LLM (via API compatível com OpenAI) para classificar cada chunk em categorias clínicas e grava esse resultado em JSON.
- `pipeline/06_build_faiss_vectorstore.py`: lê os chunks enriquecidos e constrói um índice vetorial FAISS com embeddings HuggingFace.
- `pipeline/07_summarize_chunk_statistics.py`: gera um CSV com contagens de campos temáticos (como `patient_context`, `diagnostic_method`, `outcome`).
- `API/`: API FastAPI para consultar o índice vetorial.
  - `main.py`: inicialização da API e configuração de CORS.
  - `chat_rag_refinado.py`: endpoints `/chat` e `/Enviar_Prompt`.
  - `rag_core.py`: funções de busca vetorial, inferência de categorias e montagem de prompt.
  - `requirements.txt`: dependências mínimas para rodar apenas a API.

O arquivo `keys_prompts.md` guarda **exemplos de prompts e listas de KEYWORDS**, que podem ser adaptados para outras especialidades médicas ou domínios.

---

## ⚙️ Como Rodar o Pipeline (PT-BR)

1. Crie e ative um ambiente virtual (opcional, mas recomendado) e instale o `requirements.txt` da raiz.
2. Garanta que você tem as dependências de sistema para **OCR/PDF** (por exemplo, Poppler e Tesseract instalados na máquina; em Ubuntu, algo como `sudo apt install poppler-utils tesseract-ocr` resolve na maioria dos casos).
3. Defina um nome de tema com a variável de ambiente `TEMA` (por exemplo, `estenose_aortica`, `transplante_figado`, `uti_ventilacao_mecanica`).
4. Execute, na raiz do projeto:

```bash
# 1) Buscar e baixar tarballs
TEMA=meu_tema python pipeline/01_download_pmc_metadata_and_tarballs.py
# ou a versão com Europe PMC + similaridade semântica
TEMA=meu_tema python pipeline/01b_download_europe_pmc_semantic_filter.py

# 2) Extrair PDFs
TEMA=meu_tema python pipeline/02_extract_pdfs_from_tarballs.py

# 3) Extrair texto para markdown
TEMA=meu_tema python pipeline/03_extract_text_to_markdown.py

# 4) Gerar chunks em JSON
TEMA=meu_tema python pipeline/04_chunk_markdown_documents.py

# 5) Classificar semanticamente os chunks com LLM
TEMA=meu_tema python pipeline/05_classify_chunks_with_llm.py

# 6) Construir o índice vetorial FAISS
TEMA=meu_tema python pipeline/06_build_faiss_vectorstore.py

# 7) (Opcional) Contagens de campos temáticos
TEMA=meu_tema python pipeline/07_summarize_chunk_statistics.py
```

Isso criará uma estrutura como:

```
meu_tema/
  ├── tarballs/
  ├── extraidos/              # ou pdfs_extraidos/, a depender do fluxo usado
  ├── relatos_md/
  ├── processed/
  │   ├── chunks_por_documento.json
  │   └── chunks_por_documento_enriquecido.json
  └── vectorstore/
      ├── index.faiss
      └── index.pkl
```

---

### ✅ Smoke test rápido do pipeline

Depois de rodar o passo 04 (geração de chunks), você já consegue verificar se o ambiente está saudável:

```bash
# Verificar se o JSON de chunks existe
ls meu_tema/processed/chunks_por_documento.json
```

Se o arquivo existir e tiver tamanho razoável, o pipeline básico está funcionando; os passos 05–07 adicionam classificação semântica, índice vetorial FAISS e estatísticas agregadas.

## 🌐 API RAG (FastAPI) – PT-BR

Dentro da pasta `API/`:

```bash
cd API
pip install -r requirements.txt

# Certifique-se de que o diretório vectorstore/ contém index.faiss e index.pkl
uvicorn main:app --reload --port 8000
```

A API expõe:

- `GET /` e `GET /health`: endpoints de status/healthcheck.
- `POST /chat`: recebe um JSON com `{"mensagem": "sua pergunta"}` e retorna o prompt completo montado + a lista de chunks relevantes.
- `POST /Enviar_Prompt`: encaminha um prompt bruto para um servidor LM Studio configurado em `chat_rag_refinado.py`.

> Por padrão, o `rag_core.py` assume que existe um diretório `vectorstore/` dentro de `API/`.  
> Você pode:
> - copiar o `vectorstore` gerado pelo pipeline (`meu_tema/vectorstore/`) para `API/vectorstore/`, ou
> - definir a variável `VECTORSTORE_PATH` para a API ler diretamente do caminho desejado.

Se a API subir, mas o índice vetorial ainda não existir, o endpoint `/chat` retornará uma mensagem de erro explicando que é preciso rodar o pipeline até a etapa `06_build_faiss_vectorstore.py` antes de usar o RAG.

---

## 🧠 Adaptação para Outros Temas (PT-BR)

- **Palavras‑chave (KEYWORDS)**: ajuste as listas em `pipeline/01_download_pmc_metadata_and_tarballs.py` ou `pipeline/01b_download_europe_pmc_semantic_filter.py` para o seu domínio.
- **Prompt de classificação**: personalize o prompt em `pipeline/05_classify_chunks_with_llm.py` para refletir as categorias de interesse (não precisa ser apenas medicina).
- **Camadas de análise**: o JSON de chunks enriquecidos pode alimentar dashboards, análises estatísticas ou outros modelos.

### ✅ Smoke test rápido da API

Com o ambiente Python configurado e o `vectorstore/` no lugar (ou `VECTORSTORE_PATH` apontando para o índice):

```bash
cd API
uvicorn main:app --reload --port 8000
```

Depois disso, acesse `http://localhost:8000/health` no navegador ou via `curl`.  
Se a resposta for `{"status":"OK"}`, a API está saudável e pronta para receber requisições.

---

## 🔒 Ética e Licenciamento (PT-BR)

- Os artigos vêm de coleções **Open Access** do PMC; verifique sempre as licenças de uso de cada subconjunto.
- Ao usar os textos para pesquisa ou publicação, cite adequadamente os **autores originais** e os periódicos.

---

## ✍️ Contribuições & Contato (PT-BR)

Sugestões de melhoria, issues e PRs são bem‑vindos — especialmente para:

- novos prompts e templates de classificação;
- generalização para outros domínios além de medicina;
- integração com outros backends de LLM e mecanismos de busca vetorial.

Se este projeto te ajudou ou serviu de inspiração, fica o convite para entrar em contato:

- **Instagram**: `@cassiopo7`
- **LinkedIn**: [Cassio Pinheiro](https://www.linkedin.com/in/cassio-pinheiro-9baa7939/)
- **E-mail**: `cassiopo7@gmail.com`


