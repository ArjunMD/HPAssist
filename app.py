# app.py
import streamlit as st
import math
import hashlib
from datetime import datetime
from typing import Optional, TypedDict, Literal, Any
import json
from pathlib import Path


# ----------------- Sections -----------------
NOTE_SECTIONS = [
    "PMH",
    "Medications",
    "Background (visits)",
    "Background (data)",
    "Subjective",
    "EMS",
    "ED Course",
    "Assessment and Plan",
]

TAB_SECTIONS = [
    "PMH",
    "Medications",
    "Background (visits)",
    "Background (data)",
    "Pre-hospital",
    "Assessment and Plan",
    "AI Review",
]


# ----------------- PMH -----------------
PMH_OPTIONS = [
    "AFib",
    "AFlutter",
    "Alcohol use disorder",
    "Anemia",  # Chronic
    "Anxiety",
    "Asthma",
    "Bipolar disorder",
    "BPH",
    "CAD",  # Last PCI
    "Cancer",  # active/surveillance/remission
    "Cardiomyopathy",
    "CHF",  # Last EF
    "Chronic pain",  # Chronic opioid use
    "Cirrhosis",
    "CKD",  # Stage
    "COPD",  # On home O2
    "Cognitive impairment",
    "CVA",
    "Depression",
    "T1DM",
    "T2DM",  # insulin-dependent
    "ESRD on HD",
    "ESRD on PD",
    "GERD",
    "Gout",
    "Chronic hepatitis",  # B/C
    "HIV",  # On ART
    "HLD",
    "HTN",
    "Hypothyroidism",
    "Immunocompromised state",
    "Obesity",
    "OA",
    "OSA",  # CPAP
    "PUD",
    "Rheumatoid arthritis",
    "Schizophrenia",
    "Seizure disorder",
    "SUD",  # Specify
    "TUD",
    "VTE",
    "Chronic respiratory failure",
    "Insomnia",
    "Mechanical heart valve",
    "PAD",
    "Peripheral neuropathy",
    "PTSD",
    "Raynaud phenomenon",
    "ILD",
]

PMH_OPTIONS = sorted(PMH_OPTIONS, key=str.lower)
PMH_KEYS = {opt: f"pmh_chk_{i}" for i, opt in enumerate(PMH_OPTIONS)}

# ----------------- Medications -----------------
MED_OPTIONS = [
    "Acetaminophen",
    "Albuterol inhaler",
    "Allopurinol",
    "Amlodipine",
    "Apixaban",
    "Aspirin",
    "Atorvastatin",
    "Bupropion",
    "Carvedilol",
    "Clopidogrel",
    "CPAP",
    "Escitalopram",
    "Furosemide",
    "Gabapentin",
    "Home O2",
    "Hydrochlorothiazide",
    "Insulin",
    "Levothyroxine",
    "Lisinopril",
    "Losartan",
    "Metformin",
    "Metoprolol",
    "Omeprazole",
    "Pantoprazole",
    "Prednisone",
    "Rosuvastatin",
    "Sertraline",
    "Spironolactone",
    "Tamsulosin",
    "Trazodone",
    "Warfarin",
]

MED_OPTIONS = sorted(MED_OPTIONS, key=str.lower)


def _med_key(opt: str) -> str:
    safe = "".join(c.lower() if c.isalnum() else "_" for c in opt).strip("_")
    h = hashlib.md5(opt.encode("utf-8")).hexdigest()[:8]
    return f"med_chk_{safe}_{h}"


MED_KEYS = {opt: _med_key(opt) for opt in MED_OPTIONS}

# ----------------- PMH parentheses rules -----------------
ANTICOAG_MEDS = {"Apixaban", "Warfarin"}  # extend as needed

# ----------------- PMH optional detail prompts -----------------
PMH_DETAIL_PROMPTS: list[dict[str, Any]] = [
    {
        "opt": "AFlutter",
        "type": "selectbox",
        "label": "AFlutter — Type",
        "key": "pmh_detail_aflutter_type",
        "options": ["", "Typical", "Atypical"],
    },
    {
        "opt": "Alcohol use disorder",
        "type": "text_input",
        "label": "Alcohol use disorder — Drinks per day",
        "key": "pmh_detail_etoh_drinks_per_day",
        "placeholder": "e.g., ~6 drinks/day",
    },
    {
        "opt": "Cirrhosis",
        "type": "text_input",
        "label": "Cirrhosis — Details",
        "key": "pmh_detail_cirrhosis_detail",
        "placeholder": "e.g., decompensated; HE+; Ascites-; Variceal bleed-; HRS-; Jaundice+",
    },
    {
        "opt": "CKD",
        "type": "selectbox",
        "label": "CKD — Stage",
        "key": "pmh_detail_ckd_stage",
        "options": ["", "Stage 1", "Stage 2", "Stage 3", "Stage 3a", "Stage 3b", "Stage 4", "Stage 5"],
    },
    {
        "opt": "Cognitive impairment",
        "type": "selectbox",
        "label": "Cognitive impairment — Severity",
        "key": "pmh_detail_cog_impair_severity",
        "options": ["", "mild", "moderate", "severe"],
    },
    {
        "opt": "CVA",
        "type": "text_input",
        "label": "CVA — Year",
        "key": "pmh_detail_cva_year",
        "placeholder": "e.g., 2018",
    },
    {
        "opt": "ESRD on HD",
        "type": "selectbox",
        "label": "ESRD on HD — Schedule",
        "key": "pmh_detail_esrd_hd_sched",
        "options": ["", "MWF", "TThS"],
    },
    {
        "opt": "ESRD on PD",
        "type": "text_input",
        "label": "ESRD on PD — Regimen",
        "key": "pmh_detail_esrd_pd_regimen",
        "placeholder": "e.g., nightly CCPD",
    },
    {
        "opt": "HTN",
        "type": "selectbox",
        "label": "HTN — # of meds",
        "key": "pmh_detail_htn_medcount",
        "options": ["", "1-med", "2-med", "3-med", "4-med"],
    },
    {
        "opt": "Immunocompromised state",
        "type": "text_input",
        "label": "Immunocompromised state — Specify",
        "key": "pmh_detail_immunocomp_specify",
        "placeholder": "e.g., chronic steroids, chemo, transplant, HIV",
    },
    {
        "opt": "SUD",
        "type": "text_input",
        "label": "SUD — Specify",
        "key": "pmh_detail_sud_specify",
        "placeholder": "e.g., methamphetamine, opioids",
    },
    {
        "opt": "TUD",
        "type": "text_input",
        "label": "TUD — Packs per day",
        "key": "pmh_detail_tud_ppd",
        "placeholder": "e.g., 1 ppd",
    },
    {
        "opt": "VTE",
        "type": "text_input",
        "label": "VTE — Year",
        "key": "pmh_detail_vte_year",
        "placeholder": "e.g., 2021",
    },
    {
        "opt": "CHF",
        "type": "text_input",
        "label": "CHF — Last EF",
        "key": "pmh_detail_chf_ef",
        "placeholder": "e.g., EF 35% (TTE 10/2025)",
    },
    {
        "opt": "CAD",
        "type": "text_input",
        "label": "CAD — Last PCI",
        "key": "pmh_detail_cad_last_pci",
        "placeholder": "e.g., DES to RCA 2022",
    },
    {
        "opt": "Cancer",
        "type": "selectbox",
        "label": "Cancer status",
        "key": "pmh_detail_cancer_status",
        "options": ["", "active", "surveillance", "remission"],
        "help": "Renders as Cancer (active/surveillance/remission)",
    },
]

PMH_DETAIL_PROMPTS.sort(key=lambda p: (p.get("label") or p["opt"]).casefold())
PMH_DETAIL_KEYS: dict[str, str] = {p["opt"]: p["key"] for p in PMH_DETAIL_PROMPTS}
CHIEF_COMPLAINT_KEY = "chief_complaint"


def med_selected(med_name: str) -> bool:
    k = MED_KEYS.get(med_name)
    return bool(k and st.session_state.get(k, False))


def any_med_selected(meds: set[str]) -> bool:
    return any(med_selected(m) for m in meds)


def pmh_display(opt: str) -> str:
    # --- DM types ---
    if opt == "T1DM":
        return "DM (type 1)"
    if opt == "T2DM":
        if med_selected("Insulin"):
            return "DM (type 2; on insulin)"
        return "DM (type 2)"

    # --- Med-driven parentheses ---
    if opt == "OSA" and med_selected("CPAP"):
        return "OSA (CPAP)"
    if opt == "COPD" and med_selected("Home O2"):
        return "COPD (On home O2)"
    if opt == "AFib" and any_med_selected(ANTICOAG_MEDS):
        return "AFib (AC)"

    # --- VTE: combine year + AC ---
    if opt == "VTE":
        bits: list[str] = []
        dk = PMH_DETAIL_KEYS.get("VTE")
        year = (st.session_state.get(dk) or "").strip() if dk else ""
        if year:
            bits.append(year)
        if any_med_selected(ANTICOAG_MEDS):
            bits.append("AC")
        return f"VTE ({'; '.join(bits)})" if bits else "VTE"

    # --- User-entered detail prompts (generic) ---
    dk = PMH_DETAIL_KEYS.get(opt)
    if dk:
        val = (st.session_state.get(dk) or "").strip()
        return f"{opt} ({val})" if val else opt

    return opt


# ----------------- Shared helpers (dates + phrasing) -----------------
def _format_detail(detail: str, default_prefix: str) -> str:
    d = (detail or "").strip()
    return f"{default_prefix} {d}" if d else ""


def parse_mdy_date(s: str) -> Optional[datetime]:
    """Expected: MM/DD/YY (single-digit month/day ok), e.g. 1/7/26 or 01/07/26"""
    if not s or not s.strip():
        return None
    try:
        return datetime.strptime(s.strip(), "%m/%d/%y")
    except ValueError:
        return None


def _label_spacer() -> None:
    # tiny spacer to visually align buttons with labeled inputs (same “label line” height)
    st.markdown("<div style='height: 1.55rem;'></div>", unsafe_allow_html=True)


# ----------------- Background (visits) -----------------
VISITS_SPECIALTIES = [
    "Cardiology",
    "Nephrology",
    "Gastroenterology",
    "Pulmonology",
    "Infectious Disease",
    "Oncology",
    "Hematology",
    "Neurology",
]
VISITS_SPECIALTIES = sorted(VISITS_SPECIALTIES, key=str.lower)

VISITS_SPECIALTY_ENCOUNTERS = [
    {"id": f"spec_{sp.lower().replace(' ', '_')}", "label": f"{sp}", "display": f"{sp} visit"}
    for sp in VISITS_SPECIALTIES
]
VISITS_SPECIALTY_ENCOUNTERS = sorted(VISITS_SPECIALTY_ENCOUNTERS, key=lambda e: e["label"].casefold())

VISITS_GENERAL_ENCOUNTERS = [
    {"id": "ed", "label": "ED", "display": "ED visit"},
    {"id": "uc", "label": "Urgent care", "display": "Urgent care visit"},
    {"id": "pcp", "label": "PCP", "display": "PCP visit"},
]
VISITS_GENERAL_ENCOUNTERS = sorted(VISITS_GENERAL_ENCOUNTERS, key=lambda e: e["label"].casefold())

VISITS_ADMISSION = {"id": "admission", "label": "Admission"}
VISITS_ENCOUNTERS = VISITS_GENERAL_ENCOUNTERS + VISITS_SPECIALTY_ENCOUNTERS + [VISITS_ADMISSION]
VISITS_KEYS = {e["id"]: f"vis_enc_chk_{e['id']}" for e in VISITS_ENCOUNTERS}

MAX_BG_INSTANCES = 6  # cap how many "Add another" entries you can create per type

VIS_ADM_COUNT_KEY = "vis_adm_count"
VIS_ADM_WHERE_KEY = "vis_adm_where"  # "here" / "OSH"
VIS_ADM_START_KEY = "vis_adm_start"
VIS_ADM_END_KEY = "vis_adm_end"
VIS_ADM_DETAIL_KEY = "vis_adm_detail"
VISITS_FREE_TEXT_KEY = "visits_free_text"


def visits_count_key(enc_id: str) -> str:
    return f"vis_enc_count_{enc_id}"


def visits_date_key(enc_id: str, idx: int = 0) -> str:
    return f"vis_enc_date_{enc_id}" if idx == 0 else f"vis_enc_date_{enc_id}_{idx}"


def visits_detail_key(enc_id: str, idx: int = 0) -> str:
    return f"vis_enc_detail_{enc_id}" if idx == 0 else f"vis_enc_detail_{enc_id}_{idx}"


def adm_where_key(idx: int = 0) -> str:
    return VIS_ADM_WHERE_KEY if idx == 0 else f"{VIS_ADM_WHERE_KEY}_{idx}"


def adm_start_key(idx: int = 0) -> str:
    return VIS_ADM_START_KEY if idx == 0 else f"{VIS_ADM_START_KEY}_{idx}"


def adm_end_key(idx: int = 0) -> str:
    return VIS_ADM_END_KEY if idx == 0 else f"{VIS_ADM_END_KEY}_{idx}"


def adm_detail_key(idx: int = 0) -> str:
    return VIS_ADM_DETAIL_KEY if idx == 0 else f"{VIS_ADM_DETAIL_KEY}_{idx}"


def _encounter_display(enc: dict) -> str:
    return enc.get("display") or enc["label"]


def ensure_encounter_instance(enc_id: str, idx: int) -> None:
    dk = visits_date_key(enc_id, idx)
    tk = visits_detail_key(enc_id, idx)
    if dk not in st.session_state:
        st.session_state[dk] = ""
    if tk not in st.session_state:
        st.session_state[tk] = ""


def ensure_admission_instance(idx: int) -> None:
    wk = adm_where_key(idx)
    sk = adm_start_key(idx)
    ek = adm_end_key(idx)
    dk = adm_detail_key(idx)
    if wk not in st.session_state:
        st.session_state[wk] = "here"
    if sk not in st.session_state:
        st.session_state[sk] = ""
    if ek not in st.session_state:
        st.session_state[ek] = ""
    if dk not in st.session_state:
        st.session_state[dk] = ""


def sync_visits_to_note() -> None:
    """Build Background (visits) text and write it to the note."""
    entries = []  # (unparseable_flag, dt_or_max, stable_idx, bullet_text)
    stable_idx = 0

    # Non-admission encounters
    for enc in VISITS_GENERAL_ENCOUNTERS + VISITS_SPECIALTY_ENCOUNTERS:
        enc_id = enc["id"]
        if not st.session_state.get(VISITS_KEYS[enc_id], False):
            continue

        label = _encounter_display(enc)
        count = int(st.session_state.get(visits_count_key(enc_id), 1) or 1)
        count = max(1, min(MAX_BG_INSTANCES, count))

        for i in range(count):
            ensure_encounter_instance(enc_id, i)
            date_txt = (st.session_state.get(visits_date_key(enc_id, i)) or "").strip()
            detail = (st.session_state.get(visits_detail_key(enc_id, i)) or "").strip()

            parts = [label]
            if date_txt:
                parts.append(f"on {date_txt}")
            d = _format_detail(detail, default_prefix="for")
            if d:
                parts.append(d)

            bullet = "- " + " ".join(parts).strip()

            dt = parse_mdy_date(date_txt)
            entries.append((dt is None, dt or datetime.max, stable_idx, bullet))
            stable_idx += 1

    # Admission (possibly multiple admissions)
    if st.session_state.get(VISITS_KEYS["admission"], False):
        adm_count = int(st.session_state.get(VIS_ADM_COUNT_KEY, 1) or 1)
        adm_count = max(1, min(MAX_BG_INSTANCES, adm_count))

        for i in range(adm_count):
            ensure_admission_instance(i)
            where = (st.session_state.get(adm_where_key(i)) or "here").strip()
            start = (st.session_state.get(adm_start_key(i)) or "").strip()
            end = (st.session_state.get(adm_end_key(i)) or "").strip()
            detail = (st.session_state.get(adm_detail_key(i)) or "").strip()

            parts = [f"Admission {where}"]
            if start or end:
                if start and end:
                    parts.append(f"from {start} to {end}")
                elif start and not end:
                    parts.append(f"from {start}")
                elif end and not start:
                    parts.append(f"to {end}")

            d = _format_detail(detail, default_prefix="for")
            if d:
                parts.append(d)

            bullet = "- " + " ".join(parts).strip()

            sort_dt = parse_mdy_date(start) or parse_mdy_date(end)
            entries.append((sort_dt is None, sort_dt or datetime.max, stable_idx, bullet))
            stable_idx += 1

    # Sort: parseable first, then chronological oldest->newest, then stable entry order
    entries.sort(key=lambda t: (t[0], t[1], t[2]))
    bullets = [b for _, _, _, b in entries]

    free_text = (st.session_state.get(VISITS_FREE_TEXT_KEY) or "").strip()

    lines: list[str] = []
    if bullets:
        lines.append("Selected recent medical encounters:")
        lines.extend(bullets)

    if free_text:
        if lines:
            lines.append("")
        lines.append(free_text)

    st.session_state.note_sections["Background (visits)"] = "\n".join(lines).strip()


def inc_encounter(enc_id: str) -> None:
    ck = visits_count_key(enc_id)
    cur = int(st.session_state.get(ck, 1) or 1)
    if cur >= MAX_BG_INSTANCES:
        return
    st.session_state[ck] = cur + 1
    ensure_encounter_instance(enc_id, cur)  # new idx = old count
    sync_visits_to_note()


def dec_encounter(enc_id: str) -> None:
    ck = visits_count_key(enc_id)
    cur = int(st.session_state.get(ck, 1) or 1)

    if cur <= 1:
        # Behave like unchecking the encounter type (remove the only entry)
        st.session_state[VISITS_KEYS[enc_id]] = False
        st.session_state[ck] = 1
        st.session_state[visits_date_key(enc_id, 0)] = ""
        st.session_state[visits_detail_key(enc_id, 0)] = ""
        sync_visits_to_note()
        return

    last_idx = cur - 1
    st.session_state[visits_date_key(enc_id, last_idx)] = ""
    st.session_state[visits_detail_key(enc_id, last_idx)] = ""
    st.session_state[ck] = cur - 1
    sync_visits_to_note()


def inc_admission() -> None:
    cur = int(st.session_state.get(VIS_ADM_COUNT_KEY, 1) or 1)
    if cur >= MAX_BG_INSTANCES:
        return
    st.session_state[VIS_ADM_COUNT_KEY] = cur + 1
    ensure_admission_instance(cur)  # new idx
    sync_visits_to_note()


def dec_admission() -> None:
    cur = int(st.session_state.get(VIS_ADM_COUNT_KEY, 1) or 1)

    if cur <= 1:
        st.session_state[VISITS_KEYS["admission"]] = False
        st.session_state[VIS_ADM_COUNT_KEY] = 1
        st.session_state[adm_where_key(0)] = "here"
        st.session_state[adm_start_key(0)] = ""
        st.session_state[adm_end_key(0)] = ""
        st.session_state[adm_detail_key(0)] = ""
        sync_visits_to_note()
        return

    last_idx = cur - 1
    st.session_state[adm_where_key(last_idx)] = "here"
    st.session_state[adm_start_key(last_idx)] = ""
    st.session_state[adm_end_key(last_idx)] = ""
    st.session_state[adm_detail_key(last_idx)] = ""
    st.session_state[VIS_ADM_COUNT_KEY] = cur - 1
    sync_visits_to_note()


def visits_on_toggle(toggled_id: str) -> None:
    if toggled_id != "admission" and st.session_state.get(VISITS_KEYS.get(toggled_id, ""), False):
        ensure_encounter_instance(toggled_id, 0)
    if toggled_id == "admission" and st.session_state.get(VISITS_KEYS["admission"], False):
        ensure_admission_instance(0)
    sync_visits_to_note()


# ----------------- Background (data) -----------------
BGD_IMAGING_STUDIES = [
    {"id": "tte", "label": "TTE"},
    {"id": "tee", "label": "TEE"},
    {"id": "cxr", "label": "CXR"},
    {"id": "ct_head", "label": "CT head"},
    {"id": "ct_ap", "label": "CT A/P"},
    {"id": "ct_pe", "label": "CT PE protocol"},
    {"id": "cta_head_neck", "label": "CTA head/neck"},
    {"id": "mri_brain", "label": "MRI brain"},
    {"id": "us_ruq", "label": "RUQ ultrasound"},
    {"id": "duplex_le", "label": "LE venous duplex"},
    {"id": "stress", "label": "Stress test"},
    {"id": "cath", "label": "Cardiac cath"},
    {"id": "pfts", "label": "PFTs"},
    {"id": "eeg", "label": "EEG"},
]

BGD_IMAGING_STUDIES = sorted(BGD_IMAGING_STUDIES, key=lambda e: e["label"].casefold())
BGD_LABS = [{"id": "lab", "label": "Labs"}]
BGD_ITEMS = BGD_IMAGING_STUDIES + BGD_LABS
BGD_KEYS = {e["id"]: f"bgd_chk_{e['id']}" for e in BGD_ITEMS}

BGD_FREE_TEXT_KEY = "bgd_free_text"


def bgd_count_key(item_id: str) -> str:
    return f"bgd_count_{item_id}"


def bgd_date_key(item_id: str, idx: int = 0) -> str:
    return f"bgd_date_{item_id}" if idx == 0 else f"bgd_date_{item_id}_{idx}"


def bgd_detail_key(item_id: str, idx: int = 0) -> str:
    return f"bgd_detail_{item_id}" if idx == 0 else f"bgd_detail_{item_id}_{idx}"


def bgd_lab_name_key(idx: int = 0) -> str:
    return "bgd_lab_name" if idx == 0 else f"bgd_lab_name_{idx}"


def ensure_bgd_instance(item_id: str, idx: int) -> None:
    dk = bgd_date_key(item_id, idx)
    tk = bgd_detail_key(item_id, idx)
    if dk not in st.session_state:
        st.session_state[dk] = ""
    if tk not in st.session_state:
        st.session_state[tk] = ""
    if item_id == "lab":
        nk = bgd_lab_name_key(idx)
        if nk not in st.session_state:
            st.session_state[nk] = ""


def sync_data_to_note() -> None:
    """Build Background (data) text and write it to the note."""
    entries = []  # (unparseable_flag, dt_or_max, stable_idx, bullet_text)
    stable_idx = 0

    # Imaging/studies
    for item in BGD_IMAGING_STUDIES:
        item_id = item["id"]
        if not st.session_state.get(BGD_KEYS[item_id], False):
            continue

        label = item["label"]
        count = int(st.session_state.get(bgd_count_key(item_id), 1) or 1)
        count = max(1, min(MAX_BG_INSTANCES, count))

        for i in range(count):
            ensure_bgd_instance(item_id, i)
            date_txt = (st.session_state.get(bgd_date_key(item_id, i)) or "").strip()
            detail = (st.session_state.get(bgd_detail_key(item_id, i)) or "").strip()

            parts = [label]
            if date_txt:
                parts.append(f"on {date_txt}")

            d = _format_detail(detail, default_prefix="showed")
            if d:
                parts.append(d)

            bullet = "- " + " ".join(parts).strip()
            dt = parse_mdy_date(date_txt)
            entries.append((dt is None, dt or datetime.max, stable_idx, bullet))
            stable_idx += 1

    # Labs (user types lab name)
    if st.session_state.get(BGD_KEYS["lab"], False):
        item_id = "lab"
        count = int(st.session_state.get(bgd_count_key(item_id), 1) or 1)
        count = max(1, min(MAX_BG_INSTANCES, count))

        for i in range(count):
            ensure_bgd_instance(item_id, i)
            date_txt = (st.session_state.get(bgd_date_key(item_id, i)) or "").strip()
            lab_name = (st.session_state.get(bgd_lab_name_key(i)) or "").strip()
            detail = (st.session_state.get(bgd_detail_key(item_id, i)) or "").strip()

            display = lab_name if lab_name else "Lab"
            parts = [display]
            if date_txt:
                parts.append(f"on {date_txt}")

            d = _format_detail(detail, default_prefix="was")
            if d:
                parts.append(d)

            bullet = "- " + " ".join(parts).strip()
            dt = parse_mdy_date(date_txt)
            entries.append((dt is None, dt or datetime.max, stable_idx, bullet))
            stable_idx += 1

    entries.sort(key=lambda t: (t[0], t[1], t[2]))
    bullets = [b for _, _, _, b in entries]

    free_text = (st.session_state.get(BGD_FREE_TEXT_KEY) or "").strip()

    lines: list[str] = []
    if bullets:
        lines.append("Selected recent data:")
        lines.extend(bullets)

    if free_text:
        if lines:
            lines.append("")
        lines.append(free_text)

    st.session_state.note_sections["Background (data)"] = "\n".join(lines).strip()


def inc_bgd(item_id: str) -> None:
    ck = bgd_count_key(item_id)
    cur = int(st.session_state.get(ck, 1) or 1)
    if cur >= MAX_BG_INSTANCES:
        return
    st.session_state[ck] = cur + 1
    ensure_bgd_instance(item_id, cur)  # new idx = old count
    sync_data_to_note()


def dec_bgd(item_id: str) -> None:
    ck = bgd_count_key(item_id)
    cur = int(st.session_state.get(ck, 1) or 1)

    if cur <= 1:
        st.session_state[BGD_KEYS[item_id]] = False
        st.session_state[ck] = 1
        st.session_state[bgd_date_key(item_id, 0)] = ""
        st.session_state[bgd_detail_key(item_id, 0)] = ""
        if item_id == "lab":
            st.session_state[bgd_lab_name_key(0)] = ""
        sync_data_to_note()
        return

    last_idx = cur - 1
    st.session_state[bgd_date_key(item_id, last_idx)] = ""
    st.session_state[bgd_detail_key(item_id, last_idx)] = ""
    if item_id == "lab":
        st.session_state[bgd_lab_name_key(last_idx)] = ""
    st.session_state[ck] = cur - 1
    sync_data_to_note()


def bgd_on_toggle(toggled_id: str) -> None:
    if st.session_state.get(BGD_KEYS.get(toggled_id, ""), False):
        ensure_bgd_instance(toggled_id, 0)
    sync_data_to_note()


# ----------------- Pre-hospital -----------------
PREHOSP_SUBJECTIVE_KEY = "prehosp_subjective"
PREHOSP_EMS_KEY = "prehosp_ems"
ADMISSION_REASON_KEY = "admission_reason"
UNSTABLE_PROBLEMS_KEY = "unstable_problems"
ED_INTERVENTIONS_KEY = "ed_interventions"
ALT_ED_COURSE_KEY = "alt_ed_course"
ED_OBJECTIVE_FINDINGS_KEY = "ed_objective_findings"


def _ensure_terminal_punct(s: str) -> str:
    s = (s or "").strip()
    if not s:
        return ""
    return s if s[-1] in ".?!" else s + "."


def _clean_intervention_line(s: str) -> str:
    s = (s or "").strip()
    while s and s[-1] in ".;,":
        s = s[:-1].rstrip()
    return s

# ----------------- AI Review -----------------
AI_FACTS_KEY = "ai_review_facts"
AI_QUESTIONS_KEY = "ai_review_questions"
AI_RESULT_KEY = "ai_review_result"          # parsed dict
AI_RESULT_RAW_KEY = "ai_review_result_raw"  # raw JSON string
AI_ERROR_KEY = "ai_review_error"

def _split_nonempty_lines(s: str) -> list[str]:
    return [ln.strip() for ln in (s or "").splitlines() if ln.strip()]

def build_ai_review_payload() -> dict[str, Any]:
    """
    Everything accumulated in the app (including A&P), plus user-added AI facts/questions.
    Keep this payload free of direct identifiers if used with real patient data.
    """
    # Sections already composed by your sync_* functions
    sections = {k: (st.session_state.note_sections.get(k) or "").strip() for k in NOTE_SECTIONS}

    # PMH (display strings) + free text
    pmh_selected = [pmh_display(opt) for opt in PMH_OPTIONS if st.session_state.get(PMH_KEYS[opt], False)]
    pmh_other = _split_nonempty_lines(st.session_state.get("pmh_other") or "")
    chief_complaint = (st.session_state.get(CHIEF_COMPLAINT_KEY) or "").strip()

    # Meds (selected + free text)
    meds_selected = [opt for opt in MED_OPTIONS if st.session_state.get(MED_KEYS[opt], False)]
    meds_other = _split_nonempty_lines(st.session_state.get("med_other") or "")

    # A&P problems (structured)
    probs = _get_problems()
    # Preserve the same “active + primary first” logic used for note rendering
    probs_active = [p for p in probs if p.get("active", True)]
    primary = None
    for p in probs_active:
        if _is_primary_problem(p):
            primary = p
            break
    ordered = ([primary] if primary else []) + [p for p in probs_active if not _is_primary_problem(p)]

    ap_structured: list[dict[str, Any]] = []
    n = 0
    for p in ordered:
        if not p:
            continue
        title = (p.get("title") or "").strip() or ("Primary admission diagnosis" if _is_primary_problem(p) else "Problem")
        plan = _norm_plan_paragraph(p.get("plan") or "")
        # Include even if blank; model can flag missing info
        n += 1
        ap_structured.append(
            {
                "number": n,
                "id": p.get("id", ""),
                "title": title,
                "plan": plan,
                "sources": p.get("sources") or [],
                "is_primary": bool(_is_primary_problem(p)),
            }
        )

    extra_facts = _split_nonempty_lines(st.session_state.get(AI_FACTS_KEY) or "")
    user_questions = _split_nonempty_lines(st.session_state.get(AI_QUESTIONS_KEY) or "")

    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "pmh": {
            "selected": pmh_selected,
            "other": pmh_other,
            "chief_complaint": chief_complaint,
        },
        "medications": {
            "home_selected": meds_selected,
            "other": meds_other,
        },
        "note_sections": sections,  # includes Subjective/EMS/ED Course/Background/Assessment and Plan
        "assessment_and_plan_structured": ap_structured,
        "ai_review_inputs": {
            "extra_facts_one_per_line": extra_facts,
            "questions_one_per_line": user_questions,
        },
        "rendered_note_text": build_note_text(),
    }
    return payload

AI_REVIEW_SYSTEM_INSTRUCTIONS = """You are a clinician-facing assistant helping review an inpatient admission note.
You will be given a JSON payload containing:
- pmh.selected: list of PMH strings (already formatted for display)
- pmh.other: additional PMH lines
- pmh.chief_complaint: optional
- medications.home_selected: list of home meds selected
- medications.other: additional meds lines
- note_sections: text for Background (visits), Background (data), Subjective, EMS, ED Course, Assessment and Plan, etc.
- assessment_and_plan_structured: ordered problems with number/title/plan (primary problem is #1)
- ai_review_inputs.extra_facts_one_per_line: extra facts the user wants you to consider (each is standalone)
- ai_review_inputs.questions_one_per_line: questions to answer explicitly (each is standalone)

Rules:
- Do not invent facts not present in the payload. If something is missing, say so and list what would help.
- Provide clinician-oriented suggestions for consideration; the treating clinician remains responsible for decisions.
- Focus on safety: can’t-miss diagnoses, red flags, and management pitfalls.
- Output MUST follow the required JSON schema (the API enforces it). Keep answers concise but specific.
"""

AI_REVIEW_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "management_improvements": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "problem_number": {"type": "integer"},
                    "problem_title": {"type": "string"},
                    "suggestions": {"type": "array", "items": {"type": "string"}},
                    "missing_info": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["problem_number", "problem_title", "suggestions", "missing_info"],
            },
        },
        "cant_miss_or_rare_differentials": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "differential": {"type": "string"},
                    "applies_to_problem_numbers": {"type": "array", "items": {"type": "integer"}},
                    "why_consider": {"type": "string"},
                    "red_flags": {"type": "array", "items": {"type": "string"}},
                    "suggested_workup_or_next_steps": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "differential",
                    "applies_to_problem_numbers",
                    "why_consider",
                    "red_flags",
                    "suggested_workup_or_next_steps",
                ],
            },
        },
        "answers_to_user_questions": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                },
                "required": ["question", "answer"],
            },
        },
        "global_safety_notes": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "management_improvements",
        "cant_miss_or_rare_differentials",
        "answers_to_user_questions",
        "global_safety_notes",
    ],
}

def run_ai_review() -> None:
    """
    Calls OpenAI Responses API (gpt-5.2) and stores results in session_state.
    """
    st.session_state[AI_ERROR_KEY] = ""
    st.session_state[AI_RESULT_KEY] = None
    st.session_state[AI_RESULT_RAW_KEY] = ""

    api_key = st.secrets.get("OPENAI_API_KEY", "")
    if not api_key:
        raise RuntimeError("Missing OPENAI_API_KEY in Streamlit secrets.")

    from openai import OpenAI  # lazy import so the app still runs without the package installed
    client = OpenAI(api_key=api_key)

    payload = build_ai_review_payload()
    payload_str = json.dumps(payload, indent=2, ensure_ascii=False)

    response = client.responses.create(
        model="gpt-5.2",
        input=[
            {"role": "system", "content": AI_REVIEW_SYSTEM_INSTRUCTIONS},
            {"role": "user", "content": payload_str},
        ],
        reasoning={"effort": "none"},
        text={
            "verbosity": "low",
            "format": {
                "type": "json_schema",
                "name": "ai_review",
                "strict": True,
                "schema": AI_REVIEW_SCHEMA,
            },
        },
        max_output_tokens=2000,
    )

    raw = (response.output_text or "").strip()
    st.session_state[AI_RESULT_RAW_KEY] = raw

    try:
        parsed = json.loads(raw) if raw else None
    except Exception:
        parsed = None

    st.session_state[AI_RESULT_KEY] = parsed


# ----------------- App config -----------------
st.set_page_config(
    page_title="Nocturnist Admission Note Builder",
    page_icon="🩺",
    layout="wide",
)


# ----------------- Core note helpers -----------------
def build_note_text() -> str:
    lines: list[str] = []

    OMIT_SECTIONS = {"Medications"}  # remove entirely
    NO_TITLE_SECTIONS = {
        "PMH",
        "Background (visits)",
        "Background (data)",
        "Subjective",
        "EMS",
        "ED Course",
    }  # keep content only, no header

    for name in NOTE_SECTIONS:
        if name in OMIT_SECTIONS:
            continue

        content = (st.session_state.note_sections.get(name) or "").strip()
        if name == "Assessment and Plan" and not content:
            continue

        if name in NO_TITLE_SECTIONS:
            if content:
                lines.append(content)
                lines.append("")
            continue

        # default behavior for other sections (keep headers)
        if content:
            lines.append(f"{name}:\n{content}")
        else:
            lines.append(f"{name}:")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def human_join(items: list[str]) -> str:
    items = [x.strip() for x in items if x and x.strip()]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return f"{', '.join(items[:-1])}, and {items[-1]}"


def _cap_first_alpha(s: str) -> str:
    s = (s or "").strip()
    if not s:
        return ""
    chars = list(s)
    for i, ch in enumerate(chars):
        if ch.isalpha():
            chars[i] = ch.upper()
            break
    return "".join(chars)


def _norm_problem_title(s: str) -> str:
    s = (s or "").strip()
    while s and s[-1] in ".;,":
        s = s[:-1].rstrip()
    s = " ".join(s.split())
    return _cap_first_alpha(s)


def _norm_plan_paragraph(s: str) -> str:
    # Paragraph form: collapse internal newlines into spaces, preserve user punctuation.
    s = (s or "").strip()
    if not s:
        return ""
    parts = [ln.strip() for ln in s.splitlines() if ln.strip()]
    return " ".join(parts).strip()


# ----------------- PMH + meds -> note -----------------
def sync_pmh_to_note() -> None:
    selected = [opt for opt in PMH_OPTIONS if st.session_state.get(PMH_KEYS[opt], False)]
    other = (st.session_state.get("pmh_other") or "").strip()
    extras = [ln.strip() for ln in other.splitlines() if ln.strip()]

    combined = selected + extras
    dedup: dict[str, str] = {}
    for x in combined:
        k = x.casefold()
        if k not in dedup:
            dedup[k] = x

    tuples: list[tuple[str, str]] = []
    for base in dedup.values():
        disp = pmh_display(base) if base in PMH_OPTIONS else base
        tuples.append((base.casefold(), disp))

    tuples.sort(key=lambda t: t[0])
    items = [disp for _, disp in tuples]
    pmh_txt = human_join(items)

    cc = (st.session_state.get(CHIEF_COMPLAINT_KEY) or "").strip()
    # strip trailing punctuation so we can add a clean sentence-ending period
    while cc and cc[-1] in ".;,":
        cc = cc[:-1].rstrip()

    if cc:
        if pmh_txt:
            pmh_txt = f"{pmh_txt} who presented with {cc}"
        else:
            pmh_txt = f"Presented with {cc}"

    # ensure terminal punctuation when we form a sentence with CC
    if cc and pmh_txt and pmh_txt[-1] not in ".?!":
        pmh_txt += "."

    st.session_state.note_sections["PMH"] = pmh_txt


def pmh_on_toggle(_: str) -> None:
    sync_pmh_to_note()


def sync_meds_to_note() -> None:
    selected = [opt for opt in MED_OPTIONS if st.session_state.get(MED_KEYS[opt], False)]
    other = (st.session_state.get("med_other") or "").strip()

    lines: list[str] = []
    if selected:
        lines.extend([f"- {x}" for x in selected])

    if other:
        extras = [ln.strip() for ln in other.splitlines() if ln.strip()]
        lines.extend([f"- {x}" for x in extras])

    st.session_state.note_sections["Medications"] = "\n".join(lines).strip()


def med_on_toggle(_: str) -> None:
    sync_meds_to_note()
    sync_pmh_to_note()


# ----------------- Assessment & Plan: Problem objects -----------------
ProblemSource = Literal["Admission", "Unstable", "PMH", "Manual"]


class Problem(TypedDict):
    id: str
    title: str
    sources: list[ProblemSource]
    active: bool
    plan: str  # paragraph (rendered as a single paragraph in the note)


AP_PROBLEMS_KEY = "ap_problems"
AP_IMPORT_LOCKED_KEY = "ap_import_locked"

# Primary problem behavior
PRIMARY_PROBLEM_ID = "prob_primary"
PRIMARY_TITLE_WIDGET_KEY = f"ap_prob_{PRIMARY_PROBLEM_ID}_title"
AP_PRIMARY_MANUAL_KEY = "ap_primary_manual"  # user edited title vs auto-from prehospital
AP_PRIMARY_LAST_FROM_PREHOSP_KEY = "ap_primary_last_from_prehosp"

# ----------------- HARD-CODED PMH -> MED SUGGESTIONS -----------------
PMH_TO_MEDS_SUGGEST: dict[str, set[str]] = {
    # Cardiac / Vascular
    "AFib": {"Apixaban", "Warfarin", "Metoprolol", "Carvedilol"},
    "AFlutter": {"Apixaban", "Warfarin", "Metoprolol", "Carvedilol"},
    "CHF": {"Furosemide", "Spironolactone", "Metoprolol", "Carvedilol", "Lisinopril", "Losartan"},
    "Cardiomyopathy": {"Furosemide", "Spironolactone", "Metoprolol", "Carvedilol", "Lisinopril", "Losartan"},
    "CAD": {"Aspirin", "Clopidogrel", "Atorvastatin", "Rosuvastatin", "Metoprolol", "Carvedilol"},
    "PAD": {"Aspirin", "Clopidogrel", "Atorvastatin", "Rosuvastatin"},
    "HTN": {"Amlodipine", "Lisinopril", "Losartan", "Hydrochlorothiazide", "Metoprolol", "Carvedilol"},
    "HLD": {"Atorvastatin", "Rosuvastatin"},
    "CVA": {"Aspirin", "Clopidogrel", "Atorvastatin", "Rosuvastatin"},
    "VTE": {"Apixaban", "Warfarin"},
    "Mechanical heart valve": {"Warfarin"},
    "Raynaud phenomenon": {"Amlodipine"},

    # Pulm / Sleep
    "COPD": {"Albuterol inhaler", "Home O2", "Prednisone"},
    "Asthma": {"Albuterol inhaler", "Prednisone"},
    "OSA": {"CPAP"},
    "Chronic respiratory failure": {"Home O2"},
    "ILD": {"Home O2"},

    # Endocrine / Renal
    "T1DM": {"Insulin", "Metformin"},
    "T2DM": {"Insulin", "Metformin"},
    "Hypothyroidism": {"Levothyroxine"},
    "CKD": {"Lisinopril", "Losartan"},
    "ESRD on HD": set(),
    "ESRD on PD": set(),

    # GI
    "GERD": {"Omeprazole", "Pantoprazole"},
    "PUD": {"Omeprazole", "Pantoprazole"},
    "Cirrhosis": {"Spironolactone", "Furosemide"},

    # GU
    "BPH": {"Tamsulosin"},

    # Pain / Neuro / Psych
    "Gout": {"Allopurinol"},
    "Chronic pain": {"Gabapentin", "Acetaminophen"},
    "Peripheral neuropathy": {"Gabapentin"},
    "Depression": {"Sertraline", "Escitalopram", "Bupropion", "Trazodone"},
    "Anxiety": {"Sertraline", "Escitalopram"},
    "PTSD": {"Sertraline", "Escitalopram"},
    "Insomnia": {"Trazodone"},
}

SOURCE_ORDER_WEIGHT: dict[ProblemSource, int] = {"Admission": 0, "Unstable": 1, "PMH": 2, "Manual": 3}


def _is_primary_problem(p: Problem) -> bool:
    return (p.get("id") or "") == PRIMARY_PROBLEM_ID


def _home_meds_selected() -> list[str]:
    selected = [opt for opt in MED_OPTIONS if st.session_state.get(MED_KEYS[opt], False)]
    return sorted(selected, key=str.lower)


def _problem_id_for(title: str) -> str:
    base = _norm_problem_title(title).casefold()
    if not base:
        base = f"manual_{datetime.now().isoformat(timespec='seconds')}"
    h = hashlib.md5(base.encode("utf-8")).hexdigest()[:10]
    return f"prob_{h}"


def _get_problems() -> list[Problem]:
    return st.session_state.get(AP_PROBLEMS_KEY, [])


def _set_problems(probs: list[Problem]) -> None:
    st.session_state[AP_PROBLEMS_KEY] = probs


def _problem_index(pid: str) -> Optional[int]:
    probs = _get_problems()
    for i, p in enumerate(probs):
        if p["id"] == pid:
            return i
    return None


def _primary_source_weight(p: Problem) -> int:
    sources = p.get("sources") or []
    if not sources:
        return SOURCE_ORDER_WEIGHT["Manual"]
    return min(SOURCE_ORDER_WEIGHT.get(s, SOURCE_ORDER_WEIGHT["Manual"]) for s in sources)


def _ensure_primary_problem_exists() -> None:
    probs = _get_problems()
    for p in probs:
        if p.get("id") == PRIMARY_PROBLEM_ID:
            p["active"] = True
            _set_problems(probs)
            return

    probs.insert(
        0,
        {
            "id": PRIMARY_PROBLEM_ID,
            "title": "",
            "sources": ["Admission"],
            "active": True,
            "plan": "",
        },
    )
    _set_problems(probs)


def _get_primary_problem() -> Problem:
    _ensure_primary_problem_exists()
    probs = _get_problems()
    for p in probs:
        if p.get("id") == PRIMARY_PROBLEM_ID:
            return p
    return {
        "id": PRIMARY_PROBLEM_ID,
        "title": "",
        "sources": ["Admission"],
        "active": True,
        "plan": "",
    }


def sync_primary_problem_from_prehosp() -> None:
    """Primary problem title is sourced from Pre-hospital 'Reason for admission' unless user edited it in A&P."""
    _ensure_primary_problem_exists()
    probs = _get_problems()
    idx = _problem_index(PRIMARY_PROBLEM_ID)
    if idx is None:
        return

    pre = _norm_problem_title(st.session_state.get(ADMISSION_REASON_KEY) or "")
    last = (st.session_state.get(AP_PRIMARY_LAST_FROM_PREHOSP_KEY) or "").strip()
    manual = bool(st.session_state.get(AP_PRIMARY_MANUAL_KEY, False))
    cur = (probs[idx].get("title") or "").strip()

    should_sync = (not manual) or (cur.strip() == last)

    if should_sync:
        probs[idx]["title"] = pre
        st.session_state[AP_PRIMARY_LAST_FROM_PREHOSP_KEY] = pre
        st.session_state[AP_PRIMARY_MANUAL_KEY] = False
        _set_problems(probs)

        if PRIMARY_TITLE_WIDGET_KEY in st.session_state:
            st.session_state[PRIMARY_TITLE_WIDGET_KEY] = pre


def _reorder_problems_default(probs: list[Problem]) -> list[Problem]:
    """Primary always first.
    Then ACTIVE non-primary problems ordered: Admission->Unstable->PMH->Manual (stable).
    Archived problems are kept at the end (relative order preserved)."""
    primary: list[tuple[int, Problem]] = []
    active: list[tuple[int, Problem]] = []
    archived: list[tuple[int, Problem]] = []

    for i, p in enumerate(probs):
        if _is_primary_problem(p):
            primary.append((i, p))
            continue
        if p.get("active", True):
            active.append((i, p))
        else:
            archived.append((i, p))

    primary_sorted = sorted(primary, key=lambda t: t[0])
    active_sorted = sorted(active, key=lambda t: (_primary_source_weight(t[1]), t[0]))
    archived_sorted = sorted(archived, key=lambda t: t[0])
    return [p for _, p in primary_sorted] + [p for _, p in active_sorted] + [p for _, p in archived_sorted]


def _established_problem_candidates() -> list[tuple[str, ProblemSource]]:
    """Everything EXCEPT the primary admission diagnosis (problem 1)."""
    out: list[tuple[str, ProblemSource]] = []

    raw_unstable = st.session_state.get(UNSTABLE_PROBLEMS_KEY) or ""
    for line in raw_unstable.splitlines():
        t = _norm_problem_title(_clean_intervention_line(line))
        if t:
            out.append((t, "Unstable"))

    for opt in PMH_OPTIONS:
        if st.session_state.get(PMH_KEYS[opt], False):
            out.append((_norm_problem_title(pmh_display(opt)), "PMH"))

    other = (st.session_state.get("pmh_other") or "").strip()
    for line in other.splitlines():
        t = _norm_problem_title(line)
        if t:
            out.append((t, "PMH"))

    return out


def _suggest_meds_for_title(title: str, selected_meds: set[str]) -> list[str]:
    """
    Hard-coded only:
    - If the problem title exactly matches a current PMH display string (after normalization),
      suggest meds from PMH_TO_MEDS_SUGGEST for that PMH option.
    - No substring / expression parsing.
    """
    norm_title = _norm_problem_title(title)
    if not norm_title:
        return []

    suggested: set[str] = set()

    for opt, meds in PMH_TO_MEDS_SUGGEST.items():
        disp = _norm_problem_title(pmh_display(opt))
        if disp and disp.casefold() == norm_title.casefold():
            suggested |= meds

    return sorted([m for m in suggested if m in selected_meds], key=str.lower)


def sync_ap_to_note() -> None:
    _ensure_primary_problem_exists()

    probs_all = _get_problems()
    probs_active = [p for p in probs_all if p.get("active", True)]
    if not probs_active:
        st.session_state.note_sections["Assessment and Plan"] = ""
        return

    # Identify primary (may be blank early)
    primary = None
    for p in probs_active:
        if _is_primary_problem(p):
            primary = p
            break
    if primary is None:
        primary = _get_primary_problem()

    # Primary first, then other active problems
    ordered_active: list[Problem] = [primary] + [p for p in probs_active if not _is_primary_problem(p)]

    def _has_content(p: Problem) -> bool:
        title = (p.get("title") or "").strip()
        plan = (p.get("plan") or "").strip()
        return bool(title or plan)

    visible = [p for p in ordered_active if _has_content(p)]

    # If nothing meaningful entered, don't show the A&P section at all
    if not visible:
        st.session_state.note_sections["Assessment and Plan"] = ""
        return

    lines: list[str] = []
    for i, p in enumerate(visible, 1):
        raw_title = (p.get("title") or "").strip()
        title = raw_title or ("Primary admission diagnosis" if _is_primary_problem(p) else "Problem")
        header = f"{i}. {title}"

        lines.append(header)

        plan = _norm_plan_paragraph(p.get("plan") or "")
        if plan:
            lines.append(f"   {plan}")

        lines.append("")

    st.session_state.note_sections["Assessment and Plan"] = "\n".join(lines).strip()


def import_established_problems(append_new: bool = True) -> None:
    if st.session_state.get(AP_IMPORT_LOCKED_KEY, False):
        return
    st.session_state[AP_IMPORT_LOCKED_KEY] = True

    _ensure_primary_problem_exists()
    sync_primary_problem_from_prehosp()

    candidates = _established_problem_candidates()

    merged: dict[str, dict[str, Any]] = {}
    for title, src in candidates:
        t = _norm_problem_title(title)
        if not t:
            continue
        k = t.casefold()
        merged.setdefault(k, {"title": t, "sources": set()})
        merged[k]["sources"].add(src)

    probs = _get_problems()

    existing_by_title = {
        (_norm_problem_title(p.get("title") or "").casefold()): p
        for p in probs
        if (not _is_primary_problem(p)) and _norm_problem_title(p.get("title") or "")
    }

    for k, payload in merged.items():
        title = payload["title"]
        sources = sorted(list(payload["sources"]))

        if k in existing_by_title:
            p = existing_by_title[k]
            cur_sources = set(p.get("sources") or [])
            p["sources"] = sorted(list(cur_sources | set(sources)))  # type: ignore[assignment]
        else:
            if not append_new:
                continue
            pid = _problem_id_for(title)
            probs.append(
                {
                    "id": pid,
                    "title": title,
                    "sources": sources,  # type: ignore[typeddict-item]
                    "active": True,
                    "plan": "",
                }
            )

    probs = _reorder_problems_default(probs)
    _set_problems(probs)
    sync_ap_to_note()


def move_problem(pid: str, delta: int) -> None:
    """Move within ACTIVE non-primary problems only."""
    if pid == PRIMARY_PROBLEM_ID:
        return

    probs = _get_problems()
    active_indices = [i for i, p in enumerate(probs) if p.get("active", True) and (not _is_primary_problem(p))]
    idx = _problem_index(pid)
    if idx is None or idx not in active_indices:
        return

    pos = active_indices.index(idx)
    new_pos = pos + delta
    if new_pos < 0 or new_pos >= len(active_indices):
        return

    i1 = active_indices[pos]
    i2 = active_indices[new_pos]
    probs[i1], probs[i2] = probs[i2], probs[i1]
    _set_problems(probs)
    sync_ap_to_note()


def archive_problem(pid: str) -> None:
    if pid == PRIMARY_PROBLEM_ID:
        return
    idx = _problem_index(pid)
    if idx is None:
        return
    probs = _get_problems()
    probs[idx]["active"] = False
    _set_problems(probs)
    sync_ap_to_note()


def restore_problem(pid: str) -> None:
    if pid == PRIMARY_PROBLEM_ID:
        return
    idx = _problem_index(pid)
    if idx is None:
        return
    probs = _get_problems()
    probs[idx]["active"] = True
    _set_problems(probs)
    sync_ap_to_note()


def add_manual_problem() -> None:
    pid = _problem_id_for(f"manual_{datetime.now().isoformat(timespec='seconds')}")
    probs = _get_problems()
    probs.append(
        {
            "id": pid,
            "title": "",
            "sources": ["Manual"],
            "active": True,
            "plan": "",
        }
    )
    probs = _reorder_problems_default(probs)
    _set_problems(probs)
    sync_ap_to_note()


def _ensure_widget_default(key: str, value: Any) -> None:
    if key not in st.session_state:
        st.session_state[key] = value


def update_problem_field(pid: str, field: str, widget_key: str) -> None:
    idx = _problem_index(pid)
    if idx is None:
        return

    raw = st.session_state.get(widget_key, "")

    if field == "title":
        cleaned = _norm_problem_title(str(raw))
        st.session_state[widget_key] = cleaned
        raw = cleaned

        if pid == PRIMARY_PROBLEM_ID:
            last = (st.session_state.get(AP_PRIMARY_LAST_FROM_PREHOSP_KEY) or "").strip()
            if (cleaned or "").strip() != last:
                st.session_state[AP_PRIMARY_MANUAL_KEY] = True
            else:
                st.session_state[AP_PRIMARY_MANUAL_KEY] = False

    if field == "plan":
        cleaned_plan = str(raw)
        st.session_state[widget_key] = cleaned_plan
        raw = cleaned_plan

    probs = _get_problems()
    probs[idx][field] = raw  # type: ignore[literal-required]
    _set_problems(probs)
    sync_ap_to_note()


def append_home_med_sentence_to_plan(pid: str, med: str, action: str) -> None:
    """
    Button-driven: append a sentence into the problem's plan textbox (paragraph style).
    Examples:
      - "Continue atorvastatin."
      - "Hold warfarin."
    """
    action = (action or "").strip().lower()
    if action not in ("continue", "hold"):
        return

    # Only allow actions on currently selected home meds
    if med not in set(_home_meds_selected()):
        return

    idx = _problem_index(pid)
    if idx is None:
        return

    sentence = f"{action.capitalize()} {med}."
    plan_key = f"ap_prob_{pid}_plan"

    probs = _get_problems()
    cur_plan = (st.session_state.get(plan_key) or probs[idx].get("plan", "") or "").strip()

    # De-dupe (simple, case-insensitive substring check)
    if sentence.casefold() in cur_plan.casefold():
        return

    # Append as a paragraph (space-separated sentences)
    new_plan = (cur_plan + " " + sentence).strip() if cur_plan else sentence

    st.session_state[plan_key] = new_plan
    probs[idx]["plan"] = new_plan
    _set_problems(probs)
    sync_ap_to_note()


def _upgrade_ap_problem_schema() -> None:
    """Handle older saved session state shapes gracefully; strip removed fields."""
    probs = _get_problems()
    changed = False

    for p in probs:
        # Ensure required keys
        if "sources" not in p:
            p["sources"] = ["Manual"]
            changed = True
        if "active" not in p:
            p["active"] = True
            changed = True
        if "title" not in p:
            p["title"] = ""
            changed = True
        if "plan" not in p or not isinstance(p.get("plan", ""), str):
            p["plan"] = ""
            changed = True

        # Strip removed legacy keys
        for legacy in ("due_to_primary", "due_to", "meds"):
            if legacy in p:
                try:
                    del p[legacy]
                    changed = True
                except Exception:
                    pass

    if changed:
        _set_problems(probs)


def sync_prehosp_to_note() -> None:
    """Write Subjective + EMS + ED Course content into note headers."""
    subj = (st.session_state.get(PREHOSP_SUBJECTIVE_KEY) or "").strip()
    ems = (st.session_state.get(PREHOSP_EMS_KEY) or "").strip()

    st.session_state.note_sections["Subjective"] = subj

    if ems:
        st.session_state.note_sections["EMS"] = (
            "The patient arrived via ambulance. The out-of-hospital team noted " + ems
        )
    else:
        st.session_state.note_sections["EMS"] = ""

    alt = (st.session_state.get(ALT_ED_COURSE_KEY) or "").strip()
    if alt:
        st.session_state.note_sections["ED Course"] = (
            "In the emergency department, " + _ensure_terminal_punct(alt)
        )
        sync_primary_problem_from_prehosp()
        sync_ap_to_note()
        return

    reason = (st.session_state.get(ADMISSION_REASON_KEY) or "").strip()
    while reason and reason.endswith("."):
        reason = reason[:-1].rstrip()

    raw_obj = st.session_state.get(ED_OBJECTIVE_FINDINGS_KEY) or ""
    objective_items: list[str] = []
    for line in raw_obj.splitlines():
        cleaned = _clean_intervention_line(line)
        if cleaned:
            objective_items.append(cleaned)

    raw_unstable = st.session_state.get(UNSTABLE_PROBLEMS_KEY) or ""
    unstable_items: list[str] = []
    for line in raw_unstable.splitlines():
        cleaned = _clean_intervention_line(line)
        if cleaned:
            unstable_items.append(cleaned)

    raw = st.session_state.get(ED_INTERVENTIONS_KEY) or ""
    items: list[str] = []
    for line in raw.splitlines():
        cleaned = _clean_intervention_line(line)
        if cleaned:
            items.append(cleaned)

    sentences: list[str] = []

    # Reason for admission sentence (first)
    if reason:
        if objective_items:
            # No "(see comprehensive objective findings below)" when we're explicitly listing findings
            sentences.append(
                "During evaluation and management in the emergency department, "
                f"it was determined that the patient needs admission for {reason}."
            )
        else:
            sentences.append(
                "During evaluation and management in the emergency department (see comprehensive objective findings below), "
                f"it was determined that the patient needs admission for {reason}."
            )

    # Unstable problems sentence (second)
    if unstable_items:
        sentences.append(f"They were also found to have {human_join(unstable_items)}.")

    # Objective findings sentence (third — after reason + unstable)
    if objective_items:
        findings = "; ".join(objective_items)
        sentences.append(f"Selected objective findings include: {findings}.")

    # ED interventions sentence (last)
    if items:
        sentences.append(f"They have so far been managed with {human_join(items)}.")

    st.session_state.note_sections["ED Course"] = " ".join(sentences).strip()

    sync_primary_problem_from_prehosp()
    sync_ap_to_note()


# ----------------- Persistence (autosave to disk) -----------------
AUTOSAVE_DIR = Path("data") / "autosave"
AUTOSAVE_DIR.mkdir(parents=True, exist_ok=True)

_DRAFT_ID_KEY = "_draft_id"
_AUTOSAVE_LOADED_KEY = "_autosave_loaded"
_CLEAR_CONFIRM_KEY = "_clear_confirm"


def _safe_slug(s: str) -> str:
    s = (s or "").strip() or "default"
    out: list[str] = []
    for ch in s:
        if ch.isalnum():
            out.append(ch.lower())
        elif ch in ("-", "_"):
            out.append(ch)
        else:
            out.append("_")
    return "".join(out).strip("_")[:64] or "default"


def _draft_path() -> Path:
    if _DRAFT_ID_KEY not in st.session_state:
        st.session_state[_DRAFT_ID_KEY] = "default"
    draft_id = _safe_slug(str(st.session_state[_DRAFT_ID_KEY]))
    return AUTOSAVE_DIR / f"{draft_id}.json"


def _is_jsonable(v) -> bool:
    try:
        json.dumps(v)
        return True
    except Exception:
        return False


# ---- Autosave: skip transient trigger-widget keys (buttons, etc.) ----
_PERSIST_SKIP_PREFIXES = (
    "add_", "rem_",
    "bgd_add_", "bgd_rem_",
    "ap_q_",
)


def _skip_persist_key(k: str) -> bool:
    if k in (AI_RESULT_KEY, AI_RESULT_RAW_KEY, AI_ERROR_KEY):
        return True
    if not k:
        return True
    if k.startswith("FormSubmitter:"):
        return True
    if k.endswith("_btn"):
        return True
    if k.startswith(_PERSIST_SKIP_PREFIXES):
        return True
    return False


def load_autosave() -> None:
    """Load saved session_state from disk once per Streamlit session."""
    if st.session_state.get(_AUTOSAVE_LOADED_KEY, False):
        return

    path = _draft_path()
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                for k, v in data.items():
                    if _skip_persist_key(str(k)):
                        continue
                    st.session_state[k] = v
        except Exception:
            pass

    st.session_state[_AUTOSAVE_LOADED_KEY] = True


def save_autosave() -> None:
    """Save json-serializable session_state to disk."""
    path = _draft_path()

    payload = {}
    for k, v in st.session_state.items():
        if k == _AUTOSAVE_LOADED_KEY:
            continue
        if _skip_persist_key(str(k)):
            continue
        if _is_jsonable(v):
            payload[k] = v

    try:
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    except Exception:
        pass


def clear_autosave() -> None:
    """Delete saved draft file and reset current session (keeps draft id)."""
    path = _draft_path()
    try:
        if path.exists():
            path.unlink()
    except Exception:
        pass

    draft_id = st.session_state.get(_DRAFT_ID_KEY, "default")
    st.session_state.clear()
    st.session_state[_DRAFT_ID_KEY] = draft_id
    st.rerun()


# ---------- State ----------
def init_state() -> None:
    if "note_sections" not in st.session_state:
        st.session_state.note_sections = {name: "" for name in NOTE_SECTIONS}
    else:
        for name in NOTE_SECTIONS:
            st.session_state.note_sections.setdefault(name, "")

    # PMH checkbox state
    for opt in PMH_OPTIONS:
        k = PMH_KEYS[opt]
        if k not in st.session_state:
            st.session_state[k] = False

    st.session_state.setdefault("pmh_other", "")
    st.session_state.setdefault(CHIEF_COMPLAINT_KEY, "")

    for k in PMH_DETAIL_KEYS.values():
        st.session_state.setdefault(k, "")

    # Medications checkbox state
    for opt in MED_OPTIONS:
        k = MED_KEYS[opt]
        st.session_state.setdefault(k, False)

    st.session_state.setdefault("med_other", "")

    # Background (visits) checkbox state
    for enc in VISITS_ENCOUNTERS:
        ck = VISITS_KEYS[enc["id"]]
        st.session_state.setdefault(ck, False)

    # Background (visits) counts + base instance fields
    for enc in VISITS_GENERAL_ENCOUNTERS + VISITS_SPECIALTY_ENCOUNTERS:
        ckey = visits_count_key(enc["id"])
        st.session_state.setdefault(ckey, 1)
        ensure_encounter_instance(enc["id"], 0)

    st.session_state.setdefault(VIS_ADM_COUNT_KEY, 1)
    ensure_admission_instance(0)

    st.session_state.setdefault(VISITS_FREE_TEXT_KEY, "")

    # Background (data) checkbox state
    for item in BGD_ITEMS:
        ck = BGD_KEYS[item["id"]]
        st.session_state.setdefault(ck, False)

    for item in BGD_ITEMS:
        ckey = bgd_count_key(item["id"])
        st.session_state.setdefault(ckey, 1)
        ensure_bgd_instance(item["id"], 0)

    st.session_state.setdefault(BGD_FREE_TEXT_KEY, "")

    # Pre-hospital free text
    st.session_state.setdefault(PREHOSP_SUBJECTIVE_KEY, "")
    st.session_state.setdefault(PREHOSP_EMS_KEY, "")
    st.session_state.setdefault(ADMISSION_REASON_KEY, "")
    st.session_state.setdefault(UNSTABLE_PROBLEMS_KEY, "")
    st.session_state.setdefault(ED_INTERVENTIONS_KEY, "")
    st.session_state.setdefault(ALT_ED_COURSE_KEY, "")
    st.session_state.setdefault(ED_OBJECTIVE_FINDINGS_KEY, "")

    # A&P state
    st.session_state.setdefault(AP_PROBLEMS_KEY, [])
    st.session_state.setdefault(AP_PRIMARY_MANUAL_KEY, False)
    st.session_state.setdefault(AP_PRIMARY_LAST_FROM_PREHOSP_KEY, "")
    st.session_state.setdefault(AP_IMPORT_LOCKED_KEY, False)

    _ensure_primary_problem_exists()
    _upgrade_ap_problem_schema()

    # AI Review
    st.session_state.setdefault(AI_FACTS_KEY, "")
    st.session_state.setdefault(AI_QUESTIONS_KEY, "")
    st.session_state.setdefault(AI_RESULT_KEY, None)
    st.session_state.setdefault(AI_RESULT_RAW_KEY, "")
    st.session_state.setdefault(AI_ERROR_KEY, "")



load_autosave()
init_state()

# Prime note content once on load (safe no-op if empty)
sync_pmh_to_note()
sync_meds_to_note()
sync_visits_to_note()
sync_data_to_note()
sync_prehosp_to_note()
sync_ap_to_note()


# ---------- UI ----------
st.title("Admission Note Builder")

tabs = st.tabs(TAB_SECTIONS)

for tab, name in zip(tabs, TAB_SECTIONS):
    with tab:
        st.subheader(name)

        if name == "PMH":
            ncols = 3
            cols = st.columns(ncols)
            per_col = math.ceil(len(PMH_OPTIONS) / ncols)

            for c in range(ncols):
                start = c * per_col
                end = min(start + per_col, len(PMH_OPTIONS))
                with cols[c]:
                    for opt in PMH_OPTIONS[start:end]:
                        st.checkbox(
                            opt,
                            key=PMH_KEYS[opt],
                            on_change=pmh_on_toggle,
                            args=(opt,),
                        )

            with st.expander("PMH parentheses (optional quick prompts)", expanded=True):
                ncols = 3
                cols = st.columns(ncols)

                visible_prompts = [
                    p for p in PMH_DETAIL_PROMPTS
                    if st.session_state.get(PMH_KEYS.get(p["opt"], ""), False)
                ]

                for i, p in enumerate(visible_prompts):
                    with cols[i % ncols]:
                        wtype = p["type"]

                        if wtype == "text_input":
                            st.text_input(
                                p["label"],
                                key=p["key"],
                                placeholder=p.get("placeholder", ""),
                                on_change=sync_pmh_to_note,
                            )
                        elif wtype == "selectbox":
                            st.selectbox(
                                p["label"],
                                options=p.get("options", [""]),
                                key=p["key"],
                                on_change=sync_pmh_to_note,
                                help=p.get("help", None),
                            )
                        else:
                            st.warning(f"Unknown PMH detail prompt type: {wtype}")

            st.text_area(
                "Other PMH (one per line)",
                key="pmh_other",
                height=120,
                on_change=sync_pmh_to_note,
                placeholder="e.g.\nCrohn's disease\nSickle cell disease",
            )

            st.text_input(
                "Chief complaint (optional)",
                key=CHIEF_COMPLAINT_KEY,
                placeholder="e.g., shortness of breath",
                on_change=sync_pmh_to_note,
            )

            sync_pmh_to_note()

        elif name == "Medications":
            ncols = 3
            cols = st.columns(ncols)
            per_col = math.ceil(len(MED_OPTIONS) / ncols)

            for c in range(ncols):
                start = c * per_col
                end = min(start + per_col, len(MED_OPTIONS))
                with cols[c]:
                    for opt in MED_OPTIONS[start:end]:
                        st.checkbox(
                            opt,
                            key=MED_KEYS[opt],
                            on_change=med_on_toggle,
                            args=(opt,),
                        )

            st.text_area(
                "Other meds (one per line)",
                key="med_other",
                height=120,
                on_change=sync_meds_to_note,
                placeholder="e.g.\nDulaglutide weekly\nEntresto\nIron supplement",
            )

            sync_meds_to_note()

        elif name == "Background (visits)":
            enc_groups = [
                ("General", VISITS_GENERAL_ENCOUNTERS),
                ("Specialist visits", VISITS_SPECIALTY_ENCOUNTERS),
                ("Admission", [VISITS_ADMISSION]),
            ]

            for group_title, group in enc_groups:
                st.markdown(f"*{group_title}*")
                ncols = 3
                cols = st.columns(ncols)
                per_col = math.ceil(len(group) / ncols) if group else 1

                for c in range(ncols):
                    start = c * per_col
                    end = min(start + per_col, len(group))
                    with cols[c]:
                        for enc in group[start:end]:
                            st.checkbox(
                                enc["label"],
                                key=VISITS_KEYS[enc["id"]],
                                on_change=visits_on_toggle,
                                args=(enc["id"],),
                            )

                st.write("")

            admission_selected = st.session_state.get(VISITS_KEYS["admission"], False)

            for enc in VISITS_GENERAL_ENCOUNTERS + VISITS_SPECIALTY_ENCOUNTERS:
                enc_id = enc["id"]
                if not st.session_state.get(VISITS_KEYS[enc_id], False):
                    continue

                label = _encounter_display(enc)
                ckey = visits_count_key(enc_id)
                count = int(st.session_state.get(ckey, 1) or 1)
                count = max(1, min(MAX_BG_INSTANCES, count))
                st.session_state[ckey] = count

                for i in range(count):
                    ensure_encounter_instance(enc_id, i)

                    # First row: Date + What happened + Add/Remove (no separate header row)
                    if i == 0:
                        d1, d2, b_add, b_rem = st.columns([1, 3, 1, 1])
                    else:
                        d1, d2 = st.columns([1, 3])

                    with d1:
                        st.text_input(
                            f"{label} #{i+1} — Date (M/D/YY)",
                            key=visits_date_key(enc_id, i),
                            placeholder="e.g., 1/7/26",
                            on_change=sync_visits_to_note,
                        )

                    with d2:
                        st.text_input(
                            f"{label} #{i+1} — What happened",
                            key=visits_detail_key(enc_id, i),
                            placeholder="type for...",
                            on_change=sync_visits_to_note,
                        )

                    if i == 0:
                        with b_add:
                            _label_spacer()
                            st.button(
                                "Add another",
                                key=f"add_{enc_id}",
                                on_click=inc_encounter,
                                args=(enc_id,),
                                use_container_width=True,
                                disabled=(count >= MAX_BG_INSTANCES),
                            )
                        with b_rem:
                            _label_spacer()
                            st.button(
                                "Remove last",
                                key=f"rem_{enc_id}",
                                on_click=dec_encounter,
                                args=(enc_id,),
                                use_container_width=True,
                            )

            if admission_selected:
                adm_count = int(st.session_state.get(VIS_ADM_COUNT_KEY, 1) or 1)
                adm_count = max(1, min(MAX_BG_INSTANCES, adm_count))
                st.session_state[VIS_ADM_COUNT_KEY] = adm_count

                for i in range(adm_count):
                    ensure_admission_instance(i)

                    if i == 0:
                        c_where, c_start, c_end, c_detail, b_add, b_rem = st.columns([0.9, 1, 1, 2.2, 1, 1])
                    else:
                        c_where, c_start, c_end, c_detail = st.columns([0.9, 1, 1, 2.2])

                    with c_where:
                        st.radio(
                            f"Admission #{i+1} — Where",
                            options=["here", "OSH"],
                            key=adm_where_key(i),
                            horizontal=True,
                            on_change=sync_visits_to_note,
                        )

                    with c_start:
                        st.text_input(
                            f"Admission #{i+1} — Start date (M/D/YY)",
                            key=adm_start_key(i),
                            placeholder="e.g., 1/3/26",
                            on_change=sync_visits_to_note,
                        )

                    with c_end:
                        st.text_input(
                            f"Admission #{i+1} — End date (M/D/YY)",
                            key=adm_end_key(i),
                            placeholder="e.g., 1/5/26",
                            on_change=sync_visits_to_note,
                        )

                    with c_detail:
                        st.text_input(
                            f"Admission #{i+1} — What happened",
                            key=adm_detail_key(i),
                            placeholder="e.g., treated for CHF exacerbation; discharged on increased diuretics",
                            on_change=sync_visits_to_note,
                        )

                    if i == 0:
                        with b_add:
                            _label_spacer()
                            st.button(
                                "Add another",
                                key="add_adm",
                                on_click=inc_admission,
                                use_container_width=True,
                                disabled=(adm_count >= MAX_BG_INSTANCES),
                            )
                        with b_rem:
                            _label_spacer()
                            st.button(
                                "Remove last",
                                key="rem_adm",
                                on_click=dec_admission,
                                use_container_width=True,
                            )

            st.text_area(
                "Additional background (optional)",
                key=VISITS_FREE_TEXT_KEY,
                height=160,
                placeholder="Anything else you want in Background (visits).",
                on_change=sync_visits_to_note,
            )

            sync_visits_to_note()

        elif name == "Background (data)":
            data_groups = [
                ("Imaging / studies", BGD_IMAGING_STUDIES),
                ("Labs", BGD_LABS),
            ]

            for group_title, group in data_groups:
                st.markdown(f"*{group_title}*")
                ncols = 3
                cols = st.columns(ncols)
                per_col = math.ceil(len(group) / ncols) if group else 1

                for c in range(ncols):
                    start = c * per_col
                    end = min(start + per_col, len(group))
                    with cols[c]:
                        for item in group[start:end]:
                            st.checkbox(
                                item["label"],
                                key=BGD_KEYS[item["id"]],
                                on_change=bgd_on_toggle,
                                args=(item["id"],),
                            )
                st.write("")

            # ---- Imaging / studies details ----
            for item in BGD_IMAGING_STUDIES:
                item_id = item["id"]
                if not st.session_state.get(BGD_KEYS[item_id], False):
                    continue

                label = item["label"]
                ckey = bgd_count_key(item_id)
                count = int(st.session_state.get(ckey, 1) or 1)
                count = max(1, min(MAX_BG_INSTANCES, count))
                st.session_state[ckey] = count

                for i in range(count):
                    ensure_bgd_instance(item_id, i)

                    # First row: Date + Result + Add/Remove (no separate header row)
                    if i == 0:
                        d1, d2, b_add, b_rem = st.columns([1, 3, 1, 1])
                    else:
                        d1, d2 = st.columns([1, 3])

                    with d1:
                        st.text_input(
                            f"{label} #{i+1} — Date (M/D/YY)",
                            key=bgd_date_key(item_id, i),
                            placeholder="e.g., 1/7/26",
                            on_change=sync_data_to_note,
                        )

                    with d2:
                        st.text_input(
                            f"{label} #{i+1} — Result summary",
                            key=bgd_detail_key(item_id, i),
                            placeholder="e.g., EF 35%; global hypokinesis; no pericardial effusion",
                            on_change=sync_data_to_note,
                        )

                    if i == 0:
                        with b_add:
                            _label_spacer()
                            st.button(
                                "Add another",
                                key=f"bgd_add_{item_id}",
                                on_click=inc_bgd,
                                args=(item_id,),
                                use_container_width=True,
                                disabled=(count >= MAX_BG_INSTANCES),
                            )
                        with b_rem:
                            _label_spacer()
                            st.button(
                                "Remove last",
                                key=f"bgd_rem_{item_id}",
                                on_click=dec_bgd,
                                args=(item_id,),
                                use_container_width=True,
                            )

                st.write("")

            # ---- Labs details ----
            if st.session_state.get(BGD_KEYS["lab"], False):
                item_id = "lab"
                ckey = bgd_count_key(item_id)
                count = int(st.session_state.get(ckey, 1) or 1)
                count = max(1, min(MAX_BG_INSTANCES, count))
                st.session_state[ckey] = count

                for i in range(count):
                    ensure_bgd_instance(item_id, i)

                    # First row: Date + Lab name + Notes + Add/Remove
                    if i == 0:
                        c1, c2, c3, b_add, b_rem = st.columns([1, 1, 2, 1, 1])
                    else:
                        c1, c2, c3 = st.columns([1, 1, 2])

                    with c1:
                        st.text_input(
                            f"Lab #{i+1} — Date (M/D/YY)",
                            key=bgd_date_key(item_id, i),
                            placeholder="e.g., 1/7/26",
                            on_change=sync_data_to_note,
                        )
                    with c2:
                        st.text_input(
                            f"Lab #{i+1} — Lab name",
                            key=bgd_lab_name_key(i),
                            placeholder="e.g., Troponin, BNP, Cr, Lactate",
                            on_change=sync_data_to_note,
                        )
                    with c3:
                        st.text_input(
                            f"Lab #{i+1} — Notes / result (optional)",
                            key=bgd_detail_key(item_id, i),
                            placeholder="e.g., 0.24 → 0.31 → 0.18; no ischemic ECG changes",
                            on_change=sync_data_to_note,
                        )

                    if i == 0:
                        with b_add:
                            _label_spacer()
                            st.button(
                                "Add another",
                                key="bgd_add_lab",
                                on_click=inc_bgd,
                                args=(item_id,),
                                use_container_width=True,
                                disabled=(count >= MAX_BG_INSTANCES),
                            )
                        with b_rem:
                            _label_spacer()
                            st.button(
                                "Remove last",
                                key="bgd_rem_lab",
                                on_click=dec_bgd,
                                args=(item_id,),
                                use_container_width=True,
                            )

                st.write("")

            st.text_area(
                "Additional data (optional)",
                key=BGD_FREE_TEXT_KEY,
                height=160,
                placeholder="Anything else you want in Background (data).",
                on_change=sync_data_to_note,
            )

            sync_data_to_note()

        elif name == "Pre-hospital":

            def _hdr(title: str, subtitle: str) -> None:
                st.markdown(
                    '<div style="display:flex; align-items:baseline; gap:0.5rem; margin-bottom:-0.25rem;">'
                    f'<div style="font-weight:600;">{title}</div>'
                    '<div style="color:rgba(49, 51, 63, 0.6); font-size:0.85rem;">'
                    f"{subtitle}"
                    "</div>"
                    "</div>",
                    unsafe_allow_html=True,
                )

            # Subjective
            _hdr("Subjective", "")
            st.text_area(
                label="Subjective",
                key=PREHOSP_SUBJECTIVE_KEY,
                height=180,
                placeholder="Patient-reported story / symptoms / context...",
                on_change=sync_prehosp_to_note,
                label_visibility="collapsed",
            )

            # EMS
            _hdr("EMS", "The patient arrived via ambulance. The out-of-hospital team noted")
            st.text_area(
                label="EMS",
                key=PREHOSP_EMS_KEY,
                height=180,
                placeholder="EMS report / scene info / vitals / interventions...",
                on_change=sync_prehosp_to_note,
                label_visibility="collapsed",
            )

            # Reason for admission
            _hdr(
                "Reason for admission",
                "During evaluation and management in the emergency department (see comprehensive objective findings below), "
                "it was determined that the patient needs admission for",
            )
            st.text_input(
                label="Reason for admission",
                key=ADMISSION_REASON_KEY,
                placeholder="e.g., pneumonia, CHF exacerbation, sepsis, etc.",
                on_change=sync_prehosp_to_note,
                label_visibility="collapsed",
            )

            # Unstable problems
            _hdr("Unstable problems", "They were also found to have")
            st.text_area(
                label="Unstable problems (one per line)",
                key=UNSTABLE_PROBLEMS_KEY,
                height=110,
                placeholder="e.g.\nHypotension requiring pressor\nAF with RVR\nHypoxia requiring BiPAP",
                on_change=sync_prehosp_to_note,
                label_visibility="collapsed",
            )

            # ED interventions
            _hdr("ED interventions", "They have so far been managed with")
            st.text_area(
                label="ED interventions (one per line)",
                key=ED_INTERVENTIONS_KEY,
                height=140,
                placeholder="e.g.\nCeftriaxone\nAzithromycin\nFurosemide",
                on_change=sync_prehosp_to_note,
                label_visibility="collapsed",
            )

            # (Optional) Objective findings
            _hdr("(Optional) Objective findings", "")
            st.text_area(
                label="(Optional) Objective findings",
                key=ED_OBJECTIVE_FINDINGS_KEY,
                height=120,
                placeholder="One finding per line...\nHypoxia requiring 4L NC\nLactate 3.2\nCXR: RLL infiltrate",
                on_change=sync_prehosp_to_note,
                label_visibility="collapsed",
            )

            # Alternate ED Course
            _hdr("(Alternate) ED Course", "")
            st.text_area(
                label="(Alternate) ED Course",
                key=ALT_ED_COURSE_KEY,
                height=140,
                placeholder="If filled, overrides the template above.",
                on_change=sync_prehosp_to_note,
                label_visibility="collapsed",
            )

        elif name == "Assessment and Plan":
            _ensure_primary_problem_exists()
            _upgrade_ap_problem_schema()
            sync_primary_problem_from_prehosp()

            import_locked = bool(st.session_state.get(AP_IMPORT_LOCKED_KEY, False))

            top1, top2 = st.columns([1, 1])
            with top1:
                st.button(
                    "Import established problems",
                    key="ap_import_btn",
                    on_click=import_established_problems,
                    use_container_width=True,
                    disabled=import_locked,
                    help="Disabled after first import. Use 'Clear all data' to reset.",
                )
                if import_locked:
                    st.caption("Import established problems is locked until you click 'Clear all data'.")

            with top2:
                st.button(
                    "Add custom problem",
                    key="ap_add_custom_btn",
                    on_click=add_manual_problem,
                    use_container_width=True,
                )

            selected_meds = _home_meds_selected()

            if not selected_meds:
                st.info("Select home meds in the Medications tab to enable medication action buttons for PMH problems.")

            probs = _get_problems()

            # --- Primary admission diagnosis (Problem 1) ---
            primary = _get_primary_problem()

            st.markdown(
                '<div style="display:flex; align-items:baseline; gap:0.5rem; margin-bottom:-0.25rem;">'
                '<div style="font-weight:700;">Primary Admission Diagnosis</div>'
                '<div style="color:rgba(49, 51, 63, 0.6); font-size:0.85rem;">'
                "from Pre-hospital &#x2192; Reason for admission"
                "</div>"
                "</div>",
                unsafe_allow_html=True,
            )

            primary_title_key = f"ap_prob_{PRIMARY_PROBLEM_ID}_title"
            _ensure_widget_default(primary_title_key, primary.get("title", ""))

            st.text_input(
                label="Primary Admission Diagnosis",
                key=primary_title_key,
                label_visibility="collapsed",
                on_change=update_problem_field,
                args=(PRIMARY_PROBLEM_ID, "title", primary_title_key),
                placeholder="e.g., Community-acquired pneumonia",
            )

            primary_plan_key = f"ap_prob_{PRIMARY_PROBLEM_ID}_plan"
            _ensure_widget_default(primary_plan_key, primary.get("plan", ""))
            st.text_area(
                "Plan",
                key=primary_plan_key,
                height=130,
                on_change=update_problem_field,
                args=(PRIMARY_PROBLEM_ID, "plan", primary_plan_key),
                placeholder="Plan",
            )

            st.markdown("---")

            # --- Other problems ---
            active_non_primary = [p for p in probs if p.get("active", True) and (not _is_primary_problem(p))]
            archived_non_primary = [p for p in probs if (not p.get("active", True)) and (not _is_primary_problem(p))]
            visible = active_non_primary

            if not visible:
                st.markdown(
                    "No additional problems yet. Click **Import established problems** to pull in PMH + unstable problems, "
                    "or click **Add custom problem**."
                )
            else:
                active_ids = [p["id"] for p in active_non_primary]

                first = True
                for p in visible:
                    pid = p["id"]
                    is_active = bool(p.get("active", True))

                    active_pos = active_ids.index(pid) if (is_active and pid in active_ids) else -1
                    note_num = (active_pos + 2) if is_active else None

                    if not first:
                        st.markdown("---")
                    first = False

                    sources = p.get("sources") or []
                    is_pmh_only = set(sources) == {"PMH"}

                    title_key = f"ap_prob_{pid}_title"
                    _ensure_widget_default(title_key, p.get("title", ""))

                    # Single-line header via the textbox label (reduces vertical sprawl)
                    src_txt = " / ".join(sources).strip()
                    if note_num is not None:
                        problem_label = f"Problem #{note_num}" + (f" ({src_txt})" if src_txt else "")
                    else:
                        problem_label = "Problem" + (f" ({src_txt})" if src_txt else "")

                    st.text_input(
                        problem_label,
                        key=title_key,
                        on_change=update_problem_field,
                        args=(pid, "title", title_key),
                        placeholder="e.g., Acute kidney injury",
                    )

                    plan_key = f"ap_prob_{pid}_plan"
                    _ensure_widget_default(plan_key, p.get("plan", ""))
                    st.text_area(
                        "Plan",
                        key=plan_key,
                        height=130,
                        on_change=update_problem_field,
                        args=(pid, "plan", plan_key),
                        placeholder="Plan",
                    )

                    # --- Quick med action buttons (PMH problems only; meds are hard-coded) ---
                    if is_active and selected_meds and is_pmh_only:
                        meds_for_buttons = _suggest_meds_for_title(p.get("title", ""), set(selected_meds))

                        if meds_for_buttons:
                            with st.expander("Home med actions", expanded=False):
                                for med in meds_for_buttons:
                                    c1, c2 = st.columns(2)
                                    with c1:
                                        st.button(
                                            f"Continue {med}",
                                            key=f"ap_q_{pid}_{hashlib.md5(f'{med}:continue'.encode()).hexdigest()[:8]}",
                                            on_click=append_home_med_sentence_to_plan,
                                            args=(pid, med, "continue"),
                                            use_container_width=True,
                                        )
                                    with c2:
                                        st.button(
                                            f"Hold {med}",
                                            key=f"ap_q_{pid}_{hashlib.md5(f'{med}:hold'.encode()).hexdigest()[:8]}",
                                            on_click=append_home_med_sentence_to_plan,
                                            args=(pid, med, "hold"),
                                            use_container_width=True,
                                        )

            # --- Bottom: compact problem manager (no details) ---
            st.markdown("---")
            st.caption("Manage problems (reorder / archive)")

            pid_to_p: dict[str, Problem] = {p["id"]: p for p in probs if not _is_primary_problem(p)}
            active_ids = [p["id"] for p in active_non_primary]

            if active_non_primary:
                for i, pid in enumerate(active_ids):
                    p = pid_to_p[pid]
                    title = (p.get("title") or "").strip() or "Untitled problem"

                    up_disabled = (i <= 0)
                    dn_disabled = (i >= len(active_ids) - 1)

                    c_title, c_up, c_dn, c_arch = st.columns([0.88, 0.04, 0.04, 0.04])

                    with c_title:
                        st.markdown(f"**{i+2}.** {title}")

                    with c_up:
                        st.button(
                            "↑",
                            key=f"ap_mgmt_up_{pid}_btn",
                            on_click=move_problem,
                            args=(pid, -1),
                            disabled=up_disabled,
                            help="Move up",
                            use_container_width=True,
                        )

                    with c_dn:
                        st.button(
                            "↓",
                            key=f"ap_mgmt_dn_{pid}_btn",
                            on_click=move_problem,
                            args=(pid, +1),
                            disabled=dn_disabled,
                            help="Move down",
                            use_container_width=True,
                        )

                    with c_arch:
                        st.button(
                            "🗄",
                            key=f"ap_mgmt_arch_{pid}_btn",
                            on_click=archive_problem,
                            args=(pid,),
                            help="Archive",
                            use_container_width=True,
                        )

            else:
                st.caption("No non-primary problems yet.")

            # Archived list (minimal) — always visible as an expander
            st.markdown("<div style='height:0.25rem;'></div>", unsafe_allow_html=True)
            with st.expander("Archived problems", expanded=False):
                if not archived_non_primary:
                    st.caption("No archived problems.")
                else:
                    for p in archived_non_primary:
                        pid = p["id"]
                        title = (p.get("title") or "").strip() or "Untitled problem"
                        c_title, c_rest = st.columns([0.80, 0.20])
                        with c_title:
                            st.markdown(
                                f"<span style='color:rgba(49,51,63,0.6);'>{title}</span>",
                                unsafe_allow_html=True,
                            )
                        with c_rest:
                            st.button(
                                "↩︎ Restore",
                                key=f"ap_mgmt_rest_{pid}_btn",
                                on_click=restore_problem,
                                args=(pid,),
                                use_container_width=True,
                            )

            sync_ap_to_note()

        elif name == "AI Review":
            st.caption("Tip: Avoid direct patient identifiers if you plan to send this to an external API.")

            st.text_area(
                "Additional facts for AI (one per line)",
                key=AI_FACTS_KEY,
                height=160,
                placeholder="e.g.\nBaseline Cr 1.1\nHas a mechanical valve\nLives alone; limited supports",
            )

            st.text_area(
                "Questions for AI (one per line)",
                key=AI_QUESTIONS_KEY,
                height=160,
                placeholder="e.g.\nShould I order a CT PE?\nAny medication interactions to watch?\nWhat labs should I trend overnight?",
            )

            c1, c2 = st.columns([1, 1])
            with c1:
                if st.button("Run AI Review", key="ai_review_run_btn", use_container_width=True):
                    with st.spinner("Running AI review..."):
                        try:
                            run_ai_review()
                        except Exception as e:
                            st.session_state[AI_ERROR_KEY] = str(e)

            with c2:
                if st.button("Clear AI Output", key="ai_review_clear_btn", use_container_width=True):
                    st.session_state[AI_RESULT_KEY] = None
                    st.session_state[AI_RESULT_RAW_KEY] = ""
                    st.session_state[AI_ERROR_KEY] = ""

            err = (st.session_state.get(AI_ERROR_KEY) or "").strip()
            if err:
                st.error(err)

            result = st.session_state.get(AI_RESULT_KEY)

            if isinstance(result, dict):
                st.markdown("### 1) Ideas to improve management of listed A&P problems")
                for item in result.get("management_improvements", []):
                    st.markdown(f"**Problem {item.get('problem_number')}: {item.get('problem_title','')}**")
                    sugg = item.get("suggestions") or []
                    if sugg:
                        st.markdown("\n".join([f"- {s}" for s in sugg]))
                    miss = item.get("missing_info") or []
                    if miss:
                        st.markdown("*Missing info to refine this:*")
                        st.markdown("\n".join([f"- {m}" for m in miss]))
                    st.write("")

                st.markdown("### 2) Can’t-miss / rare differentials worth considering")
                for d in result.get("cant_miss_or_rare_differentials", []):
                    probs = d.get("applies_to_problem_numbers") or []
                    st.markdown(f"**{d.get('differential','')}**  (applies to problems: {', '.join(map(str, probs)) if probs else '—'})")
                    why = (d.get("why_consider") or "").strip()
                    if why:
                        st.markdown(f"- **Why consider:** {why}")
                    rflags = d.get("red_flags") or []
                    if rflags:
                        st.markdown("- **Red flags:**")
                        st.markdown("\n".join([f"  - {rf}" for rf in rflags]))
                    steps = d.get("suggested_workup_or_next_steps") or []
                    if steps:
                        st.markdown("- **Suggested workup / next steps:**")
                        st.markdown("\n".join([f"  - {stp}" for stp in steps]))
                    st.write("")

                st.markdown("### 3) Answers to your specific questions")
                qs = result.get("answers_to_user_questions", []) or []
                if not qs:
                    st.info("No questions provided in the Questions box.")
                for qa in qs:
                    st.markdown(f"**Question:** {qa.get('question','')}")
                    st.markdown(f"**Answer:** {qa.get('answer','')}")
                    st.write("")

                notes = result.get("global_safety_notes") or []
                if notes:
                    st.markdown("### Safety notes")
                    st.markdown("\n".join([f"- {n}" for n in notes]))

            elif (st.session_state.get(AI_RESULT_RAW_KEY) or "").strip():
                st.warning("AI returned output, but it could not be parsed as JSON. Showing raw output:")
                st.code(st.session_state.get(AI_RESULT_RAW_KEY) or "", language="json")

            with st.expander("Model instructions (system prompt)", expanded=False):
                st.code(AI_REVIEW_SYSTEM_INSTRUCTIONS, language="text")

            with st.expander("Payload sent to the model (JSON)", expanded=False):
                st.code(json.dumps(build_ai_review_payload(), indent=2, ensure_ascii=False), language="json")


        else:
            st.write("")

st.divider()

st.subheader("Current note text (copy/paste)")
note_text = build_note_text()
st.code(note_text, language="text")


# ---- Clear all data (UI) ----
with st.sidebar:
    st.markdown("---")
    st.subheader("Danger zone")

    if st.button("Clear all data", key="clear_all_btn", use_container_width=True):
        st.session_state[_CLEAR_CONFIRM_KEY] = True

    if st.session_state.get(_CLEAR_CONFIRM_KEY, False):
        st.error("This will erase all inputs and delete the autosaved draft for this device.")
        if st.button("Confirm clear", key="confirm_clear_btn", use_container_width=True):
            st.session_state[_CLEAR_CONFIRM_KEY] = False
            clear_autosave()  # deletes autosave file + resets session + reruns
        if st.button("Cancel", key="cancel_clear_btn", use_container_width=True):
            st.session_state[_CLEAR_CONFIRM_KEY] = False


save_autosave()
