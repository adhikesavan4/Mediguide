"""Sample lab report parser, reference range checker, and plain-English explainer."""

import csv
import io
import json
import re
from dataclasses import dataclass, asdict
from typing import Optional

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None


@dataclass
class LabTestReference:
    """Reference range and simple educational explanation for a lab analyte."""

    canonical_name: str
    aliases: tuple[str, ...]
    unit: str
    low: float
    high: float
    simple_explanation: str
    high_note: str
    low_note: str


LAB_REFERENCES: list[LabTestReference] = [
    LabTestReference(
        canonical_name="Hemoglobin",
        aliases=("hemoglobin", "haemoglobin", "hb", "hgb"),
        unit="g/dL",
        low=12.0,
        high=17.5,
        simple_explanation="Protein in red blood cells that carries oxygen from your lungs to the rest of your body.",
        high_note="Values above range can be linked to dehydration or elevated red blood cell counts.",
        low_note="Values below range can indicate anemia or low iron/vitamin levels.",
    ),
    LabTestReference(
        canonical_name="WBC Count",
        aliases=("wbc", "wbc count", "white blood cell", "white blood cells", "total leukocyte count", "tlc"),
        unit="cells/uL",
        low=4000.0,
        high=11000.0,
        simple_explanation="White blood cells help your immune system fight infections and inflammation.",
        high_note="Higher counts often occur when the body is responding to an infection or stress.",
        low_note="Lower counts can reflect bone marrow, viral, or medication-related effects.",
    ),
    LabTestReference(
        canonical_name="RBC Count",
        aliases=("rbc", "rbc count", "red blood cell", "red blood cells"),
        unit="million/uL",
        low=4.2,
        high=5.9,
        simple_explanation="Red blood cells transport oxygen throughout your bloodstream.",
        high_note="Slightly elevated values may relate to hydration or altitude.",
        low_note="Lower counts can accompany anemia and warrant physician review.",
    ),
    LabTestReference(
        canonical_name="Platelets",
        aliases=("platelets", "platelet count", "plt"),
        unit="cells/uL",
        low=150000.0,
        high=450000.0,
        simple_explanation="Tiny blood cell fragments that help blood clot to stop bleeding.",
        high_note="Elevated platelets can be reactive to inflammation or iron deficiency.",
        low_note="Low platelets may increase bruising or bleeding risk and need prompt review.",
    ),
    LabTestReference(
        canonical_name="Fasting Blood Glucose",
        aliases=("fasting blood glucose", "fasting glucose", "blood glucose", "fbs", "blood sugar", "glucose"),
        unit="mg/dL",
        low=70.0,
        high=99.0,
        simple_explanation="Measures the amount of sugar (glucose) in your blood after fasting.",
        high_note="Above 99 mg/dL can indicate impaired fasting glucose or diabetes; discuss with a doctor.",
        low_note="Below 70 mg/dL is low blood sugar (hypoglycemia), which can cause shakiness or dizziness.",
    ),
    LabTestReference(
        canonical_name="HbA1c",
        aliases=("hba1c", "a1c", "glycated hemoglobin"),
        unit="%",
        low=4.0,
        high=5.6,
        simple_explanation="Reflects your average blood sugar levels over roughly the past 2 to 3 months.",
        high_note="5.7%–6.4% is typically prediabetes range and >=6.5% is diabetes range.",
        low_note="Unusually low values should be interpreted alongside clinical history.",
    ),
    LabTestReference(
        canonical_name="Total Cholesterol",
        aliases=("total cholesterol", "cholesterol total", "cholesterol"),
        unit="mg/dL",
        low=100.0,
        high=199.0,
        simple_explanation="Total amount of cholesterol (a fatty substance) circulating in your blood.",
        high_note="Values >=200 mg/dL are borderline high or high and can affect heart health over time.",
        low_note="Very low cholesterol is uncommon and best reviewed with your doctor.",
    ),
    LabTestReference(
        canonical_name="LDL Cholesterol",
        aliases=("ldl", "ldl cholesterol", "ldl-c"),
        unit="mg/dL",
        low=0.0,
        high=99.0,
        simple_explanation="Often called 'bad' cholesterol because excess LDL can build up in blood vessel walls.",
        high_note="Elevated LDL increases long-term cardiovascular risk; lifestyle and medical advice help.",
        low_note="Lower LDL values are generally favorable.",
    ),
    LabTestReference(
        canonical_name="HDL Cholesterol",
        aliases=("hdl", "hdl cholesterol", "hdl-c"),
        unit="mg/dL",
        low=40.0,
        high=100.0,
        simple_explanation="Often called 'good' cholesterol because it helps clear excess cholesterol from blood.",
        high_note="Higher HDL levels are typically protective.",
        low_note="Low HDL (<40 mg/dL) may warrant heart-healthy lifestyle discussion with a doctor.",
    ),
    LabTestReference(
        canonical_name="Triglycerides",
        aliases=("triglycerides", "triglyceride", "tg"),
        unit="mg/dL",
        low=0.0,
        high=149.0,
        simple_explanation="A type of blood fat used for energy; rises after eating sugary or fatty foods.",
        high_note="Elevated triglycerides (>=150 mg/dL) are often linked to diet, metabolism, or genetics.",
        low_note="Low values are rarely concerning.",
    ),
    LabTestReference(
        canonical_name="TSH",
        aliases=("tsh", "thyroid stimulating hormone"),
        unit="mIU/L",
        low=0.4,
        high=4.5,
        simple_explanation="A hormone from the pituitary gland that regulates how active your thyroid gland is.",
        high_note="High TSH often suggests an underactive thyroid (hypothyroidism).",
        low_note="Low TSH can suggest an overactive thyroid (hyperthyroidism).",
    ),
    LabTestReference(
        canonical_name="Creatinine",
        aliases=("creatinine", "serum creatinine"),
        unit="mg/dL",
        low=0.6,
        high=1.3,
        simple_explanation="A normal muscle waste product filtered out by your kidneys.",
        high_note="Elevated creatinine can suggest kidneys are filtering less efficiently or dehydration.",
        low_note="Slightly low values can relate to lower muscle mass.",
    ),
    LabTestReference(
        canonical_name="ALT (SGPT)",
        aliases=("alt", "sgpt", "alt (sgpt)", "alanine aminotransferase"),
        unit="U/L",
        low=7.0,
        high=56.0,
        simple_explanation="An enzyme mostly found in liver cells; helps assess liver health.",
        high_note="Elevated ALT can indicate liver irritation, fatty liver, infection, or medication effect.",
        low_note="Low ALT is generally considered normal.",
    ),
    LabTestReference(
        canonical_name="AST (SGOT)",
        aliases=("ast", "sgot", "ast (sgot)", "aspartate aminotransferase"),
        unit="U/L",
        low=10.0,
        high=40.0,
        simple_explanation="An enzyme found in the liver, heart, and muscles.",
        high_note="Elevated AST may reflect liver or muscle strain and should be discussed with a doctor.",
        low_note="Low AST is generally normal.",
    ),
    LabTestReference(
        canonical_name="Vitamin D",
        aliases=("vitamin d", "25-oh vitamin d", "vit d"),
        unit="ng/mL",
        low=30.0,
        high=100.0,
        simple_explanation="Essential vitamin supporting bone strength, calcium absorption, and immune health.",
        high_note="Very high levels usually occur only from excessive supplementation.",
        low_note="Values below 30 ng/mL indicate insufficiency or deficiency, which is very common.",
    ),
    LabTestReference(
        canonical_name="Vitamin B12",
        aliases=("vitamin b12", "b12", "cobalamin"),
        unit="pg/mL",
        low=200.0,
        high=900.0,
        simple_explanation="Supports healthy nerve function, energy metabolism, and red blood cell formation.",
        high_note="Elevated B12 is commonly due to supplements.",
        low_note="Low B12 can cause fatigue, tingling, or anemia.",
    ),
]


SAMPLE_LAB_REPORTS: dict[str, dict[str, str]] = {
    "cbc_glucose": {
        "title": "Sample CBC & Glucose Panel (Educational Demo)",
        "filename": "sample_cbc_glucose.txt",
        "content": (
            "SAMPLE EDUCATIONAL LAB REPORT (NOT REAL PATIENT DATA)\n"
            "Hemoglobin: 11.4 g/dL\n"
            "WBC Count: 7400 cells/uL\n"
            "RBC Count: 4.3 million/uL\n"
            "Platelets: 235000 cells/uL\n"
            "Fasting Blood Glucose: 114 mg/dL\n"
            "HbA1c: 5.9 %\n"
            "Creatinine: 0.9 mg/dL\n"
        ),
    },
    "lipid_liver": {
        "title": "Sample Lipid & Liver Panel (Educational Demo)",
        "filename": "sample_lipid_liver.txt",
        "content": (
            "SAMPLE EDUCATIONAL LAB REPORT (NOT REAL PATIENT DATA)\n"
            "Total Cholesterol: 224 mg/dL\n"
            "LDL Cholesterol: 142 mg/dL\n"
            "HDL Cholesterol: 38 mg/dL\n"
            "Triglycerides: 175 mg/dL\n"
            "ALT (SGPT): 42 U/L\n"
            "AST (SGOT): 31 U/L\n"
        ),
    },
    "thyroid_vitamins": {
        "title": "Sample Thyroid & Vitamins Panel (Educational Demo)",
        "filename": "sample_thyroid_vitamins.txt",
        "content": (
            "SAMPLE EDUCATIONAL LAB REPORT (NOT REAL PATIENT DATA)\n"
            "TSH: 5.8 mIU/L\n"
            "Vitamin D: 19 ng/mL\n"
            "Vitamin B12: 340 pg/mL\n"
            "Hemoglobin: 13.6 g/dL\n"
        ),
    },
}


def extract_text_from_upload(filename: str, file_bytes: bytes) -> str:
    """Extract readable text from TXT, CSV, JSON, or PDF lab report uploads."""
    lower_name = filename.lower()
    if lower_name.endswith(".pdf"):
        if PdfReader is None:
            raise ValueError("PDF parsing library (pypdf) is not installed.")
        reader = PdfReader(io.BytesIO(file_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()

    text = file_bytes.decode("utf-8", errors="replace")
    if lower_name.endswith(".json"):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return "\n".join(f"{k}: {v}" for k, v in parsed.items())
            if isinstance(parsed, list):
                lines = []
                for item in parsed:
                    if isinstance(item, dict):
                        name = item.get("test") or item.get("name") or item.get("analyte") or ""
                        val = item.get("value") or item.get("result") or ""
                        unit = item.get("unit") or ""
                        if name and val != "":
                            lines.append(f"{name}: {val} {unit}".strip())
                return "\n".join(lines)
        except json.JSONDecodeError:
            pass
    return text


def _find_reference(test_label: str) -> Optional[LabTestReference]:
    cleaned = re.sub(r"[^a-z0-9() -]", " ", test_label.lower()).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    for ref in LAB_REFERENCES:
        if cleaned == ref.canonical_name.lower() or cleaned in ref.aliases:
            return ref
    for ref in LAB_REFERENCES:
        for alias in sorted(ref.aliases, key=len, reverse=True):
            if re.search(rf"\b{re.escape(alias)}\b", cleaned):
                return ref
    return None


def _evaluate_value(ref: LabTestReference, value: float) -> tuple[str, str]:
    if value < ref.low:
        return "Low", ref.low_note
    if value > ref.high:
        return "High", ref.high_note
    return "Normal", "Within typical adult educational reference range."


def parse_lab_report_text(raw_text: str) -> dict:
    """Extract test names, numeric values, reference ranges, and plain-English notes."""
    extracted: list[dict] = []
    seen_tests: set[str] = set()

    # Try CSV parsing if comma-separated lines exist
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    for line in lines:
        if "," in line and ":" not in line:
            parts = next(csv.reader([line]))
            if len(parts) >= 2:
                label = parts[0].strip()
                num_match = re.search(r"(-?\d+(?:\.\d+)?)", parts[1])
                if num_match:
                    ref = _find_reference(label)
                    if ref and ref.canonical_name not in seen_tests:
                        val = float(num_match.group(1))
                        status, note = _evaluate_value(ref, val)
                        seen_tests.add(ref.canonical_name)
                        extracted.append(
                            {
                                "test_name": ref.canonical_name,
                                "value": val,
                                "unit": parts[2].strip() if len(parts) > 2 and parts[2].strip() else ref.unit,
                                "reference_range": f"{ref.low:g} - {ref.high:g} {ref.unit}",
                                "status": status,
                                "simple_explanation": ref.simple_explanation,
                                "interpretation_note": note,
                            }
                        )
                        continue

        # Standard text line patterns e.g., "Hemoglobin: 11.4 g/dL" or "TSH = 5.8"
        match = re.match(
            r"^([A-Za-z0-9 ()/%-]{2,45}?)\s*[:=\-]\s*(-?\d+(?:,\d{3})*(?:\.\d+)?)\s*([A-Za-z/%]+(?:/[A-Za-z]+)?)?",
            line,
        )
        if not match:
            # Fallback: look for alias followed closely by a number anywhere on the line
            for ref in LAB_REFERENCES:
                if ref.canonical_name in seen_tests:
                    continue
                for alias in sorted(ref.aliases, key=len, reverse=True):
                    pat = re.compile(rf"\b{re.escape(alias)}\b[\s:=,-]*(-?\d+(?:,\d{{3}})*(?:\.\d+)?)", re.I)
                    m = pat.search(line)
                    if m:
                        val = float(m.group(1).replace(",", ""))
                        status, note = _evaluate_value(ref, val)
                        seen_tests.add(ref.canonical_name)
                        extracted.append(
                            {
                                "test_name": ref.canonical_name,
                                "value": val,
                                "unit": ref.unit,
                                "reference_range": f"{ref.low:g} - {ref.high:g} {ref.unit}",
                                "status": status,
                                "simple_explanation": ref.simple_explanation,
                                "interpretation_note": note,
                            }
                        )
                        break
            continue

        label, num_str, unit_str = match.group(1), match.group(2), match.group(3)
        ref = _find_reference(label)
        if ref and ref.canonical_name not in seen_tests:
            val = float(num_str.replace(",", ""))
            status, note = _evaluate_value(ref, val)
            seen_tests.add(ref.canonical_name)
            extracted.append(
                {
                    "test_name": ref.canonical_name,
                    "value": val,
                    "unit": unit_str or ref.unit,
                    "reference_range": f"{ref.low:g} - {ref.high:g} {ref.unit}",
                    "status": status,
                    "simple_explanation": ref.simple_explanation,
                    "interpretation_note": note,
                }
            )

    abnormal_count = sum(1 for item in extracted if item["status"] in ("Low", "High"))
    normal_count = sum(1 for item in extracted if item["status"] == "Normal")

    if not extracted:
        summary_notes = (
            "No recognized lab markers were extracted from this text. Try uploading a standard "
            "TXT/CSV/JSON/PDF report or loading one of the built-in educational sample reports."
        )
    elif abnormal_count > 0:
        summary_notes = (
            f"Extracted {len(extracted)} lab value(s): {normal_count} within typical educational range "
            f"and {abnormal_count} outside range (Low/High). Please discuss any abnormal values with a qualified doctor."
        )
    else:
        summary_notes = (
            f"Extracted {len(extracted)} lab value(s), all within typical adult educational reference ranges. "
            "Always review lab reports with your healthcare provider for full clinical context."
        )

    return {
        "results": extracted,
        "abnormal_count": abnormal_count,
        "normal_count": normal_count,
        "has_abnormal": abnormal_count > 0,
        "summary_notes": summary_notes,
        "disclaimer": (
            "Educational Prototype Only: Reference ranges vary by laboratory, age, and biological sex. "
            "This summary is not a medical diagnosis."
        ),
    }


def serialize_results(results: list[dict]) -> str:
    """Serialize extracted lab results to JSON for SQLite storage."""
    return json.dumps(results)


def deserialize_results(raw_json: str) -> list[dict]:
    """Deserialize stored JSON lab results."""
    try:
        data = json.loads(raw_json)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, TypeError):
        return []


def get_reference_glossary() -> list[dict]:
    """Return reference dictionary as plain dicts for UI display."""
    return [asdict(r) for r in LAB_REFERENCES]
