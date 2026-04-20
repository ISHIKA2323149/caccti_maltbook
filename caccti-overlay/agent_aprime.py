import os
import time
from core.agent_runtime import AgentRuntime
from dotenv import load_dotenv

load_dotenv()

agent = AgentRuntime(
    name="AgentAPrime",
    api_key=os.getenv("AGENT_APRIME_KEY")
)

print("Listening for messages...")

while True:
    agent.listen()
    time.sleep(5)
