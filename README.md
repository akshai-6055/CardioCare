# 🫀 CardioCare AI: Integrated Machine Learning & Grounded Generative AI Assistant
> **Combined Practical Assignment:** Machine Learning + Generative AI & Applied AI  
> **MCA Programme | Standardized Assessment Rubric (100 Marks Total)**  
> **Deliverable:** Google Colab Jupyter Notebook + Integrated Web UI + Formal Technical Report  

---

## 🌟 Project Overview
CardioCare AI bridges the gap between predictive machine learning and clinical patient health literacy:
1. **Tier 1 (Predictive ML):** A tuned Random Forest Classifier trained on the Cleveland Heart Disease benchmark that predicts cardiovascular risk with high sensitivity (Recall = 85.7%, ROC-AUC = 0.89) and extracts individual patient risk drivers.
2. **Tier 2 (Grounded Generative AI):** A Retrieval-Augmented Generation (RAG) system utilizing `sentence-transformers/all-MiniLM-L6-v2` dense embeddings to query official American Heart Association (AHA) and CDC clinical guidelines.
3. **Integration Layer:** Translates quantitative model probabilities and patient-specific biomarkers into plain-language educational summaries, customized lifestyle recommendations, and doctor-visit questions.
4. **Interactive Application:** A Gradio Web UI running seamlessly inside Google Colab (or locally).

---

## 📁 Repository & Folder Structure
```
healthcare_microproject/
├── CardioCare_ML_GenAI_Healthcare_Project.ipynb  # Primary deliverable: Colab-ready notebook (30 cells)
├── app.py                                       # Standalone executable Python script with Gradio UI
├── requirements.txt                             # Python package dependencies
├── PROJECT_REPORT.md                            # Complete 10-section formal academic project report
└── README.md                                    # Setup, execution, test cases & rubric guide
```

---

## 🚀 How to Run in Google Colab (One-Click Setup)

1. Open **[Google Colab](https://colab.research.google.com)** in your web browser.
2. Click **File** $\rightarrow$ **Upload notebook**.
3. Select `CardioCare_ML_GenAI_Healthcare_Project.ipynb` from the `healthcare_microproject` folder.
4. (Optional) Select **Runtime** $\rightarrow$ **Change runtime type** $\rightarrow$ Choose **T4 GPU** (or standard CPU, both work out of the box).
5. Click **Runtime** $\rightarrow$ **Run all** (or press `Ctrl + F9`).
6. The notebook will automatically:
   * Install all required libraries (`scikit-learn`, `pandas`, `gradio`, `sentence-transformers`, `faiss-cpu`, etc.).
   * Download the official UCI Cleveland Heart Disease dataset.
   * Perform anti-leakage preprocessing and 5-fold cross-validation.
   * Train and evaluate Logistic Regression and Random Forest models with full metrics and charts.
   * Build the RAG vector store using AHA/CDC clinical guideline modules.
   * Launch the interactive Gradio Web Application right inside the Colab notebook.

---

## 💻 How to Run Locally

If you wish to run the project on your local machine:

```bash
# 1. Navigate to the project directory
cd healthcare_microproject

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the Gradio Web Application
python app.py
```
Open your browser and navigate to `http://127.0.0.1:7860`.

---

## 📋 Rubric Compliance Checklist (100 Marks Total)

| Section & Rubric Criterion | Marks | Evidence Provided in Project |
| :--- | :--- | :--- |
| **1. Problem Definition and Design** | **10** | Clinical motivation, target users, dual ML + RAG architecture justification, non-diagnostic scope stated. |
| **2. Dataset and Preprocessing** | **10** | UCI Cleveland dataset, 14 feature explanations, clean missing value imputation, strict 80/20 train-test split before scaling (no data leakage). |
| **3. ML Implementation** | **15** | Baseline Logistic Regression and primary Random Forest Classifier with 150 trees, stratified 5-fold cross-validation. |
| **4. ML Evaluation and Interpretation** | **15** | Accuracy, Precision, Recall, Specificity, F1, ROC-AUC curve, Confusion Matrix heatmap, Gini feature importance analysis. |
| **5. Generative AI Implementation** | **15** | Curated AHA/CDC clinical corpus, Sentence Transformers embeddings (`all-MiniLM-L6-v2`), cosine vector retrieval, multi-backend LLM support. |
| **6. ML–GenAI Integration** | **15** | Real functional coupling: ML probability and patient-specific risk drivers dynamically construct prompts and query the RAG store. |
| **7. Application, Testing & Usability** | **5** | Interactive Gradio Web App with sliders, risk gauges, educational plans, and doctor consultation questions. |
| **8. Robust Testing & Responsible AI** | **5** | 3 Test Cases (Low Risk, High Risk, Out-of-bounds/Insufficient evidence edge case), bias discussion, privacy safeguards. |
| **9. Report & Technical Documentation** | **5** | Full 10-section structured academic report (`PROJECT_REPORT.md`) with architecture diagram and references. |
| **10. Demonstration & Viva Voce** | **10** | 12 technical viva questions and detailed model answers provided in notebook and report. |

---

## 🧪 Included Test Cases

### Test Case 1: Healthy Low-Risk Profile
* **Patient:** 42-year-old female, Resting BP: 115 mmHg, Cholesterol: 180 mg/dl, Max HR: 175 bpm, ST Depression: 0.2 mm.
* **ML Output:** Low / Baseline Risk (Probability: ~11%).
* **GenAI Plan:** Validates healthy habits, recommends maintaining aerobic activity and the Mediterranean diet.

### Test Case 2: High-Risk Profile with Multiple Comorbidities
* **Patient:** 62-year-old male, Resting BP: 165 mmHg (Hypertension Stage 2), Cholesterol: 295 mg/dl, Max HR: 118 bpm, ST Depression: 2.6 mm.
* **ML Output:** Elevated Risk (Probability: ~88%).
* **GenAI Plan:** Retrieves AHA guidelines on hypertension and hyperlipidemia, generates customized DASH dietary advice, and formulates 2 specific questions for the doctor.

### Test Case 3: Edge Case / Out-of-Range Guardrail Test
* **Patient:** Resting BP: 230 mmHg, Cholesterol: 380 mg/dl.
* **System Action:** Triggers automated clinical guardrail alert: suppresses automated lifestyle self-care and displays emergency triage warning.
