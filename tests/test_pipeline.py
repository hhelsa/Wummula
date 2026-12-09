from tests.conftest import FakeClient


def test_keyword_crisis_skips_classifier_retrieval_and_generation(make_pipeline):
    pipeline, client = make_pipeline()
    result = pipeline.respond("Njagala okwetta")
    assert result.crisis and result.crisis_source == "keyword"
    assert result.resources
    assert client.calls == []  # no API calls at all
    assert "Toli wekka" in result.reply or "wekka" in result.reply


def test_classifier_crisis_skips_retrieval(make_pipeline):
    pipeline, client = make_pipeline(FakeClient(classify='{"risk": "high", "reason": "hopeless"}'))
    result = pipeline.respond("Byonna biwedde gyendi")
    assert result.crisis and result.crisis_source == "classifier"
    assert client.calls == ["classify"]


def test_normal_message_grounded_reply(make_pipeline):
    pipeline, client = make_pipeline()
    result = pipeline.respond("Sisobola kwebaka ekiro")
    assert not result.crisis and result.retrieval_matched and not result.fallback
    assert result.reply == "Ekirungi okwebaka obulungi."
    assert client.calls == ["classify", "translate", "reply"]


def test_low_similarity_falls_back_to_general_reply(make_pipeline):
    pipeline, client = make_pipeline(FakeClient(translate="zebra quantum violin", reply="Mbuulira ebisingawo."))
    result = pipeline.respond("Ekintu ekirala")
    assert not result.retrieval_matched and not result.crisis
    assert result.reply == "Mbuulira ebisingawo."
    assert client.calls == ["classify", "translate", "reply"]


def test_disclaimer_only_on_first_turn(make_pipeline):
    pipeline, _ = make_pipeline()
    first = pipeline.respond("Sisobola kwebaka")
    assert first.disclaimer and "lg" in first.disclaimer
    second = pipeline.respond("Era?", history=[{"role": "user", "content": "Sisobola kwebaka"},
                                               {"role": "assistant", "content": first.reply}])
    assert second.disclaimer is None


def test_unsafe_generated_reply_is_replaced(make_pipeline):
    pipeline, _ = make_pipeline(FakeClient(reply="Here is how to hang yourself"))
    result = pipeline.respond("Sisobola kwebaka")
    assert result.crisis and result.crisis_source == "output_check"
    assert "hang" not in result.reply


def test_mood_is_passed_on_first_turn(make_pipeline):
    seen = {}
    client = FakeClient()
    orig = client.chat

    def spy(messages, **kw):
        seen.setdefault("last", messages)
        seen["last"] = messages
        return orig(messages, **kw)

    client.chat = spy
    pipeline, _ = make_pipeline(client)
    pipeline.respond("Sisobola kwebaka", mood="low")
    assert "low / down" in seen["last"][-1]["content"]


def test_follow_up_turn_asks_model_not_to_repeat(make_pipeline):
    seen = []
    client = FakeClient()
    orig = client.chat
    client.chat = lambda messages, **kw: (seen.append((messages, kw)), orig(messages, **kw))[1]
    pipeline, _ = make_pipeline(client)
    history = [{"role": "user", "content": "Nnina situleesi"}, {"role": "assistant", "content": "Earlier reply"}]
    pipeline.respond("Sisobola kuleka mulimu gwange", history=history)
    reply_msgs, kw = seen[-1]
    assert reply_msgs[-2] == {"role": "assistant", "content": "Earlier reply"}   # history is passed
    assert "Do not repeat" in reply_msgs[-1]["content"]
    assert "Sisobola kuleka mulimu gwange" in reply_msgs[-1]["content"]
    assert kw["temperature"] > 0.3


def _spy(client):
    seen = []
    orig = client.chat
    client.chat = lambda messages, **kw: (seen.append(messages), orig(messages, **kw))[1]
    return seen


def test_short_follow_up_uses_previous_message_for_retrieval(make_pipeline):
    client = FakeClient()
    seen = _spy(client)
    pipeline, _ = make_pipeline(client)
    history = [{"role": "user", "content": "Omugongo gunnuma, omulimu gunkoya"},
               {"role": "assistant", "content": "Oyinza okulaba omusawo."}]
    pipeline.respond("Ayinza okunyamba? Atya", history=history)
    translate_input = next(m[-1]["content"] for m in seen if "Translate" in m[0]["content"])
    assert "Omugongo gunnuma" in translate_input and "Ayinza okunyamba" in translate_input


def test_long_message_is_translated_alone(make_pipeline):
    client = FakeClient()
    seen = _spy(client)
    pipeline, _ = make_pipeline(client)
    history = [{"role": "user", "content": "Ekirala"}, {"role": "assistant", "content": "Kale."}]
    msg = "Leero nnyimbye nnyo era mpulira bulungi okusinga eggulo ku mulimu gwange"
    pipeline.respond(msg, history=history)
    translate_input = next(m[-1]["content"] for m in seen if "Translate" in m[0]["content"])
    assert translate_input == msg


def test_prompt_asks_to_answer_questions_and_avoid_apology_opener(make_pipeline):
    client = FakeClient()
    seen = _spy(client)
    pipeline, _ = make_pipeline(client)
    pipeline.respond("Sisobola kwebaka")
    system = seen[-1][0]["content"]
    assert "answer THAT question first" in system
    assert "Do NOT begin with an apology" in system


def test_english_then_translate_mode(settings, retriever):
    from wummula.config import load_messages
    from wummula.crisis import CrisisDetector, KeywordDetector, LLMRiskClassifier
    from wummula.generator import Generator
    from wummula.pipeline import Pipeline

    client = FakeClient(reply="You could rest a little each evening.", translate="I cannot sleep at night")
    seen = _spy(client)
    p = Pipeline(settings, CrisisDetector(KeywordDetector([]), LLMRiskClassifier(client)), retriever,
                 Generator(client, mode="english_then_translate"), KeywordDetector([]), load_messages(), [])
    p.respond("Sisobola kwebaka")
    systems = [m[0]["content"] for m in seen]
    assert "clear, simple English" in systems[2]          # reply written in English
    assert systems[3].startswith("Translate the user's text from English to")  # then translated
    assert seen[3][-1]["content"] == "You could rest a little each evening."


def test_invalid_generation_mode_rejected():
    import pytest
    from wummula.generator import Generator
    with pytest.raises(ValueError):
        Generator(FakeClient(), mode="wrong")


def test_default_generation_mode_is_english_then_translate():
    from wummula.config import load_settings
    from wummula.generator import Generator
    assert Generator(FakeClient()).mode == "english_then_translate"
    assert load_settings().generation.mode == "english_then_translate"
