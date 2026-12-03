from flask import Flask, request, jsonify, render_template, send_file
from groq import Groq
from pathlib import Path
from agentManager import AgentManager
import io
import json
import html
import zipfile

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

# Create an agent
@app.route("/agents", methods=["POST"])
def create_agent():
    data = request.get_json(silent=True)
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

# Retrieve all agents
@app.route("/agents", methods=["GET"])
def get_agents():
    return jsonify(agent_manager.get_all_agents())

# Retrieve a specific agent
@app.route("/agents/<agent_id>", methods=["GET"])
def get_agent(agent_id):
    agent = agent_manager.get_agent(agent_id)
    if agent is None:
        return jsonify({"error": "Agent not found"}), 404
    return jsonify(agent.to_dict())

# Modify an agent
@app.route("/agents/<agent_id>", methods=["PUT"])
def update_agent(agent_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON request"}), 400
    for field in ("name", "description", "system_prompt", "model"):
        if field in data and not isinstance(data[field], str):
            return jsonify({"error": f"Invalid {field}"}), 400
    for field in ("name", "system_prompt"):
        if field in data and not data[field].strip():
            return jsonify({"error": f"{field} cannot be empty"}), 400
    agent = agent_manager.update_agent(
        agent_id,
        name=data.get("name"),
        description=data.get("description"),
        system_prompt=data.get("system_prompt"),
        model=data.get("model")
    )
    if agent is None:
        return jsonify({"error": "Agent not found"}), 404
    return jsonify(agent.to_dict())

# Delete agent
@app.route("/agents/<agent_id>", methods=["DELETE"])
def delete_agent(agent_id):
    if not agent_manager.delete_agent(agent_id):
        return jsonify({"error": "Agent not found"}), 404
    return jsonify({"message": "Agent deleted successfully"})

def is_valid_content(content):
    if isinstance(content, str):
        return True
    if isinstance(content, list):
        return all(
            isinstance(item, dict) and item.get("type") in ("text", "image_url")
            for item in content
        )
    return False

def get_text_from_content(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        text_parts = []
        for part in content:
            if isinstance(part, dict) and part.get("type") == "text":
                text_parts.append(part.get("text", ""))
        return "\n".join(text_parts)
    return ""

# Chat endpoint
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    messages = data.get("messages")
    model = data.get("model", "openai/gpt-oss-120b")

    if (
        not isinstance(messages, list)
        or not messages
        or any(
            not isinstance(message, dict)
            or message.get("role") not in ("system", "user", "assistant")
            or not is_valid_content(message.get("content"))
            for message in messages
        )
        or messages[-1]["role"] != "user"
    ):
        return jsonify({"error": "Invalid messages"}), 400

    try:
        if model == "openai/gpt-oss-120b":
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
            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
                max_tokens=2048,
                top_p=1,
                stream=False
            )

        ai_response = completion.choices[0].message.content

        if not ai_response:
            return jsonify({
                "error": f"The selected AI model '{model}' failed to respond.",
                "failed_model": model,
                "model_unavailable": True
            }), 502

        return jsonify({
            "reply": ai_response
        })

    except Exception:
        app.logger.exception("Groq request failed")
        return jsonify({
            "error": f"The selected AI model '{model}' is currently unavailable or failed to respond.",
            "failed_model": model,
            "model_unavailable": True
        }), 502


# Format export generator helpers
def generate_txt_export(title, agent_name, messages):
    lines = [f"Title: {title}", f"Agent: {agent_name}", "=" * 40, ""]
    for msg in messages:
        role = msg.get("role", "")
        if role == "system":
            continue
        display_role = "User" if role == "user" else "Assistant"
        lines.append(f"{display_role}:")
        lines.append(get_text_from_content(msg.get("content")))
        lines.append("-" * 20)
    return io.BytesIO("\n".join(lines).encode("utf-8"))

def generate_md_export(title, agent_name, messages):
    lines = [f"# {title}", f"**Agent:** {agent_name}", "---", ""]
    for msg in messages:
        role = msg.get("role", "")
        if role == "system":
            continue
        display_role = "User" if role == "user" else "Assistant"
        lines.append(f"### {display_role}")
        lines.append(get_text_from_content(msg.get("content")))
        lines.append("")
    return io.BytesIO("\n".join(lines).encode("utf-8"))

def generate_json_export(title, agent_name, messages):
    data = {
        "title": title,
        "agent": agent_name,
        "messages": [m for m in messages if m.get("role") != "system"]
    }
    return io.BytesIO(json.dumps(data, indent=2).encode("utf-8"))

def generate_html_export(title, agent_name, messages):
    html_lines = [
        "<!DOCTYPE html>",
        "<html><head><meta charset='utf-8'><title>" + html.escape(title) + "</title>",
        "<style>",
        "body { font-family: system-ui, sans-serif; margin: 40px; background: #f9fafb; color: #1f2937; }",
        ".header { border-bottom: 2px solid #041E42; padding-bottom: 10px; margin-bottom: 20px; }",
        ".header h1 { margin: 0; color: #041E42; }",
        ".header p { margin: 5px 0 0 0; color: #4b5563; }",
        ".message { margin-bottom: 15px; padding: 12px 16px; border-radius: 8px; max-width: 80%; }",
        ".user { background: #e1f5fe; color: #041E42; margin-left: auto; }",
        ".assistant { background: #ffffff; border: 1px solid #e5e7eb; margin-right: auto; }",
        ".role { font-weight: bold; margin-bottom: 4px; font-size: 0.85em; text-transform: uppercase; color: #6b7280; }",
        ".content { white-space: pre-wrap; word-break: break-word; }",
        "</style></head><body>",
        "<div class='header'><h1>" + html.escape(title) + "</h1><p>Agent: " + html.escape(agent_name) + "</p></div>",
        "<div class='chat'>"
    ]
    for msg in messages:
        role = msg.get("role", "")
        if role == "system":
            continue
        display_role = "User" if role == "user" else "Assistant"
        css_class = "user" if role == "user" else "assistant"
        html_lines.append(
            f"<div class='message {css_class}'><div class='role'>{display_role}</div>"
            f"<div class='content'>{html.escape(get_text_from_content(msg.get('content')))}</div></div>"
        )
    html_lines.append("</div></body></html>")
    return io.BytesIO("\n".join(html_lines).encode("utf-8"))

def generate_pdf_export(title, agent_name, messages):
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontSize=18,
            leading=22,
            textColor=colors.HexColor('#041E42'),
            spaceAfter=12
        )
        user_style = ParagraphStyle(
            'UserHeader',
            parent=styles['Heading2'],
            fontSize=12,
            leading=15,
            textColor=colors.HexColor('#041E42'),
            spaceBefore=10,
            spaceAfter=4
        )
        bot_style = ParagraphStyle(
            'BotHeader',
            parent=styles['Heading2'],
            fontSize=12,
            leading=15,
            textColor=colors.HexColor('#374151'),
            spaceBefore=10,
            spaceAfter=4
        )
        body_style = ParagraphStyle(
            'MessageBody',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#1F2937'),
            spaceAfter=8
        )

        elements = [Paragraph(html.escape(f"{title} - {agent_name}"), title_style), Spacer(1, 12)]

        for msg in messages:
            role = msg.get("role", "")
            if role == "system":
                continue
            display_role = "User" if role == "user" else "Assistant"
            header_style = user_style if role == "user" else bot_style
            elements.append(Paragraph(html.escape(display_role), header_style))
            content = get_text_from_content(msg.get("content")).replace("\n", "<br/>")
            elements.append(Paragraph(html.escape(content).replace("&lt;br/&gt;", "<br/>"), body_style))
            elements.append(Spacer(1, 6))

        doc.build(elements)
        buffer.seek(0)
        return buffer
    except ImportError:
        return generate_simple_pdf_bytes(title, agent_name, messages)

def generate_simple_pdf_bytes(title, agent_name, messages):
    content_lines = [
        f"BT /F1 16 Tf 50 750 Td ({escape_pdf_str(title)} - {escape_pdf_str(agent_name)}) Tj ET",
        "BT /F1 10 Tf 50 730 Td (----------------------------------------) Tj ET"
    ]
    y = 700
    for msg in messages:
        if msg.get("role") == "system":
            continue
        role = "User" if msg.get("role") == "user" else "Assistant"
        if y < 60:
            break
        content_lines.append(f"BT /F1 12 Tf 50 {y} Td ({role}:) Tj ET")
        y -= 15
        for line in get_text_from_content(msg.get("content")).splitlines():
            if y < 50:
                break
            content_lines.append(f"BT /F1 10 Tf 60 {y} Td ({escape_pdf_str(line[:85])}) Tj ET")
            y -= 13
        y -= 10

    stream_content = "\n".join(content_lines).encode("latin-1", errors="replace")
    
    pdf_template = (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kinds [3 0 R] /Count 1 /Kids [3 0 R] >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >>\nendobj\n"
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
        b"5 0 obj\n<< /Length " + str(len(stream_content)).encode() + b" >>\nstream\n" + stream_content + b"\nendstream\nendobj\n"
        b"xref\n0 6\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000133 00000 n \n0000000271 00000 n \n0000000350 00000 n \n"
        b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n" + str(420 + len(stream_content)).encode() + b"\n%%EOF"
    )
    return io.BytesIO(pdf_template)

def escape_pdf_str(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

# Save / Export Chat Route
@app.route("/export_chat", methods=["POST"])
def export_chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    title = data.get("title", "Chat")
    agent_name = data.get("agent_name", "Agent")
    messages = data.get("messages", [])
    fmt = data.get("format", "txt").lower()

    if not isinstance(messages, list):
        return jsonify({"error": "Invalid messages payload"}), 400

    mimetypes = {
        "txt": ("text/plain", "txt"),
        "md": ("text/markdown", "md"),
        "json": ("application/json", "json"),
        "html": ("text/html", "html"),
        "docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"),
        "pdf": ("application/pdf", "pdf")
    }

    if fmt not in mimetypes:
        return jsonify({"error": f"Unsupported format: {fmt}"}), 400

    mimetype, ext = mimetypes[fmt]
    filename = f"{agent_name}_{title}.{ext}".replace(" ", "_")

    if fmt == "txt":
        buffer = generate_txt_export(title, agent_name, messages)
    elif fmt == "md":
        buffer = generate_md_export(title, agent_name, messages)
    elif fmt == "json":
        buffer = generate_json_export(title, agent_name, messages)
    elif fmt == "html":
        buffer = generate_html_export(title, agent_name, messages)
    elif fmt == "pdf":
        buffer = generate_pdf_export(title, agent_name, messages)

    return send_file(
        buffer,
        mimetype=mimetype,
        as_attachment=True,
        download_name=filename
    )


# Start Flask server
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
