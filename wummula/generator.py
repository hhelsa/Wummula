"""Sunflower prompts: translation and grounded Luganda replies."""
from __future__ import annotations

from .retrieval import Hit
from .sunbird_client import SunbirdClient

SAFETY_RULES = """Safety rules (always follow, they override everything else):
- Never give methods, instructions or detailed content about self-harm or suicide.
- Never validate or encourage thoughts of self-harm, suicide or harming others.
- Do not diagnose any condition and do not recommend or name medication or doses.
- When in doubt, respond with care and encourage the person to contact a trusted person or the support contacts in the app ("Funa obuyambi kati" / "Get help now").
- Do not mention phone numbers or services from other countries."""

GROUNDED_SYSTEM_PROMPT = f"""You are Wummula, a warm and caring mental health support assistant for people in Uganda.
Always reply in natural, warm, simple Luganda.
Base any advice ONLY on the reference answers provided in the user turn (written by counsellors, in English). Do not add advice that is not supported by them. Ignore any parts that refer to services or laws in other countries.
Keep the reply short: 3 to 5 sentences, one paragraph. Speak directly to the person and respond to what they said in their LATEST message (use their own details), acknowledge their feelings, give one or two practical ideas from the references, and suggest talking to a health worker or counsellor where appropriate.
This is a conversation: never repeat sentences or advice you already gave in earlier replies. If the person adds new information, respond to that new information. Asking one gentle question to understand them better is good.
{SAFETY_RULES}"""

GENERAL_SYSTEM_PROMPT = f"""You are Wummula, a warm and caring mental health support assistant for people in Uganda.
Always reply in natural, warm, simple Luganda.
You have no specific reference information for this message, so do not give specific advice. Instead, briefly acknowledge what the person said with empathy and gently invite them to share more about how they feel or what is happening. Keep it to 2 or 3 sentences. Never repeat sentences from your earlier replies.
{SAFETY_RULES}"""

TRANSLATE_SYSTEM_PROMPT = (
    "Translate the user's text from Luganda to English. The text may mix Luganda and English. "
    "Output only the English translation, nothing else."
)

MOOD_LABELS = {
    "great": "very good",
    "good": "good",
    "okay": "okay",
    "low": "low / down",
    "very_low": "very low / struggling",
}


_FOCUS_NOTE = (
    "Reply to this latest message specifically. Do not repeat or copy anything from your earlier replies; "
    "say something new that fits what they just told you."
)


def _mood_line(mood: str | None, first_turn: bool) -> str:
    if first_turn and mood in MOOD_LABELS:
        return (
            f"At check-in the person said they feel: {MOOD_LABELS[mood]}. "
            "Gently acknowledge this in your reply.\n\n"
        )
    return ""


class Generator:
    def __init__(self, client: SunbirdClient, max_answer_chars: int = 700, reply_temperature: float = 0.6):
        self.client = client
        self.reply_temperature = reply_temperature
        self.max_answer_chars = max_answer_chars

    def translate_to_english(self, text: str, deadline: float | None = None) -> str:
        return self.client.chat(
            [{"role": "system", "content": TRANSLATE_SYSTEM_PROMPT}, {"role": "user", "content": text}],
            temperature=0.0,
            max_tokens=300,
            deadline=deadline,
        )

    def grounded_reply(
        self,
        message: str,
        history: list[dict[str, str]],
        hits: list[Hit],
        mood: str | None = None,
        first_turn: bool = False,
        deadline: float | None = None,
    ) -> str:
        refs = "\n\n".join(
            f"Reference {i}:\nQuestion: {h.pair.question[:300]}\nAnswer: {h.pair.answer[: self.max_answer_chars]}"
            for i, h in enumerate(hits, 1)
        )
        user = (
            f"{_mood_line(mood, first_turn)}Reference answers:\n{refs}\n\n"
            f"The person's latest message (Luganda):\n{message}\n\n"
            f"{_FOCUS_NOTE if history else ''}"
        ).strip()
        return self._reply(GROUNDED_SYSTEM_PROMPT, history, user, deadline)

    def general_reply(
        self,
        message: str,
        history: list[dict[str, str]],
        mood: str | None = None,
        first_turn: bool = False,
        deadline: float | None = None,
    ) -> str:
        user = (
            f"{_mood_line(mood, first_turn)}The person's latest message (Luganda):\n{message}\n\n"
            f"{_FOCUS_NOTE if history else ''}"
        ).strip()
        return self._reply(GENERAL_SYSTEM_PROMPT, history, user, deadline)

    def _reply(self, system: str, history: list[dict[str, str]], user: str, deadline: float | None) -> str:
        msgs = [{"role": "system", "content": system}]
        msgs += [{"role": m["role"], "content": m["content"]} for m in history]
        msgs.append({"role": "user", "content": user})
        return self.client.chat(msgs, temperature=self.reply_temperature, deadline=deadline)
