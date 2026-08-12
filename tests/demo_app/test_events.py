import pytest
from httpx import AsyncClient

from apps.demo_app.kafka_producer import MockKafkaProducer


@pytest.mark.kafka
async def test_user_signup_publishes_event(client: AsyncClient, mock_kafka: MockKafkaProducer):
    # Verify starting state is empty
    assert len(mock_kafka.events) == 0

    # Register user via API endpoint (triggers kafka event publish)
    payload = {
        "email": "kafka_test_user@example.com",
        "password": "password123",
        "full_name": "Kafka Event Tester"
    }
    response = await client.post("/api/register", json=payload)
    assert response.status_code == 200

    # Verify event was emitted
    assert len(mock_kafka.events) == 1
    event = mock_kafka.events[0]

    # Assert topic and key properties
    assert event["topic"] == "user-signup"
    assert event["key"] == "kafka_test_user@example.com"

    # Assert payload details
    val = event["value"]
    assert val["email"] == "kafka_test_user@example.com"
    assert val["full_name"] == "Kafka Event Tester"
    assert "user_id" in val
    assert "registered_at" in val

    # Assert helper getter works
    events_list = mock_kafka.get_events_by_topic("user-signup")
    assert len(events_list) == 1
    assert events_list[0]["key"] == "kafka_test_user@example.com"
