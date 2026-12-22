
import csv
import json
import re
import math
from pathlib import Path
from collections import Counter, defaultdict

BASE = Path("data/processed")

PROCESS_FILE = BASE / "CSMPA_36_processes.csv"
CATALOG_FILE = Path(
    "data/raw/oscal-content/nist.gov/CSF/v2.0/json/"
    "NIST_CSF_v2.0_catalog.json"
)

COVERAGE_FILE = BASE / "CSMPA_process_coverage_audit.csv"

OUTPUT = BASE / "CSMPA_missing_mapping_candidates.csv"

TOP_K = 5

STOPWORDS = {
    "the", "and", "or", "of", "to", "in", "for",
    "a", "an", "is", "are", "be", "by", "with",
    "from", "on", "as", "at", "that", "this",
    "it", "their", "its", "through", "into",
    "ensure", "use", "using", "organization",
    "organizational", "cybersecurity"
}


def tokenize(text):
    words = re.findall(
        r"[a-zA-Z][a-zA-Z0-9-]*",
        str(text).lower()
    )

    return [
        word for word in words
        if word not in STOPWORDS and len(word) > 2
    ]


def collect_subcategories(obj, results):
    if isinstance(obj, dict):

        if obj.get("class") == "subcategory":

            code = obj.get("id", "")

            if code:

                statement = ""

                for part in obj.get("parts", []):
                    if part.get("name") == "statement":
                        statement = part.get("prose", "")
                        break

                status = "active"

                for prop in obj.get("props", []):
                    if prop.get("name") == "status":
                        status = prop.get("value", "active")

                if statement and status != "withdrawn":
                    results[code] = {
                        "code": code,
                        "statement": statement,
                        "status": status
                    }

        for value in obj.values():
            collect_subcategories(value, results)

    elif isinstance(obj, list):
        for item in obj:
            collect_subcategories(item, results)


def cosine_similarity(vector_a, vector_b):

    dot = sum(
        vector_a.get(word, 0) * vector_b.get(word, 0)
        for word in vector_a
    )

    norm_a = math.sqrt(
        sum(value ** 2 for value in vector_a.values())
    )

    norm_b = math.sqrt(
        sum(value ** 2 for value in vector_b.values())
    )

    if norm_a == 0 or norm_b == 0:
        return 0

    return dot / (norm_a * norm_b)


def main():

    with PROCESS_FILE.open(
        encoding="utf-8-sig", newline=""
    ) as f:
        processes = list(csv.DictReader(f))

    with COVERAGE_FILE.open(
        encoding="utf-8-sig", newline=""
    ) as f:
        coverage = list(csv.DictReader(f))

    with CATALOG_FILE.open(
        encoding="utf-8"
    ) as f:
        catalog = json.load(f)

    subcategories = {}
    collect_subcategories(catalog, subcategories)

    missing_codes = {
        row["process_code"]
        for row in coverage
        if row["coverage_status"] == "NO_ACTIVE_MAPPING"
    }

    missing_processes = [
        row for row in processes
        if row["code"] in missing_codes
    ]

    documents = []

    for process in processes:
        documents.append(tokenize(process["description"]))

    for item in subcategories.values():
        documents.append(tokenize(item["statement"]))

    document_frequency = Counter()

    for tokens in documents:
        document_frequency.update(set(tokens))

    total_documents = len(documents)

    def tfidf(tokens):

        counts = Counter(tokens)
        total = len(tokens)

        if total == 0:
            return {}

        vector = {}

        for word, count in counts.items():

            tf = count / total

            idf = math.log(
                (1 + total_documents) /
                (1 + document_frequency[word])
            ) + 1

            vector[word] = tf * idf

        return vector

    subcategory_vectors = {
        code: tfidf(tokenize(item["statement"]))
        for code, item in subcategories.items()
    }

    results = []

    for process in missing_processes:

        process_vector = tfidf(
            tokenize(process["description"])
        )

        candidates = []

        for code, item in subcategories.items():

            score = cosine_similarity(
                process_vector,
                subcategory_vectors[code]
            )

            candidates.append({
                "process_code": process["code"],
                "process_name": process["name"],
                "process_description": process["description"],
                "csf_subcategory": code,
                "csf_statement": item["statement"],
                "similarity_score": round(score, 6),
                "review_decision": "PENDING"
            })

        candidates.sort(
            key=lambda x: x["similarity_score"],
            reverse=True
        )

        results.extend(candidates[:TOP_K])

    fields = [
        "process_code",
        "process_name",
        "process_description",
        "csf_subcategory",
        "csf_statement",
        "similarity_score",
        "review_decision"
    ]

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:

        writer = csv.DictWriter(
            f, fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(results)

    print("=" * 60)
    print("MISSING PROCESS MAPPING CANDIDATES")
    print("=" * 60)

    print("Missing processes:", len(missing_processes))
    print("Active CSF subcategories:", len(subcategories))
    print("Top candidates per process:", TOP_K)
    print("Total candidate records:", len(results))

    print("\nTOP CANDIDATES")

    for process in missing_processes:

        print("\n", process["code"], "-", process["name"])

        selected = [
            row for row in results
            if row["process_code"] == process["code"]
        ]

        for row in selected:
            print(
                row["csf_subcategory"],
                "| Similarity:",
                row["similarity_score"]
            )

    print("\nOutput:", OUTPUT)
    print("CANDIDATE GENERATION COMPLETED")


if __name__ == "__main__":
    main()

