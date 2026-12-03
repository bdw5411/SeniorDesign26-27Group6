import json
from tools.toolRegistry import TOOL_DEFINITIONS, AVAILABLE_TOOLS

def run_agent_workflow(client, model, messages):
    workflow_messages = [message.copy() for message in messages]

    tool_instructions = """
    You have access to specialized academic tools.

    Follow these tool selection rules:

    1. When the professor requests an assignment, syllabus,
       lecture, or lab, call generate_academic_material.

    2. When the professor requests a grading rubric,
       call generate_rubric.

    3. When the professor requests changes to previously
       generated academic materials, call revise_academic_material.

    4. Use relevant information from the conversation history
       when constructing tool arguments.

    5. Preserve all additional instructions and constraints
       provided by the professor when constructing tool arguments.

    6. Do not generate academic materials directly when an
       appropriate academic tool is available.

    7. After a tool successfully executes, present its result
       to the professor without unnecessarily modifying its content.
       Preserve its draft status.

    8. For ordinary questions that do not require academic
       material generation, respond normally without calling a tool.

    9. If required information is missing, ask the professor
       for clarification rather than inventing information.
    """

    if workflow_messages and workflow_messages[0]["role"] == "system":
        workflow_messages[0]["content"] += "\n\n" + tool_instructions
    else:
        workflow_messages.insert(0, {
            "role": "system",
            "content": tool_instructions
        })

    max_iterations = 5
    for iteration in range(max_iterations):
        response = client.chat.completions.create(
            model = model,
            messages = workflow_messages,
            tools = TOOL_DEFINITIONS,
            tool_choice = "auto",
            max_completion_tokens = 4096
        )
        assistant_message = response.choices[0].message
        if not assistant_message.tool_calls:
            return assistant_message.content
        workflow_messages.append(
            assistant_message.model_dump(exclude_none = True)
        )
        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            print(f"\nTool selected: {tool_name}") #testing functionality
            print(f"Tool arguments: {tool_call.function.arguments}") #testing functionality
            try:
                if tool_name not in AVAILABLE_TOOLS:
                    raise ValueError(f"Unknown tool: {tool_name}")
                arguments = json.loads(
                    tool_call.function.arguments
                )
                tool_function = AVAILABLE_TOOLS[tool_name]
                tool_result = tool_function(
                    client = client,
                    model = model,
                    **arguments
                )
                print("\nTool execution result:")
                print(tool_result)
                if not isinstance(tool_result, str):
                    raise ValueError("Tool returned invalid content.")
            except Exception as error:
                print(f"\nTool execution failed: {error}")
                tool_result = json.dumps({"error": str(error)})
            workflow_messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result
            })
    raise RuntimeError("Maximum tool-calling iterations reached.")    