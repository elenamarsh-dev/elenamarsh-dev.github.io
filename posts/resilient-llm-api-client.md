# Building a Resilient OpenAI-Compatible API Client

An OpenAI-compatible endpoint can make it easy to switch providers, but the label does not guarantee identical behavior. A resilient client needs bounded time and retries, clear rules for uncertain outcomes, and checks for the features the application actually uses.

## Decide what “compatible” means

Providers may differ in supported endpoints, model names, tool-call formats, streaming events, parameter handling, and error responses. A request that works for ordinary chat may still fail when it uses tools, JSON output, streaming, or a particular usage field.

Write down the features your application depends on and test each provider and model against them. Treat parameters as part of that contract: if a provider rejects a required parameter, return a clear error instead of silently dropping it and changing the request’s meaning.

Keep provider-specific details in a small adapter or configuration layer. Map your application’s model names to each provider’s names, and make unsupported features explicit. Changing a base URL alone is a useful configuration shortcut, not evidence that two services behave the same way.

## Put a budget around each call

A request needs an end-to-end deadline as well as connection and read timeouts. A connection timeout limits how long the client waits to connect; a read timeout limits how long it waits for data. Those values do not always impose a strict wall-clock limit on a response that arrives in pieces, so check the behavior of the HTTP library you use.

Retries must fit within the same operation budget. Otherwise, each attempt can get a fresh timeout and turn a short call into a long wait. Pick one retry owner: if the SDK, proxy, and application all retry independently, their attempts can multiply.

For a small client, a reasonable starting point is three total attempts, a 30-second operation budget, a short connection timeout, and a read timeout capped by the remaining time. Tune these values to the application’s latency needs. A user-facing request may need a tighter deadline than a background job.

Here is a synchronous example using `requests`. It retries connection failures and selected statuses with exponential backoff and full jitter, and honors a numeric or date-form `Retry-After` value when it fits the remaining budget.

```python
import os
import random
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests


def retry_after_seconds(value):
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            when = parsedate_to_datetime(value)
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            return max(0.0, (when - datetime.now(timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return None


def create_chat_completion(base_url, model, prompt):
    url = base_url.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {os.environ['API_KEY']}"}
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }

    deadline = time.monotonic() + 30.0
    retryable_statuses = {408, 429, 502, 503, 504}

    for attempt in range(3):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("API operation deadline exceeded")

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=(min(3.0, remaining), min(20.0, remaining)),
                allow_redirects=False,
            )
        except (requests.ConnectionError, requests.Timeout):
            if attempt == 2:
                raise
            delay = random.uniform(0.0, min(4.0, 0.5 * (2 ** attempt)))
        else:
            if response.status_code not in retryable_statuses:
                response.raise_for_status()
                return response.json()

            if attempt == 2:
                response.raise_for_status()

            delay = retry_after_seconds(response.headers.get("Retry-After"))
            if delay is None:
                delay = random.uniform(0.0, min(4.0, 0.5 * (2 ** attempt)))
            response.close()

        if delay >= deadline - time.monotonic():
            raise TimeoutError("Retry delay exceeds remaining API deadline")
        time.sleep(delay)

    raise RuntimeError("API retry loop ended unexpectedly")


# Example:
# result = create_chat_completion(
#     "https://api.example.com/v1", "model-name", "Say hello."
# )
```

This example disables redirects so credentials are not forwarded to another destination. In production, constrain configured base URLs to approved HTTPS hosts. Also classify `429` responses using the provider’s error details: rate limiting may be temporary, while an exhausted billing quota will not recover after a short wait. The status code alone cannot tell you which case occurred.

The `requests` timeout is not a strict total deadline for every possible response pattern. For tighter guarantees, use a client and execution model that can enforce cancellation across the full operation. Regardless of library, include queueing, retry delays, and response reading in the application’s budget.

## Retry only failures that may recover

Connection resets and temporary server errors can be worth retrying. Authentication errors, permission failures, and invalid requests usually need a changed credential or request, so repeating them unchanged wastes time. A `500` can be transient or deterministic; use provider documentation and observed behavior to decide whether it belongs in the retry policy.

A timeout does not prove the server failed to finish the request. The server may have completed the generation after the client lost its connection. Retrying can incur another charge or repeat work. If the provider documents idempotency support for the endpoint, use a stable key for the same logical operation and check its scope and retention rules. Without that support, represent the result as uncertain and reconcile it if possible.

Backoff reduces pressure on a struggling service, while jitter helps avoid many clients retrying together. `Retry-After` is useful guidance, but it is not permission to wait past the caller’s deadline. Stop when the delay does not fit the remaining budget.

## Treat streaming as a separate failure mode

A streamed response can fail after some text has already reached the user. Restarting and appending a new generation may repeat text or produce a different answer. Unless the provider documents resumable streams, mark interrupted output as incomplete and offer an explicit restart.

For server-sent events, parse events incrementally rather than assuming each network chunk contains one complete event. Chunks may split a line or event across reads. Handle the provider’s documented completion marker, surface malformed or unknown events, and close the response when the consumer cancels. Do not report a stream as complete just because the connection ended.

Streaming also complicates deadlines: a read timeout often measures idle time between bytes, not total generation time. Track both the overall operation deadline and an idle limit suitable for the application.

## Protect tool actions outside the model call

Retrying generation and retrying a tool action are different decisions. If a model asks the application to send an email or create a record, a repeated generation may produce a different tool call. A model-generated call ID is not a reliable deduplication key across generations.

Assign a stable application-level identifier to each business operation. Store its execution state and result, and return the stored result when the same operation is requested again. Use transactional safeguards or the downstream service’s own documented idempotency mechanism for external side effects. For longer workflows, checkpoint confirmed steps and reconcile state before resuming after an ambiguous failure.

Bound concurrency and queue length as well. A retry policy can still overload your application if requests accumulate faster than they complete. When capacity is exhausted, reject or shed work clearly instead of allowing an unbounded backlog.

## Make failures observable

Record the provider, model, HTTP status, latency, attempt count, request ID, and whether completion is confirmed or uncertain. Avoid logging prompt content by default, and redact credentials and sensitive response data. These fields help distinguish a provider outage from bad configuration, a quota problem, or an application timeout.

Test the exact features and failure cases your client relies on: ordinary responses, tool calls, streaming interruptions, rate limits, invalid credentials, malformed responses, and slow connections. Include provider and model in that test matrix. Compatibility is a behavior you verify, not a property you can infer from a shared API shape.

## Checklist

- Set connection, read, and overall operation time limits.
- Choose one retry owner and cap attempts and elapsed time.
- Retry only selected transient failures; inspect rate-limit details.
- Use jitter, honor `Retry-After` within the remaining budget, and stop cleanly.
- Treat timed-out side effects as uncertain; use documented idempotency or reconciliation.
- Test the features you use against every supported provider and model.
- Record useful request metadata while redacting credentials and prompt content.
- Bound concurrency and queue length, and make incomplete streams explicit.