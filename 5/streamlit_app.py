"""
Streamlit App: GenAI Urban Mobility Insights Assistant
Professional Dark Interface
"""

import streamlit as st
import pandas as pd
from data_analyzer import TaxiDataAnalyzer
from gemini_assistant import UrbanMobilityAssistant
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Urban Mobility Analysis",
    layout="wide",
    initial_sidebar_state="collapsed",
    page_icon="🚕"
)

# Custom CSS - Professional Dark Theme
st.markdown("""
<style>
    /* Global Settings */
    :root {
        --bg-color: #0E1117;
        --card-bg: #161B22;
        --border-color: #30363D;
        --text-color: #E6EDF3;
        --accent-color: #238636;
        --secondary-text: #8B949E;
    }
    
    .stApp {
        background-color: var(--bg-color);
        color: var(--text-color);
    }
    
    /* Remove streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Typography */
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji";
    }
    
    .header-title {
        font-size: 28px;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.5rem;
    }
    
    .header-subtitle {
        font-size: 16px;
        color: var(--secondary-text);
        margin-bottom: 2.5rem;
        border-bottom: 1px solid var(--border-color);
        padding-bottom: 1rem;
    }
    
    /* KPI Cards - Dark & Clean */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1.5rem;
        margin-bottom: 3rem;
    }
    
    .kpi-card {
        background: var(--card-bg);
        border: 1px solid var(--border-color);
        border-radius: 6px;
        padding: 1.25rem;
    }
    
    .kpi-label {
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: var(--secondary-text);
        margin-bottom: 0.5rem;
    }
    
    .kpi-value {
        font-size: 24px;
        font-weight: 600;
        color: #FFFFFF;
    }
    
    /* Chat Interface */
    .message-container {
        margin-bottom: 1.5rem;
    }
    
    .user-msg {
        background: #21262D;
        padding: 1rem 1.25rem;
        color: #FFFFFF;
        font-size: 15px;
        line-height: 1.5;
        border-radius: 6px;
        border: 1px solid var(--border-color);
        margin-bottom: 0.5rem;
    }
    
    .ai-msg {
        background: transparent;
        padding: 0;
        color: var(--text-color);
        font-size: 15px;
        line-height: 1.6;
        border-left: 3px solid var(--accent-color);
        padding-left: 1.25rem;
        margin-left: 0.25rem;
    }
    
    .timestamp {
        font-size: 11px;
        color: #484F58;
        margin-bottom: 4px;
    }
    
    /* Input Form Styling */
    .stTextInput input {
        background-color: #0D1117;
        color: #FFFFFF;
        border: 1px solid #30363D;
        border-radius: 6px;
        padding: 12px;
    }
    
    .stTextInput input:focus {
        border-color: #58A6FF;
        box-shadow: none;
    }
    
    /* Buttons */
    .stButton button {
        background-color: #238636;
        color: #FFFFFF;
        border: 1px solid rgba(240, 246, 252, 0.1);
        border-radius: 6px;
        font-weight: 600;
        transition: 0.2s;
    }
    
    .stButton button:hover {
        background-color: #2EA043;
        border-color: #8B949E;
        color: #FFFFFF;
    }
    
    .stButton button:active {
        background-color: #238636;
    }
    
    /* Secondary Button */
    [data-testid="baseButton-secondary"] {
        background-color: #21262D;
        color: #C9D1D9;
        border: 1px solid #30363D;
    }
    
    [data-testid="baseButton-secondary"]:hover {
        background-color: #30363D;
        border-color: #8B949E;
        color: #FFFFFF;
    }
    
    /* Sidebar styling preference */
    [data-testid="stSidebar"] {
        background-color: #0E1117;
        border-right: 1px solid #30363D;
    }

</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = False
    st.session_state.analyzer = None
    st.session_state.assistant = None
    st.session_state.chat_history = []

def initialize_app():
    """Initialize data analyzer and AI assistant"""
    try:
        # Paths
        csv_path = r"C:\Users\Keerthivasan\Desktop\Blend\final_assessment\cleaned_yellow_tripdata_2015-01.csv"
        api_key = "AIzaSyBMcqqf7hNGknmrE-EzAD_VSL5juFvbftE"
        
        # Initialize components
        with st.spinner("Initializing Analytics Engine..."):
            st.session_state.analyzer = TaxiDataAnalyzer(csv_path)
        
        with st.spinner("Connecting to Gemini AI..."):
            st.session_state.assistant = UrbanMobilityAssistant(
                api_key=api_key,
                data_analyzer=st.session_state.analyzer
            )
        
        st.session_state.initialized = True
        return True
        
    except Exception as e:
        st.error(f"Initialization Failed: {str(e)}")
        return False

def main():
    """Main application - Professional Dark Theme"""
    
    # Initialize app if not done
    if not st.session_state.initialized:
        if not initialize_app():
            st.stop()
            
    # Layout Container
    with st.container():
        # Header
        st.markdown('<div class="header-title">Urban Mobility Analytics</div>', unsafe_allow_html=True)
        st.markdown('<div class="header-subtitle">NYC Taxi Data Intelligence System</div>', unsafe_allow_html=True)
        
        # KPI Section
        if st.session_state.analyzer:
            stats = st.session_state.analyzer.get_basic_stats()
            
            st.markdown(f"""
            <div class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-label">Total Trips</div>
                    <div class="kpi-value">{stats['total_trips']:,}</div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Total Revenue</div>
                    <div class="kpi-value">${stats['total_revenue']/1e6:.1f}M</div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Avg. Fare</div>
                    <div class="kpi-value">${stats['avg_fare']:.2f}</div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Avg. Distance</div>
                    <div class="kpi-value">{stats['avg_distance']:.1f} mi</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        # Main Grid
        col_chat, col_sidebar = st.columns([7, 3])
        
        with col_chat:
            st.markdown("#### Analysis Console")
            
            # Input Area
            with st.form(key='query_form', clear_on_submit=True):
                user_question = st.text_input(
                    "Query",
                    placeholder="Ask about peak hours, busy zones, revenue trends...",
                    label_visibility="collapsed"
                )
                
                col_actions = st.columns([1, 4])
                with col_actions[0]:
                    submit_button = st.form_submit_button("Run Analysis", use_container_width=True)
            
            st.markdown("<br>", unsafe_allow_html=True)

            # Processing
            if submit_button and user_question:
                with st.spinner("Processing query..."):
                    answer = st.session_state.assistant.answer_question(user_question)
                    st.session_state.chat_history.append({
                        'type': 'question',
                        'question': user_question,
                        'answer': answer,
                        'timestamp': datetime.now().strftime("%H:%M")
                    })
                st.rerun()
                
            # Results Log (Newest first for "Console" feel)
            if st.session_state.chat_history:
                for chat in reversed(st.session_state.chat_history):
                    if chat['type'] == 'summary':
                        st.markdown(f"""
                        <div class="message-container">
                             <div class="timestamp">REPORT GENERATED AT {chat['timestamp']}</div>
                             <div class="ai-msg">{chat['answer'].replace(chr(10), '<br>')}</div>
                        </div>
                        <hr style="border-color: #30363D; margin: 2rem 0;">
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="message-container">
                            <div class="timestamp">{chat['timestamp']}</div>
                            <div class="user-msg">{chat['question']}</div>
                            <div class="ai-msg">{chat['answer'].replace(chr(10), '<br>')}</div>
                        </div>
                        <hr style="border-color: #30363D; margin: 2rem 0;">
                        """, unsafe_allow_html=True)

        # Right Sidebar (Actions & Info)
        with col_sidebar:
            st.markdown("#### Actions")
            
            if st.button("📄 Generate Executive Report", use_container_width=True):
                 with st.spinner("Generating Report..."):
                    summary = st.session_state.assistant.generate_executive_summary()
                    st.session_state.chat_history.append({
                        'type': 'summary',
                        'question': 'Executive Summary Report',
                        'answer': summary,
                        'timestamp': datetime.now().strftime("%H:%M")
                    })
                    st.rerun()
            
            if st.button("🗑️ Clear Console", type="secondary", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()

            st.markdown("---")
            st.caption("System Status: Online")
            st.caption(f"Model: Gemini 2.5 Flash")
            
if __name__ == "__main__":
    main()
