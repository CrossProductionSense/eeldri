# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Undo/Redo history stack manager for CircuitDocument."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from quantum_studio.domain.models import CircuitDocument


class HistoryManager:
    """Manages undo and redo stacks for circuit documents."""

    def __init__(self, max_depth: int = 50):
        self.max_depth = max_depth
        self.undo_stack: List[Dict[str, Any]] = []
        self.redo_stack: List[Dict[str, Any]] = []

    def push(self, doc: CircuitDocument) -> None:
        """Push a new document state onto the undo stack, clearing the redo stack."""
        doc_dict = doc.to_dict()
        # Avoid duplicate pushes if state is identical to current top
        if self.undo_stack and self.undo_stack[-1] == doc_dict:
            return
        self.undo_stack.append(doc_dict)
        if len(self.undo_stack) > self.max_depth:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def undo(self, current_doc: CircuitDocument) -> Optional[CircuitDocument]:
        """Undo the last action, moving current state to redo stack."""
        if not self.undo_stack:
            return None
        self.redo_stack.append(current_doc.to_dict())
        prev_data = self.undo_stack.pop()
        return CircuitDocument.from_dict(prev_data)

    def redo(self, current_doc: CircuitDocument) -> Optional[CircuitDocument]:
        """Redo the last undone action, moving current state to undo stack."""
        if not self.redo_stack:
            return None
        self.undo_stack.append(current_doc.to_dict())
        next_data = self.redo_stack.pop()
        return CircuitDocument.from_dict(next_data)

    def can_undo(self) -> bool:
        return len(self.undo_stack) > 0

    def can_redo(self) -> bool:
        return len(self.redo_stack) > 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "undo_stack": self.undo_stack,
            "redo_stack": self.redo_stack,
            "max_depth": self.max_depth,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> HistoryManager:
        mgr = cls(max_depth=data.get("max_depth", 50))
        mgr.undo_stack = list(data.get("undo_stack", []))
        mgr.redo_stack = list(data.get("redo_stack", []))
        return mgr
