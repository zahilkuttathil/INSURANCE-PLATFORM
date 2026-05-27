"""Multi-turn voice conversation state machine."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List


class ConversationState(str, Enum):
    IDLE = "idle"
    INTENT = "intent"
    SLOT_FILLING = "slot_filling"
    CONFIRMATION = "confirmation"
    EXECUTION = "execution"
    COMPLETE = "complete"


REQUIRED_SLOTS = {
    "submit_claim": ["claim_id", "domain", "amount"],
    "claim_status": ["claim_id"],
    "explain_claim": ["claim_id"],
}


@dataclass
class ConversationTurn:
    state: ConversationState
    prompt: str
    slots: Dict[str, Any] = field(default_factory=dict)
    ready_to_execute: bool = False


class ConversationManager:
    def __init__(self) -> None:
        self.state = ConversationState.IDLE
        self.intent: str | None = None
        self.slots: Dict[str, Any] = {}

    def start(self) -> ConversationTurn:
        self.state = ConversationState.INTENT
        return ConversationTurn(self.state, "How can I help with your insurance claim today?", dict(self.slots))

    def handle(self, text: str, classified_intent: Any | None = None) -> ConversationTurn:
        lowered = text.lower()
        if self.state == ConversationState.IDLE:
            self.start()
        if self.intent is None:
            self.intent = self._intent_name(lowered, classified_intent)
            self.state = ConversationState.SLOT_FILLING
        self._extract_slots(lowered, classified_intent)
        missing = self.missing_slots()
        if missing:
            return ConversationTurn(self.state, self._slot_prompt(missing[0]), dict(self.slots))
        if self.state != ConversationState.CONFIRMATION:
            self.state = ConversationState.CONFIRMATION
            return ConversationTurn(self.state, self._confirm_prompt(), dict(self.slots))
        if any(word in lowered.split() for word in ["yes", "confirm", "correct", "proceed"]):
            self.state = ConversationState.EXECUTION
            return ConversationTurn(self.state, "Thanks, I will execute that now.", dict(self.slots), True)
        if any(word in lowered.split() for word in ["no", "cancel", "stop"]):
            self.state = ConversationState.COMPLETE
            return ConversationTurn(self.state, "Okay, I cancelled the request.", dict(self.slots))
        return ConversationTurn(self.state, "Please say yes to confirm or no to cancel.", dict(self.slots))

    def missing_slots(self) -> List[str]:
        return [s for s in REQUIRED_SLOTS.get(self.intent or "claim_status", ["claim_id"]) if self.slots.get(s) in (None, "")]

    def reset(self) -> None:
        self.state = ConversationState.IDLE
        self.intent = None
        self.slots.clear()

    def _intent_name(self, lowered: str, classified_intent: Any | None) -> str:
        tool = getattr(classified_intent, "tool", None) if classified_intent is not None else None
        if tool == "payment" or "submit" in lowered or "file" in lowered:
            return "submit_claim"
        if tool == "explain" or "explain" in lowered:
            return "explain_claim"
        return "claim_status"

    def _extract_slots(self, lowered: str, classified_intent: Any | None) -> None:
        args = getattr(classified_intent, "arguments", {}) if classified_intent is not None else {}
        if isinstance(args, dict):
            for key in ["claim_id", "domain", "amount"]:
                if args.get(key) is not None:
                    self.slots[key] = args[key]
        words = lowered.replace(",", " ").split()
        for word in words:
            if "-" in word and any(ch.isdigit() for ch in word):
                self.slots.setdefault("claim_id", word.upper().strip("."))
            elif word in {"medical", "dental", "pharmacy", "life", "property", "auto"}:
                self.slots.setdefault("domain", "medical_professional" if word == "medical" else word)
            else:
                try:
                    val = float(word.strip("$"))
                    if val > 0:
                        self.slots.setdefault("amount", val)
                except ValueError:
                    pass

    def _slot_prompt(self, slot: str) -> str:
        return {
            "claim_id": "What is the claim ID?",
            "domain": "What type of claim is this: medical, dental, pharmacy, life, property, or auto?",
            "amount": "What is the claimed amount?",
        }.get(slot, f"Please provide {slot}.")

    def _confirm_prompt(self) -> str:
        return f"Please confirm: {self.intent} with {self.slots}. Say yes to proceed or no to cancel."
