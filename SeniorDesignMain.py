
from flask import Flask, request, jsonify, render_template
from groq import Groq
from pathlib import Path
from agentManager import AgentManager

# Initialize Flask
app = Flask(__name__)
agent_manager = AgentManager()
# Read API key
project_folder = Path(__file__).resolve().parent

with open(project_folder / "APIKey.txt", "r") as file:
    api_key = file.read().strip()

# Initialize Groq client
client = Groq(api_key=api_key)

# Home page
@app.route("/")
def home():
    return render_template("index.html")


#create an agent
@app.route("/agents", methods = ["POST"])
def create_agent():
    data = request.get_json(silent = True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400
    name = data.get("name", "")
    description = data.get("description", "")
    system_prompt = data.get("system_prompt", "")
    model = data.get("model", "openai/gpt-oss-120b")
    if not all(isinstance(value, str) for value in (name, description, system_prompt, model)):
        return jsonify({"error": "Invalid agent configuration"}), 400
    if not name.strip() or not system_prompt.strip():
        return jsonify({"error": "Agent name and system prompt are required"}), 400
    agent = agent_manager.create_agent(name, description, system_prompt, model)
    return jsonify(agent.to_dict()), 201
#retrieve all agents
@app.route("/agents", methods=["GET"])
def get_agents():
    return jsonify(agent_manager.get_all_agents())

#retrieve a specific agent
@app.route("/agents/<agent_id>", methods=["GET"])
def get_agent(agent_id):
    agent = agent_manager.get_agent(agent_id)
    if agent is None:
        return jsonify({"error": "Agent not found"}), 404
    return jsonify(agent.to_dict())

#modify an agent
@app.route("/agents/<agent_id>", methods=["PUT"])
def update_agent(agent_id):
    data = request.get_json(silent = True)
    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON request"}), 400
    for field in ("name", "description", "system_prompt", "model"):
        if field in data and not isinstance(data[field], str):
            return jsonify({"error": f"Invalid {field}"}), 400
    for field in ("name", "system_prompt"):
        if field in data and not data[field].strip():
            return jsonify({"error": f"{field} cannot be empty"}), 400
    agent = agent_manager.update_agent(agent_id, name = data.get("name"), description = data.get("description"), system_prompt = data.get("system_prompt"), model = data.get("model"))
    if agent is None:
        return jsonify({"error": "Agent not found"}), 404
    return jsonify(agent.to_dict()) 

#delete agent
@app.route("/agents/<agent_id>", methods = ["DELETE"])
def delete_agent(agent_id):
    if not agent_manager.delete_agent(agent_id):
        return jsonify({"error": "Agent not found"}), 404
    return jsonify({"message": "Agent deleted successfully"})

# Chat endpoint
@app.route("/chat", methods=["POST"])
def chat():

    # Receive conversation history from JavaScript
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    messages = data.get("messages")
    
    # Retrieve the model from the frontend payload, default to gpt-oss-120b
    model = data.get("model", "openai/gpt-oss-120b")

    if (
        not isinstance(messages, list)
        or not messages
        or any(
            not isinstance(message, dict)
            or message.get("role") not in
                ("system", "user", "assistant")
            or not isinstance(message.get("content"), str)
            for message in messages
        )
        or messages[-1]["role"] != "user"
    ):
        return jsonify({"error": "Invalid messages"}), 400



    try:
        # Determine parameters based on model type
        if model == "openai/gpt-oss-120b":
            # Reasoning model parameters
            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=1,
                max_completion_tokens=2048,
                top_p=1,
                reasoning_effort="medium",
                stream=False
            )
        else:
            # Standard model parameters (for Qwen and others)
            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7, # Standard models can use lower temperatures
                max_tokens=2048, # Standard models use max_tokens
                top_p=1,
                stream=False
            )

        # Extract AI response
        ai_response = completion.choices[0].message.content

        if not ai_response:
            return jsonify({"error": "Empty AI response"}), 502

        # Send response back to JavaScript
        return jsonify({
            "reply": ai_response
        })

    except Exception:
        app.logger.exception("Groq request failed")
        return jsonify({
            "error": "Unable to generate a response"
        }), 502


# Start Flask server
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
