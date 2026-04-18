import csv
from datetime import date

from config import APPLICATION_FILE, DATA_FILE, PROFILE_FILE, TRACKER_FILE


def determine_eligibility(marks: float, family_income: float) -> tuple[str, str]:
    if marks >= 75 and family_income <= 250000:
        return "Eligible", "Student meets the default scholarship criteria."
    if marks >= 60 and family_income <= 500000:
        return "Review Required", "Student is close to the criteria and should be reviewed."
    return "Not Eligible", "Student does not meet the default scholarship criteria."


def _load_csv_rows(path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def _save_csv_rows(path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def save_submission(record: dict) -> None:
    rows = load_submissions()
    rows.append(record)
    _save_csv_rows(DATA_FILE, rows)


def load_submissions() -> list[dict]:
    return _load_csv_rows(DATA_FILE)


def delete_submission(row_index: int) -> None:
    rows = load_submissions()
    if 0 <= row_index < len(rows):
        del rows[row_index]
    _save_csv_rows(DATA_FILE, rows)


def update_submission(row_index: int, updated_record: dict) -> None:
    rows = load_submissions()
    if 0 <= row_index < len(rows):
        rows[row_index] = updated_record
    _save_csv_rows(DATA_FILE, rows)


def save_profiles(profiles: list[dict]) -> None:
    _save_csv_rows(PROFILE_FILE, profiles)


def load_profiles() -> list[dict]:
    return _load_csv_rows(PROFILE_FILE)


def save_tracker_items(items: list[dict]) -> None:
    _save_csv_rows(TRACKER_FILE, items)


def load_tracker_items() -> list[dict]:
    return _load_csv_rows(TRACKER_FILE)


def estimate_scholarship_amount(marks: float, family_income: float) -> int:
    if marks >= 90 and family_income <= 250000:
        return 120000
    if marks >= 80 and family_income <= 400000:
        return 90000
    if marks >= 70 and family_income <= 600000:
        return 60000
    if marks >= 60:
        return 35000
    return 20000


def load_applications() -> list[dict]:
    return _load_csv_rows(APPLICATION_FILE)


def save_application(record: dict) -> None:
    rows = load_applications()
    rows.append(record)
    _save_csv_rows(APPLICATION_FILE, rows)


def update_application(row_index: int, updated_record: dict) -> None:
    rows = load_applications()
    if 0 <= row_index < len(rows):
        rows[row_index] = updated_record
    _save_csv_rows(APPLICATION_FILE, rows)


def update_application_status(row_index: int, status: str) -> None:
    rows = load_applications()
    if 0 <= row_index < len(rows):
        rows[row_index]["status"] = status
        if status == "Under Review":
            rows[row_index]["review_note"] = "Application is under officer review."
        elif status == "Approved":
            rows[row_index]["review_note"] = "Approved by portal officer."
            rows[row_index]["payment_status"] = "Pending Disbursement"
            rows[row_index]["payment_reference"] = rows[row_index].get("payment_reference", "")
        elif status == "Rejected":
            rows[row_index]["review_note"] = "Rejected during document review."
            rows[row_index]["payment_status"] = "Not Applicable"
    _save_csv_rows(APPLICATION_FILE, rows)


def update_payment_status(row_index: int, payment_status: str, payment_reference: str = "") -> None:
    rows = load_applications()
    if 0 <= row_index < len(rows):
        rows[row_index]["payment_status"] = payment_status
        rows[row_index]["payment_reference"] = payment_reference.strip()
        if payment_status == "Disbursed":
            rows[row_index]["review_note"] = "Scholarship amount disbursed successfully."
    _save_csv_rows(APPLICATION_FILE, rows)


def build_application_record(form_data: dict, scholarship: dict) -> dict:
    estimated_amount = estimate_scholarship_amount(float(form_data["marks"]), float(form_data["income"]))
    today_iso = date.today().isoformat()
    return {
        "application_id": f"APP-{scholarship['scholarship_id']}-{today_iso.replace('-', '')}-{form_data['aadhaar'][-4:]}",
        "name": form_data["name"],
        "aadhaar": form_data["aadhaar"],
        "income": f"{float(form_data['income']):.2f}",
        "marks": f"{float(form_data['marks']):.2f}",
        "course": form_data["course"],
        "bank_name": form_data["bank_name"],
        "bank_account": form_data["bank_account"],
        "ifsc_code": form_data["ifsc_code"],
        "mobile_number": form_data.get("mobile_number", ""),
        "email_id": form_data.get("email_id", ""),
        "sslc_number": form_data.get("sslc_number", ""),
        "rd_number": form_data.get("rd_number", ""),
        "district_address": form_data.get("district_address", ""),
        "college_registration_number": form_data.get("college_registration_number", ""),
        "scholarship": scholarship["name"],
        "scholarship_id": scholarship["scholarship_id"],
        "category": scholarship["category"],
        "amount": str(estimated_amount),
        "status": "Pending",
        "date": today_iso,
        "official_url": scholarship["official_url"],
        "payment_status": "Not Initiated",
        "payment_reference": "",
        "aadhaar_uploaded": form_data["aadhaar_uploaded"],
        "income_certificate_uploaded": form_data["income_certificate_uploaded"],
        "documents_uploaded": form_data["documents_uploaded"],
        "review_note": "Application Submitted",
    }
