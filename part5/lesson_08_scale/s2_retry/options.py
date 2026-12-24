"""How long do the real libraries wait? We ask them."""

import inspect

from google.adk.models import FallbackModel
from google.adk.plugins import (
    ReflectAndRetryModelPlugin,
    ReflectAndRetryToolPlugin,
)
from google.adk.workflow import RetryConfig
from google.genai import types
from google.genai._api_client import retry_args
from tenacity import RetryCallState


def google_genai(options, attempt):
    """One wait, from the real code of google-genai."""
    state = RetryCallState(None, None, (), {})
    state.attempt_number = attempt
    return retry_args(options)["wait"](state)


def adk_workflow(options, attempt):
    """One wait, from the real code of ADK."""
    return options.get_retry_delay(attempt)


def show(name, library, options):
    print(f"{name:<34}", end="")
    for attempt in (1, 2, 3, 4):
        waits = [library(options, attempt) for _ in range(2000)]
        text = f"{min(waits):.0f} to {max(waits):.0f} s"
        print(f"{text:>11}", end="")
    print()


def retries_of(plugin):
    settings = inspect.signature(plugin).parameters
    return settings["max_retries"].default


print(f"Wait before retry number {1:>18}{2:>11}{3:>11}{4:>11}")
show("HttpRetryOptions()", google_genai, types.HttpRetryOptions())
show(
    "HttpRetryOptions(jitter=8)",
    google_genai,
    types.HttpRetryOptions(jitter=8),
)
show("ADK workflow: RetryConfig()", adk_workflow, RetryConfig())
print()
tries = retry_args(None)["stop"].max_attempt_number
print("Without HttpRetryOptions:", tries, "try, no retry")
codes = sorted(FallbackModel.DEFAULT_STATUS_CODES)
print("FallbackModel goes on after:", codes)
for plugin in (
    ReflectAndRetryToolPlugin,
    ReflectAndRetryModelPlugin,
):
    number = retries_of(plugin)
    print(f"{plugin.__name__}: {number} retries, no waiting")
