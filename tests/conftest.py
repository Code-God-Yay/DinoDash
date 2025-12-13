# conftest for project-wide pytest configuration
import os
import sys

# Ensure the project's root is on sys.path so tests can import `src`.
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
