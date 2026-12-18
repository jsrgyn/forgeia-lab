"""Bounded local trace records. Never pass user input or exception bodies."""
from contextlib import contextmanager
from collections import deque,Counter
from time import perf_counter
from secrets import randbits
from opentelemetry import trace

recent=deque(maxlen=200)
counts=Counter()


@contextmanager
def span(name):
    parent=trace.get_current_span().get_span_context()
    ctx=trace.SpanContext(parent.trace_id or randbits(128),randbits(64),False)
    start=perf_counter()
    with trace.use_span(trace.NonRecordingSpan(ctx),record_exception=False,set_status_on_exception=False):
        try:
            yield
        finally:
            counts[name]+=1
            recent.append(dict(operation=name,trace=trace.format_trace_id(ctx.trace_id),
                               span=trace.format_span_id(ctx.span_id),ms=round((perf_counter()-start)*1000,3)))
