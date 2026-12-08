"""Vercel Python function. Vercel looks for a class named `handler`."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jobfeed.server import Handler as handler  # noqa: E402,F401
