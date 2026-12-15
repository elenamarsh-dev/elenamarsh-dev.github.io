# A Minimal Agent Loop in Python

An agent loop is a small control flow that lets a model choose between answering and calling a tool. The useful engineering work is around that loop: define a strict message format, limit what tools can do, handle failures as data, and stop predictably when the task is complete or the budget is exhausted.

## The basic shape

A minimal loop has four parts:

1. Send the task and available context to the model.
2. Inspect the model’s response.
3. Either return a final answer or execute one requested tool.
4. Send the tool result back and repeat.

The model should return a structured response. For example:

```json
{"type": "tool_call", "name": "read_file", "arguments": {"path": "README.md"}}
```

When it is finished, it should return:

```json
{"type": "final", "answer": "The requested summary is ready."}
```

The exact API format depends on the model provider. Keep that provider specific translation in a small adapter. The rest of the application can work with the two response types above.

A model response is untrusted input. It can contain an unknown tool name, missing arguments, the wrong data type, an oversized value, or malformed JSON. Validate it before calling anything.

## Start with narrow tools

The easiest tool to secure is one that has a small purpose and a small input surface. A `read_file` tool that can read files under one directory is easier to reason about than a general shell tool.

This example allows reads below a `workspace` directory and limits the returned content to 6,000 characters:

```python
from pathlib import Path

ROOT = Path("workspace").resolve()
MAX_OUTPUT = 6000

def read_file(arguments):
    if not isinstance(arguments, dict):
        raise ValueError("arguments must be an object")

    path = arguments.get("path")
    if not isinstance(path, str) or not path:
        raise ValueError("path must be a non-empty string")

    candidate = (ROOT / path).resolve()
    if candidate == ROOT or ROOT not in candidate.parents:
        raise ValueError("path is outside the workspace")

    text = candidate.read_bytes()[:MAX_OUTPUT].decode("utf-8", errors="replace")
    return text

TOOLS = {"read_file": read_file}

def run_tool(call):
    if not isinstance(call, dict):
        raise ValueError("tool call must be an object")

    name = call.get("name")
    arguments = call.get("arguments", {})

    if not isinstance(name, str) or name not in TOOLS:
        raise ValueError(f"unknown tool: {name!r}")

    result = TOOLS[name](arguments)
    if not isinstance(result, str):
        raise TypeError("tool results must be strings")

    return result[:MAX_OUTPUT]
```

Resolving the path before checking it matters. A simple string check can be defeated with values such as `workspace/../secrets.txt` or a symlink pointing outside the workspace.

Each additional tool should have a similarly clear boundary. A database tool might accept a record ID instead of arbitrary SQL. A network tool should allow only approved domains and use finite connect and read timeouts. With `requests`, for example, use a timeout such as `timeout=(3, 10)` rather than allowing a request to wait forever.

Tools that change state require more care. Sending an email, deleting a file, publishing content, or charging a payment should have an explicit confirmation step and a way to verify the outcome. A model saying “sent” is not proof that the external action succeeded.

## The loop needs a budget

The loop should have a hard step limit. Eight tool calls is a reasonable default for a small task, although a multi-file investigation may need more. A limit of zero would prevent useful work; an unlimited loop turns a model mistake into unbounded latency and cost.

The loop below accepts a `model` callable. The callable receives the conversation and returns one of the structured dictionaries described above. This keeps the control flow independent of a particular provider SDK.

```python
import json

def run_agent(task, model, max_steps=8):
    messages = [{"role": "user", "content": task}]
    seen_calls = set()

    for step in range(max_steps):
        reply = model(messages)

        if not isinstance(reply, dict):
            raise ValueError("model response must be an object")

        kind = reply.get("type")

        if kind == "final":
            answer = reply.get("answer")
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("final response needs a non-empty answer")

            return {
                "status": "complete",
                "answer": answer,
                "steps": step + 1,
            }

        if kind != "tool_call":
            raise ValueError(f"unknown response type: {kind!r}")

        call = {
            "name": reply.get("name"),
            "arguments": reply.get("arguments", {}),
        }
        signature = json.dumps(call, sort_keys=True)

        if signature in seen_calls:
            return {
                "status": "incomplete",
                "reason": "the model repeated an identical tool call",
                "transcript": messages,
            }
        seen_calls.add(signature)

        messages.append({"role": "assistant", "content": reply})

        try:
            result = run_tool(call)
        except (ValueError, TypeError, OSError, UnicodeError) as error:
            result = f"ERROR: {type(error).__name__}: {error}"

        messages.append({
            "role": "tool",
            "name": call["name"],
            "content": result,
        })

    return {
        "status": "incomplete",
        "reason": f"step limit of {max_steps} reached",
        "transcript": messages,
    }
```

A tool failure becomes a clear error result that the model can interpret. It may correct the arguments, choose another tool, or explain that it cannot continue. Returning an empty string hides the failure and encourages the model to invent an answer.

The example stops on an identical tool call. That catches a common infinite retry pattern: the model requests the same invalid operation repeatedly. Repetition detection should be adapted to the task. Repeating a read may be useful if the file could change, while repeating a failed payment request could create a duplicate charge. For consequential actions, record an operation ID and treat an unknown result as a state that needs reconciliation, not as permission to retry blindly.

## Completion means more than a final message

A `final` response is a useful protocol signal, but it is not sufficient proof that the requested outcome exists. Models can claim success too early.

Add checks outside the model when the task has an observable result. If the agent edits a file, verify that the file exists and contains the expected sections. If it creates a record, retrieve the record and check its ID. If it downloads an artifact, verify its size and format. These checks should be ordinary Python code with clear failure messages.

For tasks without a reliable external check, require the final response to include the result and a short status summary. The application can reject an empty answer, but it cannot automatically judge every claim inside the answer.

There are three useful stopping conditions:

- The model returns a valid final response.
- A required external condition passes.
- A safety or resource budget is exhausted.

When the second or third condition stops the loop, return an incomplete status. Include the reason and enough transcript or partial output for the caller to decide what happens next. Never silently turn “ran out of steps” into “completed successfully.”

## Handle temporary failures carefully

Retries are useful for temporary network failures, rate limits, and service unavailability. They are dangerous when the operation may already have succeeded.

Use a small capped retry policy, such as two retries with delays of 0.5 and 1.5 seconds. Retry only errors that the adapter can identify as temporary. A timeout while reading a response does not always mean that a write failed; the server may have processed it before the connection broke.

For read-only operations, a retry is usually straightforward. For writes, use an idempotency key when the external service supports one, or check the resulting state before trying again. The agent loop should receive a concise error such as `temporary network failure` or `operation status unknown`, rather than a large stack trace.

Keep tool output bounded. A file read, web page, browser console, or command log can consume the entire model context. Truncate output at the tool boundary and say that truncation occurred. A useful error or summary is better than silently dropping the end of a result.

## Logging and permissions

Log each step with the tool name, elapsed time, success or failure, and a request identifier. Avoid logging raw prompts, authorization headers, cookies, or complete tool results by default. Logs are often stored longer and accessed by more people than the agent conversation.

Give the model only the tools needed for the current task. Read-only tools can often run automatically. Actions that send messages, modify production data, spend money, or delete information should require an explicit application-level approval. The approval decision belongs in the program that owns the side effect, where it can be audited and enforced consistently.

A minimal loop is enough to build a useful prototype, but reliability comes from its boundaries. Strict response validation, narrow tools, finite budgets, honest error messages, and observable completion checks prevent most failures before they become expensive or confusing.

## Checklist

- [ ] Define explicit `tool_call` and `final` response formats.
- [ ] Validate tool names, argument types, and argument limits.
- [ ] Restrict file, network, database, and browser access.
- [ ] Set a hard step limit, such as eight calls.
- [ ] Cap tool output before adding it to the conversation.
- [ ] Return tool failures as clear error results.
- [ ] Detect repeated calls and unchanged failures.
- [ ] Retry only bounded, known temporary failures.
- [ ] Verify important outcomes outside the model.
- [ ] Report incomplete work when a budget or safety rule stops the loop.
- [ ] Keep secrets out of prompts and logs.