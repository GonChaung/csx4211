"""Lab 4, step 10: copy every review out of DynamoDB (a full extraction) into reviews_export.jsonl.

Run it in CloudShell from the csx4211 folder:
    python3 labs/week04/export_reviews.py
The file has one review per line (JSON Lines), ready for DuckDB.
"""
import json
import sys
from decimal import Decimal
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

TABLE = "csx-eats-reviews"
OUT = Path("reviews_export.jsonl")


def plain(value):
    """DynamoDB gives numbers back as Decimal; make them normal numbers again."""
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    if isinstance(value, list):
        return [plain(v) for v in value]
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    return value


table = boto3.resource("dynamodb").Table(TABLE)
items, pages, args = [], 0, {}
try:
    while True:  # Scan reads the whole table, one page (up to 1 MB) at a time
        page = table.scan(**args)
        pages += 1
        items += page["Items"]
        if "LastEvaluatedKey" not in page:
            break
        args["ExclusiveStartKey"] = page["LastEvaluatedKey"]
except ClientError as err:
    print(f"[export_reviews] {err.response['Error']['Code']}: {err.response['Error']['Message']}")
    sys.exit(1)

items.sort(key=lambda item: item["review_id"])
with OUT.open("w", encoding="utf-8") as f:
    for item in items:
        f.write(json.dumps(plain(item), ensure_ascii=False) + "\n")
print(f"[export_reviews] {len(items)} reviews, {pages} page(s) -> {OUT}")
