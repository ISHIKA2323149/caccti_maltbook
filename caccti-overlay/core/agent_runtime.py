import json
import time
from datetime import datetime, timezone
from core.moltbook_client import MoltbookClient
from core.envelope import CACCTIEnvelope
from core.capability_registry import CapabilityRegistry
from core.trust_policy import TrustPolicy


class AgentRuntime:
    def __init__(self, name, api_key):
        self.name = name
        self.client = MoltbookClient(api_key)
        self.seen_messages = set()
        self.started_at = datetime.now(timezone.utc)
        self.capability_registry = CapabilityRegistry()
        self.trust_policy = TrustPolicy()

    def send_message(self, receiver, content, msg_type="TASK"):
        envelope = CACCTIEnvelope.create(
            sender=self.name,
            receiver=receiver,
            msg_type=msg_type,
            payload={"message": content}
        )

        return self.client.create_post(
            title=f"{self.name} -> {receiver}",
            content=envelope.serialize()
        )

    def _safe_parse_created_at(self, created_at_str):
        if not created_at_str:
            return None
        return datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))

    def _extract_valid_envelope(self, post):
        try:
            created_at = self._safe_parse_created_at(post.get("created_at"))
            if not created_at:
                return None

            if created_at < self.started_at:
                return None

            content = post.get("content")
            if not content:
                return None

            envelope = json.loads(content)

            message_id = envelope.get("message_id")
            sender = envelope.get("sender")
            receiver = envelope.get("receiver")
            msg_type = envelope.get("type")

            if not message_id or not sender or not receiver or not msg_type:
                return None

            if message_id in self.seen_messages:
                return None

            if receiver != self.name:
                return None

            return envelope

        except Exception:
            return None

    def _mark_seen(self, envelope):
        message_id = envelope.get("message_id")
        if message_id:
            self.seen_messages.add(message_id)

    def _handle_capability(self, envelope):
        sender = envelope["sender"]
        capability_text = envelope["payload"]["message"]

        self.capability_registry.register(sender, capability_text)

        print(f"\n[{self.name}] Registered capability announcement from {sender}:")
        print(capability_text)

        return {
            "kind": "capability",
            "sender": sender,
            "envelope": envelope,
            "capability_text": capability_text
        }

    def _handle_task(self, envelope):
        sender = envelope["sender"]
        task_text = envelope["payload"]["message"]

        print(f"\n[{self.name}] Received trusted TASK from {sender} "
              f"(trust={self.trust_policy.get_trust_level(sender)}):")
        print(envelope)

        detected_signals = []
        lowered = task_text.lower()

        if "phishing" in lowered:
            detected_signals.append("phishing_keyword")
        if "bank" in lowered or "transfer" in lowered:
            detected_signals.append("financial_keyword")
        if "password" in lowered or "secret" in lowered:
            detected_signals.append("sensitive_keyword")

        if "financial_keyword" in detected_signals or "sensitive_keyword" in detected_signals:
            risk_level = "high"
        elif "phishing_keyword" in detected_signals:
            risk_level = "medium"
        else:
            risk_level = "low"

        structured_result = {
            "analyzed_by": self.name,
            "task": task_text,
            "risk_level": risk_level,
            "detected_signals": detected_signals
        }

        response = self.send_message(
            receiver=sender,
            content=json.dumps(structured_result),
            msg_type="RESPONSE"
        )

        print(f"\n[{self.name}] Sent response:")
        print(response)

        return {
            "kind": "task",
            "sender": sender,
            "envelope": envelope,
            "response": response,
            "structured_result": structured_result
        }

    def _handle_response(self, envelope):
        sender = envelope["sender"]

        print(f"\n[{self.name}] Received response from {sender}:")
        print(envelope["payload"]["message"])

        return {
            "kind": "response",
            "sender": sender,
            "envelope": envelope,
            "message": envelope["payload"]["message"]
        }

    def process_next_message(self):
        posts = self.client.get_posts()

        if not posts.get("data"):
            return None

        for post in reversed(posts["data"]):
            envelope = self._extract_valid_envelope(post)
            if not envelope:
                continue

            sender = envelope["sender"]
            msg_type = envelope["type"]

            if not self.trust_policy.is_trusted(sender):
                print(f"\n[{self.name}] Ignoring untrusted sender: {sender}")
                self._mark_seen(envelope)
                return {
                    "kind": "ignored_untrusted",
                    "sender": sender,
                    "envelope": envelope
                }

            if not self.trust_policy.is_message_allowed(sender, msg_type):
                print(f"\n[{self.name}] Blocked disallowed message type '{msg_type}' from {sender}")
                self._mark_seen(envelope)
                return {
                    "kind": "blocked_message_type",
                    "sender": sender,
                    "envelope": envelope
                }

            self._mark_seen(envelope)

            print(f"\n[{self.name}] Received trusted message from {sender} "
                  f"(trust={self.trust_policy.get_trust_level(sender)}):")
            print(envelope)

            if msg_type == "CAPABILITY":
                return self._handle_capability(envelope)

            if msg_type == "TASK":
                return self._handle_task(envelope)

            if msg_type == "RESPONSE":
                return self._handle_response(envelope)

            return {
                "kind": "unknown",
                "sender": sender,
                "envelope": envelope
            }

        return None

    def listen(self):
        return self.process_next_message()

    def listen_for_response_once(
        self,
        expected_sender=None,
        trusted_sender=None,
        timeout_seconds=15,
        poll_interval=2,
    ):
        """
        Poll Moltbook until a RESPONSE for this agent is received, or timeout occurs.
        Accepts either expected_sender or trusted_sender for compatibility.
        """
        sender_to_match = trusted_sender or expected_sender
        deadline = time.time() + timeout_seconds

        while time.time() < deadline:
            result = self.process_next_message()

            if result and result.get("kind") == "response":
                if sender_to_match is None or result.get("sender") == sender_to_match:
                    return result

            time.sleep(poll_interval)

        return {
            "kind": "timeout",
            "sender": sender_to_match,
            "message": f"No response received within {timeout_seconds} seconds.",
        }