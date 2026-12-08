"""Vercel Python function: Vercel looks for a top-level class named `handler`."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jobfeed.server import Handler  # noqa: E402


class handler(Handler):
    pass
