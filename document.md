# 📘 Technical & API Documentation

## 1. System Architecture

The application follows a decoupled three-tier machine learning workflow:

```text
┌─────────────────────┐      HTTP POST (JSON)      ┌──────────────────────────┐
│  Streamlit Frontend │ ─────────────────────────► │     FastAPI Backend      │
│    (frontend.py)    │                            │         (app.py)         │
└─────────────────────┘ ◄───────────────────────── └──────────────────────────┘
                           JSON Response (200 OK)               │
                                                                ▼
                                                   ┌──────────────────────────┐
                                                   │   Scikit-Learn Pipeline  │
                                                   │       (model.pkl)        │
                                                   └──────────────────────────┘
```

1. **Client Layer (`frontend.py`):** Collects raw applicant inputs, enforces basic UI bounds, previews engineered features, and dispatches JSON payloads via `requests`.
2. **API & Validation Layer (`app.py`):** Validates raw inputs using Pydantic `BaseModel`, computes derived features dynamically, formats them into a Pandas `DataFrame`, and invokes model inference.
3. **Inference Layer (`model.pkl`):** Executes preprocessing (`OneHotEncoder` + passthrough numeric features) and classifies the record using a trained `RandomForestClassifier`.

---

## 2. Machine Learning Pipeline (`Fast_api_ml_model.ipynb`)

### Dataset & Split
- **Dataset:** `insurance.csv` (100 records, 7 raw features, 1 multi-class target `insurance_premium_category`).
- **Target Classes:** `Low`, `Medium`, `High`.
- **Train/Test Split:** 80% Training / 20% Testing (`random_state=1`).
- **Validation Accuracy:** **90.0%** on the hold-out test set.

### Feature Engineering Logic
Both the training notebook and `app.py` apply identical deterministic transformations:

| Engineered Feature | Formula / Rule | Output Type |
| :--- | :--- | :--- |
| **`bmi`** | $\text{weight (kg)} / \text{height (m)}^2$ | `float` |
| **`lifestyle_risk`** | • `"high"` if `smoker == True` AND `bmi > 30`<br>• `"medium"` if `smoker == True` OR `bmi > 27`<br>• `"low"` otherwise | `str` |
| **`age_group`** | • `"young"` if `age < 25`<br>• `"adult"` if `25 <= age < 45`<br>• `"middle age"` if `45 <= age < 60`<br>• `"senior"` if `age >= 60` | `str` |
| **`city_tier`** | • `1` if `city` in Tier 1 metro list (7 cities)<br>• `2` if `city` in Tier 2 city list (48 cities)<br>• `3` for all other cities | `int` |

### Preprocessing & Classifier
- **Categorical Features (`OneHotEncoder`):** `age_group`, `lifestyle_risk`, `occupation`, `city_tier` (expands to 17 binary columns).
- **Numerical Features (`passthrough`):** `bmi`, `income_lpa` (2 columns).
- **Total Transformed Features:** 19 features fed into `RandomForestClassifier(random_state=42)`.

---

## 3. API Reference

### `POST /predict`
Predicts the insurance premium category for a single applicant.

#### Request Body Schema (`UserInput`)

| Field | Type | Constraints / Allowed Values | Description |
| :--- | :--- | :--- | :--- |
| `age` | `integer` | `0 < age < 120` | Applicant's age in years |
| `weight` | `float` | `weight > 0` | Applicant's weight in kilograms |
| `height` | `float` | `0 < height < 2.5` | Applicant's height in meters |
| `income_lpa` | `float` | `income_lpa > 0` | Annual income in Lakhs Per Annum |
| `smoker` | `boolean` | `true` or `false` | Whether the applicant smokes |
| `city` | `string` | Any valid city name | City of residence (case-sensitive for Tier 1/2 lookup) |
| `occupation` | `string` | `"retired"`, `"freelancer"`, `"student"`, `"government_job"`, `"business_owner"`, `"unemployed"`, `"private_job"` | Employment category |

#### HTTP Status Codes
- **`200 OK`:** Inference succeeded. Returns `{"Prediction_category": "<Low|Medium|High>"}`.
- **`422 Unprocessable Entity`:** Input failed Pydantic validation (e.g., `height >= 2.5`, negative weight, or invalid `occupation` string).
- **`500 Internal Server Error`:** Model loading or inference failure.

---

## 4. Known Limitations & Future Improvements
- **Case Sensitivity on Cities:** City matching against `tier_1_cities` and `tier_2_cities` is currently case-sensitive (e.g., `"Mumbai"` matches Tier 1, whereas `"mumbai"` defaults to Tier 3). Normalizing `.strip().title()` in `app.py` is recommended for production.
- **Unseen Categories:** `OneHotEncoder()` uses default `handle_unknown='error'`. Because Pydantic `Literal` restricts `occupation` and computed properties restrict `age_group`, `lifestyle_risk`, and `city_tier`, unseen categories are prevented at the API boundary.
