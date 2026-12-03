import pytest
from unittest.mock import patch, MagicMock
from flask import json
from SeniorDesignMain import app  # Ensure your main file is named SeniorDesignMain.py

@pytest.fixture
def client():
    """Sets up a test client for the Flask app."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

class TestCoreRoutes:
    def test_home_page(self, client):
        """Test that the home page loads successfully."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"AI Chatbot" in response.data  # Checks if title is in HTML

class TestAPIValidation:
    def test_chat_invalid_json(self, client):
        """Test that the API rejects non-JSON payloads."""
        response = client.post("/chat", data="Not a JSON string")
        assert response.status_code == 400
        assert b"Invalid JSON request" in response.data

    def test_chat_invalid_messages_format(self, client):
        """Test that the API validates the message schema."""
        payload = {"messages": [{"role": "alien", "content": "Hello"}]}
        response = client.post("/chat", json=payload)
        assert response.status_code == 400
        assert b"Invalid messages" in response.data

class TestModelIntegration:
    @patch("SeniorDesignMain.client.chat.completions.create")
    def test_chat_successful_response_gpt_model(self, mock_create, client):
        """Test a successful chat completion by mocking the Groq API for GPT-OSS 120B."""
        # Set up the mock to return a fake Groq response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "This is a mocked AI response."
        mock_create.return_value = mock_response

        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [
                {"role": "system", "content": "You are helpful."},
                {"role": "user", "content": "Create an assignment."}
            ]
        }

        response = client.post("/chat", json=payload)
        data = json.loads(response.data)

        assert response.status_code == 200
        assert data["reply"] == "This is a mocked AI response."
        
        # Verify Groq was called with the correct parameters
        mock_create.assert_called_once_with(
            model="openai/gpt-oss-120b",
            messages=payload["messages"],
            temperature=1,
            max_completion_tokens=2048,
            top_p=1,
            reasoning_effort="medium",
            stream=False
        )

    @patch("SeniorDesignMain.client.chat.completions.create")
    def test_chat_successful_response_standard_model(self, mock_create, client):
        """Test a successful chat completion using a standard model like Qwen."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "This is a standard model response."
        mock_create.return_value = mock_response

        payload = {
            "model": "qwen/qwen3.8-27b",
            "messages": [
                {"role": "system", "content": "You are helpful."},
                {"role": "user", "content": "Create an assignment."}
            ]
        }

        response = client.post("/chat", json=payload)
        data = json.loads(response.data)

        assert response.status_code == 200
        assert data["reply"] == "This is a standard model response."
        
        # Verify Groq was called with standard parameters (max_tokens instead of max_completion_tokens)
        mock_create.assert_called_once_with(
            model="qwen/qwen3.8-27b",
            messages=payload["messages"],
            temperature=0.7,
            max_tokens=2048,
            top_p=1,
            stream=False
        )
