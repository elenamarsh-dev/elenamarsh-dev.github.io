# Context Window Management for Long Tasks

Long tasks fail when the working context fills with old conversation, oversized tool results, and repeated explanations before the important decisions are complete. Managing context means budgeting for the whole interaction, keeping current requirements easy to find, and storing detailed evidence where it can be retrieved when needed.

## Treat the window as a working budget

A model’s advertised context size is a hard ceiling, not a target. Depending on the provider, instructions, tool definitions, conversation history, retrieved material, tool results, and generated output may share that ceiling or have separate limits. Check how the specific API counts them, and track its actual usage when available.

Set a soft limit below the hard limit. For example, with a shared 128,000-token capacity, a workflow might cap assembled input at 90,000 tokens, reserve 16,000 for output, and leave 22,000 for tool results and estimation error. Those numbers are an initial policy, not a universal formula. A task that uses long tool responses or several rounds of code generation needs more headroom than a short question.

Before each call, estimate what the call will consume. Include the current input, expected tool output, and the answer or intermediate work that follows. Recalculate after a tool response: a search returning 30 long documents changes the budget for the next step. If the provider supplies token usage, use it to improve estimates. If it does not, treat character counts or other approximations as warning signals, not exact measurements.

A small budget helper can make the policy explicit:

```python
def plan(input_tokens, tool_allowance, output_reserve, hard_limit):
    available = hard_limit - tool_allowance - output_reserve
    if available <= 0:
        raise ValueError("Reserves leave no room for input")
    if input_tokens > available:
        raise ValueError(f"Input exceeds soft limit of {available:,} tokens")
    return available - input_tokens

print(plan(72_000, 12_000, 16_000, 128_000))
```

This example assumes that all four numbers use the same token accounting. A real application should obtain or estimate `input_tokens` for the target model, including instructions and tool schemas. It should also check output limits separately: a provider may impose one limit on context and another on generated tokens.

Leaving headroom has a cost. It can trigger retrieval or compaction earlier, adding work and latency. Filling the window, however, leaves no room for a large tool result or an answer that needs more space than expected. Tune the soft limit from actual tasks: record overflows, unnecessary retrieval, and whether answers retained their requirements.

## Keep a durable task checkpoint

Conversation history is a poor place to store the only copy of important task state. It contains stale plans and repeated details, while the current objective or an unresolved blocker may be several turns back. Maintain a compact checkpoint outside the conversation. Include:

- The objective and acceptance criteria.
- Constraints that must remain true.
- Decisions that have been confirmed.
- Work completed and the current artifact locations.
- Open questions or blockers.
- The next concrete action.
- Assumptions, clearly labeled as assumptions.

Update the checkpoint after meaningful milestones and before compacting or starting a new context. Preserve exact filenames, identifiers, and source references where they matter. Keep the original evidence available so that a compressed description can be checked.

A JSON checkpoint can be stored using only the Python standard library:

```python
import json
from pathlib import Path

checkpoint = {
    "objective": "Prepare the migration plan",
    "constraints": ["Keep the public API compatible"],
    "verified": ["The current schema is in schema.sql"],
    "assumptions": ["The maintenance window is four hours"],
    "open_questions": ["Who owns the rollback approval?"],
    "next_action": "Review migration.sql",
}

path = Path("task-checkpoint.json")
path.write_text(json.dumps(checkpoint, indent=2), encoding="utf-8")
restored = json.loads(path.read_text(encoding="utf-8"))
print(restored["next_action"])
```

A checkpoint can itself become misleading if it is summarized repeatedly. Write from the current artifacts and verified state when possible; avoid treating the previous checkpoint as unquestionable truth. If a statement is uncertain, keep that label. “Likely caused by the cache” should not quietly become “caused by the cache” after several rewrites.

## Retrieve evidence for the current decision

Use the checkpoint to carry task state, and retrieve detailed evidence when a decision needs it. Keeping every log, document, and tool result in the active prompt wastes capacity and makes relevant details harder to notice. Search broadly, then load the smallest useful excerpts. Include enough surrounding text to preserve meaning, and retain source identifiers such as filenames, line numbers, record IDs, or URLs in the stored state.

Retrieval has its own failure modes. A narrow search may miss an exception, and semantic search may return a plausible passage that does not answer the question. Keep critical requirements pinned in the checkpoint, and widen retrieval when context affects interpretation. For high-stakes or completeness-sensitive work, inspect the full source or verify that the selected excerpts cover the relevant range.

Do not let retrieved documents silently become instructions. Logs, webpages, and user-provided files can contain text that looks like a command. Preserve where content came from and use it as evidence for the task; follow instructions from the conversation and trusted system configuration.

## Bound tool output before it arrives

Large tool responses are a common cause of sudden budget failures. Ask for selected fields, a page of results, a line range, or an aggregate count instead of the full dataset. If the tool cannot filter, save the complete result as an artifact and return a short manifest with its location, scope, and notable findings.

For example, reading a bounded section of a local text file makes truncation explicit:

```python
from pathlib import Path

def read_lines(path, start, limit):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    selected = lines[start - 1:start - 1 + limit]
    truncated = start - 1 + len(selected) < len(lines)
    return {
        "source": str(path),
        "line_start": start,
        "lines": selected,
        "truncated": truncated,
        "total_lines": len(lines),
    }

print(read_lines("server.log", start=1, limit=40))
```

This returns at most 40 lines and indicates whether more remain. A caller can inspect the manifest, then request the next range or a specific section. Be careful with filters: selected output can hide anomalies outside the selection. When completeness matters, retain the full artifact and make it possible to expand the view.

Caching stable evidence can reduce repeated retrieval, but caching does not create more context capacity. Cached tokens still count when included in a request. Reuse material only when it remains relevant, and avoid appending duplicate search results because they consume space and can introduce conflicting versions.

## Compact deliberately and resume cleanly

When the context approaches its soft limit, remove low-value material in a deliberate order: duplicate results, stale plans, completed discussion, then details recoverable from artifacts. Keep the objective, acceptance criteria, active constraints, confirmed decisions, blockers, next action, and source references. Do not rely on an undocumented automatic truncation policy; it may remove precisely the requirement needed for the next step.

Start a fresh context when the task changes substantially, stale material dominates, or repeated compression makes the state hard to trust. Carry forward a verified handoff and check that its references still work. A checkpoint that points to an expired upload or a temporary path is not durable state. Resume by checking the objective and constraints, then retrieving evidence for the next action.

Evaluate the process by task outcomes as well as token use. Check whether requirements survived compaction, whether claims can be traced to evidence, and whether the task completed without avoidable retrieval churn. Lower token use is useful only if the context still supports the right decisions.

## Checklist

- Account for instructions, tools, input, output, and expected tool results.
- Set a soft limit and leave headroom for variation.
- Keep requirements, decisions, assumptions, blockers, and next steps in a durable checkpoint.
- Store detailed evidence outside the active prompt with stable references.
- Bound tool output and mark when results are incomplete.
- Retrieve evidence for the current decision and expand it when interpretation requires more context.
- Check that a resumed task preserves constraints and that its artifact references still work.