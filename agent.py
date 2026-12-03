from uuid import uuid4

class Agent:
    def __init__(
        self,
        name,
        description,
        system_prompt,
        model = "openai/gpt-oss-120b"
    ):
        self.id = str(uuid4())
        self.name = name
        self.description = description
        self.system_prompt = system_prompt
        self.model = model
    def to_dict(self):
        return{
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "system_prompt": self.system_prompt,
            "model": self.model
        }   