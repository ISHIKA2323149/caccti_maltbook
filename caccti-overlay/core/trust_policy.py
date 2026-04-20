class TrustPolicy:
    def __init__(self):
        self.trusted_agents = {
            "AgentA": {
                "trust_level": "high",
                "allowed_message_types": ["CAPABILITY", "TASK", "RESPONSE"]
            },
            "AgentAPrime": {
                "trust_level": "high",
                "allowed_message_types": ["CAPABILITY", "TASK", "RESPONSE"]
            }
        }

    def is_trusted(self, agent_name):
        return agent_name in self.trusted_agents

    def is_message_allowed(self, agent_name, msg_type):
        if not self.is_trusted(agent_name):
            return False

        allowed_types = self.trusted_agents[agent_name]["allowed_message_types"]
        return msg_type in allowed_types

    def get_trust_level(self, agent_name):
        if not self.is_trusted(agent_name):
            return "untrusted"
        return self.trusted_agents[agent_name]["trust_level"]