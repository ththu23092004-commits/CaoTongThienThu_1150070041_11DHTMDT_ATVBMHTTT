
from pathlib import Path
from difflib import SequenceMatcher
import re
import pandas as pd

BASE = Path(".")
ENTERPRISE = BASE / "data/raw/enterprise/enterprise-application-inventory.csv"
PRODUCTS = BASE / "results/tables/Table_14_Technology_Product_Risk_Evidence.csv"

OUT = BASE / "results/tables"
OUT.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("ENTERPRISE APPLICATION - NVD TECHNOLOGY CANDIDATE MATCHING")
print("=" * 70)

# ---------------------------------------------------------
# 1. VALIDATE INPUTS
# ---------------------------------------------------------

for path in [ENTERPRISE, PRODUCTS]:
    if not path.exists():
        raise FileNotFoundError(f"Missing input file: {path}")

apps = pd.read_csv(ENTERPRISE, dtype=str).fillna("")
tech = pd.read_csv(PRODUCTS).fillna("")

required_apps = [
    "Application Name",
    "Vendor",
    "Description",
    "Responsible Department",
    "Reporting Year"
]

required_tech = [
    "vendor",
    "product",
    "cpe_type",
    "unique_cves",
    "cpe_records"
]

for col in required_apps:
    if col not in apps.columns:
        raise ValueError(f"Enterprise missing column: {col}")

for col in required_tech:
    if col not in tech.columns:
        raise ValueError(f"Technology table missing column: {col}")

# ---------------------------------------------------------
# 2. NORMALIZATION
# ---------------------------------------------------------

STOPWORDS = {
    "the", "and", "for", "with", "from",
    "system", "application", "software",
    "service", "services", "management",
    "platform", "solution", "online",
    "app", "web", "mobile"
}

def normalize(value):
    value = str(value).lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())

def tokens(value):
    return {
        word for word in normalize(value).split()
        if len(word) >= 4 and word not in STOPWORDS
    }

def similarity(a, b):
    return SequenceMatcher(
        None, normalize(a), normalize(b)
    ).ratio()

def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)

# ---------------------------------------------------------
# 3. PREPARE UNIQUE APPLICATIONS
# ---------------------------------------------------------

apps["Application Name"] = apps["Application Name"].str.strip()
apps["Vendor"] = apps["Vendor"].str.strip()

unique_apps = (
    apps.groupby(
        ["Application Name", "Vendor"],
        dropna=False
    )
    .agg(
        reporting_years=(
            "Reporting Year",
            lambda x: ";".join(sorted(set(x)))
        ),
        departments=(
            "Responsible Department",
            lambda x: ";".join(sorted(set(x)))
        ),
        description=(
            "Description",
            lambda x: " | ".join(
                sorted(set(v for v in x if v))
            )
        ),
        source_records=("Application Name", "size")
    )
    .reset_index()
)

# ---------------------------------------------------------
# 4. PREPARE TECHNOLOGY PRODUCTS
# ---------------------------------------------------------

tech = tech.drop_duplicates(
    subset=["vendor", "product", "cpe_type"]
).copy()

tech["vendor"] = tech["vendor"].astype(str)
tech["product"] = tech["product"].astype(str)

tech_records = tech.to_dict("records")

# ---------------------------------------------------------
# 5. GENERATE CANDIDATES
# ---------------------------------------------------------

candidates = []
matched_apps = set()

for _, app in unique_apps.iterrows():

    app_name = app["Application Name"]
    app_vendor = app["Vendor"]
    app_description = app["description"]

    app_name_tokens = tokens(app_name)
    description_tokens = tokens(app_description)
    app_vendor_norm = normalize(app_vendor)

    for product in tech_records:

        vendor = str(product["vendor"])
        product_name = str(product["product"])

        vendor_norm = normalize(vendor)

        product_tokens = tokens(product_name)

        name_overlap = jaccard(
            app_name_tokens,
            product_tokens
        )

        description_overlap = jaccard(
            description_tokens,
            product_tokens
        )

        name_similarity = similarity(
            app_name, product_name
        )

        vendor_exact = (
            bool(app_vendor_norm)
            and app_vendor_norm == vendor_norm
            and app_vendor_norm not in {
                "custom in house",
                "in house",
                "unknown",
                "none"
            }
        )

        # Product name must have some independent evidence.
        # Vendor-only matching is not enough to establish a link.
        name_evidence = (
            name_overlap >= 0.20
            or name_similarity >= 0.65
            or description_overlap >= 0.20
        )

        if not name_evidence:
            continue

        score = (
            0.45 * name_overlap
            + 0.25 * description_overlap
            + 0.20 * name_similarity
            + 0.10 * float(vendor_exact)
        )

        if vendor_exact:
            match_basis = "EXACT_VENDOR_AND_NAME_EVIDENCE"
        elif name_overlap > 0:
            match_basis = "APPLICATION_PRODUCT_NAME_OVERLAP"
        else:
            match_basis = "DESCRIPTION_PRODUCT_NAME_OVERLAP"

        if score >= 0.65 and vendor_exact:
            status = "HIGH_PRIORITY_REVIEW"
        elif score >= 0.35:
            status = "MEDIUM_PRIORITY_REVIEW"
        else:
            status = "LOW_PRIORITY_REVIEW"

        candidates.append({
            "application_name": app_name,
            "application_vendor": app_vendor,
            "reporting_years": app["reporting_years"],
            "departments": app["departments"],
            "technology_vendor": vendor,
            "technology_product": product_name,
            "cpe_type": product["cpe_type"],
            "unique_cves": product["unique_cves"],
            "cpe_records": product["cpe_records"],
            "name_token_overlap": round(name_overlap, 4),
            "description_token_overlap": round(
                description_overlap, 4
            ),
            "name_similarity": round(
                name_similarity, 4
            ),
            "vendor_exact": vendor_exact,
            "candidate_score": round(score, 4),
            "match_basis": match_basis,
            "review_status": status,
            "relationship_confirmed": False,
            "source": "Enterprise Inventory + NVD CPE"
        })

        matched_apps.add(app_name)

# ---------------------------------------------------------
# 6. EXPORT CANDIDATES
# ---------------------------------------------------------

result = pd.DataFrame(candidates)

if not result.empty:
    result = result.sort_values(
        ["application_name", "candidate_score"],
        ascending=[True, False]
    )

candidate_path = OUT / "Table_55_Enterprise_Technology_Candidates.csv"

result.to_csv(
    candidate_path,
    index=False,
    encoding="utf-8-sig"
)

# ---------------------------------------------------------
# 7. EXPORT UNMATCHED APPLICATIONS
# ---------------------------------------------------------

unmatched = unique_apps[
    ~unique_apps["Application Name"].isin(matched_apps)
].copy()

unmatched_path = OUT / "Table_56_Enterprise_Unmatched_Applications.csv"

unmatched.to_csv(
    unmatched_path,
    index=False,
    encoding="utf-8-sig"
)

# ---------------------------------------------------------
# 8. SUMMARY
# ---------------------------------------------------------

print("\nSOURCE VALIDATION")
print("Enterprise records:", len(apps))
print("Unique application-vendor pairs:", len(unique_apps))
print("Unique NVD technology products:", len(tech))

print("\nMATCHING RESULTS")
print("Candidate relationships:", len(result))
print("Applications with candidates:", len(matched_apps))
print("Applications without candidates:", len(unmatched))

if not result.empty:
    print("\nREVIEW PRIORITY")
    print(result["review_status"].value_counts().to_string())

    print("\nTOP 20 CANDIDATES")
    print(
        result[
            [
                "application_name",
                "technology_vendor",
                "technology_product",
                "candidate_score",
                "review_status"
            ]
        ].head(20).to_string(index=False)
    )

print("\nOUTPUT FILES")
print(candidate_path)
print(unmatched_path)

print("\nIMPORTANT")
print("All relationships are candidates only.")
print("No application-technology links were confirmed.")
print("No technology deployment was fabricated.")

print("\nENTERPRISE TECHNOLOGY MATCHING COMPLETED")

