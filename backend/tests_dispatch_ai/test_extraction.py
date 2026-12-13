from dispatch_ai.services.extraction import extract_delay_info


def test_rule_based_detects_traffic_and_minutes():
    result = extract_delay_info("em kẹt xe ngã tư Hàng Xanh, trễ khoảng 15 phút")
    assert result["source"] == "rule"
    assert "kẹt xe" in result["reason"].lower() or "ùn tắc" in result["reason"].lower()
    assert result["extra_minutes"] == 15


def test_rule_based_detects_hours_and_minutes():
    result = extract_delay_info("xe hỏng, chắc trễ 1 tiếng 20 phút")
    assert result["source"] == "rule"
    assert result["extra_minutes"] == 80


def test_rule_based_unknown_reason_when_no_keyword():
    result = extract_delay_info("chưa rõ tình hình")
    assert result["source"] == "rule"
    assert result["extra_minutes"] is None
    assert "Khác" in result["reason"]


def test_empty_message_returns_no_content():
    result = extract_delay_info("   ")
    assert result["reason"] == "Không có nội dung"
    assert result["extra_minutes"] is None


def test_ai_path_used_when_key_and_sdk_available(monkeypatch):
    import dispatch_ai.services.extraction as extraction_mod

    monkeypatch.setattr(extraction_mod, "ANTHROPIC_API_KEY", "fake-key")

    class _Block:
        type = "text"
        text = '{"reason": "Tai nạn giao thông", "extra_minutes": 30}'

    class _Resp:
        content = [_Block()]

    class _Messages:
        def create(self, **kwargs):
            return _Resp()

    class _FakeClient:
        def __init__(self, api_key):
            self.messages = _Messages()

    fake_anthropic = type("fake_anthropic_module", (), {"Anthropic": _FakeClient})
    monkeypatch.setitem(__import__("sys").modules, "anthropic", fake_anthropic)

    result = extraction_mod.extract_delay_info("có chuyện gì đó xảy ra trên đường")
    assert result["source"] == "ai"
    assert result["reason"] == "Tai nạn giao thông"
    assert result["extra_minutes"] == 30


def test_ai_path_falls_back_on_error(monkeypatch):
    import dispatch_ai.services.extraction as extraction_mod

    monkeypatch.setattr(extraction_mod, "ANTHROPIC_API_KEY", "fake-key")

    class _FakeClient:
        def __init__(self, api_key):
            raise RuntimeError("boom")

    fake_anthropic = type("fake_anthropic_module", (), {"Anthropic": _FakeClient})
    monkeypatch.setitem(__import__("sys").modules, "anthropic", fake_anthropic)

    result = extraction_mod.extract_delay_info("em kẹt xe, trễ 10 phút")
    assert result["source"] == "rule"
    assert result["extra_minutes"] == 10
