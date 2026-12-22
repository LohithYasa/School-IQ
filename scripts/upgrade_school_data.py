#!/usr/bin/env python3
"""Enrich existing student records with school demo fields and update AWS."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.school_data import load_existing_source, enrich_records, migrate_to_dynamodb, save_csv_to_s3

def main():
    source, origin = load_existing_source()
    print(f"Loaded existing source: {origin} ({len(source)} rows)")
    school = enrich_records(source)
    os.makedirs("data", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    school.to_csv("data/school_students.csv", index=False)
    school.to_csv("reports/school_students.csv", index=False)
    print("Created school dataset:", len(school), "students")
    print("NOTE: subject marks and parent phone values are synthetic demo values.")
    try:
        count = migrate_to_dynamodb(school)
        print(f"Updated {count} existing DynamoDB student items.")
        save_csv_to_s3(school, "processed-data/school_students.csv")
        print("Uploaded processed-data/school_students.csv to S3.")
    except Exception as exc:
        print("AWS migration failed:", exc)
        print("Local CSVs remain available for dashboard preview.")
        raise
if __name__ == "__main__": main()
