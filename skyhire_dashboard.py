import streamlit as st
import spacy
from spacy import displacy
import json
import os
import pandas as pd
import sys
import altair as alt

# --- CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="SkyHire | AI Recruiter",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Using Standard Streamlit Theme
# No custom CSS overrides to ensure maximum readability
st.markdown(" ")

import requests

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))
try:
    from app.scoring import score_cv_multitrack
except ImportError:
    st.error("⚠️ scoring module not found. Please check setup.")
    st.stop()
from skyhire.utils import normalize_text

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/984/984233.png", width=80)
    st.title("SkyHire AI")
    st.markdown("**Intelligent CV Analysis**")
    st.markdown("---")
    
    st.subheader("⚙️ Model Configuration")
    model_options = {
        "🌍 Azure Cloud (Live API)": "cloud",
        "🚀 Production (Local)": "./assets/models/model-best",
        "📉 Baseline (Legacy)": "./research/models/spacy_ner/model-best" 
    }
    selected_model_label = st.selectbox("Select Engine", list(model_options.keys()))
    model_path = model_options[selected_model_label]
    
    if model_path == "cloud":
        api_url = st.text_input("Azure API Endpoint", value="https://skyhire-api.proudsea-7042cdb1.francecentral.azurecontainerapps.io")
    
    st.markdown("---")
    st.info("💡 **Tip:** Upload a JSON or Text file to begin analysis.")

# --- MAIN APP LOGIC ---

@st.cache_resource
def load_nlp(path):
    if path == "cloud":
        # For cloud mode, we still load a local model for the UI visualization (displaCy)
        # but the scoring will come from the API
        try:
            return spacy.load("en_core_web_md")
        except:
            return None
    try:
        return spacy.load(path)
    except Exception as e:
        return None

nlp = load_nlp(model_path)

if not nlp and model_path != "cloud":
    st.error(f"❌ Failed to load model from `{model_path}`.")
    st.stop()

# Header
st.title("Candidate Analysis Dashboard")
st.markdown("Upload a CV to extract **Aviation Skills**, **Certifications**, and identify **Role Fit**.")

uploaded_file = st.file_uploader("Drop CV here (JSON/TXT)", type=["json", "txt"])

# Helper to read file
def read_input(file):
    if file.type == "application/json":
        data = json.load(file)
        return data.get("text", "")
    return str(file.read(), "utf-8")

if uploaded_file:
    raw_text = read_input(uploaded_file)
    norm_text = normalize_text(raw_text)
    
    # 1. PROCESSING
    with st.spinner("Analyzing candidate profile..."):
        if model_path == "cloud":
            try:
                # Call the Azure API
                resp = requests.post(f"{api_url}/score", json={"text": norm_text}, timeout=15)
                resp.raise_for_status()
                scores = resp.json()
                # For UI displaCy visualization, we use the local background model
                doc = nlp(norm_text)
            except Exception as e:
                st.error(f"🌐 Cloud API Error: {e}")
                st.stop()
        else:
            doc = nlp(norm_text)
            scores = score_cv_multitrack(norm_text, nlp=nlp)
    
    # 2. TOP METRICS ROW
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Top Role Match", scores["best_track"].replace("_", " ").title())
    with m2:
        st.metric("Fit Score", f"{scores['best_score']}/100")
    with m3:
        n_ents = len(doc.ents)
        st.metric("Entities Found", n_ents, delta="Extracted")
    with m4:
        st.metric("Confidence", f"{scores['confidence']*100:.0f}%")

    # 3. TABS FOR DEEP DIVE
    tab1, tab2, tab3 = st.tabs(["📊 Role Fit Analysis", "📝 Text & Entities", "🔍 Debug Data"])
    
    with tab1:
        st.subheader("Role Suitability Breakdown")
        
        # Prepare Chart Data
        track_data = pd.DataFrame(scores["tracks"])
        track_data["track"] = track_data["track"].apply(lambda x: x.replace("_", " ").title())
        
        # Altair Chart
        chart = alt.Chart(track_data).mark_bar().encode(
            x=alt.X('score:Q', title='Score (0-100)'),
            y=alt.Y('track:N', sort='-x', title='Track'),
            color=alt.Color('score:Q', scale=alt.Scale(scheme='blues')),
            tooltip=['track', 'score']
        ).properties(height=300)
        
        st.altair_chart(chart, use_container_width=True)
        
        st.markdown("### 💡 Evidence Locker")
        selected_track_view = st.selectbox("Select Role to View Evidence", track_data["track"].tolist())
        
        # Flatten the evidence dictionary
        raw_evidence = next(t["evidence"] for t in scores["tracks"] if t["track"].replace("_", " ").title() == selected_track_view)
        
        # Combine all categories into one list
        all_hits = []
        for category, hits in raw_evidence.items():
            for hit in hits:
                hit["category"] = category # Add category for context
                all_hits.append(hit)
        
        if all_hits:
            for item in all_hits:
                # Icon based on category
                icon = "✨" if item['category'] == 'must' else "🔹"
                icon = "🚫" if item['category'] == 'negative' else icon
                
                with st.expander(f"{icon} {item['phrase']} ({item['category']})"):
                    st.write(f"Matched as **{item['type']}** in group **{item['category']}**.")
        else:
            st.warning("No specific evidence found for this track.")

    with tab2:
        st.subheader("Smart Entity Extraction")
        st.markdown("Highlighted terms represent extracted **Skills**, **Aviation Terms**, and **Qualifications**.")
        
        # Generate HTML
        html = displacy.render(doc, style="ent", page=True, options={"colors": {"SKILL: KNOWLEDGE": "#d4edda", "SKILL: PLANNING": "#cce5ff"}})
        
        # FIX: Inject CSS to force text color to black AND background to white
        html = html.replace("</head>", "<style>body { background-color: #ffffff !important; color: #000000 !important; } mark { color: #000000 !important; }</style></head>")
        
        st.components.v1.html(html, height=600, scrolling=True)

    with tab3:
        st.subheader("JSON Output")
        st.json(scores)

else:
    # Empty State
    st.markdown("""
    <div style='text-align: center; padding: 50px; color: #888;'>
        <h3>Waiting for Input</h3>
        <p>Please upload a file from the sidebar to start the analysis.</p>
    </div>
    """, unsafe_allow_html=True)
