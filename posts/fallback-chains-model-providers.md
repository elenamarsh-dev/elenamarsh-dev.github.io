# Fallback Chains Across Model Providers

A fallback chain sends a request to an alternate model provider when the preferred route cannot complete it. A useful chain also controls cost, latency, compatibility, data handling, and duplicate side effects across every attempt.

## Why fallback chains need design

A provider can fail in several ways. Its API may return a transient server error, reject a request because of rate limits, exceed a timeout, or accept the request while returning malformed output. The provider may also be healthy while your account has an expired credential or your request uses a feature that the selected model does not support.

These failures need different responses. A temporary `503` may justify switching providers. An invalid API key should usually fail immediately and alert an operator. A schema validation error may justify escalation to a stronger model, but blindly repeating the same prompt can reproduce the same bad result.

A fallback chain is therefore a bounded recovery path. It needs explicit rules for:

- Which providers are eligible for each task
- Which errors trigger another attempt
- How much time and money the whole task may consume
- Which request features must work on every route
- Whether a request can safely be repeated

Start with one primary provider and one configured fallback. Each additional provider adds adapters, credentials, monitoring, tests, policy review, and another set of behavior differences.

## Classify failures before switching

A practical classification has three broad groups.

**Retryable failures** are likely to improve after a short delay or on another provider. Examples include rate limits, connection resets, temporary DNS failures, and server responses in the `500` range. A retry may use the same provider if its response includes a useful retry delay; a fallback may be preferable when the provider is unavailable or its retry delay exceeds the request deadline.

**Non-retryable failures** usually indicate a problem with the request or configuration. Examples include invalid credentials, malformed JSON, unsupported parameters, excessive input size, and a missing required capability. Return these errors or route to a deliberately compatible alternative after changing the request. Repeating the same call only adds latency and may increase cost.

**Uncertain failures** occur when the client cannot tell whether the provider completed the request. A read timeout after a long generation is the important example. The server may have finished and the response may have been lost. Retrying a request that triggers an email, purchase, database write, or other external action can duplicate that action.

Keep this classification in code rather than relying on string matching throughout the application.

```python
from dataclasses import dataclass
from enum import Enum


class ErrorClass(Enum):
    RETRYABLE = "retryable"
    PERMANENT = "permanent"
    UNKNOWN = "unknown"


@dataclass
class ProviderError(Exception):
    status_code: int | None = None
    timed_out: bool = False


def classify(error: ProviderError) -> ErrorClass:
    if error.timed_out:
        return ErrorClass.UNKNOWN
    if error.status_code == 429 or (
        error.status_code is not None and error.status_code >= 500
    ):
        return ErrorClass.RETRYABLE
    if error.status_code in {400, 401, 403, 404, 413, 422}:
        return ErrorClass.PERMANENT
    return ErrorClass.UNKNOWN
```

The exact exception types will depend on the client library. The useful part is the policy boundary: the fallback controller receives a small, stable error vocabulary instead of provider-specific details.

## Put a deadline around the whole chain

Per-request timeouts are not enough. Suppose the primary gets 10 seconds, the fallback gets another 10 seconds, and each attempt has a connection retry. A user who expects a response within 12 seconds may wait much longer.

Set a total deadline, then give each attempt the remaining time. A common starting point is a 10 to 30 second total deadline for interactive text requests, with one primary attempt and one fallback attempt. Batch jobs can use different limits. The values should follow the product’s latency requirements and the model’s normal response time.

Backoff helps with rate limits and temporary server failures, but it consumes the same deadline. Use a small capped delay, such as 100 to 500 milliseconds for an interactive request, and honor a provider’s explicit retry-after value when it is shorter than the remaining budget.

```python
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def bounded_attempts(
    operations: list[Callable[[float], T]],
    total_timeout: float = 12.0,
) -> T:
    deadline = time.monotonic() + total_timeout
    last_error: Exception | None = None

    for operation in operations:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            return operation(remaining)
        except Exception as error:
            last_error = error

    if last_error is not None:
        raise last_error
    raise TimeoutError("fallback chain deadline expired")
```

In production, catch only the errors your policy allows to continue. The example shows deadline handling; it should not turn every programming bug into a provider fallback.

## Use adapters to contain provider differences

Providers often differ in authentication, message formats, token limits, tool calling, structured output, streaming behavior, and error responses. A model with a similar name at another provider is not automatically equivalent.

Define an internal request and response format. An adapter translates that format into each provider’s API and normalizes the result. For example, your application might require:

- A text answer
- A usage count when available
- A provider and model identifier
- A finish reason
- A validated JSON object for structured tasks

An adapter should reject unsupported features before making a call. If your request requires a tool call or strict JSON schema, the fallback must advertise that capability. Otherwise, return a clear error or use a separate route designed for plain text.

A small HTTP adapter can treat transport and status handling consistently:

```python
from typing import Any
import requests


def post_json(
    url: str,
    payload: dict[str, Any],
    timeout_seconds: float,
) -> dict[str, Any]:
    response = requests.post(url, json=payload, timeout=timeout_seconds)

    if response.status_code == 429 or response.status_code >= 500:
        raise RuntimeError(f"transient provider error: {response.status_code}")

    response.raise_for_status()
    body = response.json()
    if not isinstance(body, dict):
        raise ValueError("provider returned a non-object JSON response")
    return body
```

The adapter that calls this function can map the provider’s response into the internal format and raise typed errors for rate limits, authentication failures, invalid requests, and malformed responses. Keep provider URLs and credentials in configuration. Do not scatter them through business logic.

## Add cost-aware routing

Fallback is often discussed as an availability feature, but it is also a routing decision. A fallback may cost more than the primary, or a cheap first attempt may create extra validation and retry work.

Route by task type and required capability. A lower-cost model is often suitable for classification, extraction, formatting, short summaries, and routine tool selection. A stronger model may be appropriate for ambiguous requests, complex planning, code changes, or tasks that failed validation.

Use observable checks to trigger escalation:

- Required fields are missing
- The response fails a JSON schema
- A tool call contains invalid arguments
- A cited value does not match the tool result
- The answer exceeds a maximum length
- A domain rule rejects the result

A model’s self-reported confidence can be included as a signal, but it should not be the only gate. Confidence scores are not proof of correctness.

Calculate total route cost across the entire task. Include prompt tokens, output tokens, retries, tool calls, and any repair or summarization passes. A cheaper model that fails frequently may cost more after rework than a stronger model that succeeds on its first attempt.

Set budgets at the task level. For example, a request might allow two model attempts, a maximum output size, a fixed token budget, and a maximum number of tool calls. When a limit is reached, return partial progress or ask for more direction. A chain without stop conditions can become an escalation loop.

## Protect side effects

Model generation can be retried more safely than an external action. If a response requests “send this message” or “create this record,” separate planning from execution. Let the model produce a structured action, validate it, then execute it through application code.

For actions that may be retried, use an idempotency key derived from the task and action identity. The receiving system should record that key and return the existing result when it sees the same action again. If the provider supports idempotency keys, pass one consistently across retries.

A timeout does not prove that an action failed. Record whether the action reached the execution boundary, and make the reconciliation process explicit. This matters for payments, bookings, notifications, and any operation where duplication has real consequences.

## Apply the same policy to every provider

Fallback should not silently bypass your budget, privacy, or concurrency controls. Apply the same limits to all routes:

- Maximum input and output tokens
- Maximum task spend
- Allowed data classes
- Retention and logging rules
- Concurrency limits
- Tool permissions
- Regional or deployment restrictions

If a request contains sensitive data, the router needs enough metadata to exclude providers that are not approved for that data. Redacting content for a fallback can also change task quality, so validate the resulting request before sending it.

Cache stable work when it is safe. Document summaries, deterministic extraction results, and tool responses may be reusable, but cache keys should include the relevant prompt version, input identity, permissions, and freshness rules. A stale result can be cheaper than a new call while still being wrong for the current task.

## Observe the chain as one operation

Log a request or task identifier across all attempts. For each attempt, record the selected provider, model, capability route, start and end time, error class, token usage when available, and whether the result passed validation. Avoid logging prompts or outputs that contain sensitive data unless your data policy permits it.

Track fallback rate separately from overall success rate. A rising fallback rate can hide a failing primary provider until the fallback also becomes unavailable. Monitor deadline exhaustion, malformed responses, validation failures, cost per successful task, and duplicate action prevention.

Test the chain with controlled failures:

- Primary rate limiting
- Primary server errors
- Invalid credentials
- Unsupported features
- Slow responses and read timeouts
- Malformed provider output
- Fallback exhaustion
- A timed-out side effect that actually completed

A fallback chain is working when it fails predictably, stays within its limits, and gives operators enough information to fix the primary problem.

## Checklist

- Define retryable, permanent, and uncertain error classes.
- Set one total deadline and per-attempt timeouts.
- Start with one primary and one compatible fallback.
- Normalize provider responses through adapters.
- Validate structured output before accepting it.
- Route by capability and task difficulty, not model name alone.
- Count tokens, retries, tool calls, and repair work in total cost.
- Enforce budgets, permissions, data rules, and concurrency limits on every route.
- Use idempotency keys or separate planning from side effects.
- Log each attempt and alert on rising fallback rates.
- Test outages, rate limits, malformed output, timeouts, and duplicate requests.