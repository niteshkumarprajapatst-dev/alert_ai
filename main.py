"""
ALERTAI - Main Application
Run with: streamlit run main.py
"""

import streamlit as st
import os
from PIL import Image
from utils.location_permission import check_location_permission

# Page configuration
st.set_page_config(
    page_title="ALERTAI - Emergency Detection System",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'location_initialized' not in st.session_state:
    st.session_state.location_initialized = False

# Check location permission before proceeding
has_permission = check_location_permission()
if not has_permission:
    st.stop()

if not st.session_state.location_initialized and has_permission:
    st.session_state.location_initialized = True
    st.rerun()

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        color: #FF4B4B;
        padding: 1rem;
        border-radius: 10px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    .emergency-button {
        background-color: #FF4B4B;
        color: white;
        font-size: 20px;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        margin: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# Main Header
st.markdown('<h1 class="main-header">🚨 ALERTAI - Intelligent Emergency Detection System</h1>', unsafe_allow_html=True)

# Sidebar
st.sidebar.title("Navigation")
st.sidebar.markdown("---")

# Main content
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    ### 🚗 Road Accidents
    - Vehicle collisions
    - Multi-car accidents
    - Pedestrian incidents
    """)

with col2:
    st.markdown("""
    ### 🔥 Fire Emergencies
    - Building fires
    - Smoke detection
    - Fire hazards
    """)

with col3:
    st.markdown("""
    ### 🚑 Quick Response
    - Emergency contacts
    - Nearby hospitals
    - First aid guidance
    """)

st.markdown("---")

# Quick Start Section
st.header("🚀 Quick Start")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📸 Upload Image", use_container_width=True):
        st.switch_page("pages/1_📸_Upload_Image.py")

with col2:
    if st.button("📹 Live Camera", use_container_width=True):
        st.switch_page("pages/2_📹_Live_Camera.py")

with col3:
    if st.button("📊 Dashboard", use_container_width=True):
        st.switch_page("pages/3_📊_Dashboard.py")

# Features Section
st.markdown("---")
st.header("✨ Key Features")

features = {
    "🤖 AI-Powered Detection": "Advanced YOLO and CLIP models for accurate accident detection",
    "📍 Smart Location Services": "Automatic GPS extraction and emergency service finder",
    "⚡ Real-time Processing": "Sub-3 second detection and response generation",
    "🏥 Emergency Coordination": "Direct connection to nearby hospitals and emergency services",
    "📱 Multi-Platform Support": "Works on desktop, mobile, and tablet devices",
    "🌍 Global Coverage": "Free mapping services for worldwide deployment"
}

cols = st.columns(2)
for i, (feature, description) in enumerate(features.items()):
    with cols[i % 2]:
        st.markdown(f"**{feature}**")
        st.markdown(f"{description}")
        st.markdown("")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>ALERTAI v1.0 | Emergency Hotline: 911 (US) | 112 (EU) | 100/101/108 (India)</p>
    <p>⚠️ This is an AI assistance tool. Always contact official emergency services in critical situations.</p>
</div>
""", unsafe_allow_html=True)