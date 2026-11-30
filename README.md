
# 🚨 CrowdPulse AI Pro v2.0

### LLM-Powered Multi-Agent Crowd Monitoring System with Human-in-the-Loop

## 📌 Project Overview

CrowdPulse AI Pro is an intelligent crowd monitoring
simulation that combines Multi-Agent Systems,
Machine Learning, Large Language Models and
Human-in-the-Loop decision review.

The system analyzes simulated crowd occupancy,
identifies threshold exceedances, forecasts crowd
trends and generates AI-powered explanations.

## 🚀 Key Features

- Multi-Agent Architecture
- Agent-to-Agent Communication
- Automated Risk Classification
- Machine Learning Crowd Forecasting
- Isolation Forest Anomaly Detection
- Local LLM Integration using Qwen2.5
- Offline AI Inference using Ollama
- AI Advisory Chatbot
- Human-in-the-Loop Decision Review
- Human Approval and Rejection
- Human Feedback Collection
- SQLite Database Integration
- Historical Analytics
- Interactive Plotly Visualizations
- CSV Report Generation
- 10 Interactive Dashboard Pages

## 🧠 Intelligent Agents

| Agent | Responsibility |
|---|---|
| Zone Agents (4) | Monitor simulated occupancy |
| Coordinator Agent | Coordinate agent results |
| Risk Assessment Agent | Classify simulated risk |
| Recommendation Agent | Generate rule-based recommendations |
| Prediction Agent | Forecast crowd counts |
| Anomaly Detection Agent | Identify unusual counts |
| LLM Advisory Agent | Explain simulation results |

## 👤 Human-in-the-Loop

Human reviewers can inspect system recommendations
and select one of the following decisions:

- Approved
- Rejected
- Needs Further Review

Human feedback and decisions are stored in SQLite
for accountability and historical analysis.

Human decisions do not override calculated risk
levels or authorize real-world actions.

## 🛠️ Technology Stack

- Python
- Streamlit
- Scikit-learn
- Linear Regression
- Isolation Forest
- Qwen2.5 0.5B
- Ollama
- REST API
- SQLite
- Plotly
- Pandas
- NumPy
- Graphviz

## 📂 Project Structure

    CrowdPulse/
    ├── app.py
    ├── agents.py
    ├── ml_engine.py
    ├── llm_engine.py
    ├── human_loop.py
    ├── database.py
    ├── requirements.txt
    ├── start_crowdpulse.bat
    ├── .streamlit/
    │   └── config.toml
    ├── .gitignore
    └── README.md

## ⚙️ Installation

Install Python and Ollama before running the project.

Create a virtual environment:

    python -m venv venv

Activate the environment on Windows:

    venv\Scripts\activate

Install dependencies:

    pip install -r requirements.txt

Download the local LLM:

    ollama pull qwen2.5:0.5b

Start Ollama if it is not already running:

    ollama serve

In another terminal, run:

    python -m streamlit run app.py --server.address 127.0.0.1

Open:

    http://127.0.0.1:8501

## 📊 Machine Learning Algorithms

### Linear Regression

Forecasts future simulated crowd counts using
synthetic historical observations.

### Isolation Forest

Identifies unusual crowd counts relative to
the synthetic training distribution.

## 🔒 Responsible AI

- Human oversight
- Explainable rule-based risk classification
- Local LLM inference
- Human decision records
- Separation of LLM explanations and risk calculations

## ⚠️ Limitations

- Uses synthetic crowd data.
- No real-time camera monitoring.
- Real-world prediction accuracy is not established.
- LLM explanations may contain inaccuracies.
- Human feedback does not automatically retrain models.
- Educational prototype, not an emergency management system.

## 🔮 Future Scope

- Computer vision-based crowd counting
- Evaluation using annotated crowd datasets
- Improved forecasting models
- Structured human feedback evaluation
- Improved LLM grounding

## 👨‍💻 Developer

Sofeen Zaid

AI and Machine Learning Student

GitHub: https://github.com/SOFEEN-ZAID
