# AdmitIt — Nocturnist Admission Note Builder

Live app: **admitit.streamlit.app**

AdmitIt is a Streamlit app that helps you rapidly assemble a clean inpatient admission note using structured inputs (PMH, meds, background, pre-hospital course) and a lightweight “problem list” A&P builder. It also includes an optional OpenAI-powered **AI Review** that returns safety/management suggestions in a strict JSON schema.

---

## Features (high level)

- **PMH builder**
  - Fast checkbox PMH entry + free-text “Other PMH”
  - Smart display formatting (e.g., DM type, AFib + anticoag = “AFib (AC)”)
  - Optional “parentheses prompts” for common details (EF, CKD stage, etc.)
  - Optional **Chief complaint** appends a sentence to PMH output

- **Home meds**
  - Checkbox list + free-text meds (one per line)
  - Drives some PMH display rules (e.g., OSA (CPAP), COPD (On home O2))

- **Background (visits)**
  - Add **multiple** visit entries per category (ED/PCP/specialists/admissions)
  - Sorts chronologically when dates are parseable (`M/D/YY`)
  - Extra free-text addendum

- **Background (data)**
  - Add **multiple** imaging/study entries + labs (with lab name field)
  - Chronologic sorting for parseable dates
  - Extra free-text addendum

- **Pre-hospital → ED Course**
  - Structured Subjective + EMS + templated ED Course text
  - Optional “Objective findings” list
  - Optional “Alternate ED Course” overrides the template

- **Assessment & Plan**
  - Maintains a primary admission diagnosis (Problem #1)
  - “Import established problems” pulls in PMH + unstable problems
  - Reorder active problems, archive/restore
  - For PMH-derived problems only: quick **Continue/Hold** buttons for suggested home meds

- **AI Review (optional)**
  - Sends a de-identified JSON payload to OpenAI
  - Receives a strictly validated JSON response (schema enforced)
  - Displays: management improvements per problem, can’t-miss differentials, answers to your questions, global safety notes

- **Autosave**
  - Draft autosave to `data/autosave/<draft_id>.json` (local filesystem)
  - “Clear all data” wipes current state + deletes autosave

---

## Local setup

### 1) Prerequisites
- Python **3.10+** recommended
- pip / venv (or conda)

### 2) Clone the repo
```bash
git clone <YOUR_REPO_URL>.git
cd <YOUR_REPO_FOLDER>
```

### 3) Create a virtual environment
```bash
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate  # Windows PowerShell
```

### 4) Install dependencies
Create a `requirements.txt` (example below) or install directly.

```bash
pip install -r requirements.txt
```

**Example `requirements.txt`:**
```text
streamlit>=1.35
openai>=1.40
```

> If you don’t plan to use AI Review, you can omit `openai` — the app imports it lazily, but you’ll still need it if you click “Run AI Review”.

### 5) Configure secrets (for AI Review)
Create this file:

**`.streamlit/secrets.toml`**
```toml
OPENAI_API_KEY = "YOUR_KEY_HERE"
```

### 6) Run locally
```bash
streamlit run app.py
```

The app will open in your browser. Drafts autosave under `data/autosave/`.

---
You can also use a preview at

**admitit.streamlit.app**

> **Important note about autosave on Streamlit Cloud:** the app writes autosave drafts to the container filesystem (`data/autosave`). On Streamlit Community Cloud, that storage is **not a durable database** and may reset with redeploys/restarts. Treat autosave as a convenience, not guaranteed long-term storage.

---

## How to use (suggested workflow)

1. **PMH tab**
   - Check PMH items and fill any optional “parentheses prompts” that appear
   - Add any extra PMH lines (one per line)
   - Optional: add chief complaint

2. **Medications tab**
   - Check home meds and add free-text meds as needed
   - Some meds affect PMH display formatting (e.g., AFib (AC), OSA (CPAP))

3. **Background (visits)**
   - Select encounter types, then add dates/details
   - Use **Add another** for repeat encounters
   - Add a free-text addendum if helpful

4. **Background (data)**
   - Select relevant imaging/studies/labs and add dates + brief results
   - Use **Add another** for repeats

5. **Pre-hospital**
   - Fill Subjective, EMS
   - Add Reason for admission, unstable problems, ED interventions
   - Optional: Objective findings (one per line)
   - Optional: Alternate ED course (overrides template)

6. **Assessment and Plan**
   - Primary admission diagnosis auto-populates from “Reason for admission” (editable)
   - Click **Import established problems** to pull in PMH + unstable problems
   - Add plans per problem; reorder; archive when appropriate
   - For PMH problems: use Continue/Hold buttons to quickly add med sentences

7. **AI Review (optional)**
   - Add extra facts and specific questions (one per line)
   - Click **Run AI Review**
   - Review outputs for safety/missing-info prompts and incorporate as appropriate

8. **Copy/paste the note**
   - The bottom panel shows **Current note text (copy/paste)**

---

## AI Review: payload + guardrails

When you click **Run AI Review**, the app builds a JSON payload containing:
- Selected PMH (already formatted)
- Selected home meds
- Rendered note sections (Background, Subjective, EMS, ED Course, A&P)
- A structured A&P array (primary problem is #1)
- Your extra facts + questions

The model is instructed to:
- **Not invent facts**
- Emphasize **safety** and missing information
- Output strict JSON matching the enforced schema

### Privacy / PHI warning
If you use AI Review with a third-party API:
- **Avoid direct identifiers** (name, DOB, MRN, address, etc.)
- Prefer de-identified summaries and problem-focused details
- You are responsible for compliance with local policy and regulations

---

## Repository layout (recommended)

```text
.
├── app.py
├── requirements.txt
├── .streamlit/
│   └── secrets.toml          # NOT committed (use Streamlit Cloud secrets instead)
└── data/
    └── autosave/
        └── default.json      # created at runtime
```

Add this to `.gitignore`:
```gitignore
data/autosave/
.streamlit/secrets.toml
```

---

## Disclaimer

This project is a clinician-facing drafting tool. It does not replace clinical judgment and is not a medical device. Always verify generated text and recommendations in context.
