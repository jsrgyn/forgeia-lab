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


def current():
    """Contexto W3C da operação em curso, para acompanhar trabalhos em fila."""
    c=trace.get_current_span().get_span_context()
    return f'00-{trace.format_trace_id(c.trace_id)}-{trace.format_span_id(c.span_id)}-01' if c.trace_id else ''


@contextmanager
def resume(parent,name):
    """Retoma o contexto guardado na fila. Valor inválido inicia outro trace, sem erro."""
    import re
    m=re.fullmatch('00-([0-9a-f]{32})-([0-9a-f]{16})-[0-9a-f]{2}',str(parent or ''))
    if not m or not int(m[1],16):
        with span(name):yield
        return
    with trace.use_span(trace.NonRecordingSpan(trace.SpanContext(int(m[1],16),int(m[2],16),True)),record_exception=False,set_status_on_exception=False):
        with span(name):yield
