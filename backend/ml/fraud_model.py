from dataclasses import dataclass
from typing import Any

import structlog

logger = structlog.get_logger()


@dataclass
class FraudDecision:
    score: float
    severity: str
    action: str


class FraudModelService:
    def __init__(self) -> None:
        self._model = None
        self._autoencoder = None
        self._trained = False

    def _get_model(self):
        if self._model is None:
            try:
                from sklearn.ensemble import IsolationForest  # type: ignore

                self._model = IsolationForest(n_estimators=100, contamination=0.05, random_state=42)
            except ImportError:
                logger.warning("sklearn_unavailable", msg="Fraud model running in stub mode")
                self._model = None
        return self._model

    def _get_autoencoder(self):
        if self._autoencoder is None:
            try:
                from tensorflow.keras import Sequential  # type: ignore
                from tensorflow.keras.layers import Dense, Input  # type: ignore

                model = Sequential(
                    [
                        Input(shape=(8,)),
                        Dense(16, activation="relu"),
                        Dense(8, activation="relu"),
                        Dense(16, activation="relu"),
                        Dense(8, activation="linear"),
                    ]
                )
                model.compile(optimizer="adam", loss="mse")
                self._autoencoder = model
            except ImportError:
                logger.warning("tensorflow_unavailable", msg="Autoencoder running in stub mode")
                self._autoencoder = None
        return self._autoencoder

    def train(self) -> None:
        model = self._get_model()
        autoencoder = self._get_autoencoder()
        if model is None:
            self._trained = True
            return
        try:
            import numpy as np  # type: ignore

            feature_matrix = np.random.normal(0.5, 0.1, size=(500, 8))
            model.fit(feature_matrix)
            if autoencoder is not None:
                autoencoder.fit(feature_matrix, feature_matrix, epochs=10, batch_size=32, verbose=0)
        except Exception as exc:
            logger.warning("fraud_model_train_failed", error=str(exc))
        self._trained = True

    def score_attempt(self, features: list[float]) -> FraudDecision:
        if not self._trained:
            self.train()

        model = self._get_model()
        autoencoder = self._get_autoencoder()

        # Stub mode: simple rule-based scoring
        if model is None:
            failed = features[6] if len(features) > 6 else 0
            ip_score = features[7] if len(features) > 7 else 0.9
            combined = -failed * 0.1 + (ip_score - 0.5) * 0.2
        else:
            try:
                import numpy as np  # type: ignore

                vector = np.array(features, dtype=float).reshape(1, -1)
                combined = float(model.decision_function(vector)[0])
                if autoencoder is not None:
                    reconstructed = autoencoder.predict(vector, verbose=0)
                    reconstruction_error = float(np.mean((vector - reconstructed) ** 2))
                    combined -= reconstruction_error
            except Exception as exc:
                logger.warning("fraud_score_failed", error=str(exc))
                combined = 0.0

        if combined < -0.40:
            return FraudDecision(combined, "critical", "blocked")
        if combined < -0.15:
            return FraudDecision(combined, "high", "flagged_for_review")
        if combined < 0.0:
            return FraudDecision(combined, "medium", "warned")
        return FraudDecision(combined, "low", "none")

    @staticmethod
    def build_features(payload: dict[str, Any]) -> list[float]:
        return [
            float(payload.get("time_of_day", 0.0)),
            float(payload.get("request_interval_ms", 0.0)),
            float(payload.get("typing_speed_otp", 0.0)),
            float(payload.get("face_confidence_score", 0.0)),
            float(payload.get("geolocation_change", 0.0)),
            float(payload.get("device_fingerprint_hash", 0.0) % 1000) / 1000,
            float(payload.get("failed_attempts_count", 0.0)),
            float(payload.get("ip_reputation_score", 0.9)),
        ]


fraud_model_service = FraudModelService()
