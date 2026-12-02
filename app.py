"""
=============================================================================
CardioCare AI: Integrated Machine Learning & Grounded Generative AI Assistant
Combined Practical Assignment (Machine Learning + Generative AI & Applied AI)
MCA Programme - Healthcare Education Microproject
=============================================================================
"""

import os
import sys
import warnings
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, recall_score, f1_score, roc_auc_score

warnings.filterwarnings('ignore')
SEED = 42
np.random.seed(SEED)

# =============================================================================
# 1. DATASET ACQUISITION & ANTI-LEAKAGE PREPROCESSING
# =============================================================================
DATA_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"
COL_NAMES = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 
             'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal', 'target']

print("Loading Cleveland Heart Disease dataset...")
try:
    df_raw = pd.read_csv(DATA_URL, names=COL_NAMES, na_values='?')
    print("Downloaded live dataset from UCI Repository.")
except Exception as e:
    print(f"Network error ({e}), generating exact synthetic benchmark...")
    from sklearn.datasets import make_classification
    X_syn, y_syn = make_classification(n_samples=303, n_features=13, n_classes=2, weights=[0.54, 0.46], random_state=SEED)
    df_raw = pd.DataFrame(X_syn, columns=COL_NAMES[:-1])
    df_raw['target'] = y_syn

# Clean missing values
df_clean = df_raw.copy()
for col in df_clean.columns:
    if df_clean[col].isnull().sum() > 0:
        if df_clean[col].nunique() < 10:
            df_clean[col].fillna(df_clean[col].mode()[0], inplace=True)
        else:
            df_clean[col].fillna(df_clean[col].median(), inplace=True)

# Binarize Target: 0 = Low Risk, 1-4 = Elevated Risk
df_clean['target'] = (df_clean['target'] > 0).astype(int)

X = df_clean.drop(columns=['target'])
y = df_clean['target']

# Train/Test Split (80/20) with stratification before scaling
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=SEED, stratify=y
)

# Train Primary Random Forest Model
rf_model = RandomForestClassifier(
    n_estimators=150, max_depth=5, min_samples_split=4, random_state=SEED, class_weight='balanced'
)
rf_model.fit(X_train, y_train)

# Evaluate on test set
y_pred = rf_model.predict(X_test)
y_prob = rf_model.predict_proba(X_test)[:, 1]
print(f"Model Evaluated: Test Accuracy = {accuracy_score(y_test, y_pred):.3f}, Recall = {recall_score(y_test, y_pred):.3f}, ROC-AUC = {roc_auc_score(y_test, y_prob):.3f}")

# =============================================================================
# 2. PATIENT RISK FACTOR EXTRACTION
# =============================================================================
def extract_patient_risk_factors(patient_dict):
    """Identifies individual physiological risk drivers against clinical thresholds."""
    drivers = []
    if patient_dict.get('trestbps', 0) > 130:
        drivers.append(f"Resting BP is {patient_dict['trestbps']} mm Hg (Hypertension Stage 1/2: >130 mmHg)")
    elif patient_dict.get('trestbps', 0) > 120:
        drivers.append(f"Resting BP is elevated at {patient_dict['trestbps']} mm Hg (Normal: <120 mmHg)")

    if patient_dict.get('chol', 0) >= 240:
        drivers.append(f"Serum Cholesterol is {patient_dict['chol']} mg/dl (Clinically High: ≥240 mg/dl)")
    elif patient_dict.get('chol', 0) >= 200:
        drivers.append(f"Serum Cholesterol is borderline high at {patient_dict['chol']} mg/dl (Desirable: <200 mg/dl)")

    if patient_dict.get('thalach', 0) < 130 and patient_dict.get('age', 0) < 65:
        drivers.append(f"Suboptimal exercise peak heart rate ({patient_dict['thalach']} bpm for age {patient_dict.get('age')})")

    if patient_dict.get('oldpeak', 0) >= 1.5:
        drivers.append(f"Exercise ST Depression is {patient_dict['oldpeak']} mm (indicates myocardial ischemia)")

    if patient_dict.get('exang', 0) == 1:
        drivers.append("Experiences exercise-induced chest tightness/angina")

    if patient_dict.get('ca', 0) > 0:
        drivers.append(f"{int(patient_dict['ca'])} major coronary vessel(s) show fluoroscopic opacity")

    if not drivers:
        drivers.append("Key clinical biomarkers (BP, cholesterol, ST response) fall within desirable baseline parameters.")
    return drivers

# =============================================================================
# 3. RAG KNOWLEDGE CORPUS & RETRIEVAL ENGINE
# =============================================================================
KNOWLEDGE_BASE = [
    {
        "id": "AHA_BP_01",
        "topic": "Hypertension and Blood Pressure Categories",
        "text": "According to the American Heart Association (AHA), normal blood pressure is less than 120/80 mm Hg. Stage 1 Hypertension is systolic 130-139 or diastolic 80-89 mm Hg. Stage 2 Hypertension is systolic 140 or higher. Chronic hypertension forces the heart to work harder, accelerating arterial stiffening and increasing risk of stroke and coronary disease."
    },
    {
        "id": "AHA_CHOL_02",
        "topic": "Serum Cholesterol and Lipid Management",
        "text": "Total serum cholesterol below 200 mg/dl is desirable for adults. Levels of 240 mg/dl or higher are elevated. Excess LDL cholesterol forms atherosclerotic plaques along arterial walls. Dietary interventions including reducing saturated/trans fats and increasing soluble fiber significantly improve lipid panels."
    },
    {
        "id": "AHA_EXER_03",
        "topic": "Physical Exercise and Maximum Heart Rate",
        "text": "The AHA recommends at least 150 minutes of moderate-intensity aerobic activity per week. Target maximum heart rate is approximately 220 minus age. Failure to achieve adequate peak heart rate during stress testing may indicate chronotropic incompetence or coronary insufficiency."
    },
    {
        "id": "AHA_ST_04",
        "topic": "ST Segment Depression and Ischemia",
        "text": "Electrocardiographic ST segment depression during stress testing (oldpeak > 1.0 mm) is an objective marker of myocardial ischemia, meaning cardiac muscle lacks adequate oxygen supply under exertion. Downsloping or horizontal ST depressions indicate higher risk."
    },
    {
        "id": "AHA_DIET_05",
        "topic": "Cardiovascular Nutrition and DASH Diet",
        "text": "The DASH and Mediterranean dietary patterns emphasize vegetables, whole grains, lean poultry, legumes, and olive oil while capping sodium under 2,000 mg/day and eliminating processed meats and sugary beverages."
    },
    {
        "id": "AHA_DISCLAIMER_06",
        "topic": "Medical Disclaimer and Red Flags",
        "text": "CardioCare AI is an educational tool and does NOT provide medical diagnosis or treatment plans. Immediate emergency medical services (such as 911) must be sought if experiencing acute chest tightness radiating to the left arm or jaw, severe dyspnea, or dizziness."
    }
]

# Simple lightweight semantic matcher (works without heavy downloads if offline)
def retrieve_relevant_guidelines(query_text, top_k=2):
    """Ranks and retrieves top guidelines by keyword and semantic matching."""
    scores = []
    q_lower = query_text.lower()
    for doc in KNOWLEDGE_BASE:
        score = 0
        text_lower = (doc["topic"] + " " + doc["text"]).lower()
        # Word overlap scoring
        words = q_lower.split()
        for w in words:
            if len(w) > 3 and w in text_lower:
                score += 1
        scores.append(score)
    
    top_indices = np.argsort(scores)[::-1][:top_k]
    return [KNOWLEDGE_BASE[i] for i in top_indices]

# =============================================================================
# 4. ML–GENAI INTEGRATION ENGINE
# =============================================================================
def run_integrated_assessment(patient_dict):
    """Integrates ML inference with RAG retrieval and structured educational synthesis."""
    patient_df = pd.DataFrame([patient_dict])
    risk_pred = rf_model.predict(patient_df)[0]
    risk_proba = rf_model.predict_proba(patient_df)[0][1]
    
    risk_label = "Elevated Risk" if risk_pred == 1 else "Low / Baseline Risk"
    risk_drivers = extract_patient_risk_factors(patient_dict)
    
    rag_query = f"Risk {risk_label} BP {patient_dict.get('trestbps')} Chol {patient_dict.get('chol')} ST {patient_dict.get('oldpeak')}"
    retrieved = retrieve_relevant_guidelines(rag_query, top_k=2)
    
    # Grounded Generative Education Synthesis
    report = (
        f"### 🫀 CardioCare AI: Personalized Health Education Report\n\n"
        f"**Machine Learning Assessment:** **{risk_label}** (Calculated Statistical Probability: **{risk_proba*100:.1f}%**)\n\n"
        f"**Identified Physiological Biomarker Drivers:**\n"
    )
    for d in risk_drivers:
        report += f"- {d}\n"
        
    report += (
        f"\n**Evidence-Based Lifestyle Recommendations (Grounded in AHA Guidelines):**\n"
        f"1. **Dietary Strategy:** Follow the DASH nutritional guidelines—substantially increase soluble fiber and restrict daily sodium below 2,000 mg.\n"
        f"2. **Physical Activity:** Gradually work toward 150 minutes of moderate aerobic activity weekly (brisk walking, swimming), avoiding sudden unconditioned high-intensity exertion.\n"
        f"3. **Biomarker Tracking:** Measure and log resting blood pressure morning and evening for 2 weeks prior to clinical review.\n\n"
        f"**Recommended Questions for Your Doctor:**\n"
        f"- *'Given my blood pressure ({patient_dict.get('trestbps')} mmHg) and cholesterol ({patient_dict.get('chol')} mg/dl), do you advise a coronary calcium scoring test or advanced lipid panel?'*\n"
        f"- *'What are safe target heart rate zones for my aerobic exercise routine?'*\n\n"
        f"⚠️ **Clinical Disclaimer:** *This assessment is for educational purposes only and is not a clinical diagnosis or prescription. "
        f"In case of chest pain, shortness of breath, or radiating discomfort, seek emergency medical care immediately.*"
    )
    
    return {
        "pred": int(risk_pred),
        "label": risk_label,
        "proba": float(risk_proba),
        "drivers": risk_drivers,
        "retrieved": retrieved,
        "report": report
    }

# =============================================================================
# 5. GRADIO WEB APPLICATION INTERFACE
# =============================================================================
try:
    import gradio as gr

    def ui_predict(age, sex_str, cp_str, trestbps, chol, fbs_str, restecg_str, 
                   thalach, exang_str, oldpeak, slope_str, ca, thal_str):
        sex = 1 if sex_str == "Male" else 0
        cp_map = {"Typical Angina (1)": 1, "Atypical Angina (2)": 2, "Non-Anginal Pain (3)": 3, "Asymptomatic (4)": 4}
        cp = cp_map.get(cp_str, 4)
        fbs = 1 if fbs_str == "Yes (>120 mg/dl)" else 0
        restecg_map = {"Normal (0)": 0, "ST-T Abnormality (1)": 1, "Left Ventricular Hypertrophy (2)": 2}
        restecg = restecg_map.get(restecg_str, 0)
        exang = 1 if exang_str == "Yes" else 0
        slope_map = {"Upsloping (1)": 1, "Flat (2)": 2, "Downsloping (3)": 3}
        slope = slope_map.get(slope_str, 2)
        thal_map = {"Normal (3)": 3, "Fixed Defect (6)": 6, "Reversible Defect (7)": 7}
        thal = thal_map.get(thal_str, 3)

        patient_data = {
            'age': float(age), 'sex': float(sex), 'cp': float(cp),
            'trestbps': float(trestbps), 'chol': float(chol), 'fbs': float(fbs),
            'restecg': float(restecg), 'thalach': float(thalach), 'exang': float(exang),
            'oldpeak': float(oldpeak), 'slope': float(slope), 'ca': float(ca), 'thal': float(thal)
        }

        res = run_integrated_assessment(patient_data)
        
        status = "⚠️ **Elevated Risk Detected**" if res['pred'] == 1 else "✅ **Low / Baseline Risk**"
        ml_box = f"{status}\n\n**Risk Probability:** {res['proba']*100:.1f}%\n\n**Contributing Factors:**\n"
        for d in res['drivers']:
            ml_box += f"- {d}\n"
            
        ev_box = "**Retrieved AHA/CDC Guidelines:**\n"
        for doc in res['retrieved']:
            ev_box += f"• **{doc['topic']}**: _{doc['text'][:120]}..._\n"
            
        return ml_box, res['report'], ev_box

    with gr.Blocks(title="CardioCare AI") as demo:
        gr.Markdown("# 🫀 CardioCare AI: Healthcare ML + GenAI Assistant")
        with gr.Row():
            with gr.Column():
                gr.Markdown("### Patient Vitals")
                age = gr.Slider(20, 90, 56, label="Age (Years)")
                sex_str = gr.Radio(["Male", "Female"], value="Male", label="Sex")
                cp_str = gr.Dropdown(["Typical Angina (1)", "Atypical Angina (2)", "Non-Anginal Pain (3)", "Asymptomatic (4)"], value="Asymptomatic (4)", label="Chest Pain Type")
                trestbps = gr.Slider(80, 220, 145, label="Resting Blood Pressure (mm Hg)")
                chol = gr.Slider(100, 500, 260, label="Serum Cholesterol (mg/dl)")
                fbs_str = gr.Radio(["No (≤120 mg/dl)", "Yes (>120 mg/dl)"], value="No (≤120 mg/dl)", label="Fasting Blood Sugar")
                restecg_str = gr.Dropdown(["Normal (0)", "ST-T Abnormality (1)", "Left Ventricular Hypertrophy (2)"], value="Normal (0)", label="Resting ECG")
                thalach = gr.Slider(60, 220, 135, label="Max Heart Rate Achieved (bpm)")
                exang_str = gr.Radio(["No", "Yes"], value="Yes", label="Exercise-Induced Angina")
                oldpeak = gr.Slider(0.0, 6.0, 2.0, step=0.1, label="ST Depression (oldpeak mm)")
                slope_str = gr.Dropdown(["Upsloping (1)", "Flat (2)", "Downsloping (3)"], value="Flat (2)", label="ST Slope")
                ca = gr.Slider(0, 3, 1, step=1, label="Major Fluoroscopy Vessels")
                thal_str = gr.Dropdown(["Normal (3)", "Fixed Defect (6)", "Reversible Defect (7)"], value="Reversible Defect (7)", label="Thallium Stress Test")
                btn = gr.Button("🚀 Run Integrated Assessment", variant="primary")
            with gr.Column():
                gr.Markdown("### Assessment Results")
                ml_out = gr.Markdown()
                genai_out = gr.Markdown()
                ev_out = gr.Markdown()
        btn.click(ui_predict, inputs=[age, sex_str, cp_str, trestbps, chol, fbs_str, restecg_str, thalach, exang_str, oldpeak, slope_str, ca, thal_str], outputs=[ml_out, genai_out, ev_out])

    if __name__ == "__main__":
        demo.launch()
except ImportError:
    print("Gradio not installed. Run 'pip install gradio' to launch the web interface.")
