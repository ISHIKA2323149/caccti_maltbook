import json
import os
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, wait
from typing import Dict, Any


class ConsensusManager:
    def __init__(self, bot_registry=None, trust_file=None):
        self.bot_registry = bot_registry or {}
        self.trust_file = trust_file or os.path.join(
            os.path.dirname(__file__), "trust_scores.json"
        )
        self.trust_scores = self._load_trust_scores()

    def _load_trust_scores(self) -> Dict[str, float]:
        if os.path.exists(self.trust_file):
            try:
                with open(self.trust_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return {
                            bot_name: float(score)
                            for bot_name, score in data.items()
                        }
            except Exception:
                pass

        default_scores = {}
        for bot_name in self.bot_registry.keys():
            default_scores[bot_name] = 0.75
        return default_scores

    def _save_trust_scores(self) -> None:
        try:
            with open(self.trust_file, "w", encoding="utf-8") as f:
                json.dump(self.trust_scores, f, indent=2)
        except Exception:
            pass

    def _clamp(self, value: float, minimum: float = 0.30, maximum: float = 0.99) -> float:
        return max(minimum, min(maximum, value))

    def _compute_dynamic_delay(self, bot_name: str, capability: str, complexity: str, user_message: str) -> float:
        """
        No manual fixed response time is stored.
        Delay is generated dynamically from:
        - capability complexity
        - message size
        - deterministic jitter per bot+message
        """
        complexity_base = {
            "low": 1.2,
            "medium": 2.1,
            "high": 3.2,
        }

        base = complexity_base.get(complexity, 2.0)
        word_factor = min(len(user_message.split()) * 0.03, 1.2)
        jitter_seed = sum(ord(c) for c in f"{bot_name}:{capability}:{user_message}")
        jitter = (jitter_seed % 90) / 100.0  # 0.00 to 0.89

        return round(base + word_factor + jitter, 2)

    def _bot_worker(
        self,
        bot_name: str,
        bot_meta: dict,
        user_message: str,
        primary_proposal: dict,
        case_id: str,
    ) -> dict:
        start = time.monotonic()

        capability = bot_meta["capability"]
        complexity = bot_meta.get("complexity", "medium")
        handler = bot_meta["handler"]
        trust_score = round(self.trust_scores.get(bot_name, 0.75), 2)

        delay_seconds = self._compute_dynamic_delay(
            bot_name=bot_name,
            capability=capability,
            complexity=complexity,
            user_message=user_message,
        )

        # Simulated processing/race delay
        time.sleep(delay_seconds)

        vote = handler(user_message, primary_proposal)
        elapsed = round(time.monotonic() - start, 2)

        return {
            "case_id": case_id,
            "bot_name": bot_name,
            "capability": capability,
            "complexity": complexity,
            "trust_score": trust_score,
            "dynamic_delay_seconds": delay_seconds,
            "response_seconds": elapsed,
            "decision": vote.get("decision", "disagree"),
            "confidence": float(vote.get("confidence", 0.50)),
            "reason": vote.get("reason", ""),
            "result": vote.get("result", {}),
            "status": "replied",  # temporary; resolved later
        }

    def _resolve_vote_status(self, vote: dict) -> dict:
        decision = vote.get("decision", "disagree")
        if decision == "agree":
            vote["status"] = "agree"
        else:
            vote["status"] = "disagree"

        vote["weighted_score"] = round(
            float(vote.get("confidence", 0.0)) * float(vote.get("trust_score", 0.0)),
            3,
        )
        return vote

    def _build_timeline(self, primary_proposal: dict, due_time_seconds: int, votes: list, final_decision: dict) -> list:
        timeline = [
            {
                "title": "Primary proposal created by Agent A",
                "body": f"Risk={primary_proposal.get('risk_level')} | "
                        f"Signals={', '.join(primary_proposal.get('detected_signals', [])) or 'none'}",
            },
            {
                "title": "Consensus request announced",
                "body": f"Due time set to {due_time_seconds} seconds for specialist bots to vote.",
            },
        ]

        for vote in sorted(votes, key=lambda x: (999 if x["response_seconds"] is None else x["response_seconds"])):
            if vote["status"] == "missed_deadline":
                body = f"No response before {due_time_seconds}s due time."
            else:
                body = (
                    f"Decision={vote['decision']} | Confidence={vote['confidence']} | "
                    f"Trust={vote['trust_score']} | Response time={vote['response_seconds']}s"
                )

            timeline.append(
                {
                    "title": f"{vote['bot_name']} {('missed deadline' if vote['status'] == 'missed_deadline' else 'replied')}",
                    "body": body,
                }
            )

        timeline.append(
            {
                "title": "Consensus finalized",
                "body": (
                    f"Winner={final_decision['winning_bot']} | "
                    f"Agreed by={', '.join(final_decision.get('agreed_by', [])) or 'none'}"
                ),
            }
        )
        return timeline

    def _update_trust_scores(self, votes: list, final_decision: dict) -> None:
        agreed_by = set(final_decision.get("agreed_by", []))

        for vote in votes:
            bot_name = vote["bot_name"]
            current = self.trust_scores.get(bot_name, 0.75)

            if vote["status"] == "agree" and bot_name in agreed_by:
                current += 0.04
            elif vote["status"] == "disagree":
                current -= 0.02
            elif vote["status"] == "missed_deadline":
                current -= 0.03

            self.trust_scores[bot_name] = round(self._clamp(current), 2)

        self._save_trust_scores()

    def run_consensus(self, user_message: str, primary_proposal: dict, due_time_seconds: int = 8) -> Dict[str, Any]:
        case_id = str(uuid.uuid4())
        started = time.monotonic()

        votes = []
        futures = {}

        with ThreadPoolExecutor(max_workers=len(self.bot_registry)) as executor:
            for bot_name, bot_meta in self.bot_registry.items():
                futures[executor.submit(
                    self._bot_worker,
                    bot_name,
                    bot_meta,
                    user_message,
                    primary_proposal,
                    case_id,
                )] = bot_name

            done, not_done = wait(futures.keys(), timeout=due_time_seconds)

            # Finished within global deadline
            for future in done:
                bot_name = futures[future]
                try:
                    vote = future.result()
                    vote = self._resolve_vote_status(vote)
                    votes.append(vote)
                except Exception as e:
                    votes.append(
                        {
                            "case_id": case_id,
                            "bot_name": bot_name,
                            "capability": self.bot_registry[bot_name]["capability"],
                            "complexity": self.bot_registry[bot_name].get("complexity", "medium"),
                            "trust_score": round(self.trust_scores.get(bot_name, 0.75), 2),
                            "dynamic_delay_seconds": None,
                            "response_seconds": None,
                            "decision": "error",
                            "confidence": 0.0,
                            "reason": f"Execution error: {e}",
                            "result": {},
                            "status": "missed_deadline",
                            "weighted_score": 0.0,
                        }
                    )

            # Missed deadline
            for future in not_done:
                bot_name = futures[future]
                future.cancel()

                votes.append(
                    {
                        "case_id": case_id,
                        "bot_name": bot_name,
                        "capability": self.bot_registry[bot_name]["capability"],
                        "complexity": self.bot_registry[bot_name].get("complexity", "medium"),
                        "trust_score": round(self.trust_scores.get(bot_name, 0.75), 2),
                        "dynamic_delay_seconds": None,
                        "response_seconds": None,
                        "decision": "no_reply",
                        "confidence": 0.0,
                        "reason": f"{bot_name} did not respond before the deadline.",
                        "result": {},
                        "status": "missed_deadline",
                        "weighted_score": 0.0,
                    }
                )

        votes.sort(key=lambda x: (999 if x["response_seconds"] is None else x["response_seconds"]))

        agree_votes = [vote for vote in votes if vote["status"] == "agree"]

        if agree_votes:
            winner = max(agree_votes, key=lambda x: x["weighted_score"])
            final_mode = "consensus"
            winning_bot = winner["bot_name"]
            final_result = winner["result"]
            agreed_by = [vote["bot_name"] for vote in agree_votes]
            final_response = (
                f"Final decision selected from consensus workflow. "
                f"Winner: {winning_bot}. Agreeing bots: {', '.join(agreed_by)}."
            )
        else:
            final_mode = "primary_fallback"
            winning_bot = "AgentA"
            final_result = primary_proposal
            agreed_by = []
            final_response = (
                "No specialist bot agreed before the due time, "
                "so Agent A kept the final decision."
            )

        final_decision = {
            "mode": final_mode,
            "case_id": case_id,
            "winning_bot": winning_bot,
            "agreed_by": agreed_by,
            "vote_count": len(votes),
            "agree_count": len(agree_votes),
            "result": final_result,
            "final_response": final_response,
            "due_time_seconds": due_time_seconds,
            "total_elapsed_seconds": round(time.monotonic() - started, 2),
        }

        self._update_trust_scores(votes, final_decision)
        timeline = self._build_timeline(primary_proposal, due_time_seconds, votes, final_decision)

        return {
            "case_id": case_id,
            "votes": votes,
            "final_decision": final_decision,
            "timeline": timeline,
            "trust_scores": self.trust_scores,
        }