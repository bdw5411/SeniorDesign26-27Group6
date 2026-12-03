MATERIAL_INSTRUCTIONS = {
    "assignment": """
    Include the following sections:
    1. Assignment title
    2. Learning objectives
    3. Assignment overview
    4. Instructions
    5. Required tasks
    6. Expected deliverables
    7. Submission requirements
    """,

    "syllabus": """
    Include the following sections:
    1. Course title
    2. Course description
    3. Learning objectives
    4. Required course materials
    5. Course schedule and topics
    6. Assessment methods
    7. Grading policies
    8. Course policies

    Use the course information and policies provided
    by the professor. Mark missing information as TBD.
    """,

    "lecture": """
    Include the following sections:
    1. Lecture title
    2. Learning objectives
    3. Topic introduction
    4. Key concepts and definitions
    5. Detailed explanations
    6. Relevant examples
    7. Practice or discussion questions
    8. Summary
    """,

    "lab": """
    Include the following sections:
    1. Lab title
    2. Learning objectives
    3. Lab overview
    4. Prerequisites
    5. Required resources and materials
    6. Step-by-step instructions
    7. Required tasks
    8. Expected deliverables
    9. Required contents of each deliverable
    10. Submission requirements
    """
}


def generate_rubric(
        client,
        model,
        assignment_content,
        additional_instructions=""
):
    additional_instructions = additional_instructions or ""
    system_prompt = """
    You are an academic teaching assistant responsible for
    generating grading rubrics for a professor.

    Generate a grading rubric based on the provided
    assignment content.

    Every grading criterion must correspond to one or
    more requirements of the assignment.

    Include the following sections:
    1. Rubric title
    2. Assignment overview
    3. Grading criteria
    4. Performance levels
    5. Description of each performance level
    6. Point allocation
    7. Total possible points

    Present the grading criteria in a table.

    Ensure that the individual point allocations add up
    to the total possible points.

    Follow any grading instructions provided by the professor.

    If no point total is specified, propose a 100-point rubric
    and clearly identify it as a suggested point allocation.

    Present the rubric as a draft for professor review.
    Do not treat the rubric as approved or finalized.
    """

    user_prompt = f"""
    Assignment content:
    {assignment_content}

    Additional instructions:
    {additional_instructions}
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        max_completion_tokens=4096
    )

    return response.choices[0].message.content
def revise_academic_material(
        client,
        model,
        material_type,
        original_content,
        revision_instructions
):
    system_prompt = f"""
    You are an academic teaching assistant responsible for
    revising academic materials for a professor.

    The material being revised is of type: {material_type}.

    Modify the original content according to the professor's
    revision instructions.

    Follow these rules:
    1. Preserve content that the professor has not requested
       to change.
    2. Maintain the original learning objectives unless
       instructed otherwise.
    3. Maintain the appropriate educational level.
    4. Do not introduce unrelated requirements.
    5. Preserve course policies unless instructed otherwise.
    6. Return the complete revised material, not just the
       modified sections.
    7. Include a brief summary of the changes made.

    If the professor requests a complete regeneration,
    generate a new version while preserving the applicable
    original requirements and constraints.

    Present the revised material as a draft for professor
    review. Do not treat it as approved or finalized.
    """

    user_prompt = f"""
    Original academic material:
    {original_content}

    Revision instructions:
    {revision_instructions}
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        max_completion_tokens=4096
    )

    return response.choices[0].message.content

def generate_academic_material(
        client,
        model,
        material_type,
        course,
        topic,
        educational_level,
        learning_objectives,
        additional_instructions = ""
):
    if material_type not in MATERIAL_INSTRUCTIONS:
        raise ValueError("Unsopported academic material type.")
    additional_instructions = additional_instructions or ""
    objectives = "\n".join(
        f"- {objective}" for objective in learning_objectives
    )

    system_prompt = f"""
    You are an academic teaching assistant responsible for
    generating academic materials for a professor.

    Generate the requested academic material type: {material_type}.

    All generated content must align with the provided learning
    objectives and be appropriate for the specified course,
    topic, and educational level.

    Follow these material-specific instructions:

    {MATERIAL_INSTRUCTIONS[material_type]}

    Follow the professor's additional instructions.

    Present the generated material as a draft for professor review.
    Do not invent course policies, deadlines, or grading requirements.
    Clearly identify missing course-specific information.
    """

    user_prompt = f"""
    Material type: {material_type}
    Course: {course}
    Topic: {topic}
    Educational level: {educational_level}

    Learning objectives:
    {objectives}

    Additional instructions:
    {additional_instructions}
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        max_completion_tokens=4096
    )

    return response.choices[0].message.content