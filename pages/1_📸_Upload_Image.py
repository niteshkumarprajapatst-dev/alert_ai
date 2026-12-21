"""
Upload Image Page
Allows users to upload and analyze images for emergency detection
"""

import streamlit as st
import os
import sys
from pathlib import Path
from PIL import Image
import cv2
import numpy as np
from datetime import datetime
import folium
from streamlit_folium import st_folium

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

# Import custom modules
from core.accident_detector import AccidentDetector
from core.location_service import LocationService
from core.response_generator import ResponseGenerator
from utils.config import config
from utils.helpers import (
    save_uploaded_file, 
    create_detection_map, 
    format_detection_results,
    create_emergency_contact_card
)

# Page configuration
st.set_page_config(
    page_title="Upload Image - ALERTAI",
    page_icon="📸",
    layout="wide"
)

# Initialize session state
if 'analyzed' not in st.session_state:
    st.session_state.analyzed = False
if 'results' not in st.session_state:
    st.session_state.results = None

# Header
st.markdown("""
    <h1 style='text-align: center; color: #FF4B4B;'>
        📸 Upload & Analyze Image
    </h1>
    """, unsafe_allow_html=True)

st.markdown("---")

# Initialize services
@st.cache_resource
def init_services():
    """Initialize AI services"""
    detector = AccidentDetector()
    location_service = LocationService()
    response_gen = ResponseGenerator()
    return detector, location_service, response_gen

detector, location_service, response_gen = init_services()

# File upload section
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    uploaded_file = st.file_uploader(
        "Choose an image to analyze",
        type=['jpg', 'jpeg', 'png', 'bmp'],
        help="Upload an image containing a potential accident or emergency"
    )
    
    # Manual location input (optional)
    with st.expander("📍 Manual Location Input (Optional)"):
        col_lat, col_lon = st.columns(2)
        with col_lat:
            manual_lat = st.number_input("Latitude", value=None, format="%.6f")
        with col_lon:
            manual_lon = st.number_input("Longitude", value=None, format="%.6f")

# Analysis section
if uploaded_file is not None:
    # Save uploaded file
    file_path, filename = save_uploaded_file(uploaded_file, config.UPLOAD_DIR)
    
    if file_path:
        # Display image
        st.markdown("### 📷 Uploaded Image")
        col1, col2, col3 = st.columns([1, 3, 1])
        
        with col2:
            image = Image.open(file_path)
            st.image(image, caption=f"Uploaded: {filename}", use_container_width=True)
        
        # Analyze button
        col1, col2, col3 = st.columns([2, 1, 2])
        with col2:
            analyze_button = st.button(
                "🔍 Analyze Image",
                type="primary",
                use_container_width=True
            )
        
        if analyze_button or st.session_state.analyzed:
            st.session_state.analyzed = True
            
            # Progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Step 1: Object Detection
            status_text.text("🤖 Running AI detection...")
            progress_bar.progress(25)
            
            detection_results = detector.analyze_image(file_path)
            
            # Step 2: Location Processing
            status_text.text("📍 Processing location data...")
            progress_bar.progress(50)
            
            fallback_coords = None
            if manual_lat and manual_lon:
                fallback_coords = {'latitude': manual_lat, 'longitude': manual_lon}
            
            location_data = location_service.process_location(file_path, fallback_coords)
            
            # Step 3: Generate Response
            status_text.text("🚨 Generating emergency response...")
            progress_bar.progress(75)
            
            if detection_results['is_emergency']:
                response_data = response_gen.generate_response(
                    detection_results['emergency_type'],
                    detection_results['severity'],
                    location_data,
                    detection_results['objects_detected']
                )
            else:
                response_data = None
            
            # Complete
            progress_bar.progress(100)
            status_text.text("✅ Analysis complete!")
            
            # Store results
            st.session_state.results = {
                'detection': detection_results,
                'location': location_data,
                'response': response_data
            }
            
            # Clear progress indicators
            progress_bar.empty()
            status_text.empty()
            
            # Display results
            st.markdown("---")
            
            # Format detection results
            formatted_results = format_detection_results(detection_results)
            
            # Emergency Status Banner
            if formatted_results['status'] == 'emergency':
                st.markdown(f"""
                    <div style="background-color: {formatted_results['color']}20; 
                         border: 2px solid {formatted_results['color']}; 
                         padding: 20px; border-radius: 10px; margin: 10px 0;">
                        <h2 style="color: {formatted_results['color']}; margin: 0;">
                            {formatted_results['title']}
                        </h2>
                        <p style="margin: 10px 0;">
                            Confidence: {formatted_results['confidence']:.1%} | 
                            Vehicles: {formatted_results['vehicle_count']} | 
                            People Detected: {'Yes' if formatted_results['person_detected'] else 'No'}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
                
                # Two column layout for emergency info
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    # Detection Results with Annotated Image
                    st.markdown("### 🔍 Detection Results")
                    
                    # Show annotated image
                    if 'annotated_image' in detection_results:
                        annotated = detection_results['annotated_image']
                        # Convert from BGR to RGB for display
                        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
                        st.image(annotated_rgb, caption="Detected Objects", use_container_width=True)
                    
                    # Detected objects list
                    if detection_results['objects_detected']:
                        st.markdown("**Detected Objects:**")
                        for obj in detection_results['objects_detected']:
                            st.markdown(f"- {obj['class']} ({obj['confidence']:.1%} confidence)")
                
                with col2:
                    # Emergency Contacts
                    if location_data and location_data.get('emergency_numbers'):
                        st.markdown(create_emergency_contact_card(
                            location_data['emergency_numbers']
                        ), unsafe_allow_html=True)
                
                # Emergency Response Information
                if response_data:
                    st.markdown("---")
                    st.markdown("### 🚨 Emergency Response")
                    
                    # Tabs for different response categories
                    tab1, tab2, tab3, tab4 = st.tabs([
                        "⚡ Immediate Actions", 
                        "🩹 First Aid", 
                        "🛡️ Safety",
                        "🏥 Nearby Services"
                    ])
                    
                    with tab1:
                        st.markdown("#### Take these actions immediately:")
                        for action in response_data['immediate_actions']:
                            st.markdown(f"- {action}")
                        
                        # Estimated response time
                        st.info(f"⏱️ Estimated Emergency Response Time: {response_data['estimated_response_time']}")
                    
                    with tab2:
                        st.markdown("#### First Aid Instructions:")
                        for instruction in response_data['first_aid_instructions']:
                            st.markdown(f"- {instruction}")
                    
                    with tab3:
                        st.markdown("#### Safety Protocols:")
                        for protocol in response_data['safety_protocols']:
                            st.markdown(f"- {protocol}")
                        
                        # Context-specific advice
                        if response_data.get('context_advice'):
                            st.markdown("#### Situation-Specific Advice:")
                            for advice in response_data['context_advice']:
                                st.warning(advice)
                    
                    with tab4:
                        # Map with nearby services
                        if location_data and location_data.get('emergency_services'):
                            services = location_data['emergency_services']
                            
                            # Create interactive map
                            m = create_detection_map(location_data, services)
                            if m:
                                st.markdown("#### 🗺️ Emergency Services Map")
                                st_folium(m, width=700, height=400)
                            
                            # List nearby services
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.markdown("##### 🏥 Nearest Hospitals")
                                for hospital in services.get('hospitals', [])[:3]:
                                    st.markdown(f"""
                                    **{hospital['name']}**  
                                    📍 {hospital['distance']} km away  
                                    📞 {hospital.get('phone', 'N/A')}
                                    """)
                            
                            with col2:
                                st.markdown("##### 🚒 Fire Stations")
                                for fire in services.get('fire_stations', [])[:3]:
                                    st.markdown(f"""
                                    **{fire['name']}**  
                                    📍 {fire['distance']} km away
                                    """)
                
                # Location Information
                if location_data and location_data.get('address'):
                    st.markdown("---")
                    st.markdown("### 📍 Location Information")
                    
                    addr = location_data['address']
                    location_text = f"""
                    **Full Address:** {addr.get('full_address', 'Unknown')}  
                    **City:** {addr.get('city', 'Unknown')}  
                    **State:** {addr.get('state', 'Unknown')}  
                    **Country:** {addr.get('country', 'Unknown')}  
                    **Location Source:** {location_data.get('location_source', 'Unknown')}
                    """
                    st.markdown(location_text)
            
            else:
                # No emergency detected
                st.success(formatted_results['message'])
                
                # Still show location if available
                if location_data and location_data.get('address'):
                    with st.expander("📍 Location Information"):
                        addr = location_data['address']
                        st.markdown(f"**Location:** {addr.get('full_address', 'Unknown')}")
            
            # Action buttons
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("📸 Analyze Another Image"):
                    st.session_state.analyzed = False
                    st.session_state.results = None
                    st.rerun()
            
            with col2:
                if detection_results['is_emergency']:
                    if st.button("📱 Share Emergency Alert", type="primary"):
                        st.info("🔗 Share functionality would be implemented here")
            
            with col3:
                if st.button("💾 Save Report"):
                    report = response_gen.generate_report(
                        detection_results,
                        location_data,
                        file_path
                    )
                    st.success(f"Report saved: {report['report_id']}")

# Sidebar information
with st.sidebar:
    st.markdown("### 📖 How to Use")
    st.markdown("""
    1. **Upload an image** containing a potential accident or emergency
    2. **Click Analyze** to process the image
    3. **Review results** and follow emergency instructions
    4. **Contact emergency services** if needed
    """)
    
    st.markdown("---")
    st.markdown("### ⚡ Quick Tips")
    st.markdown("""
    - Use clear, well-lit images for best results
    - Include GPS location if available
    - Follow all safety instructions
    - Always prioritize human safety
    """)
    
    st.markdown("---")
    st.markdown("### 🚨 Emergency Reminders")
    st.markdown("""
    **If you're in immediate danger:**
    - Call emergency services first
    - Use this tool as supplementary aid
    - Follow official instructions
    """)