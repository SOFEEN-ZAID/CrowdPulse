
import requests
import json


class LLMAdvisoryAgent:

    def __init__(self):

        self.model = "qwen2.5:0.5b"

        self.url = (
            "http://127.0.0.1:11434/api/generate"
        )

    def analyze(self, data, question=None):

        if not question:
            question = (
                "Explain the crowd simulation "
                "results in simple words."
            )

        prompt = f"""
You are CrowdPulse AI, an educational
crowd monitoring advisory assistant.

Simulation data:
{json.dumps(data, indent=2, default=str)}

Question:
{question[:1000]}

Explain the supplied data accurately.

Include:
- Overall simulated risk
- Crowd monitoring results
- Prediction and anomaly results if available
- A short conclusion

Use simple English.
Do not invent numbers.
Do not change calculated risk levels.
Do not provide operational crowd routing,
security weaknesses or evacuation plans.
Explain that this is an educational simulation.
"""

        try:

            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2,
                        "num_predict": 350,
                        "num_ctx": 4096
                    }
                },
                timeout=120
            )

            response.raise_for_status()

            result = response.json()

            answer = result.get(
                "response", ""
            ).strip()

            if not answer:
                return self.fallback(
                    data, "Empty model response"
                )

            return {
                "answer": answer,
                "mode": "Local LLM",
                "model": self.model
            }

        except Exception as error:

            return self.fallback(
                data,
                type(error).__name__
            )

    def fallback(self, data, reason=""):

        summary = data.get("summary", {})

        risk = summary.get(
            "overall_risk", "Unknown"
        )

        total = summary.get(
            "total_crowd", 0
        )

        critical = summary.get(
            "critical_zones", 0
        )

        answer = f"""
### CrowdPulse Simulation Report

- Total simulated crowd: {total}
- Overall simulated risk: {risk}
- Critical zones: {critical}

This report uses deterministic rules.
The local LLM is currently unavailable.

Educational simulation only.
Results require human review.
"""

        return {
            "answer": answer,
            "mode": "Rule-based fallback",
            "model": "Offline rules",
            "reason": reason
        }


if __name__ == "__main__":

    agent = LLMAdvisoryAgent()

    sample_data = {
        "summary": {
            "overall_risk": "CRITICAL",
            "total_crowd": 360,
            "critical_zones": 2
        },
        "data_source": "Synthetic simulation"
    }

    result = agent.analyze(sample_data)

    print("CROWDPULSE AI ADVISORY AGENT")

    print("Mode:", result["mode"])

    print("Model:", result["model"])

    print("\nAI Response:\n")

    print(result["answer"])

    if "reason" in result:
        print("Reason:", result["reason"])
