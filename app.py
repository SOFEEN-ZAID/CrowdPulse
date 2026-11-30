
from human_loop import HumanReviewAgent
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from agents import ZoneAgent, CoordinatorAgent
from ml_engine import MLCoordinator, generate_history
from llm_engine import LLMAdvisoryAgent

from database import (
    save_simulation,
    get_history,
    get_analytics
)


# PAGE CONFIGURATION

st.set_page_config(
    page_title="CrowdPulse AI Pro",
    page_icon="🚨",
    layout="wide"
)


# CUSTOM DESIGN


# INITIALIZE SYSTEM

ZONES = [
    "Main Gate",
    "Food Court",
    "Stage Area",
    "Parking Area"
]

DEFAULT_COUNTS = [45, 125, 80, 110]

if "counts" not in st.session_state:
    st.session_state.counts = DEFAULT_COUNTS.copy()

if "previous_counts" not in st.session_state:
    st.session_state.previous_counts = [40, 90, 70, 95]

if "result" not in st.session_state:
    st.session_state.result = None

if "ml_results" not in st.session_state:
    st.session_state.ml_results = {}

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "ai_report" not in st.session_state:
    st.session_state.ai_report = None


@st.cache_resource
def load_engines():

    return MLCoordinator(), LLMAdvisoryAgent()


ml_engine, llm_engine = load_engines()

human_agent = HumanReviewAgent()

if "review_status" not in st.session_state:
    st.session_state.review_status = "Pending"
# SIDEBAR

st.sidebar.title("🚨 CrowdPulse AI Pro")

st.sidebar.caption("Version 2.0")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "🤖 Multi-Agent System",
        "📈 ML Predictions",
        "🔍 Anomaly Detection",
        "🧠 LLM Analysis",
        "💬 AI Chatbot",
        "👤 Human-in-the-Loop",
        "📊 Historical Analytics",
        "📥 Download Reports",
        "ℹ️ About Project"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("Simulation Settings")

safe_limit = st.sidebar.slider(
    "Demo threshold per zone",
    20, 300, 100
)

st.sidebar.success("Multi-Agent Engine")

st.sidebar.success("Machine Learning Engine")

st.sidebar.info("Local LLM: Qwen2.5 0.5B")

st.sidebar.caption("Powered by Ollama")

st.sidebar.warning("Educational simulation only")


# RUN ANALYSIS

def run_analysis():

    agents = [
        ZoneAgent(zone, safe_limit)
        for zone in ZONES
    ]

    coordinator = CoordinatorAgent(agents)

    result = coordinator.run(
        st.session_state.counts,
        st.session_state.previous_counts
    )

    ml_results = {}

    for i, zone in enumerate(ZONES):

        history = generate_history(
            base_count=50 + i * 5,
            samples=30,
            seed=42 + i
        )

        analysis = ml_engine.analyze(
            history,
            st.session_state.counts[i]
        )

        analysis["history"] = history

        ml_results[zone] = analysis

    st.session_state.result = result

    st.session_state.ml_results = ml_results

    st.session_state.ai_report = None

    st.session_state.review_status = "Pending"

    st.session_state.chat_history = []

    st.session_state.analysis_limit = safe_limit


def get_llm_context():

    result = st.session_state.result

    return {
        "summary": result["summary"],
        "data_source": "Synthetic simulation only",
        "limitations": (
            "No cameras, no real crowd tracking, "
            "no validated safety predictions."
        )
    }


if st.session_state.result is None:
    run_analysis()


result = st.session_state.result

summary = result["summary"]

df = pd.DataFrame(result["reports"])

ml_results = st.session_state.ml_results


# MAIN HEADER

st.title("🚨 CrowdPulse AI Pro")

st.caption(
    "LLM-Powered Multi-Agent Crowd "
    "Monitoring Simulation"
)

st.info(
    "All crowd counts are simulated. "
    "This is not a validated emergency "
    "management system."
)

st.caption(
    f"Current analysis threshold: "
    f"{st.session_state.analysis_limit}"
)

if safe_limit != st.session_state.analysis_limit:

    st.warning(
        "Settings changed. Run a new analysis "
        "from the Dashboard to apply them."
    )


# 1. DASHBOARD

if page == "🏠 Dashboard":

    st.header("Intelligent Monitoring Dashboard")

    scenario = st.selectbox(
        "Select simulation scenario",
        [
            "Manual Simulation",
            "Normal Conditions",
            "Moderate Occupancy",
            "Elevated Occupancy",
            "Threshold Exceeded"
        ]
    )

    scenarios = {
        "Normal Conditions": [25, 35, 40, 30],
        "Moderate Occupancy": [65, 70, 75, 60],
        "Elevated Occupancy": [85, 90, 95, 80],
        "Threshold Exceeded": [110, 130, 120, 105]
    }

    c1, c2, c3 = st.columns(3)

    if c1.button("Apply Scenario"):

        if scenario in scenarios:

            st.session_state.previous_counts = (
                st.session_state.counts.copy()
            )

            st.session_state.counts = [
                min(300, int(v * safe_limit / 100))
                for v in scenarios[scenario]
            ]

            run_analysis()
            st.rerun()

    if c2.button("Random Simulation"):

        st.session_state.previous_counts = (
            st.session_state.counts.copy()
        )

        st.session_state.counts = (
            np.random.randint(10, 180, 4).tolist()
        )

        run_analysis()
        st.rerun()

    if c3.button("Reset Simulation"):

        st.session_state.previous_counts = (
            st.session_state.counts.copy()
        )

        st.session_state.counts = DEFAULT_COUNTS.copy()

        run_analysis()
        st.rerun()

    st.subheader("Manual Crowd Controls")

    cols = st.columns(4)

    new_counts = []

    for i, zone in enumerate(ZONES):

        with cols[i]:

            count = st.slider(
                zone,
                0, 300,
                int(st.session_state.counts[i])
            )

            new_counts.append(count)

    if st.button(
        "🚀 Run Intelligent Analysis",
        type="primary",
        use_container_width=True
    ):

        st.session_state.previous_counts = (
            st.session_state.counts.copy()
        )

        st.session_state.counts = new_counts

        run_analysis()

        st.rerun()

    st.divider()

    a, b, c, d = st.columns(4)

    a.metric(
        "Total Crowd",
        summary["total_crowd"]
    )

    b.metric("Monitoring Zones", 4)

    c.metric(
        "Critical Zones",
        summary["critical_zones"]
    )

    d.metric(
        "Overall Risk",
        summary["overall_risk"]
    )

    if summary["overall_risk"] == "CRITICAL":

        st.error(
            "Simulation threshold exceeded. "
            "Human review required."
        )

    elif summary["overall_risk"] == "HIGH":

        st.warning("Elevated simulated occupancy.")

    else:

        st.info(result["recommendation"])

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            df,
            x="Zone",
            y=["Crowd Count", "Safe Limit"],
            barmode="group",
            title="Simulated Occupancy Comparison",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        risk_counts = (
            df["Risk Level"]
            .value_counts()
            .reset_index()
        )

        risk_counts.columns = ["Risk", "Zones"]

        fig = px.pie(
            risk_counts,
            names="Risk",
            values="Zones",
            hole=0.55,
            title="Risk Distribution",
            template="plotly_dark",
            color="Risk",
            color_discrete_map={
                "LOW": "#22c55e",
                "MODERATE": "#eab308",
                "HIGH": "#f97316",
                "CRITICAL": "#ef4444"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("Zone Monitoring Report")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    if st.button("💾 Save Simulation"):

        record_id = save_simulation(
            result,
            ml_results
        )

        st.success(
            f"Simulation saved. Record ID: {record_id}"
        )


# 2. MULTI-AGENT SYSTEM

elif page == "🤖 Multi-Agent System":

    st.header("Multi-Agent Intelligence")

    a, b, c = st.columns(3)

    a.metric("Zone Agents", 4)

    b.metric("Core Agent Roles", 7)

    c.metric(
        "Communication Messages",
        len(result["messages"])
    )

    st.subheader("Agent Architecture")

    st.graphviz_chart("""
        digraph CrowdPulse {

            rankdir=TB;

            node [
                shape=box,
                style=filled,
                fillcolor="#1e293b",
                fontcolor=white,
                color="#38bdf8"
            ];

            Zone1 [label="Zone Agent 1"];
            Zone2 [label="Zone Agent 2"];
            Zone3 [label="Zone Agent 3"];
            Zone4 [label="Zone Agent 4"];

            Coordinator;
            RiskAgent;
            RecommendationAgent;
            PredictionAgent;
            AnomalyAgent;
            LLMAdvisoryAgent;
            Dashboard;

            Zone1 -> Coordinator;
            Zone2 -> Coordinator;
            Zone3 -> Coordinator;
            Zone4 -> Coordinator;

            Coordinator -> RiskAgent;
            RiskAgent -> Coordinator;

            Coordinator -> RecommendationAgent;

            PredictionAgent -> Dashboard;
            AnomalyAgent -> Dashboard;

            Coordinator -> Dashboard;

            Dashboard -> LLMAdvisoryAgent;
        }
    """)

    st.subheader("Agent Communication Log")

    for message in result["messages"]:

        with st.container(border=True):

            st.write(
                f"🤖 **{message['sender']}**"
                f" → {message['receiver']}"
            )

            st.caption(message["message"])

    st.subheader("Rule-Based Recommendation")

    st.info(result["recommendation"])


# 3. MACHINE LEARNING PREDICTIONS

elif page == "📈 ML Predictions":

    st.header("Predictive Analytics")

    st.caption(
        "Algorithm: Linear Regression | "
        "Synthetic training data"
    )

    zone = st.selectbox(
        "Select monitoring zone",
        ZONES
    )

    data = ml_results[zone]

    prediction = data["prediction"]

    a, b, c = st.columns(3)

    a.metric(
        "Predicted Trend",
        prediction["trend"]
    )

    b.metric(
        "Validation MAE",
        prediction["mae"]
    )

    c.metric(
        "Training Samples",
        prediction["training_samples"]
    )

    history = data["history"] + [
        st.session_state.counts[ZONES.index(zone)]
    ]

    future = prediction["predictions"]

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=list(range(1, len(history) + 1)),
            y=history,
            mode="lines+markers",
            name="Simulated History"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=list(range(
                len(history),
                len(history) + len(future) + 1
            )),
            y=[history[-1]] + future,
            mode="lines+markers",
            name="ML Forecast",
            line=dict(dash="dash")
        )
    )

    fig.update_layout(
        template="plotly_dark",
        title="Crowd Forecast — Next Five Steps",
        xaxis_title="Simulation Step",
        yaxis_title="Crowd Count"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        pd.DataFrame({
            "Future Step": range(1, 6),
            "Predicted Count": future
        }),
        hide_index=True,
        use_container_width=True
    )

    st.info(
        "MAE measures prediction error on "
        "held-out synthetic observations. "
        "Real-world accuracy is not established."
    )


# 4. ANOMALY DETECTION

elif page == "🔍 Anomaly Detection":

    st.header("AI Anomaly Detection")

    st.caption(
        "Isolation Forest — Unsupervised Learning"
    )

    records = []

    for zone, data in ml_results.items():

        anomaly = data["anomaly"]

        records.append({
            "Zone": zone,
            "Anomaly Detected": anomaly["anomaly"],
            "Anomaly Score": anomaly["anomaly_score"],
            "Status": anomaly["status"]
        })

    anomaly_df = pd.DataFrame(records)

    st.metric(
        "Detected Anomalies",
        int(anomaly_df["Anomaly Detected"].sum())
    )

    st.dataframe(
        anomaly_df,
        hide_index=True,
        use_container_width=True
    )

    fig = px.bar(
        anomaly_df,
        x="Zone",
        y="Anomaly Score",
        color="Status",
        template="plotly_dark",
        title="Isolation Forest Scores"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.info(
        "A negative decision score indicates "
        "an unusual value relative to the "
        "synthetic training distribution."
    )


# 5. LLM ANALYSIS

elif page == "🧠 LLM Analysis":

    st.header("LLM Advisory Agent")

    st.write("Model: Qwen2.5 0.5B")

    st.write("Inference Engine: Ollama")

    st.write("Deployment: Local and offline")

    st.warning(
        "LLM explanations may contain mistakes. "
        "Calculated dashboard results are authoritative "
        "only within this simulation."
    )

    st.json(summary)

    if st.button(
        "🧠 Generate AI Explanation",
        type="primary"
    ):

        with st.spinner("Local LLM is generating..."):

            st.session_state.ai_report = (
                llm_engine.analyze(
                    get_llm_context(),
                    "Summarize only the supplied "
                    "simulation totals and risk label. "
                    "Do not claim real-world accuracy."
                )
            )

    if st.session_state.ai_report:

        report = st.session_state.ai_report

        st.caption(
            f"Mode: {report['mode']} | "
            f"Model: {report['model']}"
        )

        st.write(report["answer"])


# 6. AI CHATBOT

elif page == "💬 AI Chatbot":

    st.header("CrowdPulse AI Assistant")

    st.caption(
        "Local LLM assistant for educational "
        "simulation summaries"
    )

    st.info(
        "Select a question about the calculated "
        "simulation results."
    )

    question = st.selectbox(
        "Ask CrowdPulse AI",
        [
            "Explain the overall simulated risk.",
            "Summarize the total simulated crowd.",
            "Explain what critical zones mean.",
            "Explain the limitations of this simulation."
        ]
    )

    if st.button("Ask AI", type="primary"):

        with st.spinner("Thinking..."):

            response = llm_engine.analyze(
                get_llm_context(),
                question
            )

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response["answer"],
            "mode": response["mode"]
        })

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.write(message["content"])

            if "mode" in message:

                st.caption(message["mode"])

    if st.button("Clear Conversation"):

        st.session_state.chat_history = []

        st.rerun()


# 7. HISTORICAL ANALYTICS

elif page == "👤 Human-in-the-Loop":

    st.header("👤 Human-in-the-Loop Control Panel")

    st.caption(
        "Human Oversight | AI Review | Accountability"
    )

    st.info(
        "Review the simulated AI recommendation "
        "before accepting or rejecting it."
    )

    a, b, c = st.columns(3)

    a.metric(
        "Simulated Risk",
        summary["overall_risk"]
    )

    b.metric(
        "Review Status",
        st.session_state.review_status
    )

    c.metric(
        "Total Crowd",
        summary["total_crowd"]
    )

    st.subheader("Calculated Simulation Results")

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )

    st.subheader("System Recommendation")

    st.info(result["recommendation"])

    if st.session_state.ai_report:

        st.subheader("LLM Generated Explanation")

        st.warning(
            "AI-generated text may contain errors."
        )

        st.write(
            st.session_state.ai_report["answer"]
        )

    else:

        st.caption(
            "Generate an explanation from the "
            "LLM Analysis page if required."
        )

    st.divider()

    st.subheader("Human Decision")

    with st.form("human_review_form"):

        decision = st.radio(
            "Select your decision",
            [
                "Approved",
                "Rejected",
                "Needs Further Review"
            ],
            index=None
        )

        feedback = st.text_area(
            "Human Feedback",
            placeholder="Explain your decision...",
            max_chars=1000
        )

        submitted = st.form_submit_button(
            "Submit Human Decision",
            type="primary",
            use_container_width=True
        )

        if submitted:

            if decision is None:

                st.error("Please select a decision.")

            elif not feedback.strip():

                st.error("Please enter your feedback.")

            else:

                review_id = human_agent.submit_review(
                    result,
                    decision,
                    feedback.strip(),
                    st.session_state.ai_report
                )

                st.session_state.review_status = decision

                st.success(
                    f"Human decision saved. "
                    f"Review ID: {review_id}"
                )

                st.rerun()

    status = st.session_state.review_status

    if status == "Approved":

        st.success(
            "Human reviewer accepted the "
            "simulation recommendation."
        )

    elif status == "Rejected":

        st.error(
            "Human reviewer rejected the "
            "simulation recommendation."
        )

    elif status == "Needs Further Review":

        st.warning(
            "Additional human review requested."
        )

    else:

        st.warning("Awaiting human review.")

    st.caption(
        "Human approval does not change the "
        "calculated risk or authorize real-world actions."
    )

    st.divider()

    st.subheader("Human Review Analytics")

    stats = human_agent.get_statistics()

    a, b, c, d = st.columns(4)

    a.metric("Total Reviews", stats["total"])

    b.metric("Approved", stats["approved"])

    c.metric("Rejected", stats["rejected"])

    d.metric("Further Review", stats["needs_review"])

    reviews = human_agent.get_reviews()

    if not reviews.empty:

        fig = px.pie(
            names=[
                "Approved",
                "Rejected",
                "Needs Further Review"
            ],
            values=[
                stats["approved"],
                stats["rejected"],
                stats["needs_review"]
            ],
            hole=0.5,
            title="Human Decision Distribution",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Human Decision History")

        st.dataframe(
            reviews,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Download Human Review Report",
            data=reviews.to_csv(index=False),
            file_name="human_review_report.csv",
            mime="text/csv"
        )

    else:

        st.info("No human reviews recorded yet.")



elif page == "📊 Historical Analytics":

    st.header("Historical Analytics")

    analytics = get_analytics()

    history = get_history()

    a, b, c, d = st.columns(4)

    a.metric(
        "Saved Simulations",
        analytics["total_simulations"]
    )

    b.metric(
        "Average Crowd",
        analytics["average_crowd"]
    )

    c.metric(
        "Critical Simulations",
        analytics["critical_events"]
    )

    d.metric(
        "Maximum Crowd",
        analytics["maximum_crowd"]
    )

    if history.empty:

        st.info(
            "Save a simulation from the Dashboard "
            "to view historical analytics."
        )

    else:

        fig = px.line(
            history.sort_values("id"),
            x="id",
            y="total_crowd",
            markers=True,
            template="plotly_dark",
            title="Saved Simulation History"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            history,
            hide_index=True,
            use_container_width=True
        )


# 8. REPORT DOWNLOADS

elif page == "📥 Download Reports":

    st.header("Simulation Reports")

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        "Download Zone Report",
        data=df.to_csv(index=False),
        file_name="crowdpulse_zone_report.csv",
        mime="text/csv"
    )

    history = get_history()

    st.download_button(
        "Download Historical Report",
        data=history.to_csv(index=False),
        file_name="crowdpulse_history.csv",
        mime="text/csv"
    )


# 9. ABOUT PROJECT

elif page == "ℹ️ About Project":

    st.header("About CrowdPulse AI Pro")

    st.markdown("""
    ### Project Objective

    To demonstrate intelligent crowd monitoring
    using cooperating software agents, machine
    learning and a local Large Language Model.

    ### Technologies Used

    - Python
    - Streamlit
    - Multi-Agent Architecture
    - Linear Regression
    - Isolation Forest
    - Scikit-learn
    - Qwen2.5 Large Language Model
    - Ollama
    - REST API
    - SQLite
    - Plotly
    - NumPy and Pandas

    ### Intelligent Agent Roles

    - Four independent Zone Agents
    - Central Coordinator Agent
    - Risk Assessment Agent
    - Recommendation Agent
    - Prediction Agent
    - Anomaly Detection Agent
    - LLM Advisory Agent

    ### Limitations

    The current version uses synthetic data.
    Real-time camera monitoring is not implemented.
    The system is an educational prototype and
    is not validated for emergency management.
    """)


# FOOTER

st.divider()

st.caption(
    "CrowdPulse AI Pro v2.0 | "
    "Multi-Agent Intelligence + ML + Local LLM"
)
