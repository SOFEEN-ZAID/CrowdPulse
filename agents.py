
from dataclasses import dataclass


@dataclass
class AgentMessage:
    sender: str
    receiver: str
    message: str


class ZoneAgent:

    def __init__(self, name, capacity):
        self.name = name
        self.capacity = capacity

    def analyze(self, count, previous_count):

        occupancy = round(
            count / self.capacity * 100, 2
        )

        growth = count - previous_count

        if occupancy >= 100:
            risk = "CRITICAL"
        elif occupancy >= 85:
            risk = "HIGH"
        elif occupancy >= 60:
            risk = "MODERATE"
        else:
            risk = "LOW"

        return {
            "Zone": self.name,
            "Crowd Count": count,
            "Safe Limit": self.capacity,
            "Occupancy (%)": occupancy,
            "Crowd Change": growth,
            "Risk Level": risk
        }


class RiskAssessmentAgent:

    def analyze(self, reports):

        critical = sum(
            r["Risk Level"] == "CRITICAL"
            for r in reports
        )

        high = sum(
            r["Risk Level"] == "HIGH"
            for r in reports
        )

        if critical:
            status = "CRITICAL"
        elif high:
            status = "HIGH"
        elif any(
            r["Risk Level"] == "MODERATE"
            for r in reports
        ):
            status = "MODERATE"
        else:
            status = "LOW"

        return {
            "overall_risk": status,
            "critical_zones": critical,
            "high_risk_zones": high,
            "total_crowd": sum(
                r["Crowd Count"] for r in reports
            )
        }


class RecommendationAgent:

    def analyze(self, risk_summary):

        risk = risk_summary["overall_risk"]

        recommendations = {
            "CRITICAL": (
                "Simulation threshold exceeded. "
                "Flag the result for human review."
            ),
            "HIGH": (
                "Elevated simulated occupancy. "
                "Review monitoring data."
            ),
            "MODERATE": (
                "Continue monitoring simulated trends."
            ),
            "LOW": (
                "All simulated indicators are normal."
            )
        }

        return recommendations[risk]


class CoordinatorAgent:

    def __init__(self, zone_agents):

        self.zone_agents = zone_agents
        self.risk_agent = RiskAssessmentAgent()
        self.recommendation_agent = RecommendationAgent()
        self.messages = []

    def run(self, counts, previous_counts):

        if not (
            len(counts)
            == len(previous_counts)
            == len(self.zone_agents)
        ):
            raise ValueError("Zone data length mismatch")

        self.messages = []
        reports = []

        for agent, count, previous in zip(
            self.zone_agents,
            counts,
            previous_counts
        ):

            report = agent.analyze(count, previous)
            reports.append(report)

            self.messages.append(
                AgentMessage(
                    sender=agent.name + " Agent",
                    receiver="Coordinator Agent",
                    message=(
                        f"Occupancy: "
                        f"{report['Occupancy (%)']}% | "
                        f"Risk: {report['Risk Level']}"
                    )
                )
            )

        summary = self.risk_agent.analyze(reports)

        self.messages.append(
            AgentMessage(
                sender="Risk Assessment Agent",
                receiver="Coordinator Agent",
                message=(
                    "Overall risk: "
                    + summary["overall_risk"]
                )
            )
        )

        recommendation = (
            self.recommendation_agent.analyze(summary)
        )

        self.messages.append(
            AgentMessage(
                sender="Recommendation Agent",
                receiver="Coordinator Agent",
                message=recommendation
            )
        )

        return {
            "reports": reports,
            "summary": summary,
            "recommendation": recommendation,
            "messages": [
                vars(message)
                for message in self.messages
            ]
        }


if __name__ == "__main__":

    zones = [
        ZoneAgent("Main Gate", 100),
        ZoneAgent("Food Court", 100),
        ZoneAgent("Stage Area", 100),
        ZoneAgent("Parking Area", 100)
    ]

    coordinator = CoordinatorAgent(zones)

    result = coordinator.run(
        counts=[45, 125, 80, 110],
        previous_counts=[40, 90, 70, 95]
    )

    print("MULTI-AGENT SYSTEM: OK")
    print(result["summary"])

    print("\nAGENT COMMUNICATION:")

    for message in result["messages"]:
        print(
            message["sender"],
            "->",
            message["receiver"],
            ":",
            message["message"]
        )
