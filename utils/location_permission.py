"""
Location permission handling utilities
"""
import streamlit as st
from streamlit.components.v1 import html

def request_location_permission():
    """
    Request location permission using browser's geolocation API
    Returns True if permission granted, False otherwise
    """
    location_script = """
    <script>
    if (!window.locationRequested) {
        window.locationRequested = true;
        if ("geolocation" in navigator) {
            navigator.geolocation.getCurrentPosition(
                function(position) {
                    // Success callback
                    const lat = position.coords.latitude;
                    const lon = position.coords.longitude;
                    localStorage.setItem('userLocation', JSON.stringify({lat, lon}));
                    localStorage.setItem('locationPermissionGranted', 'true');
                    // Redirect to dashboard after setting location
                    window.location.href = '/📊_Dashboard';
                },
                function(error) {
                    // Error callback
                    localStorage.setItem('locationError', error.message);
                    localStorage.setItem('locationPermissionGranted', 'false');
                    window.location.reload();
                }
            );
        } else {
            localStorage.setItem('locationError', 'Geolocation is not supported by this browser.');
            localStorage.setItem('locationPermissionGranted', 'false');
            window.location.reload();
        }
    }
    </script>
    """
    return html(location_script, height=0)

def check_location_permission():
    """
    Check if location permission is granted
    Returns True if permission granted, False otherwise
    """
    # Check local storage for permission status using JavaScript
    check_script = """
    <script>
    const permissionGranted = localStorage.getItem('locationPermissionGranted');
    if (permissionGranted === 'true') {
        window.parent.postMessage({type: 'location_permission', status: true}, '*');
        // Check if we're not already on the dashboard
        if (!window.location.pathname.includes('Dashboard')) {
            window.location.href = '/📊_Dashboard';
        }
    } else if (permissionGranted === 'false') {
        window.parent.postMessage({type: 'location_permission', status: false}, '*');
    }
    </script>
    """
    html(check_script, height=0)

    # Add session state for location permission if not exists
    if 'location_permission_status' not in st.session_state:
        st.session_state.location_permission_status = 'unknown'

    # Handle location permission UI
    if st.session_state.location_permission_status == 'granted':
        return True
    
    location_container = st.empty()
    
    with location_container.container():
        st.warning("📍 This application requires access to your location for emergency services.")
        if st.button("📍 Grant Location Access", type="primary"):
            request_location_permission()
            return False
        
        error_message = """
        <div style='background-color: #FFE5E5; padding: 15px; border-radius: 5px; border: 1px solid #FF0000;'>
            <h3 style='color: #FF0000; margin: 0;'>⚠️ Location Access Required</h3>
            <p style='margin: 10px 0 0 0;'>This application needs your location to:</p>
            <ul style='margin: 5px 0;'>
                <li>Provide accurate emergency response</li>
                <li>Connect with nearby emergency services</li>
                <li>Enable quick assistance in critical situations</li>
            </ul>
            <p style='margin: 10px 0 0 0;'>Please grant location access to continue.</p>
        </div>
        """
        st.markdown(error_message, unsafe_allow_html=True)
        return False

def get_user_location():
    """
    Get user's current location from browser
    Returns tuple (latitude, longitude) or None if not available
    """
    script = """
    <script>
    const loc = localStorage.getItem('userLocation');
    if (loc) {
        const {lat, lon} = JSON.parse(loc);
        if (!window.locationSent) {
            window.locationSent = true;
            window.parent.postMessage({type: 'user_location', lat, lon}, '*');
        }
    }
    </script>
    """
    html(script, height=0)
    return None