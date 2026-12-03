from agent import Agent

class AgentManager:
    def __init__(self):
        self.agents = {}
        self.create_agent(
            name = "Agent 1",
            description = "Default AI assistant",
            system_prompt = "You are a helpful AI assistant",
            model = "openai/gpt-oss-120b"
        )    



    def create_agent(self, name, description, system_prompt, model = "openai/gpt-oss-120b"):
        agent = Agent(name, description, system_prompt, model)
        self.agents[agent.id] = agent
        return agent
    def get_agent(self, agent_id):
        return self.agents.get(agent_id)
    def get_all_agents(self):
        return[agent.to_dict() for agent in self.agents.values()]
    def update_agent(self, agent_id, name = None, description = None, system_prompt = None, model = None):
        agent = self.get_agent(agent_id)
        if agent is None:
            return None
        if name is not None:
            agent.name = name
        if description is not None:
            agent.description = description
        if system_prompt is not None:
            agent.system_prompt = system_prompt
        if model is not None:
            agent.model = model
        return agent
    def delete_agent(self, agent_id):
        if agent_id not in self.agents:
            return False
        del self.agents[agent_id]
        return True