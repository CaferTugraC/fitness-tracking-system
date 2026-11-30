"""Application-layer validation mirroring BR-06 and the Access Validation Rules.

Each ``clean_*`` function returns ``(values, errors)``; ``errors`` is a dict of
field -> message. The database rules stay as the final safety net.
"""
import re
from datetime import datetime

GENDERS = ["Male", "Female", "Other"]
MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snack", "Other"]


def _text(form, key, errors, label, max_len):
    value = (form.get(key) or "").strip()
    if not value:
        errors[key] = f"{label} zorunludur."
    elif len(value) > max_len:
        errors[key] = f"{label} en fazla {max_len} karakter olabilir."
    return value


def _int(form, key, errors, label, lo=None, hi=None):
    raw = (form.get(key) or "").strip()
    if not raw:
        errors[key] = f"{label} zorunludur."
        return None
    try:
        value = int(raw)
    except ValueError:
        errors[key] = f"{label} bir tam sayı olmalıdır."
        return None
    if lo is not None and value < lo or hi is not None and value > hi:
        if hi is None:
            errors[key] = f"{label} en az {lo} olmalıdır."
        else:
            errors[key] = f"{label} {lo} ile {hi} arasında olmalıdır."
    return value


def _date(form, key, errors, label):
    raw = (form.get(key) or "").strip()
    if not raw:
        errors[key] = f"{label} zorunludur."
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        errors[key] = f"{label} geçerli bir tarih olmalıdır."
        return None


def _choice(form, key, errors, label, choices):
    value = form.get(key) or ""
    if not value:
        errors[key] = f"{label} zorunludur."
    elif value not in choices:
        errors[key] = f"{label} için geçerli bir seçim yapın."
    return value


def clean_user(form, new=True):
    e, v = {}, {}
    if new:
        v["user_id"] = (form.get("user_id") or "").strip()
        if not v["user_id"]:
            e["user_id"] = "Kimlik numarası zorunludur."
        elif not re.fullmatch(r"\d{11}", v["user_id"]):
            e["user_id"] = "Kimlik numarası tam 11 haneli olmalıdır."
    v["first_name"] = _text(form, "first_name", e, "Ad", 50)
    v["last_name"] = _text(form, "last_name", e, "Soyad", 50)
    v["address"] = _text(form, "address", e, "Adres", 255)
    v["age"] = _int(form, "age", e, "Yaş", 1, 120)
    v["gender"] = _choice(form, "gender", e, "Cinsiyet", GENDERS)
    return v, e


def clean_activity(form):
    e = {}
    return {"activity_name": _text(form, "activity_name", e, "Aktivite adı", 100)}, e


def clean_program(form):
    e, v = {}, {}
    v["user_id"] = (form.get("user_id") or "").strip()
    if not v["user_id"]:
        e["user_id"] = "Kullanıcı seçin."
    v["program_name"] = _text(form, "program_name", e, "Program adı", 100)
    v["start_date"] = _date(form, "start_date", e, "Başlangıç tarihi")
    v["end_date"] = _date(form, "end_date", e, "Bitiş tarihi")
    if v["start_date"] and v["end_date"] and v["end_date"] < v["start_date"]:
        e["end_date"] = "Bitiş tarihi başlangıç tarihinden önce olamaz."
    return v, e


def clean_step(form):
    e, v = {}, {}
    v["order_no"] = _int(form, "order_no", e, "Sıra no", 1, 32767)
    v["activity_id"] = _int(form, "activity_id", e, "Aktivite", 1)
    return v, e


def clean_log(form, program=None):
    """``program`` is the workout_programs row; used for the date-range rule."""
    e, v = {}, {}
    v["activity_date"] = _date(form, "activity_date", e, "Tarih")
    v["duration_minutes"] = _int(form, "duration_minutes", e, "Süre", 1, 1440)
    v["intensity_rpe"] = _int(form, "intensity_rpe", e, "Yoğunluk (RPE)", 1, 10)
    v["heart_rate"] = _int(form, "heart_rate", e, "Kalp atış hızı", 1, 250)
    if program and v["activity_date"]:
        if not program["start_date"] <= v["activity_date"] <= program["end_date"]:
            e["activity_date"] = (
                "Tarih program aralığında olmalıdır "
                f"({program['start_date']:%d.%m.%Y} – {program['end_date']:%d.%m.%Y})."
            )
    return v, e


def clean_meal(form):
    e, v = {}, {}
    v["user_id"] = (form.get("user_id") or "").strip()
    if not v["user_id"]:
        e["user_id"] = "Kullanıcı seçin."
    v["meal_type"] = _choice(form, "meal_type", e, "Öğün türü", MEAL_TYPES)
    v["calories"] = _int(form, "calories", e, "Kalori", 1, 20000)
    v["meal_date"] = _date(form, "meal_date", e, "Tarih")
    return v, e
