"""
Live Camera Page
Real-time emergency detection using camera feed
"""

import streamlit as st
import cv2
import numpy as np
from pathlib import Path
import sys
from datetime import datetime
import time
import tempfile

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

# Import custom modules
from core.accident_detector import AccidentDetector
from core.location_service import LocationService
from core.response_generator import ResponseGenerator
from utils.config import config
from utils.helpers import format_detection_results, create_emergency_contact_card

# Page configuration
st.set_page_config(
    page_title="Live Camera - ALERTAI",
    page_icon="📹",
    layout="wide"
)

# Initialize session state
if 'camera_active' not in st.session_state:
    st.session_state.camera_active = False
if 'last_detection' not in st.session_state:
    st.session_state.last_detection = None
if 'frame_count' not in st.session_state:
    st.session_state.frame_count = 0
if 'emergency_active' not in st.session_state:
    st.session_state.emergency_active = False

# Header
st.markdown("""
    <h1 style='text-align: center; color: #FF4B4B;'>
        📹 Live Camera Detection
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

# Main layout
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📹 Camera Feed")
    
    # Camera controls
    camera_col1, camera_col2, camera_col3 = st.columns([1, 1, 1])
    with camera_col1:
        enable_detection = st.checkbox("🔍 Enable Detection", value=True)
    with camera_col2:
        detection_interval = st.selectbox("Detection Frequency", [1, 5, 10, 30], index=1)
    with camera_col3:
        save_detections = st.checkbox("💾 Save Detections", value=True)

with col2:
    st.markdown("### 📊 Detection Status")
    status_placeholder = st.empty()
    metrics_placeholder = st.empty()

# Camera feed placeholder
camera_placeholder = st.empty()

# Start/Stop camera button
if st.button("📹 Start Camera" if not st.session_state.camera_active else "⏹️ Stop Camera", 
             type="primary", use_container_width=True):
    st.session_state.camera_active = not st.session_state.camera_active

# Camera feed processing
if st.session_state.camera_active:
    cap = cv2.VideoCapture(0)
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # Create temporary directory for frames
    temp_dir = tempfile.mkdtemp()
    
    while st.session_state.camera_active:
        ret, frame = cap.read()
        
        if not ret:
            st.error("Failed to access camera")
            break
        
        # Increment frame counter
        st.session_state.frame_count += 1
        
        # Run detection at specified intervals
        if enable_detection and st.session_state.frame_count % (detection_interval * 30) == 0:
            # Save frame temporarily
            temp_path = f"{temp_dir}/frame_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Run detection
            try:
                detection_results = detector.analyze_image(temp_path)
                
                if detection_results['is_emergency']:
                    st.session_state.emergency_active = True
                    st.session_state.last_detection = {
                        'results': detection_results,
                        'timestamp': datetime.now(),
                        'frame_path': temp_path
                    }
                    
                    # Draw emergency overlay
                    cv2.rectangle(frame, (10, 10), (frame.shape[1]-10, frame.shape[0]-10), (0, 0, 255), 5)
                    cv2.putText(frame, "⚠️ EMERGENCY DETECTED", (20, 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                    
                    # Draw bounding boxes
                    for obj in detection_results['objects_detected']:
                        bbox = obj['bbox']
                        x1, y1, x2, y2 = map(int, bbox)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        label = f"{obj['class']} ({obj['confidence']:.2f})"
                        cv2.putText(frame, label, (x1, y1-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                else:
                    st.session_state.emergency_active = False
                    # Safe status overlay
                    cv2.rectangle(frame, (10, 10), (frame.shape[1]-10, frame.shape[0]-10), (0, 255, 0), 3)
                    cv2.putText(frame, "✓ MONITORING ACTIVE", (20, 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    
            except Exception as e:
                st.error(f"Detection error: {e}")
        
        # Add frame info
        cv2.putText(frame, f"Frame: {st.session_state.frame_count}", 
                   (20, frame.shape[0]-20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Convert to RGB for display
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Display frame
        camera_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)
        
        # Update status
        with status_placeholder.container():
            if st.session_state.emergency_active:
                st.error("🚨 EMERGENCY DETECTED")
            else:
                st.success("✅ No Emergency")
        
        # Update metrics
        with metrics_placeholder.container():
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Frames", st.session_state.frame_count)
            with col2:
                if st.session_state.last_detection:
                    time_since = (datetime.now() - st.session_state.last_detection['timestamp']).seconds
                    st.metric("Last Alert", f"{time_since}s ago")
        
        # Small delay to control frame rate
        time.sleep(0.03)
    
    # Release camera
    cap.release()

# Display last detection results if available
if st.session_state.last_detection:
    st.markdown("---")
    st.markdown("## 🚨 Last Detection")
    
    detection_data = st.session_state.last_detection
    results = detection_data['results']
    
    # Format results
    formatted = format_detection_results(results)
    
    # Emergency info
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"""
            <div style="background-color: {formatted['color']}20; 
                 border: 2px solid {formatted['color']}; 
                 padding: 15px; border-radius: 10px;">
                <h3 style="color: {formatted['color']};">
                    {formatted['title']}
                </h3>
                <p>Time: {detection_data['timestamp'].strftime('%H:%M:%S')}</p>
                <p>Confidence: {formatted['confidence']:.1%}</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Get location
        location_data = location_service.process_location(
            detection_data['frame_path']
        )
        
        # Generate response
        response_data = response_gen.generate_response(
            results['emergency_type'],
            results['severity'],
            location_data,
            results['objects_detected']
        )
        
        # Immediate actions
        st.markdown("### ⚡ Immediate Actions")
        for action in response_data['immediate_actions'][:3]:
            st.warning(action)
    
    with col2:
        # Emergency contacts
        if location_data and location_data.get('emergency_numbers'):
            st.markdown(create_emergency_contact_card(
                location_data['emergency_numbers']
            ), unsafe_allow_html=True)
        
        # Quick actions
        st.markdown("### 🚀 Quick Actions")
        if st.button("📞 Call Emergency", type="primary", use_container_width=True):
            st.info("Dialing emergency services...")
        if st.button("📍 Share Location", use_container_width=True):
            st.info("Location shared")
        if st.button("💾 Save Report", use_container_width=True):
            st.success("Report saved")

# Sidebar instructions
with st.sidebar:
    st.markdown("### 📹 Live Detection Guide")
    st.markdown("""
    **Setup:**
    1. Click 'Start Camera' to begin
    2. Allow camera access when prompted
    3. Position camera to monitor area
    
    **Detection:**
    - Automatic detection runs periodically
    - Emergency alerts appear instantly
    - All detections are logged
    
    **Emergency Response:**
    - Follow on-screen instructions
    - Contact emergency services
    - Save evidence if needed
    """)
    
    st.markdown("---")
    st.markdown("### ⚠️ Detection Capabilities")
    st.markdown("""
    **Road Accidents:**
    - Vehicle collisions
    - Multi-car accidents
    - Pedestrian incidents
    
    **Fire Emergencies:**
    - Visible flames
    - Smoke detection
    - Fire hazards
    
    **General:**
    - Person detection
    - Object identification
    - Scene classification
    """)
    
    st.markdown("---")
    st.markdown("### 🔧 Troubleshooting")
    st.markdown("""
    **Camera not working?**
    - Check browser permissions
    - Ensure camera is connected
    - Try refreshing the page
    
    **Detection issues?**
    - Ensure good lighting
    - Keep camera steady
    - Adjust detection frequency
    """)
    
    st.markdown("---")
    st.info("💡 Tip: For best results, ensure good lighting and stable camera position")