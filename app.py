import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from PIL import Image
import io
import os
import random

from database import init_db, get_sightings_df, add_sighting_record, ZONES, SPECIES_ROSTER, ACTION_STATUSES
from detector import run_detection, DEFAULT_SPECIES_POOL

# Page configuration
st.set_page_config(
    page_title="ForestEye — Ratapani & Sehore Wildlife Triage",
    page_icon="🐅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Conservation CSS
st.markdown("""
<style>
    .main {
        background-color: #f4f7f6;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #e2ece9;
        border-radius: 4px 4px 0px 0px;
        padding: 10px 20px;
        font-weight: 600;
        color: #1b4332;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2d6a4f !important;
        color: white !important;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        border-left: 5px solid #2d6a4f;
    }
    .alert-banner-critical {
        background-color: #f8d7da;
        color: #721c24;
        padding: 15px;
        border-radius: 6px;
        border: 1px solid #f5c6cb;
        font-weight: bold;
        margin-bottom: 20px;
    }
    .alert-banner-safe {
        background-color: #d4edda;
        color: #155724;
        padding: 12px;
        border-radius: 6px;
        border: 1px solid #c3e6cb;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Database & Seed Data
init_db()

# Sidebar Header
st.sidebar.image("https://images.unsplash.com/photo-1534567153574-2b12153a87f0?auto=format&fit=crop&w=400&q=80", use_column_width=True)
st.sidebar.title("🌲 ForestEye MVP")
st.sidebar.markdown("**Sehore–Ratapani Wildlife Corridor**")
st.sidebar.markdown("Rapid-Triage Camera Trap Analytics & Early Warning System")

st.sidebar.markdown("---")
st.sidebar.info(
    "**Active Zones Monitored:**\n"
    "• Zone A – Delawadi Buffer (Sehore)\n"
    "• Zone B – Jhiri Gate Corridor\n"
    "• Zone C – Bhimbetka Forest Edge\n"
    "• Zone D – Budhni Railway/River Belt"
)

# Main Header & Critical Alert Check
st.title("🐅 ForestEye: Wildlife Detection & Population Monitoring")
st.markdown("*Automated SD-Card Camera-Trap Triage & Predator Intrusion Early Warning System*")

df = get_sightings_df()

# Check for recent critical sightings in buffer/corridor zones
recent_critical = df[
    (df['risk_level'] == 'Critical Risk') & 
    (df['zone'].str.contains('Buffer|Corridor', case=False, na=False))
]

if not recent_critical.empty:
    top_crit = recent_critical.iloc[0]
    st.markdown(f"""
    <div class="alert-banner-critical">
        🚨 CRITICAL PREDATOR ALERT: {top_crit['species']} detected in <b>{top_crit['zone']}</b> at {top_crit['timestamp']}! 
        Action Status: <u>{top_crit['action_status']}</u>. Immediate fringe village notification & beat patrol dispatch advised.
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="alert-banner-safe">
        🟢 Status Normal: No active high-risk predator intrusions reported in buffer zones within the last 24 hours.
    </div>
    """, unsafe_allow_html=True)

# Main Navigation Tabs
tab1, tab2, tab3 = st.tabs([
    "📸 Live Evidence Upload & Recognition", 
    "📊 Population & Activity Analytics", 
    "🚨 Community & Ranger Alert Log"
])

with tab1:
    st.header("Live Camera-Trap Evidence Upload & AI Recognition")
    st.markdown("Upload SD-card photos or short video clips from field camera traps for instantaneous species detection, bounding-box triage, and database logging.")
    
    col_upload, col_preview = st.columns([1, 1])
    
    with col_upload:
        uploaded_file = st.file_uploader("Upload Camera-Trap Media (.jpg, .png, .mp4)", type=["jpg", "jpeg", "png", "mp4"])
        
        selected_zone = st.selectbox("Assign Camera Zone", ZONES)
        
        override_choice = st.selectbox(
            "Manual Species Override (Optional Demo Control)", 
            ["Auto-Detect (AI Model)"] + [s[0] for s in DEFAULT_SPECIES_POOL]
        )
        
        timestamp_override = st.text_input("Timestamp (YYYY-MM-DD HH:MM:SS)", value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        run_btn = st.button("🚀 Run Wildlife Detection & Log Sighting", type="primary", use_container_width=True)

    with col_preview:
        if uploaded_file is not None:
            file_extension = uploaded_file.name.split('.')[-1].lower()
            
            if file_extension in ['jpg', 'jpeg', 'png']:
                image = Image.open(uploaded_file)
                
                if run_btn:
                    with st.spinner("Analyzing frame with YOLOv8 wildlife model..."):
                        annotated_img, detected_species, count, confidence, risk_level = run_detection(
                            image, override_species=override_choice
                        )
                        
                        # Determine action status
                        action_status = "Alert Dispatched" if risk_level == "Critical Risk" and ("Buffer" in selected_zone or "Corridor" in selected_zone) else "Under Observation"
                        
                        # Log to database
                        add_sighting_record(
                            timestamp=timestamp_override,
                            zone=selected_zone,
                            species=detected_species,
                            count=count,
                            confidence=confidence,
                            risk_level=risk_level,
                            image_path=uploaded_file.name,
                            action_status=action_status
                        )
                        
                        st.success("✅ Detection completed and logged successfully to database!")
                        st.image(annotated_img, caption=f"Annotated Triage: {detected_species}", use_column_width=True)
                        
                        st.markdown("### Detection Summary Card")
                        sc1, sc2, sc3 = st.columns(3)
                        sc1.metric("Detected Species", detected_species.split(' ')[0])
                        sc2.metric("Animal Count", count)
                        sc3.metric("Confidence", f"{confidence*100:.1f}%")
                        
                        badge_color = "#d9534f" if risk_level == "Critical Risk" else ("#f0ad4e" if risk_level == "Moderate Risk" else "#2d6a4f")
                        st.markdown(f"**Risk Tier:** <span style='background-color:{badge_color}; color:white; padding:4px 8px; border-radius:4px;'>{risk_level}</span>", unsafe_allow_html=True)
                else:
                    st.image(image, caption="Uploaded Camera-Trap Image (Pending Analysis)", use_column_width=True)
            elif file_extension == 'mp4':
                st.video(uploaded_file)
                if run_btn:
                    with st.spinner("Processing video clip keyframes with YOLOv8..."):
                        import tempfile
                        import cv2
                        
                        tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                        tfile.write(uploaded_file.read())
                        tfile.close()
                        
                        cap = cv2.VideoCapture(tfile.name)
                        ret, frame = cap.read()
                        cap.release()
                        try:
                            os.unlink(tfile.name)
                        except Exception:
                            pass
                            
                        if ret:
                            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                            image = Image.fromarray(frame_rgb)
                        else:
                            image = Image.new('RGB', (640, 480), color=(73, 109, 137))
                            
                        annotated_img, detected_species, count, confidence, risk_level = run_detection(
                            image, override_species=override_choice
                        )
                        
                        action_status = "Alert Dispatched" if risk_level == "Critical Risk" and ("Buffer" in selected_zone or "Corridor" in selected_zone) else "Under Observation"
                        
                        add_sighting_record(
                            timestamp=timestamp_override,
                            zone=selected_zone,
                            species=detected_species,
                            count=count,
                            confidence=confidence,
                            risk_level=risk_level,
                            image_path=uploaded_file.name,
                            action_status=action_status
                        )
                        
                        st.success("✅ Video clip keyframe analyzed and logged successfully!")
                        st.image(annotated_img, caption=f"Annotated Video Keyframe Triage: {detected_species}", use_column_width=True)
                        
                        st.markdown("### Detection Summary Card")
                        sc1, sc2, sc3 = st.columns(3)
                        sc1.metric("Detected Species", detected_species.split(' ')[0])
                        sc2.metric("Animal Count", count)
                        sc3.metric("Confidence", f"{confidence*100:.1f}%")
                        
                        badge_color = "#d9534f" if risk_level == "Critical Risk" else ("#f0ad4e" if risk_level == "Moderate Risk" else "#2d6a4f")
                        st.markdown(f"**Risk Tier:** <span style='background-color:{badge_color}; color:white; padding:4px 8px; border-radius:4px;'>{risk_level}</span>", unsafe_allow_html=True)
                else:
                    st.info("💡 Video loaded. Click 'Run Wildlife Detection & Log Sighting' above to extract keyframes and run AI triage.")
        else:
            st.info("👈 Upload an image or video clip and click 'Run Wildlife Detection & Log Sighting' to begin triage.")

with tab2:
    st.header("Population & Activity Analytics (\"Real Stats\" View)")
    st.markdown("Aggregated 30-day population trends, circadian movement patterns, and zone-wise wildlife distribution across Sehore-Ratapani.")
    
    # Refresh df
    df = get_sightings_df()
    
    # KPI Strip
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    total_sightings = len(df)
    distinct_species = df['species'].nunique()
    critical_alerts = len(df[(df['risk_level'] == 'Critical Risk') & (df['zone'].str.contains('Buffer|Corridor', na=False))])
    avg_conf = f"{df['confidence'].mean()*100:.1f}%"
    
    kpi1.metric("Total Sightings (30 Days)", total_sightings)
    kpi2.metric("Distinct Species Recorded", distinct_species)
    kpi3.metric("Critical Buffer Alerts", critical_alerts)
    kpi4.metric("Avg Detection Confidence", avg_conf)
    
    st.markdown("---")
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("Species Population Distribution")
        species_counts = df.groupby(['species', 'risk_level']).size().reset_index(name='count')
        color_map = {
            "Critical Risk": "#d9534f",
            "Moderate Risk": "#f0ad4e",
            "Low Risk": "#2d6a4f"
        }
        fig_bar = px.bar(
            species_counts, 
            x='count', 
            y='species', 
            color='risk_level',
            orientation='h',
            color_discrete_map=color_map,
            labels={'count': 'Number of Sightings', 'species': 'Species Name', 'risk_level': 'Risk Tier'}
        )
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'}, height=400)
        st.plotly_chart(fig_bar, use_container_width=True)
        
    with col_chart2:
        st.subheader("Circadian / Nocturnal Activity Curve")
        df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        hourly_counts = df.groupby(['hour', 'risk_level']).size().reset_index(name='count')
        fig_line = px.area(
            hourly_counts,
            x='hour',
            y='count',
            color='risk_level',
            color_discrete_map=color_map,
            labels={'hour': 'Hour of Day (00:00 - 23:00)', 'count': 'Sightings Count', 'risk_level': 'Risk Tier'}
        )
        fig_line.update_layout(height=400)
        st.plotly_chart(fig_line, use_container_width=True)
        
    st.subheader("Zone Activity & Risk Breakdown")
    zone_risk = df.groupby(['zone', 'risk_level']).size().reset_index(name='count')
    fig_zone = px.bar(
        zone_risk,
        x='zone',
        y='count',
        color='risk_level',
        barmode='group',
        color_discrete_map=color_map,
        labels={'zone': 'Camera Trap Zone', 'count': 'Sightings Count', 'risk_level': 'Risk Tier'}
    )
    fig_zone.update_layout(height=350)
    st.plotly_chart(fig_zone, use_container_width=True)

with tab3:
    st.header("Community & Ranger Early-Warning Alert Log")
    st.markdown("Filterable incident log table tracking predator movements, conflict risks, and ranger response status.")
    
    df = get_sightings_df()
    
    # Filter controls
    f_col1, f_col2 = st.columns(2)
    selected_zone_filter = f_col1.selectbox("Filter by Zone", ["All Zones"] + ZONES)
    selected_risk_filter = f_col2.selectbox("Filter by Risk Level", ["All Risk Levels", "Critical Risk", "Moderate Risk", "Low Risk"])
    
    filtered_df = df.copy()
    if selected_zone_filter != "All Zones":
        filtered_df = filtered_df[filtered_df['zone'] == selected_zone_filter]
    if selected_risk_filter != "All Risk Levels":
        filtered_df = filtered_df[filtered_df['risk_level'] == selected_risk_filter]
        
    st.markdown(f"**Showing {len(filtered_df)} incident records:**")
    
    # Display table with formatting
    st.dataframe(
        filtered_df[['timestamp', 'zone', 'species', 'count', 'confidence', 'risk_level', 'action_status']],
        use_container_width=True,
        hide_index=True
    )
    
    # CSV Export Button
    csv_data = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Incident Log CSV Report",
        data=csv_data,
        file_name=f"foresteye_incident_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
        type="primary"
    )
