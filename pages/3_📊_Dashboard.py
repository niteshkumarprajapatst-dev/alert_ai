"""
Dashboard Page
Analytics and monitoring dashboard for ALERTAI system
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from pathlib import Path
import sys
import folium
from streamlit_folium import st_folium
import random
from io import BytesIO

# Add parent directory to path (if you have custom modules)
sys.path.append(str(Path(__file__).parent.parent))

# Page configuration
st.set_page_config(
    page_title="Dashboard - ALERTAI",
    page_icon="📊",
    layout="wide"
)

# Header
st.markdown("""
    <h1 style='text-align: center; color: #FF4B4B;'>
        📊 ALERTAI Dashboard
    </h1>
    """, unsafe_allow_html=True)

st.markdown("---")

# Function to generate sample data
def generate_sample_data():
    """Generate sample detection data for demonstration"""
    data = []
    for i in range(30):  # last 30 days
        date = datetime.now() - timedelta(days=i)
        num_detections = random.randint(0, 5)
        for _ in range(num_detections):
            detection = {
                'timestamp': date + timedelta(hours=random.randint(0, 23), minutes=random.randint(0, 59)),
                'type': random.choice(['road_accident', 'fire']),
                'severity': random.choice(['critical', 'major', 'minor']),
                'location': random.choice(['Downtown', 'Highway 101', 'Industrial Area', 'Residential Zone']),
                'response_time': random.randint(5, 20),
                'confidence': random.uniform(0.7, 0.99),
                'vehicles_involved': random.randint(1, 4) if random.random() > 0.5 else 0,
                'people_detected': random.randint(0, 5)
            }
            data.append(detection)
    return pd.DataFrame(data)

# Initialize session state for demo data
if 'detection_history' not in st.session_state:
    st.session_state.detection_history = generate_sample_data()

# Load detection history
df = st.session_state.detection_history

# ============================
# 📈 Key Metrics
# ============================
st.markdown("### 📈 Key Metrics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_detections = len(df)
    st.metric(
        "Total Detections",
        total_detections,
        f"+{len(df[df['timestamp'] > datetime.now() - timedelta(days=7)])} this week"
    )

with col2:
    critical_count = len(df[df['severity'] == 'critical'])
    st.metric(
        "Critical Incidents",
        critical_count,
        f"{(critical_count/total_detections*100):.1f}%" if total_detections > 0 else "0%"
    )

with col3:
    avg_response = df['response_time'].mean() if len(df) > 0 else 0
    st.metric(
        "Avg Response Time",
        f"{avg_response:.1f} min",
        "-2.3 min vs last month"
    )

with col4:
    accuracy = df['confidence'].mean() if len(df) > 0 else 0
    st.metric(
        "Detection Accuracy",
        f"{accuracy*100:.1f}%",
        "+1.2% vs last month"
    )

st.markdown("---")

# ============================
# 📊 Charts
# ============================
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📅 Detections Over Time")
    daily_counts = df.groupby(df['timestamp'].dt.date).size().reset_index()
    daily_counts.columns = ['date', 'count']
    fig_timeline = px.line(
        daily_counts, x='date', y='count',
        title='Daily Detection Trend',
        labels={'count': 'Number of Detections', 'date': 'Date'}
    )
    fig_timeline.update_traces(line_color='#FF4B4B')
    st.plotly_chart(fig_timeline, use_container_width=True)

with col2:
    st.markdown("### 🎯 Detection Types")
    type_counts = df['type'].value_counts()
    fig_types = px.pie(
        values=type_counts.values,
        names=type_counts.index,
        title='Distribution by Emergency Type',
        color_discrete_map={'road_accident': '#FF6B6B', 'fire': '#FFA500'}
    )
    st.plotly_chart(fig_types, use_container_width=True)

# ============================
# ⚠️ Severity Analysis
# ============================
st.markdown("### ⚠️ Severity Analysis")
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    severity_data = df.groupby(['type', 'severity']).size().reset_index(name='count')
    fig_severity = px.bar(
        severity_data, x='type', y='count', color='severity',
        title='Severity Distribution by Emergency Type',
        color_discrete_map={'critical': '#FF0000', 'major': '#FF8C00', 'minor': '#FFD700'}
    )
    st.plotly_chart(fig_severity, use_container_width=True)

with col2:
    response_by_severity = df.groupby('severity')['response_time'].mean().reset_index()
    fig_response = px.bar(
        response_by_severity, x='severity', y='response_time', color='severity',
        title='Avg Response Time by Severity',
        color_discrete_map={'critical': '#FF0000', 'major': '#FF8C00', 'minor': '#FFD700'}
    )
    fig_response.update_yaxis(title='Minutes')
    st.plotly_chart(fig_response, use_container_width=True)

with col3:
    confidence_by_type = df.groupby('type')['confidence'].mean().reset_index()
    confidence_by_type['confidence'] *= 100
    fig_confidence = px.bar(
        confidence_by_type, x='type', y='confidence', color='type',
        title='Detection Confidence by Type',
        color_discrete_map={'road_accident': '#FF6B6B', 'fire': '#FFA500'}
    )
    fig_confidence.update_yaxis(title='Confidence %', range=[0, 100])
    st.plotly_chart(fig_confidence, use_container_width=True)

st.markdown("---")

# ============================
# 📍 Location Analysis
# ============================
st.markdown("### 📍 Location Analysis")
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("#### Incident Heatmap")
    m = folium.Map(location=[40.7128, -74.0060], zoom_start=11)
    sample_locations = {
        'Downtown': [40.7580, -73.9855],
        'Highway 101': [40.7282, -74.0776],
        'Industrial Area': [40.6892, -74.0445],
        'Residential Zone': [40.7489, -73.9680]
    }
    location_counts = df['location'].value_counts()
    for location, count in location_counts.items():
        if location in sample_locations:
            folium.CircleMarker(
                location=sample_locations[location],
                radius=count * 3,
                popup=f"{location}: {count} incidents",
                color='red',
                fill=True,
                fillColor='red'
            ).add_to(m)
    st_folium(m, width=700, height=400)

with col2:
    st.markdown("#### Top Incident Locations")
    location_stats = df.groupby('location').agg({
        'timestamp': 'count',
        'severity': lambda x: (x == 'critical').sum()
    }).rename(columns={'timestamp': 'Total', 'severity': 'Critical'})
    location_stats = location_stats.sort_values('Total', ascending=False).head(10)
    st.dataframe(location_stats, use_container_width=True)

# ============================
# 📋 Recent Detections
# ============================
st.markdown("---")
st.markdown("### 📋 Recent Detections")

col1, col2, col3, col4 = st.columns(4)
with col1: filter_type = st.selectbox("Type", ["All", "road_accident", "fire"])
with col2: filter_severity = st.selectbox("Severity", ["All", "critical", "major", "minor"])
with col3: filter_days = st.number_input("Last N Days", min_value=1, max_value=30, value=7)
with col4: filter_location = st.selectbox("Location", ["All"] + df['location'].unique().tolist())

filtered_df = df.copy()
if filter_type != "All": filtered_df = filtered_df[filtered_df['type'] == filter_type]
if filter_severity != "All": filtered_df = filtered_df[filtered_df['severity'] == filter_severity]
if filter_location != "All": filtered_df = filtered_df[filtered_df['location'] == filter_location]
filtered_df = filtered_df[filtered_df['timestamp'] > datetime.now() - timedelta(days=filter_days)]

display_df = filtered_df.sort_values('timestamp', ascending=False).head(20)
display_df['timestamp'] = display_df['timestamp'].dt.strftime('%Y-%m-%d %H:%M')
display_df['confidence'] = (display_df['confidence'] * 100).round(1).astype(str) + '%'
display_df['response_time'] = display_df['response_time'].astype(str) + ' min'

st.dataframe(
    display_df[['timestamp', 'type', 'severity', 'location', 'confidence', 'response_time', 'vehicles_involved', 'people_detected']],
    use_container_width=True
)

# ============================
# 🔧 System Status
# ============================
st.markdown("---")
st.markdown("### 🔧 System Status")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("""
    <div style="background-color: #90EE90; padding: 20px; border-radius: 10px; text-align: center;">
        <h4>AI Models</h4>
        <p style="font-size: 24px;">✅ Operational</p>
        <p>YOLO: Active<br>CLIP: Active</p>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown("""
    <div style="background-color: #90EE90; padding: 20px; border-radius: 10px; text-align: center;">
        <h4>Location Service</h4>
        <p style="font-size: 24px;">✅ Online</p>
        <p>GPS: Active<br>Geocoding: OK</p>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown("""
    <div style="background-color: #90EE90; padding: 20px; border-radius: 10px; text-align: center;">
        <h4>Emergency API</h4>
        <p style="font-size: 24px;">✅ Connected</p>
        <p>Response: 98ms<br>Status: 200 OK</p>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown("""
    <div style="background-color: #FFE5B4; padding: 20px; border-radius: 10px; text-align: center;">
        <h4>Storage</h4>
        <p style="font-size: 24px;">⚠️ 78% Used</p>
        <p>7.8GB / 10GB<br>Clean up recommended</p>
    </div>
    """, unsafe_allow_html=True)

# ============================
# 📊 Sidebar
# ============================
with st.sidebar:
    st.markdown("### 📊 Dashboard Controls")
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.session_state.detection_history = generate_sample_data()
        st.rerun()

    st.markdown("---")
    st.markdown("### 📥 Export Options")
    export_format = st.selectbox("Export Format", ["CSV", "Excel", "JSON"])
    if st.button("📥 Export Data", use_container_width=True):
        if export_format == "CSV":
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"alertai_data_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        elif export_format == "Excel":
            output = BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Detections")
            st.download_button(
                label="Download Excel",
                data=output.getvalue(),
                file_name=f"alertai_data_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            json_data = df.to_json(orient="records", date_format="iso")
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name=f"alertai_data_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )

    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    st.info(f"""
    **Total Incidents**: {len(df)}
    **Critical**: {len(df[df['severity'] == 'critical'])}
    **This Week**: {len(df[df['timestamp'] > datetime.now() - timedelta(days=7)])}
    **Avg Confidence**: {df['confidence'].mean()*100:.1f}%
    """)

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("""
    **ALERTAI Dashboard v1.0**

    Monitor and analyze emergency detections in real-time.

    © 2024 ALERTAI System
    """)
