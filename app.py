
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# ==========================================
# 1. CROWD ZONE AGENT
# ==========================================

class ZoneAgent:

    def __init__(self, name, capacity):
        self.name = name
        self.capacity = capacity
        self.crowd_count = 0
        self.status = "NORMAL"

    def monitor(self, count):

        self.crowd_count = count

        if count >= self.capacity:
            self.status = "ALERT"
        else:
            self.status = "NORMAL"

        return {
            "Zone": self.name,
            "Crowd Count": count,
            "Safe Limit": self.capacity,
            "Status": self.status
        }


# ==========================================
# 2. CENTRAL COORDINATOR
# ==========================================

class CrowdCoordinator:

    def __init__(self, agents):
        self.agents = agents

    def check_all_zones(self, counts):

        results = []

        for agent, count in zip(self.agents, counts):
            result = agent.monitor(count)
            results.append(result)

        alerts = [
            item for item in results
            if item["Status"] == "ALERT"
        ]

        return results, alerts


# ==========================================
# 3. STREAMLIT PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CrowdPulse",
    page_icon="🚨",
    layout="wide"
)


# ==========================================
# 4. DASHBOARD HEADER
# ==========================================

st.title("🚨 CrowdPulse")

st.subheader(
    "Multi-Agent Crowd Density Management System"
)

st.write(
    "An intelligent crowd monitoring simulation "
    "that monitors multiple zones and generates "
    "combined alerts when crowd limits are exceeded."
)

st.divider()


# ==========================================
# 5. SIDEBAR SETTINGS
# ==========================================

st.sidebar.title("⚙️ System Settings")

safe_limit = st.sidebar.slider(
    "Safe Crowd Limit Per Zone",
    min_value=20,
    max_value=300,
    value=100
)

st.sidebar.info(
    "Each zone has an independent monitoring agent."
)


# ==========================================
# 6. DEFINE CROWD ZONES
# ==========================================

zone_names = [
    "Main Gate",
    "Food Court",
    "Stage Area",
    "Parking Area"
]

agents = [
    ZoneAgent(name, safe_limit)
    for name in zone_names
]

coordinator = CrowdCoordinator(agents)


# ==========================================
# 7. INITIALIZE SESSION STATE
# ==========================================

default_counts = [45, 125, 80, 110]

for i in range(4):

    if f"crowd_{i}" not in st.session_state:
        st.session_state[f"crowd_{i}"] = default_counts[i]


# ==========================================
# 8. CROWD SIMULATION CONTROLS
# ==========================================

st.header("🎮 Crowd Simulation")

col1, col2 = st.columns(2)

with col1:

    if st.button(
        "🎲 Generate Random Crowd",
        use_container_width=True
    ):

        for i in range(4):

            value = int(np.random.randint(10, 180))

            st.session_state[f"crowd_{i}"] = value


with col2:

    if st.button(
        "🔄 Reset Simulation",
        use_container_width=True
    ):

        for i in range(4):

            st.session_state[f"crowd_{i}"] = default_counts[i]


# ==========================================
# 9. MANUAL CROWD COUNT ADJUSTMENT
# ==========================================

st.subheader("📍 Adjust Crowd Counts")

cols = st.columns(4)

for i, zone in enumerate(zone_names):

    with cols[i]:

        st.slider(
            zone,
            min_value=0,
            max_value=300,
            key=f"crowd_{i}"
        )


# ==========================================
# 10. MULTI-AGENT MONITORING
# ==========================================

counts = [
    st.session_state[f"crowd_{i}"]
    for i in range(4)
]

results, alerts = coordinator.check_all_zones(counts)

df = pd.DataFrame(results)


# ==========================================
# 11. LIVE DASHBOARD METRICS
# ==========================================

st.divider()

st.header("📊 Live Monitoring Dashboard")

a, b, c = st.columns(3)

a.metric(
    "Total Crowd",
    sum(counts)
)

b.metric(
    "Total Zones",
    len(zone_names)
)

c.metric(
    "Active Alerts",
    len(alerts)
)


# ==========================================
# 12. COMBINED ALERT SYSTEM
# ==========================================

st.header("🚨 Crowd Alert System")

if alerts:

    st.error(
        "COMBINED ALERT: CROWD LIMIT EXCEEDED!"
    )

    for alert in alerts:

        st.warning(
            f'{alert["Zone"]}: '
            f'{alert["Crowd Count"]} people '
            f'(Safe Limit: {alert["Safe Limit"]})'
        )

else:

    st.success(
        "✅ All zones are within their safe limits."
    )


# ==========================================
# 13. ZONE AGENT REPORTS
# ==========================================

st.header("📋 Zone Agent Reports")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 14. CROWD DENSITY CHART
# ==========================================

st.header("📈 Crowd Density Comparison")

chart_df = df.set_index("Zone")[
    ["Crowd Count", "Safe Limit"]
]

st.bar_chart(chart_df)


# ==========================================
# 15. SYSTEM EVENT LOG
# ==========================================

st.header("📝 System Event Log")

st.write(
    "Last monitoring update:",
    datetime.now().strftime("%d-%m-%Y %H:%M:%S")
)

if alerts:

    for alert in alerts:

        st.write(
            f'⚠️ ALERT: {alert["Zone"]} crossed its safe limit.'
        )

else:

    st.write(
        "✅ All monitoring agents report normal crowd levels."
    )


# ==========================================
# 16. DOWNLOAD CROWD REPORT
# ==========================================

st.header("📥 Download Crowd Report")

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Crowd Report (CSV)",
    data=csv,
    file_name="crowdpulse_report.csv",
    mime="text/csv"
)


# ==========================================
# 17. FOOTER
# ==========================================

st.divider()

st.caption(
    "CrowdPulse | Multi-Agent Crowd Density Management System"
)

st.caption(
    "Educational simulation project | Python + Streamlit"
)