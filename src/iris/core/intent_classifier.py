
import logging
import re

logger = logging.getLogger(__name__)


class IntentClassifier:

    def __init__(self):

        self.intent_patterns = {
            "memory": [
                r"\bremember\b",
                r"\brecall\b",
                r"\bforget\b",
                r"\bwhat do you remember\b",
                r"\bwhat do you know about\b",
                r"\bdo you remember\b",
                r"\bsave this\b",
                r"\bwhat is my\b",
                r"\bwhat's my\b"
            ],

            "task": [
                r"\badd task\b",
                r"\bcreate task\b",
                r"\bshow tasks\b",
                r"\blist tasks\b",
                r"\bmy tasks\b",
                r"\bcomplete task\b",
                r"\bdelete task\b"
            ],

            "system": [
                r"\bcpu usage\b",
                r"\bprocessor usage\b",
                r"\bram usage\b",
                r"\bmemory usage\b",
                r"\bdisk usage\b",
                r"\bcheck storage\b",
                r"\bsystem information\b",
                r"\boperating system\b",
                r"\bsystem uptime\b",
                r"\bcheck uptime\b"
            ],

            "research": [
                r"\bresearch\b",
                r"\binvestigate\b",
                r"\blatest developments\b",
                r"\brecent developments\b",
                r"\bcompare\b",
                r"\bmarket analysis\b",
                r"\btechnical analysis\b"
            ]
        }

        logger.info("Intent Classifier initialized.")

    def classify(self, user_input: str) -> str:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        text = user_input.lower().strip()

        for intent, patterns in self.intent_patterns.items():

            for pattern in patterns:

                if re.search(pattern, text):
                    logger.info("Detected intent: %s", intent)
                    return intent

        logger.info("Detected intent: conversation")

        return "conversation"
