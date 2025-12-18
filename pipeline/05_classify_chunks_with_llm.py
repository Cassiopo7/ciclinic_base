import os
import json
import re
import time

from langchain.chat_models import ChatOpenAI


llm = ChatOpenAI(
    temperature=0,
    model="mistral-nemo-instruct-2407",
    openai_api_base=os.getenv("OPENAI_API_BASE", "http://127.0.0.1:1234/v1"),
    openai_api_key="LLMSTUDIO",
)


def extract_raw_json(text: str) -> dict:
    try:
        json_match = re.search(r"\{[\s\S]*\}", text)
        if json_match:
            return json.loads(json_match.group())
    except json.JSONDecodeError as e:
        print("⚠️ Error decoding extracted JSON:", e)
    return {}


def classify_chunk(text: str) -> dict:
    prompt = f"""
    You are a clinical research assistant helping to analyze excerpts from medical articles about mechanical ventilation with pressure support.

    Read the excerpt below and classify it using the following categories. Your response must be in JSON format with the exact keys:

    - complication_type: type of complication mentioned (e.g., ventilator-associated pneumonia, barotrauma, volutrauma, hemodynamic instability, pneumothorax, etc.)
    - cause_or_trigger: what caused or may have triggered the complication (e.g., ventilator settings, high pressure support, inappropriate tidal volume, patient comorbidities, infection, etc.)
    - patient_context: brief description of patient characteristics mentioned (e.g., age, comorbidities like COPD, ARDS, pneumonia, intubation duration)
    - diagnostic_method: how the complication was detected (e.g., chest X-ray, blood gases, clinical examination, echocardiography, CT scan)
    - clinical_response: interventions taken in response to the complication (e.g., ventilator adjustments, medication, proning, surgical intervention, oxygen therapy)
    - outcome: result after the intervention (e.g., recovery, prolonged ventilation, stabilization, worsening condition, death)
    - severity_level: mild, moderate, or severe

    If a category is not mentioned in the text, return an empty string.

    Excerpt:
    \"\"\"{text}\"\"\"
    """
    try:
        response = llm.invoke(prompt)
        print("🖨️ Raw LLM response:\n", response.content)
        return extract_raw_json(response.content)
    except Exception as e:
        print(f"❌ Error: {e}")
        return {"erro": str(e)}


if __name__ == "__main__":
    TEMA = os.getenv("TEMA", "projeto_base")

    # Load chunks
    with open(
        f"{TEMA}/processed/chunks_por_documento.json", "r", encoding="utf-8"
    ) as f:
        chunks = json.load(f)

    # Check previous progress
    output_path = f"{TEMA}/processed/chunks_por_documento_enriquecido.json"
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8") as f:
            classified = json.load(f)
    else:
        classified = []

    start_index = len(classified)
    print(f"🔄 Resuming from chunk {start_index}/{len(chunks)}")

    # Classify from where we left off
    for i in range(start_index, len(chunks)):
        print(f"🧠 Classifying {i + 1}/{len(chunks)}")
        classification = classify_chunk(chunks[i]["page_content"])
        chunks[i]["tematica"] = classification
        classified.append(chunks[i])

        # Save progress every 5 iterations (or at the end)
        if (i + 1) % 5 == 0 or (i + 1) == len(chunks):
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(classified, f, ensure_ascii=False, indent=2)
            print(f"💾 Progress saved ({i + 1}/{len(chunks)})")

        time.sleep(1)

    print("✅ Final classification complete.")


