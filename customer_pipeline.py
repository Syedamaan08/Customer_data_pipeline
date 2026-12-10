import csv
import json
import re
import hashlib
from pathlib import Path

# Project directory
BASE_DIR = Path("D:/outside").resolve()

# Output directory
ROOT = BASE_DIR / 'customer_data'
ROOT.mkdir(exist_ok=True)

# Customer ID pattern: C followed by 3 digits
CID_PATTERN = re.compile(r'C[0-9]{3}')


def process_customer_csv(input_path):

    # Get input file path
    input_file = Path(input_path)

    if not input_file.is_absolute():
        input_file = BASE_DIR / input_file

    input_file = input_file.resolve()

    # Security check: prevent path traversal
    try:
        input_file.relative_to(BASE_DIR)
    except ValueError:
        raise ValueError("Path traversal detected!")

    # Check whether file exists
    if not input_file.exists():
        raise FileNotFoundError(
            f"Input dataset not found: {input_path}"
        )

    # Read and validate customer records
    valid_records = []

    with input_file.open('r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            cid = row.get('customer_id', '').strip().upper()

            if CID_PATTERN.fullmatch(cid):
                valid_records.append(row)

    # Create clean CSV file
    out_file = ROOT / 'clean_customers.csv'

    with out_file.open('w', newline='', encoding='utf-8') as f:

        if valid_records:
            writer = csv.DictWriter(
                f,
                fieldnames=valid_records[0].keys()
            )

            writer.writeheader()
            writer.writerows(valid_records)

    # Generate SHA-256 hash
    sha256 = hashlib.sha256(
        out_file.read_bytes()
    ).hexdigest()

    print(
        f'[SUCCESS] Processed {len(valid_records)} valid records '
        f'| SHA-256: {sha256[:16]}...'
    )

    return sha256


# Main program
process_customer_csv('file.csv')

try:
    process_customer_csv('../outside/file.csv')
except ValueError as e:
    print(f"Accès refusé : {e}")
