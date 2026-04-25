import structlog

logger = structlog.get_logger()


class SentimentFilterService:
    def __init__(self) -> None:
        self._classifier = None

    def _get_classifier(self):
        if self._classifier is None:
            try:
                from transformers import pipeline  # type: ignore

                self._classifier = pipeline(
                    "sentiment-analysis",
                    model="distilbert-base-uncased-finetuned-sst-2-english",
                )
            except Exception as exc:
                logger.warning("sentiment_model_unavailable", error=str(exc), msg="Using stub sentiment filter")
                self._classifier = "stub"
        return self._classifier

    def is_allowed_question(self, text: str) -> tuple[bool, str, float]:
        clf = self._get_classifier()
        if clf == "stub" or clf is None:
            # Basic keyword blocklist as stub fallback
            blocked_words = {"spam", "hate", "abuse", "offensive", "nsfw"}
            lower = text.lower()
            flagged = any(w in lower for w in blocked_words)
            return not flagged, "NEGATIVE" if flagged else "POSITIVE", 0.99 if flagged else 0.5

        try:
            result = clf(text[:512])[0]
            label = result["label"]
            score = float(result["score"])
            allowed = not (label == "NEGATIVE" and score > 0.92)
            return allowed, label, score
        except Exception as exc:
            logger.warning("sentiment_filter_failed", error=str(exc))
            return True, "POSITIVE", 0.5


sentiment_filter_service = SentimentFilterService()
