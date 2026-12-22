"""School IQ data migration and enrichment utilities.

IMPORTANT: the seven subject scores and parent contact numbers generated here
are DEMONSTRATION values, not observed school records. Existing overall score,
attendance and trajectory indicators are preserved where available.
"""
from __future__ import annotations
import io, os, hashlib
from decimal import Decimal
import numpy as np
import pandas as pd
import boto3
from botocore.exceptions import ClientError

SUBJECTS = ["Mathematics", "Physics", "Hindi", "English", "Chemistry", "Social Studies", "Science"]
REGION = os.getenv("AWS_REGION", "ap-south-1")
BUCKET = os.getenv("S3_BUCKET", "academic-analytics-lohith-unique")
TABLE = os.getenv("DYNAMODB_TABLE", "AcademicStudentAnalytics")

def _seed(student_id: str) -> int:
    return int(hashlib.sha256(student_id.encode("utf-8")).hexdigest()[:8], 16)

def _num(row, names, default):
    for n in names:
        if n in row and pd.notna(row[n]):
            try: return float(row[n])
            except (TypeError, ValueError): pass
    return float(default)

def _tier(score, attendance, declining, lowest_subject):
    # Transparent screening rule; faculty must review before action.
    flags = int(score < 50) + int(attendance < 75) + int(declining) + int(lowest_subject < 40)
    if score < 40 or flags >= 3: return "High"
    if score < 70 or flags >= 1: return "Medium"
    return "Low"

def enrich_records(source: pd.DataFrame) -> pd.DataFrame:
    if source.empty: raise ValueError("The source dataset is empty.")
    if "student_id" not in source.columns:
        raise ValueError("Source data must contain student_id.")
    src = source.copy()
    src = src.drop_duplicates("student_id", keep="last")
    rows = []
    for idx, r in src.reset_index(drop=True).iterrows():
        sid = str(r["student_id"])
        rng = np.random.default_rng(_seed(sid))
        overall = float(np.clip(_num(r, ["average_score","latest_score","assessment_percentage"], 65), 0, 100))
        attendance = float(np.clip(_num(r, ["average_attendance","attendance_percentage"], 85), 0, 100))
        trajectory = str(r.get("overall_trajectory", "Stable"))
        # Synthetic subject estimates are centred around the preserved overall score.
        offsets = rng.normal(0, 11, len(SUBJECTS))
        subject_scores = np.clip(overall + offsets, 15, 99).round(2)
        # Keep the mean close to the existing overall score.
        subject_scores = np.clip(subject_scores + (overall - subject_scores.mean()), 15, 99).round(2)
        grade = 6 + (_seed(sid) % 5)
        section = ["A","B","C"][(_seed(sid) // 11) % 3]
        student_name = f"Student {sid[-3:]}" if len(sid) >= 3 else f"Student {idx+1:03d}"
        # Reserved fictional Indian-style 10-digit demo numbers; never use for real outreach.
        phone = str(9000000000 + (_seed(sid) % 99999999)).zfill(10)
        lowest = float(subject_scores.min())
        tier = _tier(overall, attendance, trajectory.lower() == "declining", lowest)
        row = {
            "student_id": sid, "student_name": student_name,
            "class_grade": int(grade), "section": section,
            "parent_phone": phone, "phone_is_synthetic": True,
            "average_score": round(overall,2), "average_attendance": round(attendance,2),
            "overall_trajectory": trajectory, "support_need_tier": tier,
            "recommended_action": ("Priority faculty review" if tier=="High" else
                                   "Subject support and follow-up" if tier=="Medium" else
                                   "Routine academic monitoring"),
            "classification_explanation": "School screening indicators; faculty validation required.",
            "subject_score_origin": "SYNTHETIC_DEMO_ESTIMATE",
        }
        for subject, score in zip(SUBJECTS, subject_scores):
            col = subject.lower().replace(" ","_")
            row[f"{col}_score"] = float(score)
        row["lowest_subject"] = min(SUBJECTS, key=lambda s: row[f"{s.lower().replace(' ','_')}_score"])
        row["highest_subject"] = max(SUBJECTS, key=lambda s: row[f"{s.lower().replace(' ','_')}_score"])
        # Monthly attendance and exam marks are synthetic demonstration extensions.
        for month_i, month in enumerate(["Term 1","Term 2","Term 3"]):
            row[f"attendance_{month_i+1}"] = round(float(np.clip(attendance + rng.normal(0,5), 35,100)),2)
        for exam_i, exam in enumerate(["Unit Test","Mid Term","Final Exam"]):
            for subject in SUBJECTS:
                col = subject.lower().replace(" ","_")
                row[f"{exam.lower().replace(' ','_')}_{col}"] = round(float(np.clip(row[f"{col}_score"] + rng.normal(0,5), 0,100)),2)
        rows.append(row)
    return pd.DataFrame(rows)

def load_existing_source() -> tuple[pd.DataFrame, str]:
    """Load existing analytics from local reports or S3, then raw CSV fallback."""
    candidates = [
        "reports/student_analytics.csv",
        "processed-data/student_analytics.csv",
        "data/student_performance.csv",
        "raw-data/student_performance.csv",
    ]
    for path in candidates:
        if os.path.isfile(path):
            df = pd.read_csv(path)
            if "student_id" in df.columns:
                if path.endswith("student_performance.csv") and "month" in df.columns:
                    # Aggregate the existing six-month history per student.
                    agg = {}
                    for c in ["attendance_percentage","assessment_percentage","engagement_percentage"]:
                        if c in df.columns: agg[c] = "mean"
                    if "assessment_percentage" in df.columns:
                        agg["assessment_percentage"] = "mean"
                    out = df.groupby("student_id", as_index=False).agg(agg)
                    if "attendance_percentage" in out: out = out.rename(columns={"attendance_percentage":"average_attendance"})
                    if "assessment_percentage" in out: out = out.rename(columns={"assessment_percentage":"average_score"})
                    return out, path
                return df, path
    s3 = boto3.client("s3", region_name=REGION)
    for key in ["processed-data/student_analytics.csv","reports/student_analytics.csv","raw-data/student_performance.csv"]:
        try:
            obj = s3.get_object(Bucket=BUCKET, Key=key)
            df = pd.read_csv(io.BytesIO(obj["Body"].read()))
            if "student_id" in df.columns:
                if key.endswith("student_performance.csv") and "month" in df.columns:
                    agg = {}
                    if "attendance_percentage" in df: agg["attendance_percentage"] = "mean"
                    if "assessment_percentage" in df: agg["assessment_percentage"] = "mean"
                    out = df.groupby("student_id",as_index=False).agg(agg)
                    out = out.rename(columns={"attendance_percentage":"average_attendance","assessment_percentage":"average_score"})
                    return out, f"s3://{BUCKET}/{key}"
                return df, f"s3://{BUCKET}/{key}"
        except ClientError:
            continue
    raise FileNotFoundError("Could not find the existing student analytics CSV locally or in S3.")

def migrate_to_dynamodb(df: pd.DataFrame) -> int:
    """Upsert enriched attributes without deleting existing DynamoDB attributes."""
    table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE)
    count = 0
    for _, row in df.iterrows():
        item = {}
        for k,v in row.to_dict().items():
            if pd.isna(v): continue
            if isinstance(v, (np.integer, int)): item[k] = int(v)
            elif isinstance(v, (np.floating, float)): item[k] = Decimal(str(round(float(v),2)))
            elif isinstance(v, bool): item[k] = v
            else: item[k] = str(v)
        sid = str(item["student_id"])
        # Existing aggregate fields are preserved as well as the school attributes.
        update_fields = {k:v for k,v in item.items() if k != "student_id"}
        expr_names, expr_values, sets = {}, {}, []
        for i,(k,v) in enumerate(update_fields.items()):
            nk, vk = f"#n{i}", f":v{i}"
            expr_names[nk] = k; expr_values[vk] = v; sets.append(f"{nk} = {vk}")
        table.update_item(
            Key={"student_id": sid},
            UpdateExpression="SET " + ", ".join(sets),
            ExpressionAttributeNames=expr_names,
            ExpressionAttributeValues=expr_values,
        )
        count += 1
    return count

def save_csv_to_s3(df: pd.DataFrame, key: str) -> None:
    body = df.to_csv(index=False).encode("utf-8")
    boto3.client("s3", region_name=REGION).put_object(
        Bucket=BUCKET, Key=key, Body=body, ContentType="text/csv"
    )
