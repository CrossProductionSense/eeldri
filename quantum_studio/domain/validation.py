# free signals: https://194-242-56-10.sslip.io/m/gh
"""Validation rules and diagnostic checks for quantum circuits."""

from __future__ import annotations

from typing import List, Optional

from quantum_studio.config import CONFIG
from quantum_studio.domain.gate_registry import get_gate_definition, parse_angle_expr
from quantum_studio.domain.models import CircuitDocument, Operation


class CircuitValidationError(ValueError):
    """Raised when an operation or circuit violates domain rules."""
    pass


def validate_operation(
    op: Operation,
    num_qubits: int,
    num_clbits: int,
    allow_unregistered: bool = False,
) -> None:
    """Validate a single operation against system constraints and gate definitions."""
    if not op.id:
        raise CircuitValidationError("Operation must have a non-empty unique ID.")

    gate_def = get_gate_definition(op.gate_id)
    if not gate_def and not allow_unregistered:
        raise CircuitValidationError(f"Unknown or unsupported gate ID: '{op.gate_id}'.")

    # Slot check
    if op.slot < 0 or op.slot >= CONFIG.max_slots:
        raise CircuitValidationError(
            f"Operation slot {op.slot} is out of bounds (allowed: 0 to {CONFIG.max_slots - 1})."
        )

    # Qubit index checks
    all_qs = op.targets + op.controls
    if len(all_qs) != len(set(all_qs)):
        raise CircuitValidationError(
            f"Duplicate qubit operands in operation {op.gate_id}: targets={op.targets}, controls={op.controls}."
        )

    for q in all_qs:
        if q < 0 or q >= num_qubits:
            raise CircuitValidationError(
                f"Qubit index {q} is out of range for a {num_qubits}-qubit circuit."
            )

    # Classical bit index checks
    for c in op.clbits:
        if c < 0 or c >= num_clbits:
            raise CircuitValidationError(
                f"Classical bit index {c} is out of range for a {num_clbits}-clbit circuit."
            )

    if gate_def:
        # Check targets count
        if gate_def.id == "barrier":
            # Barrier can span any number of targets >= 1
            if len(op.targets) < 1:
                raise CircuitValidationError("Barrier must target at least one qubit.")
        else:
            if len(op.targets) != gate_def.num_targets:
                raise CircuitValidationError(
                    f"Gate '{op.gate_id}' expects {gate_def.num_targets} target qubit(s), got {len(op.targets)}."
                )

        # Check controls count
        if len(op.controls) != gate_def.num_controls:
            raise CircuitValidationError(
                f"Gate '{op.gate_id}' expects {gate_def.num_controls} control qubit(s), got {len(op.controls)}."
            )

        # Check classical bits count
        if len(op.clbits) != gate_def.num_clbits:
            raise CircuitValidationError(
                f"Gate '{op.gate_id}' expects {gate_def.num_clbits} classical bit(s), got {len(op.clbits)}."
            )

        # Check parameters
        if len(op.params) != len(gate_def.params):
            raise CircuitValidationError(
                f"Gate '{op.gate_id}' expects {len(gate_def.params)} parameter(s) {gate_def.params}, got {len(op.params)}."
            )

        for p in op.params:
            try:
                parse_angle_expr(p)
            except Exception as e:
                raise CircuitValidationError(f"Invalid parameter value '{p}' for gate '{op.gate_id}': {e}")


def validate_circuit_document(doc: CircuitDocument) -> List[str]:
    """Validate full circuit document. Returns list of warning or error strings."""
    issues: List[str] = []

    if doc.num_qubits < 1 or doc.num_qubits > CONFIG.max_qubits:
        issues.append(f"Qubit count {doc.num_qubits} is outside allowed range [1, {CONFIG.max_qubits}].")

    if doc.num_clbits < 0 or doc.num_clbits > CONFIG.max_clbits:
        issues.append(f"Classical bit count {doc.num_clbits} is outside allowed range [0, {CONFIG.max_clbits}].")

    # Check for slot collisions (two operations occupying the same qubit at the same slot)
    qubit_slot_occupancy: dict[tuple[int, int], str] = {}
    for op in doc.operations:
        try:
            validate_operation(op, doc.num_qubits, doc.num_clbits)
        except CircuitValidationError as e:
            issues.append(f"Op {op.id} ({op.gate_id}): {e}")

        for q in op.all_qubits():
            key = (op.slot, q)
            if key in qubit_slot_occupancy:
                issues.append(
                    f"Collision at slot {op.slot}, qubit {q}: occupied by multiple operations ({qubit_slot_occupancy[key]} and {op.gate_id})."
                )
            else:
                qubit_slot_occupancy[key] = op.gate_id

    return issues
