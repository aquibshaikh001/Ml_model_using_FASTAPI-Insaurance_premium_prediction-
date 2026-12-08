# 🛡️ InsureAI — Insurance Premium Category Predictor

An end-to-end Machine Learning web application that predicts an applicant's insurance premium risk category (**Low**, **Medium**, or **High**) based on demographic, health, and financial inputs. 

Built with a **Scikit-Learn Random Forest** pipeline, served via a **FastAPI** REST backend, and powered by an interactive **Streamlit** frontend.

---

## ✨ Key Features

- **Automated Feature Engineering:** Dynamically computes **BMI**, **Age Group**, **Lifestyle Risk**, and **City Tier** (Tier 1, 2, or 3 across Indian cities) from raw user inputs using Pydantic `@computed_field`.
- **Decoupled Client-Server Architecture:** FastAPI handles data validation and ML model inference (`POST /predict`), while Streamlit provides a responsive, user-friendly interface.
- **Live Feature Preview:** Displays real-time derived metrics (BMI, Risk Level, City Tier) in the UI before submitting an inference request.
- **Interactive API Documentation:** Built-in Swagger UI (`/docs`) and ReDoc (`/redoc`) provided automatically by FastAPI.

---

## 🏗️ Project Structure

```text
Fast_API-Project/
├── app.py                      # FastAPI backend server & Pydantic validation
├── frontend.py                 # Streamlit web application UI
├── model.pkl                   # Serialized Scikit-Learn Random Forest pipeline
├── Fast_api_ml_model.ipynb     # Jupyter Notebook for EDA, feature engineering & model training
├── insurance.csv               # Training dataset
├── requirements.txt            # Python dependencies
├── DOCUMENTATION.md            # Detailed technical & API documentation
└── README.md                   # Project overview & setup guide
```

---

## 🚀 Quick Start & Installation

### 1. Clone the Repository
```bash
git clone https://github.com<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create & Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 💻 Running the Application

Because the frontend communicates with the backend via HTTP requests, run **both servers** in two separate terminals:

### Terminal 1 — Start the FastAPI Backend
```bash
uvicorn app:app --reload
```
- API Base URL: `http://127.0.0.1:8000`
- Interactive Swagger Docs: `http://127.0.0`

### Terminal 2 — Start the Streamlit Frontend
```bash
streamlit run frontend.py
```
- Web UI URL: `http://localhost:8501`

---

## 🔌 Example API Usage

Send a `POST` request to `http://127.0.0`:

```json
{
  "age": 30,
  "weight": 70.0,
  "height": 1.72,
  "income_lpa": 12.5,
  "smoker": false,
  "city": "Mumbai",
  "occupation": "private_job"
}
```

**Response (`200 OK`):**
```json
{
  "Prediction_category": "Low"
}
```

---

## 📄 Documentation

For deep-dive details on feature engineering formulas, model pipeline architecture, and error codes, see [DOCUMENTATION.md](DOCUMENTATION.md).
