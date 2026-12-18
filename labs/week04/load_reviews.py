"""Lab 4, step 4: put the 300 CSX Eats reviews into the DynamoDB table csx-eats-reviews.

Run it in CloudShell from the csx4211 folder:
    python3 labs/week04/load_reviews.py
"""
import json
import sys
from decimal import Decimal
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

TABLE = "csx-eats-reviews"
reviews = json.loads((Path(__file__).resolve().parent / "reviews.json").read_text(encoding="utf-8"),
                     parse_float=Decimal)

try:
    table = boto3.resource("dynamodb").Table(TABLE)
    with table.batch_writer() as batch:  # sends the reviews 25 at a time
        for review in reviews:
            batch.put_item(Item=review)
except ClientError as err:
    print(f"[load_reviews] {err.response['Error']['Code']}: {err.response['Error']['Message']}")
    print(f"[load_reviews] Is the table {TABLE} there and Active? Do step 2, then run this again.")
    sys.exit(1)

print(f"[load_reviews] put {len(reviews)} reviews into {TABLE}")
