
from pathlib import Path
import csv
import math

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"

TABLES.mkdir(parents=True, exist_ok=True)

# All risks and impact ratings use decimal fractions.
# Example: 20 percent = 0.20
# Maturity uses the original 0-5 scale.

def numbers(values):
    values = list(values)

    if not values:
        raise ValueError("Empty assessment input")

    result = []

    for value in values:
        if value is None or str(value).strip() == "":
            raise ValueError("Missing assessment value")

        number = float(value)

        if not math.isfinite(number):
            raise ValueError("Invalid assessment value")

        if number < 0:
            raise ValueError("Negative assessment value")

        result.append(number)

    return result


def paired(values, weights):
    values = numbers(values)
    weights = numbers(weights)

    if len(values) != len(weights):
        raise ValueError("Input length mismatch")

    return values, weights


def fraction_values(values):
    values = numbers(values)

    if any(value > 1 for value in values):
        raise ValueError("Expected decimal fractions between 0 and 1")

    return values


def weighted_average(values, weights):
    values, weights = paired(values, weights)

    denominator = sum(weights)

    if denominator <= 0:
        raise ValueError("Total weight must be positive")

    return sum(
        value * weight
        for value, weight in zip(values, weights)
    ) / denominator


# ==================================================
# 1. OVERALL MATURITY
# Supplementary User Guide, page 15
# ==================================================

def calculate_maturity(pm, pw):
    pm = numbers(pm)

    if any(value > 5 or not value.is_integer() for value in pm):
        raise ValueError("PM must be an integer from 0 to 5")

    return weighted_average(pm, pw)


# ==================================================
# 2. MATURITY RISK ADJUSTMENT
# Appendix, Table 1
# ==================================================

DR_FACTORS = {
    1: 2.00,
    2: 1.50,
    3: 1.00,
    4: 0.75,
    5: 0.50
}


def calculate_dr(maturity_level):
    level = numbers([maturity_level])[0]

    if level not in DR_FACTORS:
        raise ValueError(
            "No exact DR factor for this maturity level. "
            "An assessor-approved classification is required."
        )

    return DR_FACTORS[level]


# ==================================================
# 3. TECHNOLOGY ATTRIBUTE RISK
# ==================================================

def calculate_technology_attribute_risk(br, dr, rr):
    br = fraction_values([br])[0]
    rr = fraction_values([rr])[0]
    dr = numbers([dr])[0]

    if dr not in DR_FACTORS.values():
        raise ValueError("Unsupported DR factor")

    return br * dr * rr


# ==================================================
# 4. TECHNOLOGY RISK
# Supplementary User Guide, page 16
# ==================================================

def calculate_technology_risk(br_values, dr, rr_values):
    br_values, rr_values = paired(br_values, rr_values)

    return sum(
        calculate_technology_attribute_risk(br, dr, rr)
        for br, rr in zip(br_values, rr_values)
    )


# ==================================================
# 5. SERVICE RISK
# ==================================================

def calculate_service_risk(tr_values, dt_values):
    tr_values, dt_values = paired(tr_values, dt_values)
    dt_values = fraction_values(dt_values)

    return sum(
        tr * dt
        for tr, dt in zip(tr_values, dt_values)
    )


# ==================================================
# 6. DIVISION RISK
# ==================================================

def calculate_division_risk(sr_values):
    sr_values = numbers(sr_values)

    return sum(sr_values) / len(sr_values)


# ==================================================
# 7. ATTRIBUTE RISK
# ==================================================

def calculate_attribute_risk(
    technology_attribute_risks,
    risk_override=None
):
    if risk_override is not None:
        return fraction_values([risk_override])[0]

    values = numbers(technology_attribute_risks)

    return sum(values) / len(values)


# ==================================================
# 8. CONTROL EFFECTIVENESS
# Supplementary User Guide, page 17
# ==================================================

def calculate_control_effectiveness(ar_values, ir_values):
    ar_values, ir_values = paired(ar_values, ir_values)
    ir_values = fraction_values(ir_values)

    risk = sum(
        ar * ir
        for ar, ir in zip(ar_values, ir_values)
    )

    # Preserve the original formula.
    # Do not silently clamp results.
    return 1.0 - risk


# ==================================================
# 9. OVERALL EFFECTIVENESS
# ==================================================

def calculate_overall_effectiveness(ce_values, cw_values):
    ce_values = fraction_values(ce_values)

    return weighted_average(ce_values, cw_values)


# ==================================================
# 10. POTENTIAL COST DUE TO CYBER RISK
# ==================================================

def calculate_cyber_risk_cost(sr, sv, bv):
    sr, sv, bv = numbers([sr, sv, bv])

    return sr * (sv + bv)


# ==================================================
# 11. FORMULA VERIFICATION
# Synthetic unit tests only.
# These are NOT empirical research results.
# ==================================================

tests = []


def verify(name, function, args, expected):
    actual = function(*args)

    passed = math.isclose(
        actual,
        expected,
        rel_tol=1e-9,
        abs_tol=1e-9
    )

    tests.append({
        "test_name": name,
        "expected": expected,
        "actual": round(actual, 10),
        "status": "PASS" if passed else "FAIL",
        "data_type": "SYNTHETIC_UNIT_TEST"
    })


def verify_rejection(name, function, args):
    try:
        function(*args)
        passed = False
    except ValueError:
        passed = True

    tests.append({
        "test_name": name,
        "expected": "ValueError",
        "actual": "ValueError" if passed else "Accepted invalid input",
        "status": "PASS" if passed else "FAIL",
        "data_type": "SYNTHETIC_UNIT_TEST"
    })


def main():
    print("=" * 65)
    print("CSMPA FORMULA ENGINE VERIFICATION")
    print("=" * 65)

    verify(
        "Overall Maturity",
        calculate_maturity,
        ([2, 4], [1, 1]),
        3.0
    )

    for level, expected in DR_FACTORS.items():
        verify(
            f"DR Level {level}",
            calculate_dr,
            (level,),
            expected
        )

    verify(
        "Technology Attribute Risk",
        calculate_technology_attribute_risk,
        (0.20, 1.5, 0.50),
        0.15
    )

    verify(
        "Technology Risk",
        calculate_technology_risk,
        ([0.20, 0.10], 1.0, [0.50, 0.50]),
        0.15
    )

    verify(
        "Service Risk",
        calculate_service_risk,
        ([0.20, 0.10], [0.50, 0.40]),
        0.14
    )

    verify(
        "Division Risk",
        calculate_division_risk,
        ([0.20, 0.40],),
        0.30
    )

    verify(
        "Attribute Risk",
        calculate_attribute_risk,
        ([0.10, 0.30],),
        0.20
    )

    verify(
        "Attribute Risk Override",
        calculate_attribute_risk,
        ([0.10, 0.30], 0.40),
        0.40
    )

    verify(
        "Control Effectiveness",
        calculate_control_effectiveness,
        ([0.10, 0.20], [0.20, 0.40]),
        0.90
    )

    verify(
        "Overall Effectiveness",
        calculate_overall_effectiveness,
        ([0.80, 1.0], [1, 3]),
        0.95
    )

    verify(
        "Potential Cyber Risk Cost",
        calculate_cyber_risk_cost,
        (0.20, 100000, 50000),
        30000
    )

    verify_rejection(
        "Reject Missing Maturity",
        calculate_maturity,
        ([None, 3], [1, 1])
    )

    verify_rejection(
        "Reject Zero Total Weight",
        calculate_maturity,
        ([2, 3], [0, 0])
    )

    verify_rejection(
        "Reject Undefined DR Level 0",
        calculate_dr,
        (0,)
    )

    verify_rejection(
        "Reject Undefined Fractional DR Level",
        calculate_dr,
        (3.5,)
    )

    verify_rejection(
        "Reject Missing BR",
        calculate_technology_attribute_risk,
        (None, 1.0, 0.5)
    )

    verify_rejection(
        "Reject Empty Service Risk",
        calculate_division_risk,
        ([],)
    )

    verify_rejection(
        "Reject Missing Control Impact",
        calculate_control_effectiveness,
        ([0.1], [None])
    )

    verify_rejection(
        "Reject Mismatched Input Lengths",
        calculate_service_risk,
        ([0.1, 0.2], [0.5])
    )

    output = TABLES / "Table_44_CSMPA_Formula_Verification.csv"

    with output.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "test_name",
                "expected",
                "actual",
                "status",
                "data_type"
            ]
        )

        writer.writeheader()
        writer.writerows(tests)

    for test in tests:
        print(
            f"{test['test_name']:<45}"
            f"{test['status']}"
        )

    passed = sum(
        test["status"] == "PASS"
        for test in tests
    )

    failed = len(tests) - passed

    print("\n" + "=" * 65)
    print("VERIFICATION SUMMARY")
    print("=" * 65)

    print("Total tests:", len(tests))
    print("Passed:", passed)
    print("Failed:", failed)

    print("\nOUTPUT:")
    print(output)

    print("\nIMPORTANT:")
    print("Synthetic unit tests only.")
    print("Not original organizational assessment data.")
    print("No empirical assessment scores fabricated.")

    if failed:
        raise SystemExit(1)

    print("\nCSMPA FORMULA VERIFICATION PASSED")


if __name__ == "__main__":
    main()

