"""Settings, limits and what ADK makes of a cut answer."""

import pytest
from cut import CALLS, cut
from google.adk.models import LlmResponse
from google.genai import types
from settings import desk


def test_the_settings_belong_to_the_agent():
    config = desk.generate_content_config
    assert config.max_output_tokens == 2_000
    level = config.thinking_config.thinking_level
    assert level == types.ThinkingLevel.LOW


def test_a_high_limit_changes_nothing():
    assert cut(2_000)[:3] == (len(CALLS), 0, 0)


def test_no_call_gets_lost():
    for limit in (500, 200, 100):
        assert sum(cut(limit)[:3]) == len(CALLS)


def test_cut_while_thinking_is_an_error_without_words():
    answer = types.GenerateContentResponse(
        candidates=[types.Candidate(finish_reason="MAX_TOKENS")]
    )
    response = LlmResponse.create(answer)
    assert response.content is None
    assert response.error_code == types.FinishReason.MAX_TOKENS


def test_careful_a_wrong_level_name_is_only_a_warning():
    with pytest.warns(UserWarning, match="not a valid"):
        types.ThinkingConfig(thinking_level="very low")
