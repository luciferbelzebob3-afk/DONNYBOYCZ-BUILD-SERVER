"""Marian candidate, Qwen fallback; disagreement is not approval."""
from model import translate as qwen
def translate(source,context="",max_chars=None):
    from marian import translate as marian
    try:return marian(source,context,max_chars)
    except (ValueError,RuntimeError,OSError,ImportError):
        return qwen(source,context,max_chars)
