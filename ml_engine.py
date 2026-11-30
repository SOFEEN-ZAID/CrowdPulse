
import numpy as np

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import IsolationForest
from sklearn.metrics import mean_absolute_error


class PredictionAgent:

    def predict(self, history, future_steps=5):

        history = np.asarray(history, dtype=float)

        if len(history) < 5:
            raise ValueError(
                "At least five observations are required."
            )

        X = np.arange(len(history)).reshape(-1, 1)
        y = history

        # Chronological validation split
        split = int(len(history) * 0.8)

        validation_model = LinearRegression()

        validation_model.fit(
            X[:split], y[:split]
        )

        validation_predictions = (
            validation_model.predict(X[split:])
        )

        mae = mean_absolute_error(
            y[split:], validation_predictions
        )

        # Train final forecasting model
        model = LinearRegression()
        model.fit(X, y)

        future_X = np.arange(
            len(history),
            len(history) + future_steps
        ).reshape(-1, 1)

        predictions = model.predict(future_X)

        predictions = np.maximum(
            predictions, 0
        )

        slope = float(model.coef_[0])

        if slope > 0.5:
            trend = "Increasing"
        elif slope < -0.5:
            trend = "Decreasing"
        else:
            trend = "Stable"

        return {
            "algorithm": "Linear Regression",
            "predictions": [
                int(round(value))
                for value in predictions
            ],
            "trend": trend,
            "mae": round(float(mae), 2),
            "training_samples": len(history)
        }


class AnomalyDetectionAgent:

    def detect(self, history, current_count):

        history = np.asarray(
            history, dtype=float
        ).reshape(-1, 1)

        if len(history) < 10:
            raise ValueError(
                "At least ten observations are required."
            )

        model = IsolationForest(
            n_estimators=100,
            contamination=0.05,
            random_state=42
        )

        model.fit(history)

        current = np.array(
            [[current_count]]
        )

        prediction = model.predict(current)[0]

        score = model.decision_function(
            current
        )[0]

        return {
            "algorithm": "Isolation Forest",
            "anomaly": bool(prediction == -1),
            "anomaly_score": round(float(score), 4),
            "status": (
                "Unusual pattern"
                if prediction == -1
                else "Normal pattern"
            )
        }


def generate_history(
    base_count=50,
    samples=30,
    seed=42
):

    rng = np.random.default_rng(seed)

    trend = np.linspace(
        0, 10, samples
    )

    noise = rng.normal(
        0, 4, samples
    )

    history = base_count + trend + noise

    return np.maximum(
        history, 0
    ).astype(int).tolist()


class MLCoordinator:

    def __init__(self):

        self.prediction_agent = PredictionAgent()

        self.anomaly_agent = (
            AnomalyDetectionAgent()
        )

    def analyze(self, history, current_count):

        prediction = self.prediction_agent.predict(
            history + [current_count]
        )

        anomaly = self.anomaly_agent.detect(
            history,
            current_count
        )

        return {
            "prediction": prediction,
            "anomaly": anomaly,
            "data_source": "Synthetic simulation"
        }


if __name__ == "__main__":

    history = generate_history(
        base_count=50,
        samples=30
    )

    coordinator = MLCoordinator()

    result = coordinator.analyze(
        history,
        current_count=75
    )

    print("MACHINE LEARNING ENGINE: OK")

    print("\nPrediction Agent:")
    print(result["prediction"])

    print("\nAnomaly Detection Agent:")
    print(result["anomaly"])

    print("\nData Source:")
    print(result["data_source"])

