# 🎓 Student Risk & Retention Intervention System

**Course:** Statistical Machine Learning (CSET-211) — Batch 34  
**Team Members:**
* **Utkarsh** (`S25CSEU1001`) — Group Leader
* **Akshita Garg** (`S25CSEU1012`)
* **Vanshika Panwar** (`S25CSEU1016`)

---

## 📌 Project Overview
Universities typically identify struggling students only after mid-term examinations or formal course withdrawals, when the pedagogical intervention window has already closed. Aligned with **UN-SDG Goal 4 (Quality Education)**, this project models continuous behavioral telemetry (LMS clickstream volume, assignment submission delays, and average assessment scores) to predict student dropout risk early and generate **explainable, actionable intervention plans**.

---

## 🏗️ System Architecture (Cloud Training + Local Serving)
1. **Data Ingestion & EDA (OULAD Schema):** Identifies the natural **~75% Safe vs. 25% At-Risk** class imbalance.
2. **Class Rectification (SMOTE):** Synthesizes minority-class instances to eliminate majority-class decision boundary bias.
3. **Model Training & Attribution (LightGBM + TreeSHAP):** Trains a gradient-boosted classifier optimized for **High Recall** and decomposes risk predictions into per-feature SHAP attributions (`train_with_feedback.py` / `SML_Project.ipynb`).
4. **Calibrated Weight Bridge (`export_colab_weights.py`):** Exports learned model weights (`models/model_weights.json`) from Google Colab into the local serving layer.
5. **REST API & Advisory Dashboard (`main.py` + `app.py`):** A decoupled **FastAPI** backend paired with an interactive **Streamlit** UI that displays real-time risk probabilities, color-coded feature attribution bars, and personalized student feedback.

---

## 📂 Repository Structure
```text
student-risk-retention-system/
├── models/
│   └── model_weights.json        # Exported calibrated ML weights from Colab
├── SML_Project.ipynb             # Google Colab notebook (EDA, SMOTE, LightGBM, SHAP)
├── train_with_feedback.py        # Full LightGBM + TreeSHAP + Actionable Feedback script
├── export_colab_weights.py       # Colab-to-VSCode weight export script
├── train.py                      # Local fallback weight generator
├── main.py                       # FastAPI REST microservice (/predict, /explain, /feedback)
├── app.py                        # Streamlit interactive advisor dashboard
├── requirements.txt              # Project dependencies
└── README.md                     # Project documentation
```

---

## 🚀 How to Run Locally

### 1. Clone the Repository & Install Dependencies
```bash
git clone https://github.com/utkarsh-10-10/student-risk-retention-system.git
cd student-risk-retention-system
pip install -r requirements.txt
```

### 2. Start the FastAPI Backend (Terminal 1)
```bash
python -m uvicorn main:app --reload
```

### 3. Launch the Streamlit Dashboard (Terminal 2)
```bash
python -m streamlit run app.py
```
Open `http://localhost:8501` in your browser, adjust the student behavioral sliders in the sidebar, and click **Analyze Student**.

---

## 📊 Dataset Reference
* **Canonical Source:** [Open University Learning Analytics Dataset (OULAD)](https://analyse.kmi.open.ac.uk/open_dataset) — Knowledge Media Institute (KMi).