# Streaming Responses Without Tears

Streaming can make a slow operation feel responsive, but it also turns one response into a sequence of events that can be interrupted, delayed, or misread. A reliable implementation defines what each event means, detects whether the stream finished, and limits the work and memory it can consume.

## A chunk is not a message

A network read returns whatever bytes happened to arrive together. One read might contain half an event; the next might contain the rest and two more events. A UTF-8 character can also be split across reads. Parsing JSON or updating the interface for each raw chunk will eventually break.

Choose a framing protocol and parse it before processing the content. Server-Sent Events (SSE) is a practical choice for one-way updates from server to browser. Each event ends with a blank line, fields are separated from their values by a colon, and multiple `data:` lines belong to the same event. Line endings may be LF or CRLF. An SSE comment, which starts with `:`, can serve as a heartbeat and is not an application event.

Libraries such as `requests` can handle byte decoding and line boundaries. The client still needs to assemble lines into events and interpret the event type. Here is a small client for an SSE endpoint that sends JSON in its `data` field and ends with a named `done` event:

```python
import json
import requests

url = "http://localhost:8000/events"

with requests.get(url, stream=True, timeout=(5, 90)) as response:
    response.raise_for_status()
    if response.headers.get("Content-Type", "").split(";")[0] != "text/event-stream":
        raise RuntimeError("Expected an SSE response")

    fields = {}

    for line in response.iter_lines(decode_unicode=True):
        if line == "":
            if fields:
                event = fields.get("event", "message")
                data = "\n".join(fields.get("data", []))
                if event == "done":
                    break
                if event == "error":
                    raise RuntimeError(data)
                if data:
                    print(json.loads(data))
                fields = {}
            continue

        if line.startswith(":"):
            continue

        name, separator, value = line.partition(":")
        if separator and value.startswith(" "):
            value = value[1:]
        if name == "data":
            fields.setdefault("data", []).append(value)
        elif name in ("event", "id"):
            fields[name] = value
```

`iter_lines()` yields lines, not events, so the code keeps fields until it sees the blank-line delimiter. The connect timeout limits how long establishing a connection may take; the read timeout limits how long a read can wait. Pick the read timeout based on the longest expected quiet period, and send heartbeats more often than the relevant network idle timeout.

## Completion needs a signal

A closed connection does not tell you whether the work finished. The server may have completed normally, crashed after sending most of the output, or been cut off by a proxy. Give the protocol an explicit terminal event such as `done` or `error`. Mark the response complete only after receiving `done`. If the connection ends first, classify it as interrupted.

Validate authentication and request inputs before starting the response. Once HTTP headers have been sent, the server cannot change the status code to report a later failure. If the stream is still writable, send an `error` event with a safe message and a request ID that can be matched to server logs. Do not put provider credentials or internal exception details in that event.

A minimal SSE server can look like this:

```python
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        if self.path != "/events":
            self.send_error(404)
            return

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache, no-transform")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()

        try:
            for word in ("A", "stream", "is", "a", "sequence."):
                payload = json.dumps({"text": word})
                self.wfile.write(f"data: {payload}\n\n".encode("utf-8"))
                self.wfile.flush()

            self.wfile.write(b"event: done\ndata: {}\n\n")
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            return

    def log_message(self, format, *args):
        pass

ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
```

Save this as a Python file and run it, then point the client above at `/events`. It demonstrates framing and flushing, but it is not a production server: production code also needs authentication, request limits, logging, and a server or hosting platform that supports long-lived responses.

## Check the whole delivery path

Calling `flush()` only asks your application server to send buffered bytes onward. Compression middleware, a reverse proxy, a CDN, or the hosting platform can still buffer them. SSE responses usually need `Content-Type: text/event-stream`. `Cache-Control: no-cache, no-transform` and, for nginx, `X-Accel-Buffering: no` can help, but headers do not guarantee that every intermediary will stream.

Test through the deployed route, not only on localhost. For example, `curl -N https://your-host.example/events` disables curl’s output buffering so you can see whether events arrive incrementally. Check the actual production configuration for response buffering, maximum connection duration, and idle timeouts. If a platform closes an otherwise healthy connection after a fixed period, heartbeats may help with idle timeouts but cannot extend a hard maximum duration.

## Treat interruption as a normal outcome

A disconnected browser should not leave costly upstream work running. Propagate cancellation from the client connection to the operation that produces the response. Set a maximum duration, limit output size, and stop producing data if the client has gone away. Also respect backpressure: if a client reads slowly, the server should pause or cancel work instead of piling bytes into an unbounded queue.

Retries need the same care. Repeating a request may produce different output, duplicate side effects, or add cost. Do not silently append a fresh result to partial text. If retrying is safe, make the retry explicit or replace the partial result. For resumable delivery, store events and replay them from a cursor or event ID; an SSE connection by itself does not retain history.

## Detect incomplete output

Record a request ID, duration, time to first content, outcome, retry count, and any provider finish reason or output limit. Classify a response as incomplete if it ends without the terminal event, times out, hits an output limit, or fails task-specific validation. A plausible last sentence is not proof of completion.

For structured output, parse and validate the completed result before treating it as usable. If parsing fails, keep the partial result for diagnostics and return a controlled error or make one bounded repair attempt. For tasks with a required closing marker or section, validate that requirement explicitly.

Starting operational thresholds might be a 30-second idle timeout, at most one retry, and an alert when incomplete responses exceed 2% over 15 minutes with at least 50 requests. These are examples to tune by workload and provider. A small sample can make percentages misleading; compare similar requests and inspect output-limit hits separately. Respect rate-limit responses and `Retry-After`, and use backoff with jitter if a retry is appropriate.

## Keep the interface honest

Partial Markdown is often malformed while it streams: an unfinished code fence can change how following text renders. For a simpler interface, show escaped plain text during generation and format it after `done`. If rendering Markdown incrementally, throttle updates, sanitize the result, and render once more at completion. Treat streamed content as untrusted, especially links and generated HTML.

Batch UI updates rather than rerendering for every token. Updating every 50–100 milliseconds is a reasonable starting point; adjust it based on the interface and device. Show a clear in-progress state, distinguish interruption from success, and make partial content visibly provisional.

Use SSE when the server sends events in one direction. Native `EventSource` is convenient for GET requests, but it cannot send a request body or arbitrary authorization headers. Streamed `fetch()` works well when the client needs a POST body or custom headers; it still requires correct framing and parsing. Choose WebSockets when the application needs ongoing two-way communication, not just incremental server output.

## Checklist

- Define event types, payloads, ordering, and the terminal event.
- Parse complete protocol frames, not raw network chunks.
- Test split characters, fragmented events, and multiple events per read.
- Verify streaming through the deployed proxy and hosting path.
- Bound idle time, total duration, output size, and queued data.
- Cancel upstream work when the client disconnects.
- Treat EOF before `done` as incomplete, and validate completed output.
- Make retry behavior explicit and safe for the operation.
- Render streamed content as untrusted and batch interface updates.