## Exemplos de KEYWORDS e Prompts para Classificação Semântica

Este arquivo serve apenas como **referência** de como você pode desenhar `KEYWORDS` e o `prompt` de classificação no script `pipeline/05_classify_chunks_with_llm.py` para diferentes contextos clínicos.

### 1. Transplante de fígado

```python
KEYWORDS = ["liver", "transplant", "hepatic", "cirrhosis"]

prompt = f"""
You are a clinical research assistant helping to analyze excerpts from medical articles about post-surgical complications in liver transplants.

Read the excerpt below and classify it using the following categories. Your response must be in JSON format with the exact keys:

- complication_type
- cause_or_trigger
- patient_context
- diagnostic_method
- clinical_response
- outcome
- severity_level

If a category is not mentioned in the text, return an empty string.

Excerpt:
\"\"\"{{texto}}\"\"\"
"""
```

### 2. Cirurgia geral

```python
KEYWORDS = ["general surgery", "postoperative complication"]

prompt = f"""
You are a clinical research assistant helping to analyze excerpts from medical articles about post-surgical complications in general surgery procedures.

Read the excerpt below and classify it using the following categories (JSON, exact keys):
- complication_type
- cause_or_trigger
- patient_context
- diagnostic_method
- clinical_response
- outcome
- severity_level

If a category is not mentioned in the text, return an empty string.

Excerpt:
\"\"\"{{texto}}\"\"\"
"""
```

### 3. Cirurgia vascular

```python
KEYWORDS = [
    "vascular surgery",
    "bypass surgery",
    "arterial aneurysm",
    "deep vein thrombosis",
    "peripheral artery disease",
    "carotid artery disease",
]
```

O prompt pode seguir o mesmo padrão, ajustando os exemplos de complicações para o contexto vascular.

### 4. Urologia

```python
KEYWORDS = [
    "urology surgery",
    "prostatectomy",
    "nephrectomy",
    "bladder cancer",
    "renal transplant",
]
```

### 5. Neurocirurgia (exemplo)

```python
KEYWORDS = [
    "brain tumor",
    "neurosurgery",
    "craniotomy",
    "central neurocytoma",
]
```

### Como usar estes exemplos no projeto

- **KEYWORDS**: copie a lista que fizer sentido para o seu tema e adapte nos scripts de download (`pipeline/01_*.py`), se quiser focar o corpus já na coleta.
- **Prompt de classificação**: adapte o texto de `prompt` dentro de `pipeline/05_classify_chunks_with_llm.py` (função `classify_chunk`) para refletir o seu domínio e as categorias de interesse.

> Use estes blocos como **inspiração** para montar o seu próprio prompt em `pipeline/05_classify_chunks_with_llm.py`.  
> Não são usados diretamente pelo código — você pode copiar/colar e adaptar conforme o seu caso de uso.
