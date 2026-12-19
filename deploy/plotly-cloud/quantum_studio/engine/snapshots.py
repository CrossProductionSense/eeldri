# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Step-by-step state inspection and circuit prefix state calculation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional

from quantum_studio.domain.models import CircuitDocument
from quantum_studio.engine.simulator import IdealPreviewResult, compute_ideal_preview


@dataclass
class InspectionStep:
    step_index: int
    total_steps: int
    current_slot: int
    active_operations: List[str]  # IDs of operations active at this slot
    preview: Dict[str, Any]


def get_inspection_steps_count(doc: CircuitDocument) -> int:
    """Return total number of inspection slots (from 0 to max_slot + 1)."""
    if not doc.operations:
        return 1
    return doc.get_max_slot() + 1


def inspect_circuit_at_step(doc: CircuitDocument, step_index: int) -> InspectionStep:
    """Evaluate the state of the circuit after operations up to step_index (inclusive)."""
    total_steps = get_inspection_steps_count(doc)
    bounded_step = max(0, min(step_index, total_steps - 1))

    # Construct sub-circuit containing operations up to bounded_step
    prefix_doc = CircuitDocument(
        name=f"{doc.name} (Step {bounded_step})",
        num_qubits=doc.num_qubits,
        num_clbits=doc.num_clbits,
        alignment=doc.alignment,
        operations=[op for op in doc.operations if op.slot <= bounded_step],
    )

    active_ops = [op.id for op in doc.operations if op.slot == bounded_step]
    preview = compute_ideal_preview(prefix_doc)

    return InspectionStep(
        step_index=bounded_step,
        total_steps=total_steps,
        current_slot=bounded_step,
        active_operations=active_ops,
        preview=preview.to_dict(),
    )
