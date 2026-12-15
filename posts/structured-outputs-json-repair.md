# Structured Outputs and JSON Repair

Structured output features can make model responses easier to consume, but they do not make the resulting data trustworthy. A reliable system checks response status, parses strictly, validates the contract and business rules, and repairs only changes that cannot alter meaning.

## Start with a contract

A useful contract says more than “return JSON.” Define required and optional fields, types, allowed values, size limits, and what happens to unknown fields. Decide explicitly whether a field can be `null`; a missing field and a field whose value is `null` often mean different things.

For example, an invoice line might require a string product ID, a nonnegative integer quantity, and a nonnegative number for the unit price. If the currency must match the invoice header, that is a separate rule. A schema can describe many structural constraints, but cross-field rules and current business conditions usually belong in application code.

Use schema-constrained generation when the model API supports it. Check which parts of JSON Schema the specific model and API configuration enforce. Support for unions, bounds, enums, and unknown-field rules varies. Test the configured endpoint with invalid cases; validating the schema locally does not prove that generation will enforce every constraint.

Treat generation constraints as one layer of defense. They reduce formatting errors, but they cannot establish that a value is true, supported by evidence, current, or safe to act on.

## Check completion before parsing

A response that ends in the middle of an object may be truncated because of a token limit, stream interruption, or transport failure. Adding a closing brace might make it parse, while leaving out required information. Check the provider’s completion status, refusal state, and any stream or transport errors before parsing. Handle an incomplete response as incomplete; don’t pass it to a repair step and hope for the best.

Also set practical limits at the boundary: maximum response size, request timeout, and a small retry budget. If a response fails, record the failure category. For a retry, provide concise, actionable feedback such as `items[2].quantity must be an integer`. Validate the new response from the beginning. If information is missing, ask for it or return a clear failure instead of inventing a value.

## Parse strictly

Standard JSON parsing checks syntax, not whether the data matches your contract. It can also hide ambiguity. In Python, `json.loads` normally accepts duplicate object keys and keeps the last value. It accepts nonstandard constants such as `NaN` by default as well. If those behaviors matter, reject them explicitly:

```python
import json

def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")

def parse_strict(text):
    return json.loads(
        text,
        object_pairs_hook=reject_duplicate_keys,
        parse_constant=reject_constant,
    )

payload = parse_strict('{"account_id": "00123", "active": true}')
```

Keeping identifiers as strings avoids losing leading zeros and prevents problems in runtimes that cannot precisely represent very large integers. Rejecting duplicate keys matters when two components might interpret the same payload differently.

## Validate after parsing

After parsing, check types, allowed values, bounds, and required fields. Be careful with implicit conversions: in Python, `bool` is a subclass of `int`, so `isinstance(True, int)` is true. If a field must be an integer but not a boolean, check its type directly.

Here is a small standard-library example:

```python
def validate_invoice_line(value):
    if type(value) is not dict:
        raise ValueError("invoice line must be an object")

    allowed = {"product_id", "quantity", "unit_price"}
    if set(value) != allowed:
        raise ValueError("invoice line has missing or unknown fields")

    if type(value["product_id"]) is not str or not value["product_id"]:
        raise ValueError("product_id must be a nonempty string")

    if type(value["quantity"]) is not int or value["quantity"] < 0:
        raise ValueError("quantity must be a nonnegative integer")

    price = value["unit_price"]
    if type(price) not in (int, float) or price < 0:
        raise ValueError("unit_price must be a nonnegative number")

    return value

line = validate_invoice_line({
    "product_id": "SKU-42",
    "quantity": 3,
    "unit_price": 12.5,
})
```

A production contract may need stricter numeric handling, such as `Decimal` for currency, and explicit limits on string length, array size, and nesting. Unknown fields are a policy choice: rejecting them catches unexpected output early, while allowing them can help with forward compatibility. Whichever policy you choose, make it deliberate and consistent across components.

Then enforce domain rules in ordinary code: for example, whether an invoice currency matches an account, whether a date range is valid, or whether a requested operation is allowed for the current user. Check authorization against current application state immediately before consequential actions. A valid payload is still only a proposal; state may change between validation and execution. Transactions or idempotency keys can help prevent partial or duplicated effects when an operation is retried.

## Keep repair narrow

Repair is appropriate for a mechanical formatting defect with one unambiguous correction. Removing a trailing comma before a closing bracket or brace is an example. Changing `"unknown"` to `0`, guessing a customer ID, or replacing an unsupported enum value changes meaning. Reject those cases or request a new response with specific feedback.

A repair function should be small, bounded, and followed by the same strict parsing and validation as any original response. This example removes commas that occur outside strings immediately before `]` or `}`:

```python
def remove_trailing_commas(text):
    if len(text) > 100_000:
        raise ValueError("JSON input is too large")

    output = []
    in_string = False
    escaped = False
    i = 0

    while i < len(text):
        char = text[i]

        if in_string:
            output.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            i += 1
            continue

        if char == '"':
            in_string = True
            output.append(char)
            i += 1
            continue

        if char == ",":
            next_index = i + 1
            while next_index < len(text) and text[next_index].isspace():
                next_index += 1
            if next_index < len(text) and text[next_index] in "]}":
                i += 1
                continue

        output.append(char)
        i += 1

    return "".join(output)

fixed = remove_trailing_commas('{"tags": ["a", "b",],}')
data = parse_strict(fixed)
```

This handles that specific defect; it is not a general JSON repair tool. It does not fix truncation, missing fields, or invalid values. Keep the original response and record whether a payload was accepted unchanged, repaired, or regenerated. Store error categories and schema versions where useful, while redacting secrets and personal data from logs.

## Treat strings as untrusted

Schema-valid strings can still contain malicious HTML, SQL fragments, or instructions that try to influence another model or tool. Escape text for its output context, use parameterized queries, and apply authorization checks independently. Never execute returned text as code or treat it as permission to perform an action.

## Checklist

- Define required fields, types, enums, bounds, nullability, and unknown-field policy.
- Check refusals, completion status, timeouts, and transport errors before parsing.
- Parse strictly; reject duplicate keys and nonstandard constants when ambiguity matters.
- Validate structure, then business rules, permissions, and current state.
- Repair only documented mechanical defects; revalidate every repaired payload.
- Bound retries and input size, preserve provenance, and redact sensitive logs.