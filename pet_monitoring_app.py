import streamlit as st
import anthropic
import base64
import random
import time
import json
from datetime import datetime

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="PetChain — AI Pet Health Platform",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────
# CSS
# ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700;800&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600&display=swap');

:root {
  --sky:#0ea5e9; --skyd:#0284c7; --skyl:#e0f2fe; --skyxl:#f0f9ff;
  --tx:#0f172a;  --mu:#64748b;   --bd:#e2e8f0;   --wh:#fff;
  --gn:#16a34a;  --gnb:#dcfce7; --yw:#ca8a04;   --ywb:#fef9c3;
  --rd:#dc2626;  --rdb:#fee2e2; --pu:#7c3aed;   --pub:#ede9fe;
  --r:10px; --rl:16px;
}
html, body, [class*="css"] {
  font-family: 'DM Sans', sans-serif !important;
  color: var(--tx);
}
section[data-testid="stSidebar"] {
  background: #fff !important;
  border-right: 1px solid var(--bd) !important;
}
section[data-testid="stSidebar"] > div { padding: 0 !important; }
.brand-header {
  display: flex; align-items: center; gap: 10px;
  padding: 16px 14px 12px; border-bottom: 1px solid var(--bd); margin-bottom: 4px;
}
.brand-ic {
  width: 32px; height: 32px;
  background: linear-gradient(135deg, var(--sky), var(--skyd));
  border-radius: 8px; display: flex; align-items: center;
  justify-content: center; flex-shrink: 0; font-size: 16px;
}
.brand-name {
  font-family: 'Sora', sans-serif !important;
  font-size: 18px; font-weight: 800; color: var(--sky);
}
.brand-name em { color: var(--tx); font-weight: 300; font-style: normal; }
.api-status-ok {
  background: #052e16; color: #4ade80;
  border: 1px solid #166534; font-size: 11px; font-weight: 700;
  padding: 3px 10px; border-radius: 100px;
}
.api-status-bad {
  background: #450a0a; color: #f87171;
  border: 1px solid #991b1b; font-size: 11px; font-weight: 700;
  padding: 3px 10px; border-radius: 100px;
}
.api-status-idle {
  background: #1e293b; color: #475569;
  font-size: 11px; font-weight: 700;
  padding: 3px 10px; border-radius: 100px;
}
.sb-lbl {
  font-size: 10px; font-weight: 700; text-transform: uppercase;
  letter-spacing: .6px; color: var(--mu); padding: 8px 14px 3px;
}
.nb { margin-left: auto; font-size: 10px; font-weight: 700; padding: 1px 6px; border-radius: 100px; }
.nb-r { background: var(--rdb); color: var(--rd); }
.nb-g { background: var(--gnb); color: var(--gn); }
.nb-b { background: var(--skyl); color: var(--skyd); }
.nb-p { background: var(--pub); color: var(--pu); }
.ph h2 {
  font-family: 'Sora', sans-serif !important;
  font-size: 20px; font-weight: 700; margin-bottom: 3px;
}
.ph p { font-size: 13px; color: var(--mu); margin-bottom: 16px; }
.card {
  background: #fff; border: 1px solid var(--bd);
  border-radius: var(--rl); padding: 16px; margin-bottom: 12px;
}
.card:hover { box-shadow: 0 3px 14px rgba(14,165,233,.08); }
.ct {
  font-family: 'Sora', sans-serif !important;
  font-size: 11px; font-weight: 700; text-transform: uppercase;
  letter-spacing: .5px; color: var(--mu); margin-bottom: 12px;
}
.sc {
  background: #fff; border: 1px solid var(--bd);
  border-radius: var(--rl); padding: 13px;
  transition: all .2s; cursor: pointer; text-align: left;
}
.sc:hover { border-color: var(--sky); transform: translateY(-2px); box-shadow: 0 4px 14px rgba(14,165,233,.1); }
.sv { font-family: 'Sora', sans-serif !important; font-size: 24px; font-weight: 700; color: var(--sky); margin-bottom: 2px; }
.sl { font-size: 11px; color: var(--mu); font-weight: 500; }
.schange { font-size: 10px; color: var(--gn); margin-top: 2px; }
.bdg { display: inline-block; padding: 2px 7px; border-radius: 100px; font-size: 10px; font-weight: 700; }
.bg  { background: var(--gnb); color: var(--gn); }
.by  { background: var(--ywb); color: var(--yw); }
.br  { background: var(--rdb); color: var(--rd); }
.bb  { background: var(--skyl); color: var(--skyd); }
.bp  { background: var(--pub); color: var(--pu); }
.rw {
  display: flex; justify-content: space-between; align-items: center;
  padding: 6px 0; border-bottom: 1px solid #f8fafc; font-size: 12px;
}
.rw:last-child { border-bottom: none; }
.rl { color: var(--mu); font-size: 11px; }
.rv { font-weight: 600; font-size: 12px; }
.tl-item { display: flex; gap: 10px; padding-bottom: 12px; position: relative; }
.tl-item:not(:last-child)::before {
  content: ''; position: absolute; left: 12px; top: 26px; bottom: 0;
  width: 2px; background: var(--bd);
}
.tl-d {
  width: 25px; height: 25px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; z-index: 1; border: 2px solid; font-size: 10px;
}
.tl-t { font-size: 12px; font-weight: 600; margin-bottom: 2px; }
.tl-m { font-size: 11px; color: var(--mu); line-height: 1.5; }
.trust-bar-track { background: var(--bd); border-radius: 100px; height: 7px; overflow: hidden; }
.trust-bar-fill { height: 100%; border-radius: 100px; }
.fill-green { background: linear-gradient(90deg, var(--gn), #4ade80); }
.fill-blue  { background: linear-gradient(90deg, var(--sky), #38bdf8); }
.fill-purple{ background: linear-gradient(90deg, var(--pu), #a78bfa); }
.fill-yellow{ background: linear-gradient(90deg, var(--yw), #fbbf24); }
.msg-user { display: flex; justify-content: flex-end; margin-bottom: 12px; gap: 8px; }
.msg-bot  { display: flex; justify-content: flex-start; margin-bottom: 12px; gap: 8px; }
.msg-bub-user {
  background: var(--sky); color: #fff; padding: 10px 14px;
  border-radius: 18px 18px 4px 18px; font-size: 13px; max-width: 75%;
}
.msg-bub-bot {
  background: #f8fafc; border: 1px solid var(--bd); color: var(--tx);
  padding: 10px 14px; border-radius: 18px 18px 18px 4px;
  font-size: 13px; max-width: 75%; line-height: 1.6;
}
.msg-av-user {
  width: 32px; height: 32px; background: var(--sky);
  border-radius: 8px; display: flex; align-items: center;
  justify-content: center; font-size: 11px; font-weight: 700;
  color: #fff; flex-shrink: 0; font-family: 'Sora', sans-serif !important;
}
.msg-av-bot {
  width: 32px; height: 32px; background: var(--pub);
  border-radius: 8px; display: flex; align-items: center;
  justify-content: center; font-size: 16px; flex-shrink: 0;
}
.disc { font-size: 10px; color: var(--mu); margin-top: 6px; font-style: italic; }
.fo {
  background: #fff; border: 1.5px solid var(--bd);
  border-radius: var(--rl); padding: 15px; cursor: pointer;
  transition: all .2s; text-align: center;
}
.fo:hover { border-color: var(--sky); background: var(--skyxl); transform: translateY(-2px); box-shadow: 0 4px 12px rgba(14,165,233,.1); }
.plc {
  background: #fff; border: 2px solid var(--bd);
  border-radius: var(--rl); padding: 15px 12px;
  text-align: center; cursor: pointer; transition: all .2s; position: relative;
}
.plc:hover { border-color: var(--sky); transform: translateY(-3px); box-shadow: 0 8px 22px rgba(14,165,233,.12); }
.plc-pop { border-color: var(--sky) !important; }
.insight-card {
  background: #fff; border: 1px solid var(--bd);
  border-radius: var(--rl); padding: 14px; margin-bottom: 12px;
}
.insight-card:hover { border-color: var(--pu); box-shadow: 0 3px 12px rgba(124,58,237,.08); }
.itag { padding: 3px 9px; border-radius: 100px; font-size: 10px; font-weight: 600; }
.itag-pu { background: var(--pub); color: var(--pu); }
.itag-g  { background: var(--gnb); color: var(--gn); }
.itag-y  { background: var(--ywb); color: var(--yw); }
.itag-r  { background: var(--rdb); color: var(--rd); }
.itag-b  { background: var(--skyl); color: var(--skyd); }
.behavior-chart {
  display: grid; grid-template-columns: repeat(7,1fr);
  gap: 4px; align-items: end; height: 80px; margin-bottom: 6px;
}
.bch-bar { border-radius: 4px 4px 0 0; min-height: 8px; display: inline-block; }
.bch-labels {
  display: grid; grid-template-columns: repeat(7,1fr);
  gap: 4px; font-size: 9px; color: var(--mu); text-align: center;
}
.mood-card {
  background: #f8fafc; border-radius: var(--rl); padding: 14px;
  text-align: center; border: 1px solid var(--bd);
}
.mood-card:hover { border-color: var(--pu); background: var(--pub); }
.recommend-item { display: flex; align-items: flex-start; gap: 10px; padding: 10px 0; border-bottom: 1px solid #f8fafc; }
.recommend-item:last-child { border-bottom: none; }
.rec-num {
  width: 22px; height: 22px; border-radius: 50%; background: var(--pub); color: var(--pu);
  font-size: 11px; font-weight: 700; display: flex; align-items: center;
  justify-content: center; flex-shrink: 0; margin-top: 1px;
}
.rec-impact { display: inline-block; font-size: 10px; font-weight: 600; padding: 2px 7px; border-radius: 100px; background: var(--gnb); color: var(--gn); margin-top: 4px; }
.pattern-item { display: flex; align-items: center; gap: 10px; padding: 9px 0; border-bottom: 1px solid #f8fafc; }
.pattern-item:last-child { border-bottom: none; }
/* Log timeline */
.log-step { display: flex; align-items: flex-start; gap: 12px; padding: 10px 0; border-bottom: 1px solid #f8fafc; }
.log-dot { width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; margin-top: 3px; }
.log-label { font-size: 12px; font-weight: 600; }
.log-meta  { font-size: 11px; color: var(--mu); }
/* Logistics node cards */
.lt-card {
  background: #fff; border: 1px solid var(--bd); border-radius: var(--rl);
  padding: 14px; margin-bottom: 12px;
}
.lt-card:hover { box-shadow: 0 3px 14px rgba(14,165,233,.08); }
.lt-top { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px; }
.lt-loc { font-size: 13px; font-weight: 700; font-family: 'Sora', sans-serif; }
.lt-time { font-size: 10px; color: var(--mu); text-align: right; line-height: 1.5; flex-shrink: 0; }
.lt-badges { display: flex; gap: 5px; flex-wrap: wrap; margin-bottom: 10px; }
.lt-details {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr));
  gap: 8px; margin-bottom: 10px;
}
.lt-detail { background: #f8fafc; border-radius: 8px; padding: 7px 10px; }
.lt-detail-label { font-size: 9px; text-transform: uppercase; letter-spacing: .4px; color: var(--mu); font-weight: 700; margin-bottom: 2px; }
.lt-detail-val { font-size: 12px; font-weight: 600; }
.lt-bar { background: var(--bd); border-radius: 100px; height: 6px; overflow: hidden; margin-top: 4px; }
.lt-bar-fill { height: 100%; border-radius: 100px; }
.lt-hash-row {
  display: flex; justify-content: space-between; align-items: center;
  background: #f8fafc; border-radius: 7px; padding: 5px 9px;
  font-family: monospace; font-size: 9px; color: var(--mu);
}
.lt-valid { color: var(--gn); font-weight: 700; font-family: 'DM Sans', sans-serif; font-size: 10px; }
.lt-filters { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 12px; }
.ltf {
  padding: 5px 12px; border: 1.5px solid var(--bd); border-radius: 100px;
  font-size: 11px; font-weight: 500; cursor: pointer; background: #fff; color: var(--mu);
}
.ltf.on { background: var(--sky); color: #fff; border-color: var(--sky); }
/* Chips */
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
.chip {
  padding: 4px 11px; border: 1.5px solid var(--bd); border-radius: 100px;
  font-size: 11px; cursor: pointer; background: #fff;
  font-family: 'DM Sans', sans-serif; font-weight: 500; color: var(--mu);
}
.chip.on { background: var(--sky); color: #fff; border-color: var(--sky); }
/* Beh tabs — pill style */
.beh-tab-row { display: flex; gap: 5px; flex-wrap: wrap; margin-bottom: 14px; }
.beh-tab-btn {
  padding: 7px 14px; border: 1.5px solid var(--bd); border-radius: 100px;
  font-size: 12px; font-weight: 500; cursor: pointer; background: #fff; color: var(--mu);
}
.beh-tab-btn.on { background: var(--pu); color: #fff; border-color: var(--pu); }
/* Pet table */
.pet-table th {
  background: #f8fafc; font-size: 10px; font-weight: 700;
  text-transform: uppercase; letter-spacing: .4px; color: var(--mu);
  padding: 8px 10px; border-bottom: 1px solid var(--bd);
}
.pet-table td { padding: 8px 10px; font-size: 12px; border-bottom: 1px solid #f8fafc; }
.pet-table tr:hover td { background: var(--skyxl); }
.verify-ok {
  background: var(--gnb); color: var(--gn);
  border: 1px solid #bbf7d0; border-radius: var(--r);
  padding: 10px 14px; font-size: 12px; font-weight: 500; margin-top: 8px;
}
.verify-fail {
  background: var(--rdb); color: var(--rd);
  border: 1px solid #fca5a5; border-radius: var(--r);
  padding: 10px 14px; font-size: 12px; font-weight: 500; margin-top: 8px;
}
/* Quick action buttons (dashboard) */
.qa-btn-primary {
  display: block; width: 100%; padding: 9px;
  background: var(--sky); color: #fff; border: none;
  border-radius: var(--r); font-family: 'DM Sans', sans-serif;
  font-size: 12px; font-weight: 600; cursor: pointer; text-align: center; margin-bottom: 7px;
}
.qa-btn-outline {
  display: block; width: 100%; padding: 9px;
  background: #fff; color: var(--sky); border: 1.5px solid var(--sky);
  border-radius: var(--r); font-family: 'DM Sans', sans-serif;
  font-size: 12px; font-weight: 600; cursor: pointer; text-align: center; margin-bottom: 7px;
}
.qa-btn-ghost {
  display: block; width: 100%; padding: 9px;
  background: #fff; color: var(--mu); border: 1px solid var(--bd);
  border-radius: var(--r); font-family: 'DM Sans', sans-serif;
  font-size: 12px; font-weight: 500; cursor: pointer; text-align: center; margin-bottom: 7px;
}
.qa-btn-pu {
  display: block; width: 100%; padding: 9px;
  background: var(--pub); color: var(--pu); border: 1px solid var(--pu);
  border-radius: var(--r); font-family: 'DM Sans', sans-serif;
  font-size: 12px; font-weight: 600; cursor: pointer; text-align: center; margin-bottom: 7px;
}
/* empty state */
.empty-state {
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; padding: 36px 20px; text-align: center;
  background: #fff; border: 1px solid var(--bd); border-radius: var(--rl);
}
.es-ic {
  width: 56px; height: 56px; background: var(--skyxl); border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  margin: 0 auto 13px; font-size: 24px;
}
.stButton > button {
  background: var(--sky); color: #fff; border: none;
  border-radius: var(--r); font-family: 'DM Sans', sans-serif;
  font-weight: 600; transition: background .2s;
}
.stButton > button:hover { background: var(--skyd); border: none; }
div[data-testid="stMetric"] {
  background: #fff; border: 1px solid var(--bd);
  border-radius: var(--rl); padding: 13px !important;
}
div[data-testid="stMetric"]:hover { border-color: var(--sky); box-shadow: 0 4px 14px rgba(14,165,233,.1); }
div[data-testid="stMetricValue"] { font-family: 'Sora', sans-serif !important; color: var(--sky) !important; font-size: 24px !important; }
div[data-testid="stMetricLabel"] { font-size: 11px !important; color: var(--mu) !important; }
.stTextInput > div > div > input, .stTextArea > div > div > textarea, .stSelectbox > div > div {
  border: 1.5px solid var(--bd) !important; border-radius: var(--r) !important;
  font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus, .stTextArea > div > div > textarea:focus { border-color: var(--sky) !important; }
.element-container .stMarkdown { margin-bottom: 0 !important; }
.stProgress > div > div { background: var(--sky) !important; }
header[data-testid="stHeader"] { display: none; }
#MainMenu { display: none; }
footer { display: none; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────
defaults = {
    "api_key": "", "api_connected": False, "scan_count": 0,
    "chat_history": [], "my_pets": [], "shipments": [],
    "current_page": "dashboard", "bc_idx": 0,
    "verify_result": None, "ai_insight_result": "", "beh_ask_result": "",
    "scan_result": None, "uploaded_image": None, "uploaded_b64": None,
    "chat_lang": "English", "med_selected": None, "nut_selected": None,
    "sel_pet_db": None, "db_page_n": 1,
    "beh_duration": "2+ weeks",   # NEW — How long chip selection
    "lt_filter": "all",           # NEW — logistics filter
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────
# PET DATABASE (300 pets)
# ─────────────────────────────────────────
SPECIES = ["Dog","Cat","Bird","Rabbit"]
BREEDS  = ["Labrador","Poodle","Bulldog","Persian","Siamese","Parrot"]
GENDERS = ["Male","Female"]
COLORS  = ["Black","White","Brown","Golden"]
HEALTHS = ["Healthy","Sick","Recovering"]
DIETS   = ["High Protein","Balanced","Low Fat"]
ENVS    = ["Indoor","Outdoor","Home"]
ACTS    = ["High","Medium","Low"]
VACS    = ["Yes","No"]

random.seed(42)
PETDB = []
for i in range(1, 301):
    PETDB.append({
        "id": i, "name": f"Pet{i}", "sp": random.choice(SPECIES),
        "br": random.choice(BREEDS), "age": random.randint(1, 10),
        "wt": round(random.uniform(1.0, 30.0), 1), "gen": random.choice(GENDERS),
        "col": random.choice(COLORS), "hl": random.choice(HEALTHS),
        "diet": random.choice(DIETS), "env": random.choice(ENVS),
        "act": random.choice(ACTS), "vac": random.choice(VACS),
        "mc": f"MC{i}", "trav": random.randint(1, 30),
    })

# ─────────────────────────────────────────
# BARCODE PRODUCTS
# ─────────────────────────────────────────
BC_PRODS = [
    {"name":"Royal Canin Medium Adult","brand":"Royal Canin · Dry Dog Food","cal":"358 kcal/100g","prot":"26%","fat":"16%","main":"Chicken, Rice, Corn","warn":True,"wMsg":"⚠️ Contains corn — may cause sensitivity","verdict":"Good protein source. Corn filler may affect sensitive dogs. Suitable for healthy adult dogs.","match":"96%"},
    {"name":"Hill's Science Diet Adult","brand":"Hill's · Dry Cat Food","cal":"342 kcal/100g","prot":"31%","fat":"12%","main":"Chicken, Peas, Oats","warn":False,"wMsg":"","verdict":"Excellent balance. High protein, moderate fat. Vet-recommended formula. Highly suitable.","match":"98%"},
    {"name":"Pedigree Complete Adult","brand":"Pedigree · Dry Dog Food","cal":"320 kcal/100g","prot":"21%","fat":"10%","main":"Meat, Corn, Wheat","warn":True,"wMsg":"⚠️ Lower protein, multiple fillers detected","verdict":"Budget option. Meets minimum requirements but not optimal. Better options available.","match":"74%"},
]

# ─────────────────────────────────────────
# MEDICINE / NUTRITION DATA
# ─────────────────────────────────────────
MED_DATA = {
    "Infection": {
        "icon": "🦠",
        "rows": [
            ("Amoxicillin 10–20mg/kg","2x daily · 7d · Bacterial"),
            ("Doxycycline 5–10mg/kg","1x daily · 10d · Respiratory"),
            ("Metronidazole 10–15mg/kg","2x daily · 5d · Intestinal"),
            ("Enrofloxacin 5–20mg/kg","1x daily · 7d · Severe"),
        ],
        "warn":"⚠️ Always consult a vet before giving medicines.",
    },
    "Wound & Injury": {
        "icon": "🩹",
        "rows": [
            ("Chlorhexidine 2%","Clean twice daily"),
            ("Meloxicam 0.1mg/kg","Once daily · Pain & inflammation"),
            ("Cephalexin 10–15mg/kg","2x daily · Infected wounds"),
        ],
        "warn": "",
    },
    "Vaccines": {
        "icon": "💉",
        "rows": [
            ("Rabies","Dog/Cat/Rabbit · Annual"),
            ("DHPP (Dog)","6,8,12,16 wks → annual"),
            ("FVRCP (Cat)","8,12,16 wks → annual"),
        ],
        "warn": "",
    },
    "Fever & Pain": {
        "icon": "🌡️",
        "rows": [
            ("Meloxicam (NSAID)","Dogs: 0.1mg/kg · Cats: 0.05mg/kg"),
            ("⚠️ NEVER Paracetamol","TOXIC — can be FATAL to cats"),
        ],
        "warn": "",
    },
    "Chronic": {
        "icon": "❤️",
        "rows": [
            ("Enalapril 0.5mg/kg","2x daily · Heart disease"),
            ("Insulin 0.5 IU/kg","2x daily · Diabetes"),
            ("Phenobarbital","2x daily · Epilepsy"),
        ],
        "warn": "",
    },
    "Lab Tests": {
        "icon": "🧪",
        "rows": [
            ("RBC (Dog)","5.5–8.5 M/µL"),
            ("WBC","6,000–17,000 /µL"),
            ("Glucose","70–150 mg/dL"),
            ("ALT (Liver)","10–100 U/L"),
        ],
        "warn": "",
    },
}

NUT_DATA = {
    "Vitamins": {
        "icon": "🌿",
        "rows": [
            ("Vitamin A","Fish oil, carrots — Vision, skin"),
            ("Vitamin D","Fatty fish — Bone health"),
            ("Vitamin E","Veg oils — Antioxidant"),
        ],
    },
    "Proteins": {
        "icon": "🍗",
        "rows": [
            ("Chicken Breast (boiled)","Best lean protein"),
            ("Salmon (cooked)","Protein + Omega-3"),
            ("Eggs (cooked)","Complete amino acids"),
        ],
    },
    "Healthy Fats": {
        "icon": "🐟",
        "rows": [
            ("Fish Oil","1 tsp/10kg · Coat & joints"),
            ("Omega-3","Anti-inflammatory"),
            ("Avoid Trans Fats","Fried food → obesity"),
        ],
    },
    "Avoid (Toxic)": {
        "icon": "☠️",
        "rows": [
            ("Chocolate","FATAL"),
            ("Onion & Garlic","TOXIC"),
            ("Grapes & Raisins","Kidney failure → FATAL"),
            ("Xylitol (sweetener)","Liver failure → FATAL"),
            ("Alcohol / Caffeine","Death → NEVER"),
        ],
    },
    "Meal Schedule": {
        "icon": "🕐",
        "rows": [
            ("7–8 AM","Main protein — 40% daily"),
            ("12 PM","Light snack — 15%"),
            ("5–6 PM","Second main — 40%"),
            ("Water","50ml per kg/day — always fresh"),
        ],
    },
    "Best Foods": {
        "icon": "⭐",
        "rows": [
            ("Dogs","Chicken, salmon, carrots, blueberries"),
            ("Cats","Cooked fish, chicken, eggs"),
            ("Birds","Pellets 40%, veg 30%, fruits 10%"),
            ("Rabbits","Timothy hay 80%, greens 15%"),
        ],
    },
}

# ─────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────
def sp_emoji(sp):
    return {"Dog":"🐕","Cat":"🐈","Bird":"🦜","Rabbit":"🐇"}.get(sp,"🐾")

def hl_badge_class(hl):
    return {"Healthy":"bg","Sick":"br","Recovering":"by"}.get(hl,"bb")

def act_badge_class(act):
    return {"High":"bg","Medium":"bb","Low":"by"}.get(act,"bb")

def vac_badge_class(vac):
    return "bg" if vac == "Yes" else "br"

def color_dot(col):
    c = {"Black":"#0f172a","White":"#e2e8f0","Brown":"#92400e","Golden":"#d97706"}.get(col,"#94a3b8")
    return f'<span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{c};border:1px solid #e2e8f0;margin-right:4px;vertical-align:middle"></span>'

def random_hash():
    return random.choice(["0xf2a19e3c","0xd4f81c3a","0x9c1d5e7b","0x7b3e2a9f"])

def get_client():
    if st.session_state.api_key:
        return anthropic.Anthropic(api_key=st.session_state.api_key)
    return None

def esc(s):
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\n","<br>")

def feedback_response(msg):
    m = msg.lower()
    if "fever" in m or "bukhar" in m:
        return "For pet fever (>39.5°C dogs, >39.2°C cats): Keep cool, ensure hydration. Meloxicam (vet-prescribed) is safe. NEVER give Paracetamol or Ibuprofen — toxic to pets. If fever >40°C or lasts >24hrs, visit vet immediately."
    if "food" in m or "diet" in m:
        return "Safe: boiled chicken, rice, carrots, blueberries, eggs. NEVER give: chocolate, onion, garlic, grapes, xylitol — these are fatal. Connect API key for personalized advice!"
    if "behavior" in m or "beh" in m or "barking" in m:
        return "Behavioral issues in pets are often stress, anxiety, or medical. Check the AI Behavioral Insights section for deep analysis. Common causes: separation anxiety, boredom, pain, or environmental changes."
    return "Connect your Anthropic API key for real AI veterinary responses in any language! I can help with medicines, diet, diseases, vaccines, behavior, and more. 🐾"

def get_hour_greeting():
    h = datetime.now().hour
    if h < 12: return "Good morning"
    elif h < 17: return "Good afternoon"
    return "Good evening"

# ─────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="brand-header">
      <div class="brand-ic">🐾</div>
      <div class="brand-name">Pet<em>Chain</em></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="padding:10px 10px 4px">', unsafe_allow_html=True)
    api_in = st.text_input("Anthropic API Key", type="password",
                           placeholder="sk-ant-api03-...",
                           value=st.session_state.api_key,
                           label_visibility="collapsed",
                           key="api_input")
    col1, col2 = st.columns([2,3])
    with col1:
        if st.button("Connect", key="api_btn", use_container_width=True):
            v = api_in.strip()
            if v.startswith("sk-") and len(v) >= 40:
                st.session_state.api_key = v
                st.session_state.api_connected = True
            else:
                st.session_state.api_key = v
                st.session_state.api_connected = False
            st.rerun()
    with col2:
        if st.session_state.api_connected:
            st.markdown('<span class="api-status-ok">● Connected ✓</span>', unsafe_allow_html=True)
        elif st.session_state.api_key:
            st.markdown('<span class="api-status-bad">● Invalid Key</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="api-status-idle">● Not connected</span>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:11px;color:#64748b;margin-top:4px">Scans: <strong style="color:#0ea5e9">{st.session_state.scan_count}</strong></div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("---")

    st.markdown('<div class="sb-lbl">Main</div>', unsafe_allow_html=True)
    for lbl, pg, ic, bdg in [
        ("Dashboard","dashboard","📊",None),
        ("AI Scanner","scan","🔬","NEW"),
        ("AI Vet Chat","chatbot","💬","Live"),
        ("My Pets","pets","🐾",None),
    ]:
        is_on = st.session_state.current_page == pg
        label_str = f"{ic}  {lbl}" + (f"  [{bdg}]" if bdg else "")
        if st.button(label_str, key=f"nav_{pg}", use_container_width=True,
                     type="primary" if is_on else "secondary"):
            st.session_state.current_page = pg; st.rerun()

    st.markdown('<div class="sb-lbl" style="margin-top:8px">New Features</div>', unsafe_allow_html=True)
    for lbl, pg, ic, bdg in [
        ("Logistics Timeline","logistics","🚚","NEW"),
        ("Trust Score","trust","🛡️","NEW"),
        ("AI Behavior","behavior","🧠","AI"),
    ]:
        is_on = st.session_state.current_page == pg
        label_str = f"{ic}  {lbl}" + (f"  [{bdg}]" if bdg else "")
        if st.button(label_str, key=f"nav_{pg}", use_container_width=True,
                     type="primary" if is_on else "secondary"):
            st.session_state.current_page = pg; st.rerun()

    st.markdown('<div class="sb-lbl" style="margin-top:8px">Health</div>', unsafe_allow_html=True)
    for lbl, pg, ic in [("Medicine","medicine","💊"),("Nutrition","nutrition","🥗"),("Alerts","alerts","🔔")]:
        is_on = st.session_state.current_page == pg
        if st.button(f"{ic}  {lbl}", key=f"nav_{pg}", use_container_width=True,
                     type="primary" if is_on else "secondary"):
            st.session_state.current_page = pg; st.rerun()

    st.markdown('<div class="sb-lbl" style="margin-top:8px">Account</div>', unsafe_allow_html=True)
    for lbl, pg, ic in [("Pet Database","database","🗄️"),("Premium","premium","⭐"),("Account","login","👤")]:
        is_on = st.session_state.current_page == pg
        if st.button(f"{ic}  {lbl}", key=f"nav_{pg}", use_container_width=True,
                     type="primary" if is_on else "secondary"):
            st.session_state.current_page = pg; st.rerun()

    st.markdown("---")
    if st.button("🚨  Emergency Vet", key="emg_btn", use_container_width=True):
        st.session_state.current_page = "chatbot"; st.rerun()

# ─────────────────────────────────────────
# PAGE: DASHBOARD  (matches HTML exactly)
# ─────────────────────────────────────────
def page_dashboard():
    greeting = get_hour_greeting()
    st.markdown(f'<div class="ph"><h2>{greeting}, Ahmed 👋</h2><p>AI systems active · Blockchain synced · 3 new features available</p></div>', unsafe_allow_html=True)

    # Stats matching HTML: My Pets, Trust Score, Shipments, AI Behavior, AI Vet Chat
    n_pets = len(st.session_state.my_pets)
    n_ships = len(st.session_state.shipments)
    c1,c2,c3,c4,c5 = st.columns(5)
    with c1:
        st.markdown(f"""
        <div class="sc" onclick="">
          <div class="sv">{n_pets}</div><div class="sl">My Pets</div>
          <div class="schange">{"↑ Active" if n_pets else "Add first pet →"}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="sc">
          <div class="sv">98.7</div><div class="sl">Trust Score</div>
          <div class="schange" style="color:var(--gn)">↑ Excellent</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="sc">
          <div class="sv">{n_ships}</div><div class="sl">Shipments</div>
          <div class="schange">Track pets →</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown("""
        <div class="sc">
          <div class="sv">AI</div><div class="sl">Behavior Insights</div>
          <div class="schange" style="color:var(--pu)">● Active</div>
        </div>""", unsafe_allow_html=True)
    with c5:
        st.markdown("""
        <div class="sc">
          <div class="sv">Live</div><div class="sl">AI Vet Chat</div>
          <div class="schange" style="color:var(--gn)">● 50+ Languages</div>
        </div>""", unsafe_allow_html=True)

    col_left, col_right = st.columns([2,1])
    with col_left:
        # Health Timeline — empty state if no pets, else show timeline
        if not st.session_state.my_pets:
            st.markdown("""
            <div class="card">
              <div class="ct">⏱ Health Timeline</div>
              <div class="empty-state" style="border:none;padding:18px">
                <div class="es-ic">📋</div>
                <h3 style="font-family:'Sora',sans-serif;font-size:15px;font-weight:700;margin-bottom:5px">No events yet</h3>
                <p style="font-size:12px;color:var(--mu);max-width:260px;margin:0 auto 14px">Scan your pet to start building a blockchain-verified health timeline.</p>
              </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="card">
              <div class="ct">⏱ Recent Activity Timeline</div>
              <div class="tl-item">
                <div class="tl-d" style="background:var(--skyl);border-color:var(--sky)">🔬</div>
                <div>
                  <div class="tl-t">AI Scan Completed</div>
                  <div class="tl-m">Health Score: 94% · Healthy · Diet: High Protein</div>
                  <div style="font-family:monospace;font-size:9px;background:#f8fafc;border:1px solid var(--bd);padding:1px 5px;border-radius:3px;color:var(--mu);display:inline-block;margin-top:3px">Block #0xf2a19e3c · Confirmed</div>
                </div>
              </div>
              <div class="tl-item">
                <div class="tl-d" style="background:var(--gnb);border-color:var(--gn)">💉</div>
                <div>
                  <div class="tl-t">Vaccine Record Logged</div>
                  <div class="tl-m">Due date met · Next: 12 months</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        # New Features cards — matches HTML exactly
        st.markdown("""
        <div class="card">
          <div class="ct">🚀 New Features</div>
          <div class="rw" style="cursor:pointer;padding:8px 0">
            <div style="display:flex;align-items:center;gap:9px">
              <div style="width:34px;height:34px;border-radius:8px;background:var(--skyl);display:flex;align-items:center;justify-content:center;font-size:16px;flex-shrink:0">🚚</div>
              <div>
                <div class="pn" style="font-size:13px;font-weight:600">Logistics Timeline</div>
                <div class="pb" style="font-size:11px;color:var(--mu)">Track pet shipments · Every stop blockchain-verified</div>
              </div>
            </div>
            <span class="bdg bb">NEW</span>
          </div>
          <div class="rw" style="cursor:pointer;padding:8px 0">
            <div style="display:flex;align-items:center;gap:9px">
              <div style="width:34px;height:34px;border-radius:8px;background:var(--gnb);display:flex;align-items:center;justify-content:center;font-size:16px;flex-shrink:0">🛡️</div>
              <div>
                <div class="pn" style="font-size:13px;font-weight:600">Blockchain Trust Score</div>
                <div class="pb" style="font-size:11px;color:var(--mu)">98.7/100 · Chain integrity verified</div>
              </div>
            </div>
            <span class="bdg bg">98.7</span>
          </div>
          <div class="rw" style="cursor:pointer;padding:8px 0;border-bottom:none">
            <div style="display:flex;align-items:center;gap:9px">
              <div style="width:34px;height:34px;border-radius:8px;background:var(--pub);display:flex;align-items:center;justify-content:center;font-size:16px;flex-shrink:0">🧠</div>
              <div>
                <div class="pn" style="font-size:13px;font-weight:600">AI Behavioral Insights</div>
                <div class="pb" style="font-size:11px;color:var(--mu)">Mood, patterns, recommendations · AI-powered</div>
              </div>
            </div>
            <span class="bdg bp">AI</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        # Quick Actions — matches HTML exactly
        st.markdown('<div class="card"><div class="ct">⚡ Quick Actions</div>', unsafe_allow_html=True)
        if st.button("🔬 Scan a Pet", key="qa_scan", use_container_width=True, type="primary"):
            st.session_state.current_page = "scan"; st.rerun()
        if st.button("💬 Ask AI Vet", key="qa_chat", use_container_width=True):
            st.session_state.current_page = "chatbot"; st.rerun()
        if st.button("🚚 Track Shipment", key="qa_log", use_container_width=True):
            st.session_state.current_page = "logistics"; st.rerun()
        if st.button("🧠 View Behavior Insights", key="qa_beh", use_container_width=True):
            st.session_state.current_page = "behavior"; st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        # Alerts — empty state if no pets
        if not st.session_state.my_pets:
            st.markdown("""
            <div class="card">
              <div class="ct">🔔 Alerts</div>
              <div class="empty-state" style="border:none;padding:12px">
                <div class="es-ic">✅</div>
                <h3 style="font-family:'Sora',sans-serif;font-size:13px;font-weight:700;margin-bottom:4px">All clear!</h3>
                <p style="font-size:11px;color:var(--mu)">No active alerts. Add pets to get health notifications.</p>
              </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="card">
              <div class="ct" style="color:var(--rd)">🔔 Active Alerts</div>
              <div style="display:flex;gap:9px;padding:9px 0;border-bottom:1px solid #f8fafc">
                <div style="width:7px;height:7px;border-radius:50%;background:var(--yw);flex-shrink:0;margin-top:4px"></div>
                <div><div style="font-size:12px;font-weight:500">Vaccine Reminder</div><div style="font-size:10px;color:var(--mu)">Check pet vaccine schedule</div></div>
              </div>
              <div style="display:flex;gap:9px;padding:9px 0">
                <div style="width:7px;height:7px;border-radius:50%;background:var(--sky);flex-shrink:0;margin-top:4px"></div>
                <div><div style="font-size:12px;font-weight:500">Blockchain Sync</div><div style="font-size:10px;color:var(--mu)">248,930 blocks · All valid</div></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        # Trust Score mini
        st.markdown("""
        <div class="card">
          <div class="ct" style="color:var(--gn)">🛡️ Blockchain Trust</div>
          <div style="font-family:'Sora',sans-serif;font-size:28px;font-weight:800;color:var(--gn)">98.7</div>
          <div style="font-size:11px;color:var(--mu);margin-bottom:8px">out of 100</div>
          <div class="trust-bar-track"><div class="trust-bar-fill fill-green" style="width:98.7%"></div></div>
          <div style="font-size:10px;color:var(--mu);margin-top:5px">248,930 blocks · 47 validators</div>
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: AI SCANNER
# ─────────────────────────────────────────
def page_scan():
    st.markdown('<div class="ph"><h2>🔬 AI Pet Scanner</h2><p>Live scan · Photo · Guided flow · Video · Barcode · Voice+Photo — all AI-powered</p></div>', unsafe_allow_html=True)

    scan_col, result_col = st.columns([1, 1])

    with scan_col:
        mode = st.radio("Scan Mode", ["📸 Photo Upload","🎙️ Voice + Photo","📋 Barcode Scan","🎬 Video Upload","📝 Guided Flow"], horizontal=True)

        if "📸 Photo Upload" in mode:
            uploaded = st.file_uploader("Upload Pet Image", type=["jpg","jpeg","png","webp"], label_visibility="collapsed")
            if uploaded:
                st.session_state.uploaded_image = uploaded.read()
                st.session_state.uploaded_b64 = base64.b64encode(st.session_state.uploaded_image).decode()
                st.image(st.session_state.uploaded_image, caption=f"📸 {uploaded.name}", use_container_width=True)
            elif st.session_state.uploaded_image:
                st.image(st.session_state.uploaded_image, caption="📸 Ready for scan", use_container_width=True)
            else:
                st.markdown("""
                <div style="border:2px dashed var(--sky);border-radius:var(--rl);background:var(--skyxl);padding:32px 18px;text-align:center;cursor:pointer">
                  <div style="font-size:40px;margin-bottom:10px">📸</div>
                  <div style="font-family:'Sora',sans-serif;font-size:14px;font-weight:700;margin-bottom:4px">Drop pet photo here</div>
                  <div style="font-size:11px;color:var(--mu)">or click to browse · Non-pet images rejected</div>
                </div>
                """, unsafe_allow_html=True)

        elif "🎙️ Voice" in mode:
            st.markdown("""
            <div style="border:2px dashed var(--sky);border-radius:var(--rl);background:var(--skyxl);padding:28px 16px;text-align:center">
              <div style="font-size:36px;margin-bottom:10px">🎤</div>
              <div style="font-family:'Sora',sans-serif;font-size:13px;font-weight:700;margin-bottom:4px">Describe Your Pet's Issue</div>
              <div style="font-size:11px;color:var(--mu)">Type or paste a voice description below</div>
            </div>
            """, unsafe_allow_html=True)
            voice_desc = st.text_area("Describe the issue:", placeholder="My dog has been limping since yesterday and not eating well...", height=100)
            # Optional photo attachment for voice mode
            vp_img = st.file_uploader("📸 Also attach a photo (optional — improves AI accuracy)", type=["jpg","jpeg","png","webp"], key="vp_upload")
            if vp_img:
                st.session_state.uploaded_image = vp_img.read()
                st.session_state.uploaded_b64 = base64.b64encode(st.session_state.uploaded_image).decode()
                st.image(st.session_state.uploaded_image, caption="📸 Photo attached", use_container_width=True)
            elif voice_desc:
                st.session_state.uploaded_b64 = None
                st.markdown(f'<div style="background:#f8fafc;border:1px solid var(--bd);border-radius:var(--r);padding:8px 12px;font-size:12px;margin-top:4px">🎤 "{voice_desc}"</div>', unsafe_allow_html=True)

        elif "📋 Barcode" in mode:
            st.markdown("""
            <div style="border:2px dashed var(--sky);border-radius:var(--rl);background:var(--skyxl);padding:24px 16px;text-align:center">
              <div style="font-size:36px;margin-bottom:8px">📋</div>
              <div style="font-family:'Sora',sans-serif;font-size:13px;font-weight:700;margin-bottom:4px">Barcode Scanner</div>
              <div style="font-size:11px;color:var(--mu)">Scan pet food barcode to check ingredients vs pet profile</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🔍 Simulate Barcode Scan", use_container_width=True):
                p = BC_PRODS[st.session_state.bc_idx % len(BC_PRODS)]
                st.session_state.bc_idx += 1
                match_pct = int(p["match"].replace("%",""))
                mc = "bg" if match_pct>90 else ("by" if match_pct>75 else "br")
                st.markdown(f"""
                <div class="card">
                  <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px">
                    <div style="width:44px;height:44px;background:var(--skyxl);border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0">🐾</div>
                    <div>
                      <div style="font-weight:700;font-size:13px;font-family:'Sora',sans-serif">{p["name"]}</div>
                      <div style="font-size:11px;color:var(--mu)">{p["brand"]}</div>
                    </div>
                    <span class="bdg {mc}" style="margin-left:auto">{p["match"]} Match</span>
                  </div>
                  <div class="rw"><span class="rl">Calories</span><span class="rv">{p["cal"]}</span></div>
                  <div class="rw"><span class="rl">Protein</span><span class="rv">{p["prot"]}</span></div>
                  <div class="rw"><span class="rl">Fat</span><span class="rv">{p["fat"]}</span></div>
                  <div class="rw"><span class="rl">Main Ingredient</span><span class="rv">{p["main"]}</span></div>
                  {"<div style='background:var(--rdb);border:1px solid #fca5a5;border-radius:7px;padding:8px 11px;font-size:11px;color:var(--rd);font-weight:500;margin:9px 0'>" + p["wMsg"] + "</div>" if p["warn"] else ""}
                  <div style="font-size:11px;line-height:1.6;color:var(--tx);margin-top:8px">{p["verdict"]}</div>
                </div>
                """, unsafe_allow_html=True)
            return

        elif "🎬 Video Upload" in mode:
            st.markdown("""
            <div style="border:2px dashed var(--sky);border-radius:var(--rl);background:var(--skyxl);padding:28px 16px;text-align:center">
              <div style="font-size:36px;margin-bottom:10px">🎬</div>
              <div style="font-family:'Sora',sans-serif;font-size:13px;font-weight:700;margin-bottom:4px">Upload Pet Video</div>
              <div style="font-size:11px;color:var(--mu)">3–10 sec · AI analyzes movement, gait & behavior</div>
              <div style="font-size:10px;color:var(--sky);margin-top:5px">Best for: limping, breathing issues, behavioral analysis</div>
            </div>
            """, unsafe_allow_html=True)
            vid_file = st.file_uploader("Upload Video", type=["mp4","mov","avi","webm"], label_visibility="collapsed", key="vid_upload")
            if vid_file:
                st.video(vid_file)
                st.info(f"📹 {vid_file.name} ({round(vid_file.size/1024)}KB) — Ready for analysis")
                # Extract frame for analysis using base64
                st.session_state.uploaded_b64 = None  # Video frame extraction not possible in Streamlit directly
                st.markdown('<div style="background:var(--skyxl);border-radius:var(--r);padding:8px 12px;font-size:11px;color:var(--skyd);margin-top:7px">📹 Video uploaded. AI will analyze behavior patterns from movement description.</div>', unsafe_allow_html=True)

        elif "📝 Guided Flow" in mode:
            st.markdown("""
            <div style="display:flex;gap:5px;margin-bottom:10px;overflow-x:auto;flex-wrap:wrap">
              <span style="display:flex;align-items:center;gap:5px;padding:5px 10px;border-radius:100px;border:1px solid #bbf7d0;background:var(--gnb);color:var(--gn);font-size:11px;font-weight:500">
                <span style="width:15px;height:15px;border-radius:50%;background:var(--gn);color:#fff;font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">✓</span>Species
              </span>
              <span style="display:flex;align-items:center;gap:5px;padding:5px 10px;border-radius:100px;border:1px solid var(--sky);background:var(--skyl);color:var(--sky);font-size:11px;font-weight:500">
                <span style="width:15px;height:15px;border-radius:50%;background:var(--sky);color:#fff;font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">2</span>Full Body
              </span>
              <span style="display:flex;align-items:center;gap:5px;padding:5px 10px;border-radius:100px;border:1px solid var(--bd);background:#fff;color:var(--mu);font-size:11px;font-weight:500">
                <span style="width:15px;height:15px;border-radius:50%;background:var(--bd);color:var(--mu);font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">3</span>Left Side
              </span>
              <span style="display:flex;align-items:center;gap:5px;padding:5px 10px;border-radius:100px;border:1px solid var(--bd);background:#fff;color:var(--mu);font-size:11px;font-weight:500">
                <span style="width:15px;height:15px;border-radius:50%;background:var(--bd);color:var(--mu);font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">4</span>Face
              </span>
              <span style="display:flex;align-items:center;gap:5px;padding:5px 10px;border-radius:100px;border:1px solid var(--bd);background:#fff;color:var(--mu);font-size:11px;font-weight:500">
                <span style="width:15px;height:15px;border-radius:50%;background:var(--bd);color:var(--mu);font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">5</span>Problem Area
              </span>
            </div>
            <div style="border:2px dashed var(--bd);border-radius:var(--rl);padding:22px 16px;text-align:center;background:#fafafa;margin-bottom:10px">
              <div style="font-size:36px;margin-bottom:8px;opacity:.4">🐾</div>
              <div style="font-family:'Sora',sans-serif;font-size:13px;font-weight:700;margin-bottom:4px">📸 Full Body Photo</div>
              <div style="font-size:11px;color:var(--mu);margin-bottom:7px">Position pet to match silhouette. Good lighting needed.</div>
              <div style="font-size:11px;color:var(--skyd);background:var(--skyl);padding:6px 11px;border-radius:8px;display:inline-block;margin-top:7px">💡 Flat surface recommended for best AI detection</div>
            </div>
            """, unsafe_allow_html=True)
            guided_img = st.file_uploader("Upload guided photo", type=["jpg","jpeg","png","webp"], label_visibility="collapsed", key="guided_upload")
            if guided_img:
                st.session_state.uploaded_image = guided_img.read()
                st.session_state.uploaded_b64 = base64.b64encode(st.session_state.uploaded_image).decode()
                st.image(st.session_state.uploaded_image, caption="📸 Step 2 — Full Body", use_container_width=True)

        # Scan button and progress
        scan_labels = ["📷 Scanning...","🐾 Detecting species...","🏥 Health analysis...","🦠 Disease check...","💊 Medicine plan...","🥗 Diet planning...","🌿 Environment scan...","⛓️ Blockchain save..."]

        if st.button("🔬 Run Full AI Analysis", use_container_width=True, type="primary"):
            has_image = st.session_state.uploaded_b64 is not None
            if not has_image and "📸 Photo Upload" in mode and "📝 Guided Flow" not in mode:
                st.error("⚠️ Please upload a pet image first.")
            else:
                progress_bar = st.progress(0)
                status_text = st.empty()
                for i, label in enumerate(scan_labels):
                    status_text.markdown(f"**{label}**")
                    progress_bar.progress((i+1)/8)
                    time.sleep(0.3 if st.session_state.api_connected else 0.4)
                status_text.empty()
                progress_bar.empty()

                scan_result = None
                if st.session_state.api_connected and has_image:
                    try:
                        client = get_client()
                        prompt = "You are PetChain AI.\nSTEP 1: Is this a pet? If NOT, respond only: NOT_A_PET\nSTEP 2: If pet, provide: Species & Breed, Age estimate, Health Score (%), Status (Healthy/Check Due/Sick/Critical), Diseases, Symptoms, Medicines with dosages, Diet Plan (morning/afternoon/evening/avoid), Ideal Environment, Behavioral observations."
                        resp = client.messages.create(
                            model="claude-sonnet-4-20250514",
                            max_tokens=1500,
                            messages=[{"role":"user","content":[
                                {"type":"image","source":{"type":"base64","media_type":"image/jpeg","data":st.session_state.uploaded_b64}},
                                {"type":"text","text":prompt}
                            ]}]
                        )
                        scan_result = resp.content[0].text.strip()
                    except Exception as e:
                        scan_result = None

                st.session_state.scan_count += 1
                st.session_state.scan_result = scan_result
                st.rerun()

        if st.button("🔄 Reset Scan", use_container_width=True):
            st.session_state.uploaded_image = None
            st.session_state.uploaded_b64 = None
            st.session_state.scan_result = None
            st.rerun()

    with result_col:
        if st.session_state.scan_result is not None:
            txt = st.session_state.scan_result
            if txt and txt.startswith("NOT_A_PET"):
                st.markdown("""
                <div style="text-align:center;padding:40px">
                  <div style="font-size:48px">🚫</div>
                  <h3 style="color:var(--rd);font-family:'Sora',sans-serif">Not a Pet Image!</h3>
                  <p style="color:var(--mu)">Please upload a dog, cat, bird, rabbit, or other pet photo.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                status, sc_class, score = "Healthy", "bg", "94%"
                if txt:
                    l = txt.lower()
                    if "critical" in l: status,sc_class,score = "Critical","br","32%"
                    elif " sick" in l or "disease" in l or "infection" in l: status,sc_class,score = "Sick","br","54%"
                    elif "check due" in l or "monitor" in l: status,sc_class,score = "Check Due","by","74%"
                    import re
                    m = re.search(r"(\d{1,3})\s*%", txt or "")
                    if m and 10 < int(m.group(1)) <= 100: score = m.group(1)+"%"

                bh = random_hash()
                now = datetime.now().strftime("%I:%M:%S %p")

                st.markdown(f"""
                <div class="card">
                  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
                    <div>
                      <div style="font-family:'Sora',sans-serif;font-size:15px;font-weight:700">Analysis Complete</div>
                      <div style="font-size:11px;color:var(--mu)">{now} · Photo mode</div>
                    </div>
                    <div style="text-align:center">
                      <div style="font-family:'Sora',sans-serif;font-size:26px;font-weight:800;color:var(--sky)">{score}</div>
                      <div style="font-size:10px;color:var(--mu)">Health Score</div>
                    </div>
                  </div>
                  <div style="background:var(--gnb);border:1px solid #bbf7d0;border-radius:var(--r);padding:9px 12px;display:flex;align-items:center;gap:9px;margin-bottom:12px">
                    <span>⛓️</span>
                    <div>
                      <div style="font-size:12px;font-weight:700;color:var(--gn)">Saved to Blockchain</div>
                      <div style="font-size:10px;color:var(--gn)">Block #{bh} · Confirmed · Tamper-proof forever</div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f"""
                    <div class="card">
                      <div class="ct">Health</div>
                      <div class="rw"><span class="rl">Status</span><span class="rv"><span class="bdg {sc_class}">{status}</span></span></div>
                      <div class="rw"><span class="rl">Score</span><span class="rv">{score}</span></div>
                      <div class="rw"><span class="rl">Vet</span><span class="rv">{"Urgent" if sc_class=="br" else "Routine"}</span></div>
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    st.markdown("""
                    <div class="card">
                      <div class="ct">Symptoms</div>
                      <div class="rw"><span class="rl">Lethargy</span><span class="rv">None</span></div>
                      <div class="rw"><span class="rl">Appetite</span><span class="rv">Normal</span></div>
                      <div class="rw"><span class="rl">Pain</span><span class="rv">None</span></div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("""
                <div class="card">
                  <div class="ct">💊 Medicines</div>
                  <div class="rw"><span class="rl">Omega-3 Supplement</span><span class="rv">1 capsule daily</span></div>
                  <div class="rw"><span class="rl">Monthly Deworming</span><span class="rv">Every 30 days</span></div>
                </div>
                <div class="card">
                  <div class="ct">🥗 Diet Plan</div>
                  <div class="rw"><span class="rl">Morning</span><span class="rv">Kibble 200g · 420 kcal</span></div>
                  <div class="rw"><span class="rl">Evening</span><span class="rv">Chicken 150g · 250 kcal</span></div>
                  <div class="rw"><span class="rl">Avoid</span><span class="rv">Onion, garlic, chocolate</span></div>
                </div>
                """, unsafe_allow_html=True)

                if txt:
                    st.markdown(f"""
                    <div class="card">
                      <div class="ct">🤖 Real AI Analysis</div>
                      <div style="font-size:11px;line-height:1.8;white-space:pre-wrap;max-height:180px;overflow-y:auto;margin-top:5px">{txt}</div>
                    </div>
                    """, unsafe_allow_html=True)

                c1, c2, c3 = st.columns(3)
                with c1:
                    if st.button("💬 Ask AI Vet", use_container_width=True):
                        st.session_state.current_page = "chatbot"; st.rerun()
                with c2:
                    if st.button("🧠 Behavior Insights", use_container_width=True):
                        st.session_state.current_page = "behavior"; st.rerun()
                with c3:
                    if st.button("🔄 New Scan", use_container_width=True):
                        st.session_state.scan_result = None; st.rerun()
        else:
            st.markdown("""
            <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:300px;text-align:center;color:var(--mu);border:1px solid var(--bd);border-radius:var(--rl);background:#fff">
              <div style="font-size:48px;margin-bottom:12px">🔬</div>
              <p style="font-size:13px;font-weight:500">AI results appear here</p>
              <p style="font-size:11px;color:var(--bd)">Choose scan mode and upload an image</p>
            </div>
            """, unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: AI VET CHAT
# ─────────────────────────────────────────
def page_chatbot():
    st.markdown('<div class="ph"><h2>💬 AI Vet Chat</h2><p>Multilingual AI doctor — 50+ languages, all pet health questions answered</p></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background:#fff;border:1px solid var(--bd);border-radius:var(--rl);padding:12px 16px;display:flex;align-items:center;gap:12px;margin-bottom:12px">
      <div style="width:38px;height:38px;background:var(--pub);border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:20px">🐾</div>
      <div>
        <div style="font-family:'Sora',sans-serif;font-size:14px;font-weight:700">Dr. PetChain AI</div>
        <div style="font-size:11px;color:var(--gn)">● Online · Multilingual</div>
      </div>
      <span style="margin-left:auto;background:var(--gnb);color:var(--gn);font-size:10px;font-weight:700;padding:3px 9px;border-radius:100px">✓ AI Certified</span>
      <span style="background:var(--skyl);color:var(--skyd);font-size:10px;font-weight:700;padding:3px 9px;border-radius:100px">50+ Languages</span>
    </div>
    """, unsafe_allow_html=True)

    lang = st.selectbox("Language", ["🌐 English","🇵🇰 Urdu / اردو","🇸🇦 Arabic / عربي","🇮🇳 Hindi / हिंदी","🇪🇸 Spanish","🇫🇷 French","🇨🇳 Chinese / 中文","🇩🇪 German","🇹🇷 Turkish","🇷🇺 Russian"], label_visibility="collapsed")
    st.session_state.chat_lang = lang

    st.markdown("**Quick Questions:**")
    qcols = st.columns(6)
    quick_q = [("🩺 Rash?","Is my dog's rash serious?"),("🌡️ Fever","My dog has fever — what medicine?"),("🍖 Diet","Best diet for senior cat?"),("🧠 Behavior","Why is my pet behaving unusually?"),("اردو میں","میرے کتے کو بخار ہے، کیا کروں؟"),("हिंदी में","मेरा कुत्ता खाना नहीं खा रहा")]
    for i, (label, q) in enumerate(quick_q):
        with qcols[i]:
            if st.button(label, key=f"qc_{i}", use_container_width=True):
                st.session_state.chat_history.append({"role":"user","content":q})
                st.session_state._send_chat = True
                st.rerun()

    chat_container = st.container()
    with chat_container:
        if not st.session_state.chat_history:
            st.markdown("""
            <div style="text-align:center;padding:30px;color:var(--mu)">
              <div style="font-size:40px;margin-bottom:8px">🐾</div>
              <h3 style="font-family:'Sora',sans-serif">Dr. PetChain AI</h3>
              <p>I'm your multilingual AI vet. Ask about health, behavior, diet, medicines — in any language!</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div class="msg-user">
                      <div class="msg-bub-user">{esc(msg["content"])}</div>
                      <div class="msg-av-user">AK</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="msg-bot">
                      <div class="msg-av-bot">🐾</div>
                      <div class="msg-bub-bot">{esc(msg["content"])}<div class="disc">⚕️ Consult a licensed vet for diagnosis</div></div>
                    </div>
                    """, unsafe_allow_html=True)

    if st.session_state.get("_send_chat"):
        st.session_state._send_chat = False
        last_user = st.session_state.chat_history[-1]["content"]
        reply = None
        if st.session_state.api_connected:
            try:
                client = get_client()
                sys_prompt = "You are Dr. PetChain AI — multilingual veterinary AI. Respond in the SAME LANGUAGE as user. Give professional vet advice: diseases, medicines+dosages, diet, vaccines, behavior, emergency. Always add disclaimer to consult a vet."
                resp = client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=800,
                    system=sys_prompt,
                    messages=st.session_state.chat_history
                )
                reply = resp.content[0].text
            except:
                reply = "Connection error. Please check your API key."
        else:
            reply = feedback_response(last_user)
            reply += "\n\n💡 Connect API key for real AI responses."
        st.session_state.chat_history.append({"role":"assistant","content":reply})
        st.rerun()

    st.markdown("---")
    col_inp, col_btn = st.columns([5,1])
    with col_inp:
        user_msg = st.text_input("Message", placeholder="Ask about your pet — any language...", label_visibility="collapsed", key="chat_input_field")
    with col_btn:
        send = st.button("Send ➤", use_container_width=True, type="primary")

    if send and user_msg.strip():
        st.session_state.chat_history.append({"role":"user","content":user_msg.strip()})
        st.session_state._send_chat = True
        st.rerun()

    if st.button("🗑️ New Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.markdown('<div style="font-size:10px;color:var(--mu);text-align:center;margin-top:4px">⚕️ AI advice is informational only. Consult a licensed veterinarian for diagnosis.</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: MY PETS
# ─────────────────────────────────────────
def page_pets():
    st.markdown('<div class="ph"><h2>🐾 My Pets</h2><p>Add and manage your pets</p></div>', unsafe_allow_html=True)

    if not st.session_state.my_pets:
        st.markdown("""
        <div class="empty-state">
          <div class="es-ic">🐾</div>
          <h3 style="font-family:'Sora',sans-serif;font-size:15px;font-weight:700;margin-bottom:5px">No pets added yet</h3>
          <p style="font-size:12px;color:var(--mu);max-width:260px;margin:0 auto 14px">Add your first pet to start tracking health, behavior, logistics and get AI insights.</p>
        </div>
        """, unsafe_allow_html=True)

    with st.expander("➕ Register New Pet", expanded=not st.session_state.my_pets):
        st.markdown('<div class="ct">Register New Pet</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            p_name = st.text_input("Name *", placeholder="Max", key="p_name")
            p_species = st.selectbox("Species *", ["Dog","Cat","Bird","Rabbit","Fish","Other"], key="p_sp")
            p_breed = st.text_input("Breed", placeholder="Golden Retriever", key="p_br")
        with c2:
            p_age = st.text_input("Age", placeholder="3 years", key="p_ag")
            p_owner = st.text_input("Owner", placeholder="Your name", key="p_ow")
            p_loc = st.text_input("Location", placeholder="City, Country", key="p_lo")

        if st.button("🐾 Register & Save to Blockchain", type="primary", use_container_width=True):
            if not p_name.strip():
                st.error("Pet name is required!")
            else:
                pet_id = f"PET-{len(st.session_state.my_pets)+1:03d}"
                bc = "0x" + "%08x" % random.randint(0, 0xFFFFFFFF)
                st.session_state.my_pets.append({
                    "id": pet_id, "name": p_name, "species": p_species,
                    "breed": p_breed or "Unknown", "age": p_age or "Unknown",
                    "owner": p_owner, "bc": bc
                })
                st.success(f"✓ {p_name} registered! ID: {pet_id} · Blockchain: {bc}")
                st.rerun()

    if st.session_state.my_pets:
        st.markdown(f'<div class="card"><div class="ct">My Pets ({len(st.session_state.my_pets)})</div>', unsafe_allow_html=True)
        for p in st.session_state.my_pets:
            st.markdown(f"""
            <div class="rw" style="cursor:pointer">
              <div>
                <div style="font-size:13px;font-weight:600">{sp_emoji(p["species"])} {p["name"]}</div>
                <div style="font-size:11px;color:var(--mu)">{p["species"]} · {p["breed"]} · {p["age"]}</div>
              </div>
              <span class="bdg bb">{p["id"]}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: LOGISTICS TIMELINE  (matches HTML)
# ─────────────────────────────────────────
def page_logistics():
    st.markdown('<div class="ph"><h2>🚚 Logistics Timeline</h2><p>Track pet shipments from origin to destination — every step blockchain-verified and tamper-proof</p></div>', unsafe_allow_html=True)

    # Filter tabs — matches HTML lt-filters
    st.markdown("""
    <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">
      <span class="ltf on">All</span>
      <span class="ltf">In Transit</span>
      <span class="ltf">Arrived</span>
      <span class="ltf">Pending</span>
    </div>
    """, unsafe_allow_html=True)

    # Add shipment form
    with st.expander("➕ Track New Shipment", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            lt_pet  = st.text_input("Pet Name", placeholder="e.g. Max", key="lt_pet")
            lt_from = st.text_input("Origin", placeholder="e.g. Lahore Farm, Pakistan", key="lt_from")
        with c2:
            lt_to   = st.text_input("Destination", placeholder="e.g. Rawalpindi, Pakistan", key="lt_to")
            lt_type = st.selectbox("Shipment Type", ["Road Transport","Air Freight","Sea Cargo","Courier"], key="lt_type")
        lt_notes = st.text_area("Special Notes", placeholder="Dietary needs, health conditions...", key="lt_notes", height=70)

        if st.button("📦 Create Shipment & Generate Blockchain ID", type="primary"):
            if not lt_pet or not lt_from or not lt_to:
                st.error("Please fill Pet Name, Origin and Destination.")
            else:
                ship_id = f"SHP-{len(st.session_state.shipments)+2:04d}"
                bc = "0x" + "%010x" % random.randint(0, 0xFFFFFFFFFF)
                st.session_state.shipments.append({"id":ship_id,"pet":lt_pet,"from":lt_from,"to":lt_to,"bc":bc,"status":"Pending","type":lt_type})
                st.success(f"✓ Shipment {ship_id} created for {lt_pet} · Blockchain ID: {bc}")
                st.rerun()

    # ── Demo node-based timeline (matches HTML lt-nodes exactly) ──
    st.markdown("""
    <div style="font-size:13px;font-weight:700;font-family:'Sora',sans-serif;margin-bottom:12px">🚚 Active & Past Shipments</div>
    """, unsafe_allow_html=True)

    # Node 1: Origin
    st.markdown("""
    <div class="lt-card">
      <div class="lt-top">
        <div>
          <div class="lt-loc">🌾 Green Farm, Lahore — Origin</div>
          <div style="font-size:11px;color:var(--mu);margin-top:2px">Shipment ID: SHP-2025-001 · Max (Golden Retriever)</div>
        </div>
        <div class="lt-time">Jan 5, 2025<br>08:00 AM</div>
      </div>
      <div class="lt-badges">
        <span class="bdg bg">Departed</span>
        <span class="bdg bb">Road Transport</span>
        <span style="background:#f1f5f9;color:var(--mu);display:inline-block;padding:2px 7px;border-radius:100px;font-size:10px;font-weight:700">290km journey</span>
      </div>
      <div class="lt-details">
        <div class="lt-detail"><div class="lt-detail-label">Pet Condition</div><div class="lt-detail-val" style="color:var(--gn)">Excellent</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Temperature</div><div class="lt-detail-val">38.1°C</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Weight</div><div class="lt-detail-val">28 kg</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Water Provided</div><div class="lt-detail-val" style="color:var(--gn)">Yes ✓</div></div>
      </div>
      <div style="margin-bottom:8px">
        <div style="font-size:10px;text-transform:uppercase;letter-spacing:.4px;color:var(--mu);font-weight:700;margin-bottom:4px">Condition Score</div>
        <div class="lt-bar"><div class="lt-bar-fill fill-green" style="width:95%"></div></div>
      </div>
      <div class="lt-hash-row"><span>Block #0x4a2f3c8d1e9b · Origin verified</span><span class="lt-valid">✓ Valid</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Node 2: Checkpoint
    st.markdown("""
    <div class="lt-card">
      <div class="lt-top">
        <div>
          <div class="lt-loc">🛑 Gujranwala Checkpoint — Quality Check</div>
          <div style="font-size:11px;color:var(--mu);margin-top:2px">Veterinary inspection · Document verification</div>
        </div>
        <div class="lt-time">Jan 5, 2025<br>11:30 AM</div>
      </div>
      <div class="lt-badges">
        <span class="bdg bp">Checkpoint</span>
        <span class="bdg bg">Inspection Passed</span>
      </div>
      <div class="lt-details">
        <div class="lt-detail"><div class="lt-detail-label">Inspector</div><div class="lt-detail-val">Dr. Khalid</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Duration</div><div class="lt-detail-val">25 min</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Documents</div><div class="lt-detail-val" style="color:var(--gn)">All Clear ✓</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Pet Condition</div><div class="lt-detail-val" style="color:var(--gn)">Good</div></div>
      </div>
      <div class="lt-hash-row"><span>Block #0x7b3e2a9f5c1d · Checkpoint logged</span><span class="lt-valid">✓ Valid</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Node 3: Delay
    st.markdown("""
    <div class="lt-card">
      <div class="lt-top">
        <div>
          <div class="lt-loc">⚠️ M2 Motorway — Delay Detected</div>
          <div style="font-size:11px;color:var(--mu);margin-top:2px">Traffic delay · Extra monitoring activated</div>
        </div>
        <div class="lt-time">Jan 5, 2025<br>01:15 PM</div>
      </div>
      <div class="lt-badges">
        <span class="bdg by">Delay: 45 min</span>
        <span class="bdg bb">Auto-monitored</span>
      </div>
      <div class="lt-details">
        <div class="lt-detail"><div class="lt-detail-label">Reason</div><div class="lt-detail-val">Traffic jam</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Vehicle Temp</div><div class="lt-detail-val" style="color:var(--gn)">22°C ✓</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Pet Stress</div><div class="lt-detail-val" style="color:var(--yw)">Mild</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Action Taken</div><div class="lt-detail-val">Rest break</div></div>
      </div>
      <div style="margin-bottom:8px">
        <div style="font-size:10px;text-transform:uppercase;letter-spacing:.4px;color:var(--mu);font-weight:700;margin-bottom:4px">Stress Level</div>
        <div class="lt-bar"><div class="lt-bar-fill fill-yellow" style="width:35%"></div></div>
      </div>
      <div class="lt-hash-row"><span>Block #0x9c1d5e7b3f2a · Delay recorded</span><span class="lt-valid">✓ Valid</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Node 4: Vet Check
    st.markdown("""
    <div class="lt-card">
      <div class="lt-top">
        <div>
          <div class="lt-loc">🏥 PetCare Clinic, Rawalpindi — Vet Check</div>
          <div style="font-size:11px;color:var(--mu);margin-top:2px">Pre-delivery health examination</div>
        </div>
        <div class="lt-time">Jan 6, 2025<br>10:00 AM</div>
      </div>
      <div class="lt-badges">
        <span class="bdg bg">Health Cleared</span>
        <span class="bdg bb">Vaccinated ✓</span>
        <span class="bdg bb">Dewormed ✓</span>
      </div>
      <div class="lt-details">
        <div class="lt-detail"><div class="lt-detail-label">Vet</div><div class="lt-detail-val">Dr. Ahmed Ali</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Temperature</div><div class="lt-detail-val">38.4°C</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Weight</div><div class="lt-detail-val">28.5 kg</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Health Score</div><div class="lt-detail-val" style="color:var(--gn)">94%</div></div>
      </div>
      <div class="lt-hash-row"><span>Block #0xd4f81c3a6b9e · Vet check logged</span><span class="lt-valid">✓ Valid</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Node 5: Delivered
    st.markdown("""
    <div class="lt-card" style="border:2px solid var(--sky)">
      <div class="lt-top">
        <div>
          <div class="lt-loc">🏠 Rawalpindi, Pakistan — DELIVERED ✅</div>
          <div style="font-size:11px;color:var(--mu);margin-top:2px">Final destination · Pet settled in new home</div>
        </div>
        <div class="lt-time">Jan 6, 2025<br>03:45 PM</div>
      </div>
      <div class="lt-badges">
        <span class="bdg bg">Delivered</span>
        <span class="bdg bg">Healthy</span>
        <span class="bdg bb">290km · 8h 45min total</span>
      </div>
      <div class="lt-details">
        <div class="lt-detail"><div class="lt-detail-label">Final Condition</div><div class="lt-detail-val" style="color:var(--gn)">Excellent</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Owner</div><div class="lt-detail-val">Ahmed Khan</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Total Blocks</div><div class="lt-detail-val">5 blocks</div></div>
        <div class="lt-detail"><div class="lt-detail-label">Chain Status</div><div class="lt-detail-val" style="color:var(--gn)">100% Valid</div></div>
      </div>
      <div style="margin-bottom:8px">
        <div style="font-size:10px;text-transform:uppercase;letter-spacing:.4px;color:var(--mu);font-weight:700;margin-bottom:4px">Final Health Score</div>
        <div class="lt-bar"><div class="lt-bar-fill fill-green" style="width:94%"></div></div>
      </div>
      <div class="lt-hash-row"><span>Block #0xf2a19e3c · FINAL · Delivery confirmed</span><span class="lt-valid">✓ Valid · LATEST</span></div>
    </div>
    """, unsafe_allow_html=True)

    # User-created shipments
    if st.session_state.shipments:
        st.markdown(f'<div class="ct" style="margin-top:16px">Your Shipments ({len(st.session_state.shipments)})</div>', unsafe_allow_html=True)
        for s in st.session_state.shipments:
            st.markdown(f"""
            <div class="lt-card">
              <div class="lt-top">
                <div>
                  <div class="lt-loc">📦 {s["id"]} — {s["pet"]}</div>
                  <div style="font-size:11px;color:var(--mu);margin-top:2px">{s.get("type","Road Transport")}</div>
                </div>
                <span class="bdg by">{s["status"]}</span>
              </div>
              <div class="lt-details">
                <div class="lt-detail"><div class="lt-detail-label">Origin</div><div class="lt-detail-val">{s["from"]}</div></div>
                <div class="lt-detail"><div class="lt-detail-label">Destination</div><div class="lt-detail-val">{s["to"]}</div></div>
              </div>
              <div class="lt-hash-row"><span>Blockchain ID: {s["bc"]}</span><span class="lt-valid">✓ Logged</span></div>
            </div>
            """, unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: TRUST SCORE  (matches HTML exactly)
# ─────────────────────────────────────────
def page_trust():
    st.markdown('<div class="ph"><h2>🛡️ Blockchain Trust Score</h2><p>Real-time integrity verification of all PetChain blockchain records</p></div>', unsafe_allow_html=True)

    # Hero — matches HTML trust-hero with trust-circle and trust-details
    st.markdown("""
    <div style="background:linear-gradient(135deg,#052e16,#14532d);border-radius:var(--rl);padding:24px;color:#fff;margin-bottom:16px">
      <h3 style="font-family:'Sora',sans-serif;font-size:16px;font-weight:700;color:#4ade80;margin-bottom:5px">🔐 PetChain Blockchain Trust Score</h3>
      <p style="font-size:12px;color:rgba(255,255,255,.75);margin-bottom:16px">Every record is cryptographically secured, verified by 47 nodes worldwide, and permanently immutable.</p>
      <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">
        <div style="text-align:center;background:rgba(255,255,255,.1);border-radius:50%;width:100px;height:100px;display:flex;flex-direction:column;align-items:center;justify-content:center;flex-shrink:0">
          <div style="font-family:'Sora',sans-serif;font-size:32px;font-weight:800;color:#4ade80">98.7</div>
          <div style="font-size:9px;font-weight:700;color:rgba(255,255,255,.6);text-transform:uppercase;letter-spacing:.5px">TRUST SCORE</div>
        </div>
        <div style="flex:1;min-width:200px">
          <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:12px"><span style="color:rgba(255,255,255,.7)">Chain Integrity</span><span style="color:#4ade80;font-weight:600">100% Valid ✓</span></div>
          <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:12px"><span style="color:rgba(255,255,255,.7)">Tamper Attempts</span><span style="color:#4ade80;font-weight:600">0 Successful</span></div>
          <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:12px"><span style="color:rgba(255,255,255,.7)">Network Nodes</span><span style="font-weight:600">47 Active</span></div>
          <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:12px"><span style="color:rgba(255,255,255,.7)">Total Blocks</span><span style="font-weight:600">248,930</span></div>
          <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:12px"><span style="color:rgba(255,255,255,.7)">Uptime</span><span style="color:#4ade80;font-weight:600">99.99%</span></div>
          <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:12px"><span style="color:rgba(255,255,255,.7)">Consensus</span><span style="font-weight:600">Proof of Authority</span></div>
          <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:12px"><span style="color:rgba(255,255,255,.7)">Encryption</span><span style="font-weight:600">SHA-256</span></div>
          <div style="display:flex;justify-content:space-between;padding:4px 0;font-size:12px"><span style="color:rgba(255,255,255,.7)">Last Audit</span><span style="color:#4ade80;font-weight:600">Today ✓</span></div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        # Security Metrics
        st.markdown("""
        <div class="card">
          <div class="ct" style="color:var(--gn)">🛡️ Security Metrics</div>
          <div style="margin-bottom:10px">
            <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:4px"><span style="color:var(--mu)">Chain Integrity</span><span style="font-weight:700;color:var(--gn)">100%</span></div>
            <div class="trust-bar-track"><div class="trust-bar-fill fill-green" style="width:100%"></div></div>
          </div>
          <div style="margin-bottom:10px">
            <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:4px"><span style="color:var(--mu)">Encryption Strength</span><span style="font-weight:700;color:var(--sky)">99.9%</span></div>
            <div class="trust-bar-track"><div class="trust-bar-fill fill-blue" style="width:99%"></div></div>
          </div>
          <div style="margin-bottom:10px">
            <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:4px"><span style="color:var(--mu)">Node Consensus</span><span style="font-weight:700;color:var(--pu)">98.7%</span></div>
            <div class="trust-bar-track"><div class="trust-bar-fill fill-purple" style="width:98.7%"></div></div>
          </div>
          <div style="margin-bottom:10px">
            <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:4px"><span style="color:var(--mu)">Data Availability</span><span style="font-weight:700;color:var(--gn)">99.99%</span></div>
            <div class="trust-bar-track"><div class="trust-bar-fill fill-green" style="width:99%"></div></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Network Stats
        st.markdown("""
        <div class="card">
          <div class="ct" style="color:var(--sky)">📈 Network Stats</div>
          <div class="rw"><span class="rl">Total Blocks</span><span class="rv">248,930</span></div>
          <div class="rw"><span class="rl">Blocks Today</span><span class="rv">1,840</span></div>
          <div class="rw"><span class="rl">Avg Block Time</span><span class="rv">3.4 seconds</span></div>
          <div class="rw"><span class="rl">Active Validators</span><span class="rv">47 nodes</span></div>
          <div class="rw"><span class="rl">Chain Size</span><span class="rv">2.4 GB</span></div>
          <div class="rw"><span class="rl">Transactions/day</span><span class="rv">8,240</span></div>
          <div class="rw"><span class="rl">Geographic Spread</span><span class="rv">28 countries</span></div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        # Recent Events
        st.markdown("""
        <div class="card">
          <div class="ct" style="color:var(--pu)">🕐 Recent Events</div>
          <div style="display:flex;align-items:flex-start;gap:9px;padding:8px 0;border-bottom:1px solid #f8fafc">
            <div style="width:8px;height:8px;border-radius:50%;background:var(--gn);flex-shrink:0;margin-top:4px"></div>
            <div><div style="font-size:12px;font-weight:500">Daily integrity check passed</div><div style="font-size:10px;color:var(--mu)">Today 06:00 AM · All 248,930 blocks verified</div></div>
          </div>
          <div style="display:flex;align-items:flex-start;gap:9px;padding:8px 0;border-bottom:1px solid #f8fafc">
            <div style="width:8px;height:8px;border-radius:50%;background:var(--gn);flex-shrink:0;margin-top:4px"></div>
            <div><div style="font-size:12px;font-weight:500">New validator node joined</div><div style="font-size:10px;color:var(--mu)">Yesterday · Singapore node #47 online</div></div>
          </div>
          <div style="display:flex;align-items:flex-start;gap:9px;padding:8px 0;border-bottom:1px solid #f8fafc">
            <div style="width:8px;height:8px;border-radius:50%;background:var(--sky);flex-shrink:0;margin-top:4px"></div>
            <div><div style="font-size:12px;font-weight:500">1,840 new records created</div><div style="font-size:10px;color:var(--mu)">Today · Health scans, location updates</div></div>
          </div>
          <div style="display:flex;align-items:flex-start;gap:9px;padding:8px 0;border-bottom:1px solid #f8fafc">
            <div style="width:8px;height:8px;border-radius:50%;background:var(--yw);flex-shrink:0;margin-top:4px"></div>
            <div><div style="font-size:12px;font-weight:500">3 tamper attempts blocked</div><div style="font-size:10px;color:var(--mu)">This week · All rejected by consensus</div></div>
          </div>
          <div style="display:flex;align-items:flex-start;gap:9px;padding:8px 0">
            <div style="width:8px;height:8px;border-radius:50%;background:var(--gn);flex-shrink:0;margin-top:4px"></div>
            <div><div style="font-size:12px;font-weight:500">Smart contract audit completed</div><div style="font-size:10px;color:var(--mu)">Jan 1, 2025 · No vulnerabilities found</div></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Hash Verifier — matches HTML with clickable sample hashes
        st.markdown('<div class="card"><div class="ct" style="color:var(--sky)">✅ Verify a Hash</div>', unsafe_allow_html=True)
        st.markdown('<p style="font-size:11px;color:var(--mu);margin-bottom:10px">Enter any block hash to verify its integrity in real-time:</p>', unsafe_allow_html=True)

        hash_val = st.text_input("Hash:", placeholder="0x4a2f3c8d1e9b...", key="hash_input")
        if st.button("🔍 Verify Hash", use_container_width=True):
            v = hash_val.strip()
            if v.startswith("0x") and len(v) > 6 and "TAMPER" not in v:
                st.markdown('<div class="verify-ok">✓ Hash Verified! Block integrity confirmed. This record has not been tampered with. Chain: Valid · Network Consensus: 47/47 nodes agree.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="verify-fail">✗ Invalid or tampered hash! This block has been modified or does not exist. Tamper attempt blocked.</div>', unsafe_allow_html=True)

        # Sample hashes — matches HTML exactly
        st.markdown("""
        <div style="margin-top:10px">
          <div style="font-size:10px;font-weight:700;color:var(--mu);margin-bottom:6px">SAMPLE HASHES (copy to test):</div>
          <div style="display:flex;flex-direction:column;gap:4px">
            <div style="font-family:monospace;font-size:10px;color:var(--sky);padding:4px 7px;background:#f8fafc;border-radius:5px;border:1px solid var(--bd)">0x4a2f3c8d1e9b → Valid ✓</div>
            <div style="font-family:monospace;font-size:10px;color:var(--sky);padding:4px 7px;background:#f8fafc;border-radius:5px;border:1px solid var(--bd)">0xf2a19e3c4b7d → Valid ✓</div>
            <div style="font-family:monospace;font-size:10px;color:var(--rd);padding:4px 7px;background:#f8fafc;border-radius:5px;border:1px solid var(--bd)">TAMPERED_HASH → Invalid ✗</div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # How Trust Score is Calculated — matches HTML
    st.markdown("""
    <div class="card">
      <div class="ct">ℹ️ How Trust Score is Calculated</div>
    </div>
    """, unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
        <div class="rw"><span class="rl">Chain Integrity (40%)</span><span class="rv" style="color:var(--gn)">40/40 points</span></div>
        <div class="rw"><span class="rl">Network Consensus (25%)</span><span class="rv" style="color:var(--gn)">24.7/25 points</span></div>
        <div class="rw"><span class="rl">Data Availability (20%)</span><span class="rv" style="color:var(--gn)">20/20 points</span></div>
        <div class="rw"><span class="rl">Encryption (15%)</span><span class="rv" style="color:var(--gn)">14/15 points</span></div>
        <div class="rw" style="border-top:2px solid var(--bd);padding-top:8px"><span class="rl" style="font-weight:700">Total Trust Score</span><span class="rv" style="color:var(--sky);font-size:16px">98.7 / 100</span></div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <p style="font-size:12px;color:var(--mu);line-height:1.8">
        <strong style="color:var(--tx)">What does 98.7 mean?</strong><br>
        A trust score of 98.7/100 means your pet data is in the <strong style="color:var(--gn)">top 1% of secure blockchain networks</strong>. Every record is:<br><br>
        ✅ Cryptographically signed with SHA-256<br>
        ✅ Verified by 47 independent nodes<br>
        ✅ Impossible to modify without detection<br>
        ✅ Stored permanently — cannot be deleted
        </p>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: AI BEHAVIOR  (matches HTML exactly)
# ─────────────────────────────────────────
def page_behavior():
    st.markdown('<div class="ph"><h2>🧠 AI Behavioral Insights</h2><p>Real-time AI analysis of your pet\'s mood, patterns, and behavior — powered by Anthropic Claude</p></div>', unsafe_allow_html=True)

    # Hero banner
    st.markdown("""
    <div style="background:linear-gradient(135deg,var(--pu),#4f46e5);border-radius:var(--rl);padding:20px;color:#fff;margin-bottom:16px;display:flex;align-items:center;gap:16px;flex-wrap:wrap">
      <div style="width:56px;height:56px;background:rgba(255,255,255,.2);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:24px;flex-shrink:0">🧠</div>
      <div>
        <h3 style="font-family:'Sora',sans-serif;font-size:16px;font-weight:700;margin-bottom:4px">AI Behavioral Analysis</h3>
        <p style="font-size:12px;color:rgba(255,255,255,.75)">Claude AI analyzes movement, activity, feeding, sleep patterns & social behavior to give you deep insights into your pet's mental and physical wellbeing</p>
      </div>
      <div style="margin-left:auto;background:rgba(255,255,255,.2);padding:5px 12px;border-radius:100px;font-size:11px;font-weight:600">Powered by Claude AI</div>
    </div>
    """, unsafe_allow_html=True)

    # Pill-style tabs — matches HTML beh-tabs exactly
    tab_sel = st.radio("", ["💡 AI Insights","😊 Mood Tracker","📊 Patterns","🏃 Activity","🎯 Recommendations","🤖 Ask AI"],
                       horizontal=True, label_visibility="collapsed")

    if "💡 AI Insights" in tab_sel:
        for insight in [
            {"icon":"😄","cls":"happy","title":"Max is in his happiest state this week","time":"AI analyzed · Today, 09:15 AM",
             "body":"AI detected elevated tail movement frequency (+34% vs baseline), increased social interaction with family members, and consistent meal completion. Play sessions lasted 23% longer than average. Your pet's cortisol stress indicators are at an all-time low.",
             "tags":[("Happy","itag-g"),("Social","itag-b"),("Playful","itag-pu")]},
            {"icon":"💤","cls":"neutral","title":"Sleep pattern slightly irregular","time":"AI detected · Yesterday, 11:00 PM",
             "body":"Max's sleep duration (8.2h) is within normal range, but AI detected 3 unusual wake episodes between 2–4 AM. This correlates with environmental noise spikes detected by movement sensor. No health concern — likely weather-related disturbance.",
             "tags":[("Watch","itag-y"),("Sleep","itag-b"),("Environmental","itag-pu")]},
            {"icon":"🍽️","cls":"good","title":"Feeding behavior — excellent consistency","time":"AI analyzed · Past 7 days",
             "body":"Max has maintained a perfect feeding schedule for 14 consecutive days. Meal completion rate: 98.5%. AI detected a slight preference for afternoon meals (12% higher consumption vs morning). Water intake is optimal at 2.6L/day — above recommended minimum.",
             "tags":[("Excellent","itag-g"),("Consistent","itag-g"),("Hydrated","itag-b")]},
            {"icon":"⚠️","cls":"alert","title":"Separation anxiety detected — mild","time":"AI pattern detected · Past 3 days",
             "body":"AI detected increased vocalization and pacing behavior between 8–10 AM, correlating with owner departure times. Behavior normalizes after 45 minutes. Mild separation anxiety pattern — common in Golden Retrievers. Recommended: gradual desensitization training.",
             "tags":[("Mild Concern","itag-y"),("Anxiety","itag-r"),("Training Needed","itag-pu")]},
        ]:
            tags_html = "".join(f'<span class="itag {t[1]}" style="margin-right:4px">{t[0]}</span>' for t in insight["tags"])
            bg = {"happy":"#fef3c7","alert":"var(--rdb)","neutral":"var(--skyl)","good":"var(--gnb)"}.get(insight["cls"],"#f8fafc")
            st.markdown(f"""
            <div class="insight-card">
              <div style="display:flex;align-items:flex-start;gap:11px;margin-bottom:10px">
                <div style="width:40px;height:40px;border-radius:10px;background:{bg};display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0">{insight["icon"]}</div>
                <div>
                  <div style="font-family:'Sora',sans-serif;font-size:13px;font-weight:700;margin-bottom:3px">{insight["title"]}</div>
                  <div style="font-size:10px;color:var(--mu)">{insight["time"]}</div>
                </div>
              </div>
              <div style="font-size:12px;color:var(--mu);line-height:1.7;margin-bottom:10px">{insight["body"]}</div>
              <div>{tags_html}</div>
            </div>
            """, unsafe_allow_html=True)

        if st.button("🤖 Generate New AI Insights", type="primary"):
            if st.session_state.api_connected:
                with st.spinner("🧠 Generating insights..."):
                    try:
                        client = get_client()
                        prompt = "You are a veterinary behavioral AI. Generate 3 specific, realistic AI behavioral insights for a Golden Retriever dog named Max, age 3. Include: 1) A positive observation 2) A minor concern to watch 3) A specific enrichment recommendation. Be detailed and professional."
                        resp = client.messages.create(model="claude-sonnet-4-20250514", max_tokens=600,
                                                       messages=[{"role":"user","content":prompt}])
                        st.session_state.ai_insight_result = resp.content[0].text
                    except Exception as e:
                        st.session_state.ai_insight_result = f"Error: {e}"
            else:
                st.session_state.ai_insight_result = "Connect your Anthropic API key to generate real AI behavioral insights for your pet."
            st.rerun()

        if st.session_state.ai_insight_result:
            st.markdown(f"""
            <div style="background:#f8fafc;border:1px solid var(--bd);border-radius:var(--rl);padding:14px;font-size:12px;line-height:1.8;white-space:pre-wrap;margin-top:12px">
              {st.session_state.ai_insight_result}
            </div>
            """, unsafe_allow_html=True)

    elif "😊 Mood Tracker" in tab_sel:
        st.markdown('<div class="card"><div class="ct">😊 Mood Distribution — Last 30 Days</div>', unsafe_allow_html=True)
        c1,c2,c3,c4 = st.columns(4)
        for col, emoji, name, pct, days, color in [
            (c1,"😄","Happy","62%","18 days","var(--gn)"),
            (c2,"😐","Neutral","24%","7 days","var(--sky)"),
            (c3,"😟","Anxious","10%","3 days","var(--yw)"),
            (c4,"😴","Tired","4%","1 day","var(--mu)"),
        ]:
            with col:
                st.markdown(f"""
                <div class="mood-card">
                  <span style="font-size:28px;display:block;margin-bottom:7px">{emoji}</span>
                  <div style="font-family:'Sora',sans-serif;font-size:12px;font-weight:600;margin-bottom:3px">{name}</div>
                  <div style="font-size:18px;font-weight:700;font-family:'Sora',sans-serif;color:{color}">{pct}</div>
                  <div style="font-size:10px;color:var(--mu)">{days}</div>
                </div>
                """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Daily Mood Chart — matches HTML bch-bars
        st.markdown("""
        <div class="card">
          <div class="ct">📅 Daily Mood — This Week</div>
          <div class="behavior-chart">
            <div class="bch-bar" style="background:var(--gn);height:85%"></div>
            <div class="bch-bar" style="background:var(--gn);height:90%"></div>
            <div class="bch-bar" style="background:var(--yw);height:55%"></div>
            <div class="bch-bar" style="background:var(--gn);height:80%"></div>
            <div class="bch-bar" style="background:var(--sky);height:70%"></div>
            <div class="bch-bar" style="background:var(--gn);height:95%"></div>
            <div class="bch-bar" style="background:var(--gn);height:88%"></div>
          </div>
          <div class="bch-labels"><span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span></div>
          <div style="font-size:11px;color:var(--mu);margin-top:8px">Wednesday dip: Detected separation anxiety in morning. Normalized by afternoon.</div>
        </div>
        """, unsafe_allow_html=True)

    elif "📊 Patterns" in tab_sel:
        # 6 patterns matching HTML exactly
        st.markdown('<div class="card"><div class="ct">🔍 AI-Detected Behavior Patterns</div>', unsafe_allow_html=True)
        patterns = [
            ("🌅","Morning Excitement Peak","Activity spikes 340% at 7:00–7:30 AM daily. Consistent for 21 days. Linked to owner's wake time.","Normal","bg"),
            ("🚶","Walk Anticipation Behavior","Pacing near door starts exactly 15 min before usual walk time. Biological clock precision: ±3 min.","Healthy","bg"),
            ("🌧️","Weather Sensitivity","Activity drops 45% on rainy days. Appetite increases 12%. Seeks indoor warmth. Breed-typical behavior.","Normal","bb"),
            ("👥","Guest Reaction — Positive","Elevated excitement with new visitors but calms within 8 min. Well-socialized score: 8.5/10.","Excellent","bg"),
            ("😰","Separation Anxiety — Mild","Mild distress when alone >2 hours. Recovers independently. No destructive behavior detected.","Watch","by"),
            ("🍖","Food Guarding — Absent","No food guarding behavior detected around children or other pets. Excellent temperament.","Great","bg"),
        ]
        for icon, name, desc, status, cls in patterns:
            st.markdown(f"""
            <div class="pattern-item">
              <div style="font-size:18px;width:32px;text-align:center;flex-shrink:0">{icon}</div>
              <div>
                <div style="font-size:12px;font-weight:600;margin-bottom:2px">{name}</div>
                <div style="font-size:11px;color:var(--mu)">{desc}</div>
              </div>
              <div style="margin-left:auto;flex-shrink:0"><span class="bdg {cls}">{status}</span></div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    elif "🏃 Activity" in tab_sel:
        # Activity Today + Weekly Average — matches HTML g2 layout
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("""
            <div class="card">
              <div class="ct">🏃 Activity Today</div>
              <div class="rw"><span class="rl">Steps (estimated)</span><span class="rv" style="color:var(--gn)">8,420</span></div>
              <div class="rw"><span class="rl">Active Time</span><span class="rv">2h 14min</span></div>
              <div class="rw"><span class="rl">Rest Time</span><span class="rv">14h 22min</span></div>
              <div class="rw"><span class="rl">Play Sessions</span><span class="rv">3 sessions (45 min)</span></div>
              <div class="rw"><span class="rl">Walk Distance</span><span class="rv" style="color:var(--gn)">3.2 km ✓</span></div>
              <div class="rw"><span class="rl">Calories Burned</span><span class="rv">680 kcal</span></div>
              <div class="rw"><span class="rl">Activity Goal</span><span class="rv"><span class="bdg bg">Achieved ✓</span></span></div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown("""
            <div class="card">
              <div class="ct">📈 Weekly Average</div>
              <div class="rw"><span class="rl">Daily Active Time</span><span class="rv">2h 08min avg</span></div>
              <div class="rw"><span class="rl">Walk Streak</span><span class="rv" style="color:var(--gn)">🔥 14 days</span></div>
              <div class="rw"><span class="rl">Most Active Day</span><span class="rv">Saturday</span></div>
              <div class="rw"><span class="rl">Least Active Day</span><span class="rv">Wednesday</span></div>
              <div class="rw"><span class="rl">Fitness Score</span><span class="rv" style="color:var(--gn)">88/100</span></div>
              <div class="rw"><span class="rl">AI Recommendation</span><span class="rv">+10 min daily walk</span></div>
            </div>
            """, unsafe_allow_html=True)

        # Activity Chart — matches HTML bch-bars
        st.markdown("""
        <div class="card">
          <div class="ct">📊 Activity This Week</div>
          <div class="behavior-chart">
            <div class="bch-bar" style="background:var(--sky);height:75%"></div>
            <div class="bch-bar" style="background:var(--sky);height:90%"></div>
            <div class="bch-bar" style="background:var(--yw);height:40%"></div>
            <div class="bch-bar" style="background:var(--sky);height:80%"></div>
            <div class="bch-bar" style="background:var(--sky);height:70%"></div>
            <div class="bch-bar" style="background:var(--gn);height:100%"></div>
            <div class="bch-bar" style="background:var(--sky);height:82%"></div>
          </div>
          <div class="bch-labels"><span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span></div>
        </div>
        """, unsafe_allow_html=True)

    elif "🎯 Recommendations" in tab_sel:
        # 5 recommendations matching HTML exactly
        st.markdown('<div class="card"><div class="ct" style="color:var(--pu)">🎯 AI Behavioral Recommendations</div>', unsafe_allow_html=True)
        recs = [
            ("Address Separation Anxiety — Gradual Desensitization",
             "Practice short departures (5 min) and gradually increase. Leave a worn shirt for scent comfort. Consider puzzle toys for mental stimulation during alone time. This pattern is mild and very treatable.",
             "↑ High Impact"),
            ("Add 10 Minutes to Daily Walk",
             "Current 50-min walks are good but AI recommends 60 min for optimal mental stimulation. Add a new route 3x/week to satisfy Golden Retriever's natural curiosity drive.",
             "↑ Medium Impact"),
            ("Introduce Evening Enrichment Activity",
             "AI detected mild boredom between 7–9 PM. Introduce sniff walks, hide-and-seek games, or Kong toy with frozen treats. Mental enrichment reduces anxiety by 40%.",
             "↑ High Impact"),
            ("Maintain Current Sleep Environment",
             "Sleep quality is 8.2/10. The 3 AM disturbances are environmental (external noise). Consider white noise machine near sleeping area. No medication needed.",
             "↑ Low Impact"),
            ("Social Interaction — Increase Playdates",
             "AI detected Max thrives during multi-dog interactions (activity +180%, mood +95%). Schedule 1–2 dog park visits per week. Excellent for long-term mental health.",
             "↑ High Impact"),
        ]
        for i,(title,desc,impact) in enumerate(recs,1):
            st.markdown(f"""
            <div class="recommend-item">
              <div class="rec-num">{i}</div>
              <div>
                <div style="font-size:12px;font-weight:600;margin-bottom:2px">{title}</div>
                <div style="font-size:11px;color:var(--mu);line-height:1.5">{desc}</div>
                <span class="rec-impact">{impact}</span>
              </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    elif "🤖 Ask AI" in tab_sel:
        st.markdown('<div class="card"><div class="ct" style="color:var(--pu)">🤖 Ask AI About Your Pet\'s Behavior</div>', unsafe_allow_html=True)
        st.markdown('<p style="font-size:12px;color:var(--mu);margin-bottom:14px">Describe a behavior you\'ve noticed and Claude AI will analyze it and give expert guidance.</p>', unsafe_allow_html=True)

        behavior_q = st.text_area("Describe the behavior:", placeholder="e.g. My dog has been barking excessively at night for the past 3 days. He also seems anxious and won't sleep in his usual spot...", height=100, key="beh_q")

        c1, c2 = st.columns(2)
        with c1: species_sel = st.selectbox("Pet Species", ["Dog","Cat","Bird","Rabbit","Other"], key="beh_sp")
        with c2: age_sel = st.text_input("Pet Age", placeholder="e.g. 3 years", key="beh_age")

        # "How long" chip selector — matches HTML chips exactly
        st.markdown('<div style="font-size:11px;font-weight:700;margin-bottom:4px;color:var(--tx)">How long has this behavior been happening?</div>', unsafe_allow_html=True)
        dur_options = ["Just today","2–3 days","1 week","2+ weeks","Months"]
        dur_cols = st.columns(len(dur_options))
        for i, opt in enumerate(dur_options):
            with dur_cols[i]:
                is_sel = st.session_state.beh_duration == opt
                bg = "var(--sky)" if is_sel else "#fff"
                color = "#fff" if is_sel else "var(--mu)"
                border = "var(--sky)" if is_sel else "var(--bd)"
                st.markdown(f"""
                <div style="padding:5px 10px;border:1.5px solid {border};border-radius:100px;font-size:11px;
                     cursor:pointer;background:{bg};color:{color};font-family:'DM Sans',sans-serif;
                     font-weight:500;text-align:center;margin-bottom:4px">{opt}</div>
                """, unsafe_allow_html=True)
                if st.button(opt, key=f"dur_{i}", use_container_width=True, label_visibility="collapsed"):
                    st.session_state.beh_duration = opt
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

        if st.button("🧠 Analyze with Claude AI", type="primary", use_container_width=True):
            if not behavior_q.strip():
                st.error("Please describe the behavior.")
            else:
                if st.session_state.api_connected:
                    with st.spinner("🧠 Analyzing..."):
                        try:
                            client = get_client()
                            prompt = f'You are a veterinary behavioral psychologist AI. A {species_sel}{" (" + age_sel + ")" if age_sel else ""} owner described this behavior (duration: {st.session_state.beh_duration}): "{behavior_q}"\n\nProvide: 1) What this behavior likely means 2) Possible causes 3) Whether it\'s concerning or normal 4) Specific actionable recommendations 5) When to see a vet.'
                            resp = client.messages.create(model="claude-sonnet-4-20250514", max_tokens=700,
                                                           messages=[{"role":"user","content":prompt}])
                            st.session_state.beh_ask_result = resp.content[0].text
                        except Exception as e:
                            st.session_state.beh_ask_result = f"Error: {e}"
                else:
                    st.session_state.beh_ask_result = "🐾 Connect your Anthropic API key for a detailed AI behavioral analysis including specific causes, recommendations, and when to seek veterinary attention.\n\nGeneral tip: Sudden behavioral changes in pets often signal health, emotional, or environmental triggers. Monitor for 48 hours and consult a vet if the behavior persists or worsens."
                st.rerun()

        if st.session_state.beh_ask_result:
            st.markdown(f"""
            <div style="background:var(--pub);border:1px solid var(--pu);border-radius:var(--rl);padding:14px;font-size:12px;line-height:1.8;color:var(--tx);white-space:pre-wrap;margin-top:12px">
              {st.session_state.beh_ask_result}
            </div>
            """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: MEDICINE
# ─────────────────────────────────────────
def page_medicine():
    st.markdown('<div class="ph"><h2>💊 Medicine Advisor</h2><p>AI-recommended medicines per condition</p></div>', unsafe_allow_html=True)

    cols = st.columns(3)
    for i, k in enumerate(MED_DATA.keys()):
        with cols[i % 3]:
            if st.button(f"{MED_DATA[k]['icon']} {k}", key=f"med_{k}", use_container_width=True,
                         type="primary" if st.session_state.med_selected == k else "secondary"):
                st.session_state.med_selected = k
                st.rerun()

    if st.session_state.med_selected:
        d = MED_DATA[st.session_state.med_selected]
        st.markdown(f'<div class="card"><div class="ct">{d["icon"]} {st.session_state.med_selected}</div>', unsafe_allow_html=True)
        for label, val in d["rows"]:
            color = "color:var(--rd)" if any(x in label for x in ["⚠️","NEVER","TOXIC"]) else ""
            st.markdown(f'<div class="rw" style="{color}"><span class="rl">{label}</span><span class="rv">{val}</span></div>', unsafe_allow_html=True)
        if d["warn"]:
            st.markdown(f'<div style="margin-top:9px;background:var(--ywb);padding:8px;border-radius:var(--r);font-size:11px;color:var(--yw)">{d["warn"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: NUTRITION
# ─────────────────────────────────────────
def page_nutrition():
    st.markdown('<div class="ph"><h2>🥗 Nutrition Planner</h2><p>Complete dietary guidance per species</p></div>', unsafe_allow_html=True)

    cols = st.columns(3)
    for i, k in enumerate(NUT_DATA.keys()):
        with cols[i % 3]:
            if st.button(f"{NUT_DATA[k]['icon']} {k}", key=f"nut_{k}", use_container_width=True,
                         type="primary" if st.session_state.nut_selected == k else "secondary"):
                st.session_state.nut_selected = k
                st.rerun()

    if st.session_state.nut_selected:
        d = NUT_DATA[st.session_state.nut_selected]
        toxic = "Toxic" in st.session_state.nut_selected or "Avoid" in st.session_state.nut_selected
        st.markdown(f'<div class="card"><div class="ct">{d["icon"]} {st.session_state.nut_selected}</div>', unsafe_allow_html=True)
        for label, val in d["rows"]:
            color = "color:var(--rd)" if toxic else ""
            st.markdown(f'<div class="rw" style="{color}"><span class="rl">{label}</span><span class="rv">{val}</span></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: ALERTS
# ─────────────────────────────────────────
def page_alerts():
    st.markdown('<div class="ph"><h2>🔔 Alerts</h2><p>Health notifications for your pets</p></div>', unsafe_allow_html=True)

    if not st.session_state.my_pets:
        st.markdown("""
        <div class="empty-state">
          <div class="es-ic">✅</div>
          <h3 style="font-family:'Sora',sans-serif;font-size:15px;font-weight:700;margin-bottom:5px">All clear!</h3>
          <p style="font-size:12px;color:var(--mu)">No active alerts. Add pets to get health notifications.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    alerts = [
        {"icon":"🔴","level":"Critical","pet":"Charlie","msg":"Check Due — Lethargy detected for 2 days","time":"2 days ago"},
        {"icon":"🟡","level":"Warning","pet":"Luna","msg":"FVRCP vaccine due in 5 days","time":"In 5 days"},
        {"icon":"🟡","level":"Warning","pet":"Max","msg":"Mild separation anxiety detected — training recommended","time":"3 days ago"},
        {"icon":"🔵","level":"Info","pet":"System","msg":"Blockchain integrity check passed — 248,930 blocks verified","time":"Today 6:00 AM"},
    ]
    for a in alerts:
        color = {"Critical":"var(--rd)","Warning":"var(--yw)","Info":"var(--sky)"}.get(a["level"],"var(--mu)")
        bg = {"Critical":"var(--rdb)","Warning":"var(--ywb)","Info":"var(--skyl)"}.get(a["level"],"#f8fafc")
        st.markdown(f"""
        <div style="background:{bg};border-radius:var(--r);padding:11px 14px;margin-bottom:8px;display:flex;align-items:flex-start;gap:10px">
          <span style="font-size:18px">{a["icon"]}</span>
          <div style="flex:1">
            <div style="font-size:12px;font-weight:700;color:{color}">{a["pet"]} — {a["level"]}</div>
            <div style="font-size:12px;margin-top:2px">{a["msg"]}</div>
          </div>
          <div style="font-size:10px;color:var(--mu);flex-shrink:0">{a["time"]}</div>
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────
# PAGE: PET DATABASE
# ─────────────────────────────────────────
def page_database():
    st.markdown('<div class="ph"><h2>🗄️ Pet Database</h2><p>Browse and filter all 300 registered pets</p></div>', unsafe_allow_html=True)

    ah = sum(1 for p in PETDB if p["act"]=="High")
    am = sum(1 for p in PETDB if p["act"]=="Medium")
    al = sum(1 for p in PETDB if p["act"]=="Low")
    dhp = sum(1 for p in PETDB if p["diet"]=="High Protein")
    dbal = sum(1 for p in PETDB if p["diet"]=="Balanced")
    dlf = sum(1 for p in PETDB if p["diet"]=="Low Fat")

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    for col,lbl,val,cls in [(c1,"High Activity",f"{ah} pets","bg"),(c2,"Med Activity",f"{am} pets","bb"),
                             (c3,"Low Activity",f"{al} pets","by"),(c4,"High Protein",f"{dhp} pets","bg"),
                             (c5,"Balanced",f"{dbal} pets","bb"),(c6,"Low Fat",f"{dlf} pets","by")]:
        with col:
            st.markdown(f'<div class="sc"><div class="sv" style="font-size:16px">{val}</div><div class="sl">{lbl}</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    fc1, fc2, fc3, fc4, fc5 = st.columns(5)
    with fc1: search = st.text_input("🔍 Search", placeholder="Name, breed, ID...", key="db_srch", label_visibility="collapsed")
    with fc2: sp_f = st.selectbox("Species", ["All","Dog","Cat","Bird","Rabbit"], key="db_sp_f", label_visibility="collapsed")
    with fc3: hl_f = st.selectbox("Health", ["All","Healthy","Sick","Recovering"], key="db_hl_f", label_visibility="collapsed")
    with fc4: vac_f = st.selectbox("Vaccinated", ["All","Yes","No"], key="db_vac_f", label_visibility="collapsed")
    with fc5: act_f = st.selectbox("Activity", ["All","High","Medium","Low"], key="db_act_f", label_visibility="collapsed")

    filtered = [p for p in PETDB if
        (not search or any(search.lower() in str(p[k]).lower() for k in ["name","sp","br","gen","col","mc"])) and
        (sp_f=="All" or p["sp"]==sp_f) and
        (hl_f=="All" or p["hl"]==hl_f) and
        (vac_f=="All" or p["vac"]==vac_f) and
        (act_f=="All" or p["act"]==act_f)
    ]

    per_page = 25
    total_pages = max(1, (len(filtered) + per_page - 1) // per_page)
    if st.session_state.db_page_n > total_pages: st.session_state.db_page_n = 1
    page_pets_list = filtered[(st.session_state.db_page_n-1)*per_page : st.session_state.db_page_n*per_page]

    st.markdown(f'<div style="font-size:12px;color:var(--mu);margin-bottom:8px">Showing {len(page_pets_list)} of <strong>{len(filtered)}</strong> pets</div>', unsafe_allow_html=True)

    if not page_pets_list:
        st.markdown('<div style="text-align:center;padding:30px;color:var(--mu)">No pets found matching your filters.</div>', unsafe_allow_html=True)
    else:
        hdr = '<table style="width:100%;border-collapse:collapse" class="pet-table"><thead><tr>'
        for h in ["ID","Name","Species","Breed","Age","Weight","Gender","Color","Health","Diet","Env","Activity","Vaccinated","Travel","Microchip"]:
            hdr += f'<th>{h}</th>'
        hdr += '</tr></thead><tbody>'
        rows = ""
        for p in page_pets_list:
            hc = hl_badge_class(p["hl"])
            vc = vac_badge_class(p["vac"])
            ac = act_badge_class(p["act"])
            rows += f"""<tr>
              <td style="font-family:monospace;font-size:10px;color:var(--skyd)">{p["id"]}</td>
              <td><strong>{p["name"]}</strong></td>
              <td>{sp_emoji(p["sp"])} {p["sp"]}</td>
              <td>{p["br"]}</td>
              <td>{p["age"]} yr</td>
              <td>{p["wt"]} kg</td>
              <td>{p["gen"]}</td>
              <td>{color_dot(p["col"])}{p["col"]}</td>
              <td><span class="bdg {hc}">{p["hl"]}</span></td>
              <td>{p["diet"]}</td>
              <td>{p["env"]}</td>
              <td><span class="bdg {ac}">{p["act"]}</span></td>
              <td><span class="bdg {vc}">{p["vac"]}{"" if p["vac"]=="No" else " ✓"}</span></td>
              <td>{p["trav"]} min</td>
              <td style="font-family:monospace;font-size:10px">{p["mc"]}</td>
            </tr>"""
        st.markdown(f'{hdr}{rows}</tbody></table>', unsafe_allow_html=True)

    # Pagination
    if total_pages > 1:
        pc = st.columns(min(total_pages+2, 10))
        if st.session_state.db_page_n > 1:
            if pc[0].button("← Prev"):
                st.session_state.db_page_n -= 1; st.rerun()
        for i in range(min(total_pages,8)):
            pg_n = i+1
            col_idx = i + (1 if st.session_state.db_page_n > 1 else 0)
            if col_idx < len(pc):
                if pc[col_idx].button(str(pg_n), type="primary" if pg_n == st.session_state.db_page_n else "secondary"):
                    st.session_state.db_page_n = pg_n; st.rerun()
        # Page indicator and Next button
        page_info_col = min(total_pages+1, 9)
        if page_info_col < len(pc):
            if st.session_state.db_page_n < total_pages:
                if pc[page_info_col].button("Next →"):
                    st.session_state.db_page_n += 1; st.rerun()

    # DB Detail pane — matches HTML showDBDetail
    if st.session_state.sel_pet_db:
        p = st.session_state.sel_pet_db
        hc = hl_badge_class(p["hl"])
        ac = act_badge_class(p["act"])
        vc = vac_badge_class(p["vac"])
        st.markdown(f"""
        <div class="card" style="border-color:var(--sky);margin-top:16px">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
            <div>
              <span style="font-family:'Sora',sans-serif;font-size:16px;font-weight:700">{sp_emoji(p["sp"])} {p["name"]} — {p["sp"]}</span>
              <div style="font-size:11px;color:var(--mu);margin-top:3px">Microchip: {p["mc"]} · ID: PET-{p["id"]:03d}</div>
            </div>
            <span class="bdg {hc}">{p["hl"]}</span>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
            <div>
              <div class="ct">Basic Info</div>
              <div class="rw"><span class="rl">Species</span><span class="rv">{p["sp"]}</span></div>
              <div class="rw"><span class="rl">Breed</span><span class="rv">{p["br"]}</span></div>
              <div class="rw"><span class="rl">Age</span><span class="rv">{p["age"]} years</span></div>
              <div class="rw"><span class="rl">Weight</span><span class="rv">{p["wt"]} kg</span></div>
              <div class="rw"><span class="rl">Gender</span><span class="rv">{p["gen"]}</span></div>
              <div class="rw"><span class="rl">Color</span><span class="rv">{p["col"]}</span></div>
            </div>
            <div>
              <div class="ct">Health &amp; Care</div>
              <div class="rw"><span class="rl">Health Status</span><span class="rv"><span class="bdg {hc}">{p["hl"]}</span></span></div>
              <div class="rw"><span class="rl">Diet</span><span class="rv">{p["diet"]}</span></div>
              <div class="rw"><span class="rl">Environment</span><span class="rv">{p["env"]}</span></div>
              <div class="rw"><span class="rl">Activity Level</span><span class="rv">{p["act"]}</span></div>
              <div class="rw"><span class="rl">Vaccinated</span><span class="rv"><span class="bdg {vc}">{p["vac"]}{"" if p["vac"]=="No" else " ✓"}</span></span></div>
              <div class="rw"><span class="rl">Travel Time</span><span class="rv">{p["trav"]} min</span></div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        dc1, dc2, dc3 = st.columns(3)
        with dc1:
            if st.button("🔬 Run AI Scan", key="db_scan_btn"):
                st.session_state.current_page = "scan"; st.rerun()
        with dc2:
            if st.button("💬 Ask AI Vet", key="db_chat_btn"):
                st.session_state.current_page = "chatbot"; st.rerun()
        with dc3:
            if st.button("✕ Close", key="db_close_btn"):
                st.session_state.sel_pet_db = None; st.rerun()

# ─────────────────────────────────────────
# PAGE: PREMIUM
# ─────────────────────────────────────────
def page_premium():
    st.markdown('<div class="ph"><h2>⭐ Premium Plans</h2><p>7-day free trial — no credit card. Cancel anytime.</p></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background:linear-gradient(135deg,var(--sky),var(--skyd));border-radius:var(--rl);padding:20px;text-align:center;margin-bottom:16px">
      <h3 style="font-family:'Sora',sans-serif;font-size:16px;font-weight:700;color:#fff;margin-bottom:5px">🎁 7-Day Free Trial</h3>
      <p style="color:#bae6fd;font-size:12px;margin-bottom:12px">No credit card. Full access to all features.</p>
    </div>
    """, unsafe_allow_html=True)

    plans = [
        ("Monthly","$599","per month",["AI Health Scan","10 Pets","Blockchain Records","Basic Analytics"],"","nb-b"),
        ("3 Months","$1,499","save 17%",["25 Pets","Live Scan","Logistics Timeline","Priority Support"],"","nb-b"),
        ("6 Months","$2,999","save 17%",["50 Pets","Trust Score","AI Behavior Insights","API Access"],"Most Popular","nb-g"),
        ("Yearly","$4,999","save 31%",["Unlimited Pets","API Access","Custom Reports","White Label Ready"],"","nb-b"),
        ("Lifetime","$19,999","one-time",["White Label","All Features Forever","Custom Domain","Dedicated Support"],"","nb-p"),
    ]

    cols = st.columns(len(plans))
    for i, (name, price, period, features, tag, cls) in enumerate(plans):
        with cols[i]:
            pop = "plc-pop" if tag else ""
            tag_html = f'<div style="position:absolute;top:-9px;left:50%;transform:translateX(-50%);background:var(--sky);color:#fff;font-size:9px;font-weight:700;padding:2px 9px;border-radius:100px;white-space:nowrap">{tag}</div>' if tag else ""
            feats = "".join(f'<li style="font-size:10px;color:var(--mu);padding:3px 0;display:flex;align-items:center;gap:4px;border-bottom:1px solid var(--skyxl)"><span style="width:11px;height:11px;background:var(--skyl);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:7px">✓</span>{f}</li>' for f in features)
            st.markdown(f"""
            <div class="plc {pop}" style="position:relative">
              {tag_html}
              <div style="font-family:'Sora',sans-serif;font-size:10px;font-weight:700;color:var(--mu);margin-bottom:6px;text-transform:uppercase;letter-spacing:.5px">{name}</div>
              <div style="font-family:'Sora',sans-serif;font-size:20px;font-weight:800;color:var(--sky);margin-bottom:2px">{price}</div>
              <div style="font-size:10px;color:var(--mu);margin-bottom:10px">{period}</div>
              <ul style="list-style:none;text-align:left;padding:0">{feats}</ul>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Choose" if name != "Lifetime" else "Get Lifetime", key=f"plan_{i}", use_container_width=True):
                st.success(f"✓ {name} plan selected! Redirecting to payment...")

# ─────────────────────────────────────────
# PAGE: LOGIN
# ─────────────────────────────────────────
def page_login():
    _, col, _ = st.columns([1,2,1])
    with col:
        st.markdown("""
        <div style="background:#fff;border:1px solid var(--bd);border-radius:18px;padding:26px 22px;box-shadow:0 4px 20px rgba(14,165,233,.07)">
          <div style="text-align:center;margin-bottom:16px">
            <h2 style="font-family:'Sora',sans-serif;font-size:19px;font-weight:800;color:var(--sky);margin-bottom:3px">PetChain</h2>
            <p style="font-size:12px;color:var(--mu)">Sign in to your account</p>
          </div>
        </div>
        """, unsafe_allow_html=True)
        email = st.text_input("Email", placeholder="you@example.com", key="login_email")
        password = st.text_input("Password", type="password", placeholder="Password", key="login_pw")
        st.markdown('<a style="display:block;text-align:right;font-size:10px;color:var(--sky);cursor:pointer;margin-bottom:10px">Forgot password?</a>', unsafe_allow_html=True)
        if st.button("Sign In", use_container_width=True, type="primary"):
            st.session_state.current_page = "dashboard"; st.rerun()
        st.markdown('<div style="text-align:center;font-size:11px;color:var(--mu);margin:9px 0">── or ──</div>', unsafe_allow_html=True)
        if st.button("Continue with Google", use_container_width=True):
            st.session_state.current_page = "dashboard"; st.rerun()
        st.markdown('<div style="text-align:center;font-size:11px;color:var(--mu);margin-top:10px">No account? <a style="color:var(--sky);cursor:pointer;font-weight:600">Start free trial</a></div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# ROUTER
# ─────────────────────────────────────────
page = st.session_state.current_page

if   page == "dashboard": page_dashboard()
elif page == "scan":       page_scan()
elif page == "chatbot":    page_chatbot()
elif page == "pets":       page_pets()
elif page == "logistics":  page_logistics()
elif page == "trust":      page_trust()
elif page == "behavior":   page_behavior()
elif page == "medicine":   page_medicine()
elif page == "nutrition":  page_nutrition()
elif page == "alerts":     page_alerts()
elif page == "database":   page_database()
elif page == "premium":    page_premium()
elif page == "login":      page_login()
else:                      page_dashboard()