# Evaluating LLM Outputs on a Budget

A useful evaluation does not need a large labeling team or an elaborate scoring system. It needs a clear deployment decision, a small set of checks that catch expensive mistakes, and enough evidence to tell a real change from noise.

## Start with the decision

Write down what the evaluation will decide before collecting examples. For example: “Switch to the cheaper endpoint if task success does not fall by more than three percentage points and cost per successful task drops by at least 25%.” Set the acceptable quality loss in advance; otherwise, it is easy to change the standard after seeing the results.

Keep quality dimensions separate. A response can be fluent but factually unsupported, accurate but incomplete, or correct but formatted in a way that breaks your application. Track task success, factual support, and instruction compliance as distinct measures. Record critical failures, such as exposing private data or taking an unsafe action, separately. An average score should not be able to hide them.

For each dimension, use criteria someone can actually check. “Includes the three required fields” is more useful than “is high quality.” Write down examples of a pass, a partial pass, and a failure. If reviewers cannot agree on what a criterion means, refine it before labeling a large batch.

## Build a small, useful test set

Start with roughly 30 cases to find problems in the rubric, prompts, and evaluation code. Treat this as a pilot, not proof that a model is ready. Include ordinary requests, but also cases that reflect known risks: ambiguous instructions, long inputs, missing context, malformed data, and questions whose answers are absent from the supplied material.

If a rare failure would be costly, test it directly. A random sample of everyday traffic may contain too few examples to reveal it. Keep a separate count for each important slice, such as long inputs or missing context. If you deliberately include more rare cases than production traffic contains, report their results separately or weight them appropriately when calculating an overall estimate.

Keep a final holdout set that does not guide prompt changes or model selection. Once a test case influences a change, it has become development data. Repeated tuning against it can make the candidate look better on paper without improving its behavior on new requests.

## Automate what has a definite answer

Use ordinary code for checks with objective results: JSON parsing, required keys, exact constraints, executable tests, and whether a response includes a required value. These checks are cheap to repeat and easy to audit. They do not establish that an answer is factually correct or useful, but they can catch format and integration failures before anyone spends time reviewing prose.

Here is a small standard-library check for a response that must contain three fields:

```python
import json

def validate_response(text):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return False, f"invalid JSON: {exc.msg}"

    if not isinstance(data, dict):
        return False, "response must be a JSON object"

    required = {"answer", "sources", "confidence"}
    missing = required - data.keys()
    if missing:
        return False, f"missing fields: {sorted(missing)}"

    if not isinstance(data["answer"], str) or not data["answer"].strip():
        return False, "answer must be a non-empty string"
    if not isinstance(data["sources"], list):
        return False, "sources must be a list"
    if not isinstance(data["confidence"], (int, float)):
        return False, "confidence must be numeric"

    return True, "valid"

example = '{"answer":"Check the log first.","sources":[],"confidence":0.7}'
print(validate_response(example))
```

In a real application, check the exact constraints your code depends on. For example, also validate allowed confidence ranges, item types inside `sources`, and whether extra keys are acceptable. A response that passes schema validation can still contain a wrong answer.

## Compare candidates on the same inputs

Run both candidates on identical cases with the same tool access, retrieval setup, prompt version, and decoding settings. Save those settings alongside the outputs. Otherwise, a difference attributed to the model may have come from a changed system prompt or a different retrieval result.

For each case, record whether each candidate passed the rubric and, when possible, why it failed. Paired results are easier to interpret than two independent averages: they show which cases changed from pass to fail, or fail to pass. Report the number of cases along with rates, and avoid treating a small difference as decisive. With 100 cases, a two point difference is only two examples; that may not support the decision you need to make.

If a score or pass rate is close to your decision threshold, collect more examples from the cases that matter. Keep some randomly selected examples in the review mix, though. Reviewing only uncertain cases can miss confident errors in the evaluator itself.

A simple cost measure can keep the evaluation tied to the deployment goal:

```python
def cost_per_success(total_cost, passed, total):
    if total <= 0:
        raise ValueError("total must be positive")
    if not 0 <= passed <= total:
        raise ValueError("passed must be between 0 and total")
    if passed == 0:
        return None
    return total_cost / passed

# Example totals for one evaluation batch:
print(cost_per_success(total_cost=2.40, passed=80, total=100))
```

Include retries, judge calls, and human review in `total_cost` when they are part of the proposed workflow. The example’s output is a batch cost divided by successful cases; use the same accounting for each candidate. Latency and failure rates may also matter even when the per-success cost looks good.

## Use model judges carefully

A model judge can help compare answers on subjective criteria, but it is another model output to evaluate. It may favor longer responses, familiar phrasing, or whichever answer appears first. Hide candidate names, randomize answer order, and reverse the order for a subset of comparisons. Provide the judge with the rubric and necessary reference material, and ask it to identify concrete evidence for each decision.

Before scaling up, compare judge decisions with human labels on a small, representative subset. Have reviewers label independently where possible, then inspect disagreements. A judge that works well for “contains all required fields” may still be unreliable at checking specialized facts or subtle reasoning. Use executable checks or qualified human review for those cases.

If expert labels are unaffordable, narrow the claim. Automated checks can establish that outputs parse or pass a test suite; a model judge can provide provisional evidence about rubric-based quality. Neither alone proves broad correctness. Unresolved critical errors should receive human review.

## Watch for behavior changes after launch

An endpoint name is not a guarantee that behavior will remain fixed. Providers may change routing, serving configuration, safety behavior, or context limits. Keep a small set of safe prompts that can be replayed, and run a daily canary against them using fixed settings where supported. Twenty to one hundred prompts is a practical starting range for monitoring; the right number depends on how many important behaviors the set covers.

Save the requested model name and any returned model ID, API version, region, timestamp, latency, retry count, token usage, finish reason, and validation results. Store only the content needed for review, with private data removed or hashed where possible. Keep prompt and rubric versions so you can tell whether a change came from the service or your own application.

Compare canary results with a recorded baseline. Useful signals include structured validity, refusal and error rates, output length, latency, and rubric scores. Exact output matches are useful for deterministic tasks, but can be misleading when harmless wording changes are expected. Set investigation thresholds based on what would affect your application; a five point drop in schema validity may matter more than a change in average response length.

One failed run is a reason to inspect the samples. Repeated changes across runs, or simultaneous changes in independent signals, are stronger evidence of drift. Preserve the last known-good outputs and configuration so you can reproduce the comparison. Review the canary prompts periodically; a set that no longer resembles real requests can provide false reassurance.

## Checklist

- [ ] Define the deployment decision and acceptable quality loss before testing.
- [ ] Use observable rubric criteria and track critical failures separately.
- [ ] Include ordinary requests and targeted cases for costly failure modes.
- [ ] Keep an untouched holdout for the final comparison.
- [ ] Automate format and executable checks before paying for semantic review.
- [ ] Compare candidates on identical inputs and settings; report sample sizes.
- [ ] Calibrate model judges against human labels and audit disagreements.
- [ ] Count retries, review, and judging in cost per successful task.
- [ ] Save privacy-safe request metadata and run a fixed canary after launch.