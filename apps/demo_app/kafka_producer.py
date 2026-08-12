import json
import logging


logger = logging.getLogger("kafka_mock")

class MockKafkaProducer:
    """
    A mock Kafka producer that records events in-memory.
    Used for automated integration testing of event-driven code.
    """
    def __init__(self):
        self.events = []

    def send(self, topic: str, key: str, value: dict):
        event = {
            "topic": topic,
            "key": key,
            "value": value
        }
        self.events.append(event)
        logger.info(f"[Kafka Sim] Sent to topic '{topic}' with key '{key}': {json.dumps(value)}")

    def clear(self):
        self.events.clear()

    def get_events_by_topic(self, topic: str):
        return [e for e in self.events if e["topic"] == topic]

# Shared instance for runtime
producer = MockKafkaProducer()
