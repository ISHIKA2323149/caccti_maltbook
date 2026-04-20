class CapabilityRegistry:
    def __init__(self):
        self.registry = {}

    def register(self, agent_name, capability_text):
        self.registry[agent_name] = capability_text

    def get_capability(self, agent_name):
        return self.registry.get(agent_name)

    def find_best_agent(self, task_text):
        task_text = task_text.lower()

        for agent_name, capability_text in self.registry.items():
            capability_text_lower = capability_text.lower()

            if "conversation_analysis" in capability_text_lower and "conversation" in task_text:
                return agent_name

            if "threat_intel_sharing" in capability_text_lower and (
                "threat" in task_text or "intel" in task_text
            ):
                return agent_name

        return None
