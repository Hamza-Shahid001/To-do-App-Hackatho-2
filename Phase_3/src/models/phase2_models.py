"""
Shared Models

Imports and re-exports models from Phase 2 for use in Phase 3.
"""

import sys
from pathlib import Path

# Add Phase 2 backend to Python path
phase_2_backend = Path(__file__).parent.parent.parent.parent / "Phase_2" / "backend"
sys.path.insert(0, str(phase_2_backend))

# Import Phase 2 models
from app.models.todo import Todo, TodoBase
from app.models.user import User, UserBase

# Re-export for convenience
__all__ = ["Todo", "TodoBase", "User", "UserBase"]
