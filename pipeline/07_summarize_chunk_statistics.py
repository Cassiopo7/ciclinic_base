import os
import json
import csv
import re
from collections import defaultdict

# Generic project/topic name (can be overridden via TEMA env var)
TEMA = os.getenv("TEMA", "projeto_base")

INPUT_JSON = f"{TEMA}/processed/chunks_por_documento_enriquecido.json"
OUTPUT_CSV = f"{TEMA}/processed/contagem.csv"


def clean_value(value):
    if isinstance(value, str):
        value = value.strip()
        if len(value) > 2 and re.match(r"^[\w\s\-]+$", value, re.UNICODE):
            return value
    return None


def normalize_outcome(value):
    if value in ["v", "b", "f", "h"]:
        return "grupo_1"
    if value in ["%", "-", ".", ",", "0"]:
        return "outros"
    return value


def normalize(value):
    if isinstance(value, str):
        return value.lower()
    return value


def main():
    counts = defaultdict(
        lambda: {
            "patient_context": defaultdict(int),
            "diagnostic_method": defaultdict(int),
            "outcome": defaultdict(int),
        }
    )

    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    for chunk in chunks:
        source = chunk["metadata"].get("source", "desconhecido")
        thematics = chunk.get("tematica", {})

        if thematics.get("patient_context"):
            for patient in thematics["patient_context"]:
                if isinstance(patient, dict):
                    patient = clean_value(patient.get("nome", ""))
                else:
                    patient = clean_value(patient)

                if patient:
                    counts[source]["patient_context"][patient] += 1

        if thematics.get("diagnostic_method"):
            for diagnostic in thematics["diagnostic_method"]:
                if isinstance(diagnostic, dict):
                    diagnostic = clean_value(diagnostic.get("nome", ""))
                else:
                    diagnostic = clean_value(diagnostic)

                if diagnostic:
                    counts[source]["diagnostic_method"][diagnostic] += 1

        if thematics.get("outcome"):
            for outcome in thematics["outcome"]:
                outcome_clean = normalize_outcome(outcome)
                outcome_norm = normalize(outcome_clean)
                counts[source]["outcome"][outcome_norm] += 1

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["source", "categoria", "valor", "quantidade"])

        for norma, categories in counts.items():
            for category, values in categories.items():
                for value, qty in values.items():
                    writer.writerow([norma, category, value, qty])

    print(f"✅ CSV successfully generated at {OUTPUT_CSV}")


if __name__ == "__main__":
    main()


