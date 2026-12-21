"""
Helper Functions Module
Utility functions for ALERTAI system
"""

import os
import cv2
import numpy as np
from PIL import Image
import streamlit as st
from datetime import datetime
import base64
from pathlib import Path
import folium
from folium import plugins
import json

def save_uploaded_file(uploaded_file, upload_dir):
    """Save uploaded file to specified directory"""
    try:
        # Create unique filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = Path(uploaded_file.name).suffix
        filename = f"upload_{timestamp}{file_extension}"
        
        # Save file
        file_path = upload_dir / filename
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        return str(file_path), filename
    except Exception as e:
        st.error(f"Error saving file: {e}")
        return None, None

def resize_image(image_path, max_size=(1920, 1080)):
    """Resize image if it's too large"""
    img = Image.open(image_path)
    img.thumbnail(max_size, Image.Resampling.LANCZOS)
    return img

def image_to_base64(image_path):
    """Convert image to base64 string"""
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode('utf-8')

def create_detection_map(location_data, emergency_services):
    """Create interactive map with emergency services"""
    if not location_data or not location_data.get('gps_coords'):
        return None
    
    lat = location_data['gps_coords']['latitude']
    lon = location_data['gps_coords']['longitude']
    
    # Create map centered on incident location
    m = folium.Map(location=[lat, lon], zoom_start=14)
    
    # Add incident marker
    folium.Marker(
        [lat, lon],
        popup="📍 Incident Location",
        tooltip="Emergency Detected Here",
        icon=folium.Icon(color='red', icon='warning', prefix='fa')
    ).add_to(m)
    
    # Add emergency services markers
    if emergency_services:
        # Hospitals
        for hospital in emergency_services.get('hospitals', [])[:5]:
            folium.Marker(
                [hospital['lat'], hospital['lon']],
                popup=f"🏥 {hospital['name']}<br>Distance: {hospital['distance']} km",
                tooltip=hospital['name'],
                icon=folium.Icon(color='blue', icon='hospital-o', prefix='fa')
            ).add_to(m)
        
        # Police Stations
        for police in emergency_services.get('police_stations', [])[:3]:
            folium.Marker(
                [police['lat'], police['lon']],
                popup=f"👮 {police['name']}<br>Distance: {police['distance']} km",
                tooltip=police['name'],
                icon=folium.Icon(color='darkblue', icon='shield', prefix='fa')
            ).add_to(m)
        
        # Fire Stations
        for fire in emergency_services.get('fire_stations', [])[:3]:
            folium.Marker(
                [fire['lat'], fire['lon']],
                popup=f"🚒 {fire['name']}<br>Distance: {fire['distance']} km",
                tooltip=fire['name'],
                icon=folium.Icon(color='orange', icon='fire', prefix='fa')
            ).add_to(m)
    
    # Add radius circle
    folium.Circle(
        radius=5000,
        location=[lat, lon],
        popup="5km search radius",
        color="crimson",
        fill=False,
    ).add_to(m)
    
    return m

def format_detection_results(detection_results):
    """Format detection results for display"""
    if not detection_results['is_emergency']:
        return {
            'status': 'safe',
            'title': '✅ No Emergency Detected',
            'color': '#32CD32',
            'message': 'The scene appears to be safe. No immediate emergency detected.'
        }
    
    severity_map = {
        'critical': {'color': '#FF0000', 'icon': '🚨'},
        'major': {'color': '#FF8C00', 'icon': '⚠️'},
        'minor': {'color': '#FFD700', 'icon': '⚡'}
    }
    
    severity = detection_results['severity']
    emergency_type = detection_results['emergency_type']
    
    formatted = {
        'status': 'emergency',
        'severity': severity,
        'type': emergency_type,
        'color': severity_map.get(severity, {}).get('color', '#FF8C00'),
        'icon': severity_map.get(severity, {}).get('icon', '⚠️'),
        'title': f"{severity_map[severity]['icon']} {severity.upper()} {emergency_type.replace('_', ' ').upper()}",
        'confidence': detection_results.get('confidence', 0),
        'objects_detected': detection_results.get('objects_detected', []),
        'vehicle_count': detection_results.get('vehicle_count', 0),
        'person_detected': detection_results.get('person_detected', False)
    }
    
    return formatted

def create_emergency_contact_card(emergency_numbers, country='US'):
    """Create formatted emergency contact card"""
    numbers = emergency_numbers or {
        'police': '911',
        'fire': '911',
        'ambulance': '911'
    }
    
    card_html = f"""
    <div style="background-color: #FFE5E5; padding: 20px; border-radius: 10px; border: 2px solid #FF0000;">
        <h3 style="color: #FF0000; margin-top: 0;">📞 Emergency Contacts</h3>
        <div style="display: flex; justify-content: space-around; text-align: center;">
            <div>
                <h4>👮 Police</h4>
                <h2 style="color: #FF0000;">{numbers.get('police', '911')}</h2>
            </div>
            <div>
                <h4>🚒 Fire</h4>
                <h2 style="color: #FF0000;">{numbers.get('fire', '911')}</h2>
            </div>
            <div>
                <h4>🚑 Medical</h4>
                <h2 style="color: #FF0000;">{numbers.get('ambulance', '911')}</h2>
            </div>
        </div>
    </div>
    """
    