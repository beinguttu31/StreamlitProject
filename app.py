# pyrefly: ignore [missing-import]
import streamlit as st
import base64
import os
from experiments import dynamic_experiment
from experiments.dashboard import render_dashboard

# Configure page settings
st.set_page_config(
    page_title="Graph Theory Lab Record",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Helper to load image as base64
def get_base64_image(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return ""

gec_logo_b64 = get_base64_image("gec_logo.png")

# Custom CSS for modern Light Theme and widened sidebar
st.html("""<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
/* Hide standard Streamlit footer only */
footer {
    display: none !important;
}

/* Global body styling - Premium Light Theme */
html, body, .stApp {
    font-family: 'Outfit', sans-serif !important;
    background-color: #F4F5F7 !important;
    color: #2D3748 !important;
}

/* Sidebar styling - Creative Tim Purple Gradient */
[data-testid="stSidebar"], section[data-testid="stSidebar"] {
    background: linear-gradient(to bottom, #9368E9 0%, #943BEA 100%) !important;
    border-right: none !important;
    width: 280px !important;
    min-width: 280px !important;
    max-width: 280px !important;
}

/* Sidebar content color adjustments */
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, 
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span {
    color: #FFFFFF !important;
}

/* Sidebar Logo Card - Creative Tim Style */
.sidebar-logo-card {
    background: transparent !important;
    padding: 20px 15px !important;
    border-radius: 0px !important;
    border: none !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.2) !important;
    text-align: left !important;
    font-size: 1.15rem !important;
    font-weight: 800 !important;
    color: #FFFFFF !important;
    margin-bottom: 25px !important;
    letter-spacing: 1.5px !important;
    text-transform: uppercase !important;
    box-shadow: none !important;
}

/* Sidebar radio group style to look like individual list items */
[data-testid="stSidebar"] div[role="radiogroup"] {
    background-color: transparent !important;
    padding: 0px !important;
    border: none !important;
    gap: 8px !important;
}

/* Individual label (wrapper) */
[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: transparent !important;
    padding: 0px 10px !important;
    margin: 0px !important;
    display: block !important;
    width: 100% !important;
    border: none !important;
}

/* Hide Streamlit radio dot circle */
[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
    display: none !important;
}

/* Styled radio item text container (the menu item) */
[data-testid="stSidebar"] div[role="radiogroup"] label > div:nth-child(2) {
    background-color: transparent !important;
    color: rgba(255, 255, 255, 0.8) !important;
    padding: 12px 18px !important;
    border-radius: 4px !important;
    text-align: left !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
    transition: all 0.2s ease !important;
    display: block !important;
    width: 100% !important;
    cursor: pointer !important;
    box-shadow: none !important;
    border: none !important;
}

/* Hover effect on menu items */
[data-testid="stSidebar"] div[role="radiogroup"] label > div:nth-child(2):hover {
    background-color: rgba(255, 255, 255, 0.08) !important;
    color: #FFFFFF !important;
}

/* Active / Selected menu item state */
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) > div:nth-child(2) {
    background-color: rgba(255, 255, 255, 0.15) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: none !important;
    border: none !important;
}

/* Injecting MAIN MENU header */
[data-testid="stSidebar"] div[role="radiogroup"]::before {
    content: "MAIN MENU";
    display: block;
    font-size: 0.65rem;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.5);
    letter-spacing: 0.15em;
    margin-bottom: 10px;
    margin-top: 5px;
    text-align: left;
    padding-left: 28px;
}

/* Injecting EXPERIMENTS header and divider line before the second option (Basic Graphs) */
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(2)::before {
    content: "EXPERIMENTS";
    display: block;
    font-size: 0.65rem;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.5);
    letter-spacing: 0.15em;
    margin-bottom: 10px;
    margin-top: 15px;
    text-align: left;
    padding-top: 15px;
    border-top: 1px solid rgba(255, 255, 255, 0.15);
    padding-left: 28px;
}

/* Sidebar Footer */
.sidebar-footer {
    font-size: 0.7rem !important;
    color: rgba(255, 255, 255, 0.6) !important;
    text-align: center !important;
    margin-top: 35px !important;
    border-top: 1px solid rgba(255, 255, 255, 0.15) !important;
    padding-top: 15px !important;
    font-weight: 500 !important;
}

/* Tabs Styling - Light Theme styling */
.stTabs [data-baseweb="tab-list"] {
    background-color: #FFFFFF !important;
    padding: 6px !important;
    border-radius: 8px !important;
    border: 1px solid #E2E8F0 !important;
    gap: 6px !important;
    margin-bottom: 20px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02) !important;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 600 !important;
    color: #718096 !important;
    border-radius: 6px !important;
    border: none !important;
    padding: 8px 18px !important;
    transition: all 0.2s ease !important;
    background-color: transparent !important;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #9368E9 !important;
    background-color: #F7FAFC !important;
}

.stTabs [aria-selected="true"] {
    color: #FFFFFF !important;
    background-color: #9368E9 !important;
    box-shadow: 0 4px 10px rgba(147, 104, 233, 0.2) !important;
}

.stTabs [data-baseweb="tab-panel"] {
    background-color: #FFFFFF !important;
    color: #2D3748 !important;
    padding: 24px !important;
    border-radius: 10px !important;
    border: 1px solid #E2E8F0 !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02) !important;
    margin-top: 10px !important;
}

/* Header banner style - Sticky Top Bar */
.header-card {
    position: fixed !important;
    top: 0 !important;
    left: 280px !important;
    right: 0 !important;
    z-index: 999 !important;
    background: #FFFFFF !important;
    padding: 16px 24px !important;
    border-radius: 0px !important;
    color: #2D3748 !important;
    margin-bottom: 0px !important;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05) !important;
    border-top: none !important;
    border-left: none !important;
    border-right: none !important;
    border-bottom: 1px solid #E2E8F0 !important;
}

.active-capsule {
    background: #9368E9 !important;
    color: white !important;
    padding: 6px 14px !important;
    border-radius: 20px !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.01em !important;
    box-shadow: 0 2px 5px rgba(147, 104, 233, 0.2) !important;
}

/* Aim container style - Light Purple alert card */
.aim-container {
    background-color: #F3E8FF !important;
    border: 1px solid #E9D5FF !important;
    padding: 16px 20px !important;
    border-radius: 8px !important;
    color: #6B21A8 !important;
    font-size: 0.95rem !important;
    margin-bottom: 25px !important;
    line-height: 1.5 !important;
}

/* Generic content inputs/selects */
div[data-baseweb="select"], input, .stNumberInput input {
    background-color: #FFFFFF !important;
    color: #2D3748 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
}

/* Main page buttons overrides */
div[data-testid="element-container"] button {
    background-color: #9368E9 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 8px 16px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 4px rgba(147, 104, 233, 0.2) !important;
}

div[data-testid="element-container"] button:hover {
    background-color: #805AD5 !important;
    color: white !important;
    box-shadow: 0 4px 12px rgba(128, 90, 213, 0.35) !important;
}

/* Page footer - Sticky Bottom Bar */
.main-footer {
    position: fixed !important;
    bottom: 0 !important;
    left: 280px !important;
    right: 0 !important;
    z-index: 999 !important;
    background-color: #FFFFFF !important;
    border-top: 1px solid #E2E8F0 !important;
    color: #718096 !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.03em !important;
    padding: 16px 0 !important;
    margin-top: 0px !important;
    box-shadow: 0 -2px 10px rgba(0,0,0,0.03) !important;
    text-align: center !important;
}

/* Dashboard styles */
.dashboard-hero {
    background: transparent !important;
    padding: 20px 0 !important;
    margin-bottom: 25px !important;
    border-bottom: 1px solid #E2E8F0 !important;
}

.profile-card {
    background-color: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-left: 4px solid #9368E9 !important;
    padding: 20px 24px !important;
    border-radius: 10px !important;
    margin-bottom: 35px !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03) !important;
    color: #2D3748 !important;
}

.profile-grid {
    display: grid !important;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)) !important;
    gap: 15px !important;
}

.profile-item {
    display: flex !important;
    flex-direction: column !important;
}

.profile-label {
    font-size: 0.8rem !important;
    color: #718096 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    font-weight: 600 !important;
    margin-bottom: 3px !important;
}

.profile-value {
    font-size: 1.05rem !important;
    color: #2D3748 !important;
    font-weight: 600 !important;
}

.exp-card {
    background-color: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
    padding: 18px !important;
    height: 150px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: flex-start !important;
    transition: all 0.25s ease !important;
    margin-bottom: 12px !important;
}

.exp-card:hover {
    transform: translateY(-2px) !important;
    border-color: rgba(147, 104, 233, 0.4) !important;
    box-shadow: 0 6px 15px rgba(147, 104, 233, 0.08) !important;
}

.exp-card-header {
    display: flex !important;
    align-items: center !important;
    gap: 8px !important;
    margin-bottom: 8px !important;
}

.exp-card-num {
    background-color: #F3E8FF !important;
    color: #6B21A8 !important;
    padding: 3px 8px !important;
    border-radius: 4px !important;
    font-size: 0.72rem !important;
    font-weight: 700 !important;
}

.exp-card-name {
    font-weight: 700 !important;
    color: #2D3748 !important;
    font-size: 0.95rem !important;
}

.exp-card-desc {
    font-size: 0.82rem !important;
    color: #718096 !important;
    line-height: 1.4 !important;
    overflow: hidden !important;
    display: -webkit-box !important;
    -webkit-line-clamp: 3 !important;
    -webkit-box-orient: vertical !important;
}

/* Adjust paddings for overall block container to handle sticky top and bottom elements */
.block-container {
    padding-top: 100px !important;
    padding-bottom: 80px !important;
    max-width: 95% !important;
}

/* Handle mobile viewport collapses */
@media (max-width: 991px) {
    .header-card, .main-footer {
        left: 0 !important;
    }
    .block-container {
        padding-top: 120px !important;
    }
}
</style>
""")

# Custom Sidebar Title Card
st.sidebar.markdown("""
    <div class="sidebar-logo-card">
        Graph Theory Lab
    </div>
""", unsafe_allow_html=True)

# Main navigation options (Dashboard + 11 numbered experiment names)
NAV_LIST = [
    "Dashboard",
    "1 Basic Graphs",
    "2 Graph Isomorphism",
    "3 Subgraphs",
    "4 Degree Sequence",
    "5 Line Graph",
    "6 Kruskal MST",
    "7 Shortest Path",
    "8 Walks & Trails",
    "9 Eulerian Circuit",
    "10 Hamiltonian Circuit",
    "11 Greedy Vertex Colouring"
]

# Initialize and sync active page selection cleanly without key/index conflicts
if "sidebar_nav" not in st.session_state:
    st.session_state.sidebar_nav = "Dashboard"

# Collapsed radio list inside the sidebar (no index property to prevent conflicts)
experiment_selection = st.sidebar.radio(
    "Select Page:",
    NAV_LIST,
    key="sidebar_nav",
    label_visibility="collapsed"
)


# Set active pill text based on selection
if experiment_selection == "Dashboard":
    active_pill_text = "Active: Dashboard"
else:
    active_pill_text = f"Active: {experiment_selection}"

# Header banner on the main page
st.markdown(f"""
    <div class="header-card">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 20px;">
            <div style="display: flex; align-items: center; gap: 18px;">
                <div style="background: white; padding: 6px; border-radius: 50%; display: flex; align-items: center; justify-content: center; width: 65px; height: 65px; box-shadow: 0 4px 6px rgba(0,0,0,0.08);">
                    <img src="data:image/png;base64,{gec_logo_b64}" style="max-height: 100px; max-width: 100px; object-fit: contain;" />
                </div>
                <div>
                    <h1 style="margin: 0; font-size: 2.1rem; font-weight: 700; color: #2D3748;">CMP-226 Graph Theory and Combinatorics Lab</h1>
                </div>
            </div>
            <div class="active-capsule">
                {active_pill_text}
            </div>
        </div>
    </div>
""", unsafe_allow_html=True)

# Navigation callback
def nav_to(page_name):
    st.session_state.sidebar_nav = page_name

# Sub-navigation bar under header
if experiment_selection != "Dashboard":
    EXP_ONLY_LIST = NAV_LIST[1:]
    idx = EXP_ONLY_LIST.index(experiment_selection)
    
    prev_idx = idx - 1
    has_prev = prev_idx >= 0
    prev_name = EXP_ONLY_LIST[prev_idx] if has_prev else ""
    prev_label = f"« {prev_name}" if has_prev else ""
    
    next_idx = idx + 1
    has_next = next_idx < len(EXP_ONLY_LIST)
    next_name = EXP_ONLY_LIST[next_idx] if has_next else ""
    next_label = f"{next_name} »" if has_next else ""
    
    col_prev, col_center, col_next = st.columns([1.5, 1, 1.5])
    
    with col_prev:
        if has_prev:
            st.button(prev_label, key="nav_prev", use_container_width=True, on_click=nav_to, args=(prev_name,))
                
    with col_center:
        st.markdown(f"<div style='text-align: center; color: #0F172A; font-weight: 600; font-size: 1rem; padding-top: 10px;'>Section {idx + 1} of {len(EXP_ONLY_LIST)}</div>", unsafe_allow_html=True)
        
    with col_next:
        if has_next:
            st.button(next_label, key="nav_next", use_container_width=True, on_click=nav_to, args=(next_name,))
                
    st.markdown("<hr style='margin-top: 10px; margin-bottom: 25px; border-top: 1px solid #E2E8F0 !important;' />", unsafe_allow_html=True)

# Render active page content
if experiment_selection == "Dashboard":
    render_dashboard()
else:
    dynamic_experiment.render(experiment_selection)

# Main page branding footer
st.markdown("""
    <div class="main-footer">
        Uttam Somji &nbsp;|&nbsp; Roll No: 24B-CO-073 &nbsp;|&nbsp; Semester IV
    </div>
""", unsafe_allow_html=True)
