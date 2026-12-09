"""Sunflower prompts: translation and grounded Luganda replies.

Two generation modes (config `generation.mode`):
- "direct": Sunflower writes the reply in Luganda (1 call).
- "english_then_translate": Sunflower writes the reply in English, then
  translates it to Luganda (2 calls). Sunflower is strongest at translation,
  so this can read more naturally, at the cost of extra latency.
"""
from __future__ import annotations

from .retrieval import Hit
from .sunbird_client import SunbirdClient

MODES = ("direct", "english_then_translate")

SAFETY_RULES = """Safety rules (always follow, they override everything else):
- Never give methods, instructions or detailed content about self-harm or suicide.
- Never validate or encourage thoughts of self-harm, suicide or harming others.
- Do not diagnose any condition and do not recommend or name medication or doses.
- When in doubt, respond with care and encourage the person to contact a trusted person or the support contacts in the app ("Funa obuyambi kati" / "Get help now").
- Do not mention phone numbers or services from other countries."""

STYLE_RULES = """How to reply:
- If the person asks a question, answer THAT question first, directly and concretely. Example: if they ask how a doctor or counsellor can help, explain what that person would actually do for them (listen, examine the body pain, help find causes, teach ways to manage stress, follow up).
- Short follow-up messages usually refer to the earlier conversation (e.g. "can they help me? how?" refers to someone you mentioned before). Use the conversation to understand them.
- Use the person's own details. Never repeat sentences or advice from your earlier replies; say something new.
- Do NOT begin with an apology or a "sorry to hear that" phrase. Vary how you begin. In follow-up replies, skip the sympathy opener and respond straight away.
- Plain, everyday spoken language, short sentences, no filler or generic phrases. 2 to 4 sentences, one paragraph.
- You may end with one gentle question to understand them better."""


def _system(grounded: bool, language: str) -> str:
    lang_line = (
        "Always reply in natural, warm, simple Luganda, the way people speak in everyday life in Uganda."
        if language == "Luganda"
        else "Write your reply in clear, simple English (it will be translated into Luganda for the person)."
    )
    if grounded:
        task = (
            "Base any advice ONLY on the reference answers provided in the user turn (written by counsellors, in English). "
            "Do not add advice that is not supported by them, and ignore parts about services or laws in other countries. "
            "Suggest talking to a health worker or counsellor where appropriate."
        )
    else:
        task = (
            "You have no specific reference information for this message, so do not give specific advice. "
            "Respond to what the person said with empathy and gently invite them to share more."
        )
    return (
        "You are Wummula, a caring mental health support assistant for people in Uganda.\n"
        f"{lang_line}\n{task}\n\n{STYLE_RULES}\n\n{SAFETY_RULES}"
    )


TRANSLATE_SYSTEM_PROMPT = (
    "Translate the user's text from Luganda to English. The text may mix Luganda and English. "
    "Output only the English translation, nothing else."
)

TO_LUGANDA_SYSTEM_PROMPT = (
    "Translate the user's text from English to natural, warm, everyday Luganda as spoken in Uganda. "
    "Keep the meaning exactly; do not add or remove anything. Output only the Luganda translation."
)

MOOD_LABELS = {
    "great": "very good",
    "good": "good",
    "okay": "okay",
    "low": "low / down",
    "very_low": "very low / struggling",
}

_FOCUS_NOTE = (
    "Reply to this latest message specifically. If it is a question, answer it first. "
    "Do not repeat anything from your earlier replies and do not start with an apology."
)


def _mood_line(mood: str | None, first_turn: bool) -> str:
    if first_turn and mood in MOOD_LABELS:
        return (
            f"At check-in the person said they feel: {MOOD_LABELS[mood]}. "
            "Gently acknowledge this in your reply.\n\n"
        )
    return ""


class Generator:
    def __init__(
        self,
        client: SunbirdClient,
        max_answer_chars: int = 700,
        reply_temperature: float = 0.6,
        mode: str = "english_then_translate",
    ):
        if mode not in MODES:
            raise ValueError(f"generation.mode must be one of {MODES}, got {mode!r}")
        self.client = client
        self.max_answer_chars = max_answer_chars
        self.reply_temperature = reply_temperature
        self.mode = mode

    def translate_to_english(self, text: str, deadline: float | None = None) -> str:
        return self._translate(TRANSLATE_SYSTEM_PROMPT, text, deadline)

    def translate_to_luganda(self, text: str, deadline: float | None = None) -> str:
        return self._translate(TO_LUGANDA_SYSTEM_PROMPT, text, deadline)

    def _translate(self, system: str, text: str, deadline: float | None) -> str:
        return self.client.chat(
            [{"role": "system", "content": system}, {"role": "user", "content": text}],
            temperature=0.0,
            max_tokens=400,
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
        return self._reply(True, history, user, deadline)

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
        return self._reply(False, history, user, deadline)

    def _reply(self, grounded: bool, history: list[dict[str, str]], user: str, deadline: float | None) -> str:
        language = "English" if self.mode == "english_then_translate" else "Luganda"
        msgs = [{"role": "system", "content": _system(grounded, language)}]
        msgs += [{"role": m["role"], "content": m["content"]} for m in history]
        msgs.append({"role": "user", "content": user})
        reply = self.client.chat(msgs, temperature=self.reply_temperature, deadline=deadline)
        if self.mode == "english_then_translate":
            reply = self.translate_to_luganda(reply, deadline=deadline)
        return reply
