import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
INPUT = BASE / "data" / "original" / "practice-data.csv"
OUTPUT = BASE / "validation" / "validation-results.csv"

EXPECTED_HEADERS = [
    "event_id", "asset", "service",
    "severity", "event_type", "decision"
]

VALID_SEVERITIES = {"low", "medium", "high"}
VALID_DECISIONS = {"allow", "deny", "review"}


def validate_file(path):
    if not path.exists() or path.stat().st_size == 0:
        raise ValueError("Input file is missing or empty.")

    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != EXPECTED_HEADERS:
            raise ValueError("Invalid CSV headers.")

        rows = list(reader)

    if not rows:
        raise ValueError("Input file contains no records.")

    for row in rows:
        if any(not row[field] for field in EXPECTED_HEADERS):
            raise ValueError("Missing or empty field.")

        if row["severity"] not in VALID_SEVERITIES:
            raise ValueError("Invalid severity value.")

        if row["decision"] not in VALID_DECISIONS:
            raise ValueError("Invalid decision value.")

    return len(rows)


results = []

# T01: Normal input
try:
    count = validate_file(INPUT)
    results.append([
        "T01", "Normal input",
        "24 records processed successfully",
        f"{count} records processed successfully",
        "PASS" if count == 24 else "FAIL",
        "evidence/validation/T01-normal-input.txt"
    ])
except Exception as error:
    results.append([
        "T01", "Normal input", "24 records processed successfully",
        str(error), "FAIL",
        "evidence/validation/T01-normal-input.txt"
    ])

# T02: Empty input
empty_file = BASE / "data" / "processed" / "empty-test.csv"
empty_file.write_text("", encoding="utf-8")

try:
    validate_file(empty_file)
    observed = "Empty input was accepted."
    status = "FAIL"
except ValueError as error:
    observed = str(error)
    status = "PASS" if observed == "Input file is missing or empty." else "FAIL"

results.append([
    "T02", "Missing or empty input",
    "Input rejected with an empty-file error",
    observed, status,
    "evidence/validation/T02-empty-input.txt"
])

empty_file.unlink(missing_ok=True)

# T03: Invalid severity
invalid_file = BASE / "data" / "processed" / "invalid-test.csv"

with invalid_file.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=EXPECTED_HEADERS)
    writer.writeheader()
    writer.writerow({
        "event_id": "TEST-001",
        "asset": "LAB-01",
        "service": "Installation",
        "severity": "urgent",
        "event_type": "login",
        "decision": "review"
    })

try:
    validate_file(invalid_file)
    observed = "Invalid severity was accepted."
    status = "FAIL"
except ValueError as error:
    observed = str(error)
    status = "PASS" if observed == "Invalid severity value." else "FAIL"

results.append([
    "T03", "Constraint violation",
    "Invalid severity rejected",
    observed, status,
    "evidence/validation/T03-invalid-severity.txt"
])

invalid_file.unlink(missing_ok=True)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow([
        "test_id", "test_case", "expected",
        "observed", "pass_fail", "evidence"
    ])
    writer.writerows(results)

print("SWYNEX TASK 4 - VALIDATION RESULTS")
print("----------------------------------")

for result in results:
    print(f"{result[0]}: {result[4]} - {result[3]}")

print("----------------------------------")
print(f"Results saved to: {OUTPUT}")