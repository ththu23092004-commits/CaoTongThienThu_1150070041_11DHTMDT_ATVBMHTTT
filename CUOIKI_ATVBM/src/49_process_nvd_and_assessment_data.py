
import gzip
import json
from pathlib import Path

import pandas as pd

BASE = Path("data/raw")
NVD_DIR = BASE / "nvd"
NIST_DIR = BASE / "nist_800_53a"

OUTPUT = Path("data/processed")
OUTPUT.mkdir(parents=True, exist_ok=True)

YEARS = [2024, 2025, 2026]


def get_english_description(cve):
    descriptions = cve.get("descriptions", [])

    for item in descriptions:
        if item.get("lang") == "en":
            return item.get("value", "")

    return ""


def get_cvss(cve):
    metrics = cve.get("metrics", {})

    priority = [
        "cvssMetricV40",
        "cvssMetricV31",
        "cvssMetricV30",
        "cvssMetricV2"
    ]

    for metric_type in priority:
        entries = metrics.get(metric_type, [])

        if entries:
            metric = entries[0].get("cvssData", {})

            return {
                "cvss_version": metric.get("version", ""),
                "cvss_score": metric.get("baseScore"),
                "cvss_severity": (
                    metric.get("baseSeverity")
                    or entries[0].get("baseSeverity", "")
                ),
                "cvss_vector": metric.get("vectorString", "")
            }

    return {
        "cvss_version": "",
        "cvss_score": None,
        "cvss_severity": "",
        "cvss_vector": ""
    }


def extract_cpes(obj):
    found = set()

    if isinstance(obj, dict):
        if obj.get("vulnerable") is True:
            cpe = obj.get("criteria")
            if cpe:
                found.add(cpe)

        for value in obj.values():
            found.update(extract_cpes(value))

    elif isinstance(obj, list):
        for item in obj:
            found.update(extract_cpes(item))

    return sorted(found)


def extract_weaknesses(cve):
    result = set()

    for weakness in cve.get("weaknesses", []):
        for description in weakness.get("description", []):
            value = description.get("value", "")

            if value:
                result.add(value)

    return sorted(result)


def extract_references(cve):
    return sorted({
        item.get("url", "")
        for item in cve.get("references", [])
        if item.get("url")
    })


def process_nvd_file(path, year):
    print(f"\nProcessing NVD {year}: {path.name}")

    with gzip.open(path, "rt", encoding="utf-8") as file:
        data = json.load(file)

    records = []
    product_records = []

    for item in data.get("vulnerabilities", []):
        cve = item.get("cve", {})

        cve_id = cve.get("id", "")
        cvss = get_cvss(cve)

        cpes = extract_cpes(cve.get("configurations", []))
        weaknesses = extract_weaknesses(cve)
        references = extract_references(cve)

        record = {
            "cve_id": cve_id,
            "published": cve.get("published", ""),
            "last_modified": cve.get("lastModified", ""),
            "description": get_english_description(cve),
            **cvss,
            "weaknesses": "; ".join(weaknesses),
            "affected_cpe_count": len(cpes),
            "affected_cpes": "; ".join(cpes),
            "reference_count": len(references),
            "references": "; ".join(references),
            "source_year": year
        }

        records.append(record)

        for cpe in cpes:
            product_records.append({
                "cve_id": cve_id,
                "cpe": cpe,
                "source_year": year
            })

    df = pd.DataFrame(records)
    products = pd.DataFrame(
        product_records,
        columns=["cve_id", "cpe", "source_year"]
    )

    output_file = OUTPUT / f"CSMPA_NVD_CVE_{year}.csv"
    product_file = OUTPUT / f"CSMPA_NVD_CPE_{year}.csv"

    df.to_csv(output_file, index=False, encoding="utf-8-sig")
    products.to_csv(product_file, index=False, encoding="utf-8-sig")

    print("CVE records:", len(df))
    print("Records with CVSS:", df["cvss_score"].notna().sum())
    print("CVE-CPE relationships:", len(products))
    print("Output:", output_file)

    return df, products



def process_nist_assessment_data():
    print("\n" + "=" * 60)
    print("NIST SP 800-53A ASSESSMENT PROCEDURES")
    print("=" * 60)

    csv_path = (
        NIST_DIR / "sp800-53ar5-assessment-procedures.csv"
    )

    xlsx_path = (
        NIST_DIR / "sp800-53ar5-assessment-procedures.xlsx"
    )

    if not csv_path.exists():
        raise FileNotFoundError(csv_path)

    if not xlsx_path.exists():
        raise FileNotFoundError(xlsx_path)

    # Read CSV using Windows-1252 encoding
    df = pd.read_csv(
        csv_path,
        encoding="cp1252"
    )

    print("\nCSV records:", len(df))
    print("CSV columns:")
    print(df.columns.tolist())

    csv_output = (
        OUTPUT / "CSMPA_NIST_800_53A_procedures.csv"
    )

    df.to_csv(
        csv_output,
        index=False,
        encoding="utf-8-sig"
    )

    # Inspect Excel workbook
    excel = pd.ExcelFile(xlsx_path)

    sheet_records = []

    for sheet in excel.sheet_names:
        sheet_df = pd.read_excel(
            xlsx_path,
            sheet_name=sheet
        )

        sheet_records.append({
            "sheet_name": sheet,
            "record_count": len(sheet_df),
            "column_count": len(sheet_df.columns),
            "columns": "; ".join(
                map(str, sheet_df.columns)
            )
        })

        print("\nSheet:", sheet)
        print("Records:", len(sheet_df))
        print("Columns:", sheet_df.columns.tolist())

    pd.DataFrame(sheet_records).to_csv(
        OUTPUT / "CSMPA_NIST_800_53A_sheet_inventory.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nNIST procedures preserved:", csv_output)



def main():
    print("=" * 65)
    print("CSMPA DATA PROCESSING")
    print("=" * 65)

    if not NVD_DIR.exists():
        raise FileNotFoundError(NVD_DIR)

    all_cve = []
    all_products = []

    for year in YEARS:
        path = NVD_DIR / f"nvdcve-2.0-{year}.json.gz"

        if not path.exists():
            raise FileNotFoundError(
                f"Missing NVD file: {path}"
            )

        df, products = process_nvd_file(path, year)

        all_cve.append(df)
        all_products.append(products)

    combined = pd.concat(all_cve, ignore_index=True)
    combined_products = pd.concat(
        all_products,
        ignore_index=True
    )

    combined = combined.drop_duplicates(
        subset=["cve_id"],
        keep="last"
    )

    combined_products = combined_products.drop_duplicates()

    combined.to_csv(
        OUTPUT / "CSMPA_NVD_CVE_2024_2026.csv",
        index=False,
        encoding="utf-8-sig"
    )

    combined_products.to_csv(
        OUTPUT / "CSMPA_NVD_CPE_2024_2026.csv",
        index=False,
        encoding="utf-8-sig"
    )

    process_nist_assessment_data()

    print("\n" + "=" * 65)
    print("PROCESSING SUMMARY")
    print("=" * 65)

    print("Unique CVEs:", len(combined))
    print("CVE records with CVSS:", combined["cvss_score"].notna().sum())
    print("CVE-CPE relationships:", len(combined_products))

    print("\nCVSS severity distribution:")
    print(
        combined["cvss_severity"]
        .replace("", "NOT_REPORTED")
        .value_counts()
        .to_string()
    )

    print("\nOUTPUT DIRECTORY:", OUTPUT)
    print("PROCESSING COMPLETED")


if __name__ == "__main__":
    main()

