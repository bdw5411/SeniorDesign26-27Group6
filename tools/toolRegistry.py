from tools.academicTools import generate_academic_material, generate_rubric, revise_academic_material

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "generate_academic_material",
            "description": (
                "Generate academic materials including assignments, Course syllabi, lecture materials, and labs alligned with the professor's learning objectives, course, topic, and intended educational level."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "material_type": {
                        "type": "string",
                        "enum": ["assignment", "syllabus", "lecture", "lab"],
                        "description": (
                            "Type of academic material requested by the professor."
                        )
                    },
                    "course": {
                        "type": "string",
                        "description": "Name of the course."
                    },
                    "topic": {
                        "type": "string",
                        "description": "Subject of the assignment."
                    },
                    "educational_level": {
                        "type": "string",
                        "description": "Intended educational level."
                    },
                    "learning_objectives": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "description": "Learning objectives provided by the professor."
                    },
                    "additional_instructions": {
                        "type": ["string", "null"],
                        "description": (
                            "All additional requirements, constraints, resources, "
                            "policies, and deliverables specified by the professor. "
                            "Preserve all explicit instructions from the request. "
                            "Use an empty string if no additional instructions "
                            "are provided."
                        )
                    }
                },
                "required": [
                    "material_type",
                    "course",
                    "topic",
                    "educational_level",
                    "learning_objectives"
                ],
                "additionalProperties": False
            }
        }
    },
    {  
        "type": "function",
        "function": {
            "name": "generate_rubric",
            "description": (
                "Generate a grading rubric based on existing "
                "assignment content and the professor's grading "
                "instructions. Use this tool when the professor "
                "requests a rubric for an assignment."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "assignment_content": {
                        "type": "string",
                        "description": (
                            "The existing assignment content, including "
                            "its instructions, requirements, and deliverables. "
                            "Use the relevant assignment from the conversation "
                            "history when available."
                        )
                    },
                    "additional_instructions": {
                        "type": ["string", "null"],
                        "description": (
                            "All additional grading instructions, point totals, "
                            "criterion weights, or constraints provided by "
                            "the professor. Preserve all explicit instructions. "
                            "Use an empty string if no additional instructions "
                            "are provided."
                        )
                    }
                },
                "required": [
                    "assignment_content"
                ],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "revise_academic_material",
            "description": (
                "Revise, modify, or regenerate previously generated "
                "academic materials according to the professor's "
                "additional instructions. Use the relevant original "
                "material from the conversation history."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "material_type": {
                        "type": "string",
                        "enum": [
                            "assignment",
                            "syllabus",
                            "lecture",
                            "lab",
                            "rubric"
                        ],
                        "description": "Type of material being revised."
                    },
                    "original_content": {
                        "type": "string",
                        "description": (
                            "The complete original academic material "
                            "to be revised."
                        )
                    },
                    "revision_instructions": {
                        "type": "string",
                        "description": (
                            "The professor's requested changes or "
                            "regeneration instructions."
                        )
                    }
                },
                "required": [
                    "material_type",
                    "original_content",
                    "revision_instructions"
                ],
                "additionalProperties": False
            }
        }
    }
]

AVAILABLE_TOOLS = {
    "generate_academic_material": generate_academic_material,
    "generate_rubric": generate_rubric,
    "revise_academic_material": revise_academic_material
}