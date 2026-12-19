# free signals: https://194-242-56-10.sslip.io/m/gh
"""Deterministic command operations for mutating CircuitDocument."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, Union

from quantum_studio.config import CONFIG
from quantum_studio.domain.gate_registry import get_gate_definition
from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.domain.validation import CircuitValidationError, validate_operation


def add_operation(
    doc: CircuitDocument,
    gate_id: str,
    targets: List[int],
    controls: Optional[List[int]] = None,
    control_states: Optional[str] = None,
    clbits: Optional[List[int]] = None,
    params: Optional[List[Union[float, str]]] = None,
    slot: int = 0,
    label: Optional[str] = None,
    op_id: Optional[str] = None,
) -> Operation:
    """Add a new operation to the document at the given or next available slot."""
    controls = controls or []
    clbits = clbits or []
    gate_def = get_gate_definition(gate_id)

    if params is None and gate_def:
        params = list(gate_def.default_params)
    elif params is None:
        params = []

    # If slot is already occupied for any of the targets/controls, find next free slot in freeform or left mode
    all_needed_qs = set(targets) | set(controls)
    cur_slot = max(0, slot)
    while any(q in doc.occupied_qubits_at_slot(cur_slot) for q in all_needed_qs):
        cur_slot += 1
        if cur_slot >= CONFIG.max_slots:
            raise CircuitValidationError(f"Cannot place operation: maximum slots ({CONFIG.max_slots}) exceeded.")

    op = Operation.create(
        gate_id=gate_id,
        targets=targets,
        controls=controls,
        control_states=control_states,
        clbits=clbits,
        params=params,
        slot=cur_slot,
        label=label,
        op_id=op_id,
    )

    validate_operation(op, doc.num_qubits, doc.num_clbits)
    doc.operations.append(op)

    if doc.alignment == "left":
        realign_circuit(doc, "left")

    return op


def delete_operation(doc: CircuitDocument, op_id: str) -> bool:
    """Remove an operation by ID. Returns True if removed, False if not found."""
    initial_len = len(doc.operations)
    doc.operations = [op for op in doc.operations if op.id != op_id]
    if len(doc.operations) < initial_len:
        if doc.alignment == "left":
            realign_circuit(doc, "left")
        return True
    return False


def move_operation(
    doc: CircuitDocument,
    op_id: str,
    new_slot: int,
    new_targets: Optional[List[int]] = None,
    new_controls: Optional[List[int]] = None,
) -> Operation:
    """Move an operation to a new slot or new qubits."""
    op = doc.find_operation_by_id(op_id)
    if not op:
        raise CircuitValidationError(f"Operation with ID '{op_id}' not found.")

    targets = list(new_targets) if new_targets is not None else list(op.targets)
    controls = list(new_controls) if new_controls is not None else list(op.controls)

    all_qs = set(targets) | set(controls)
    occupied = doc.occupied_qubits_at_slot(new_slot, exclude_op_id=op_id)
    if any(q in occupied for q in all_qs):
        raise CircuitValidationError(f"Slot {new_slot} is already occupied on qubit(s) {all_qs & occupied}.")

    candidate = Operation.create(
        gate_id=op.gate_id,
        targets=targets,
        controls=controls,
        control_states=op.control_states,
        clbits=op.clbits,
        params=op.params,
        slot=new_slot,
        label=op.label,
        op_id=op.id,
    )
    validate_operation(candidate, doc.num_qubits, doc.num_clbits)

    op.slot = new_slot
    op.targets = targets
    op.controls = controls

    if doc.alignment == "left":
        realign_circuit(doc, "left")

    return op


def update_operation_params(
    doc: CircuitDocument,
    op_id: str,
    params: List[Union[float, str]],
    targets: Optional[List[int]] = None,
    controls: Optional[List[int]] = None,
    clbits: Optional[List[int]] = None,
) -> Operation:
    """Update operation parameters and operands."""
    op = doc.find_operation_by_id(op_id)
    if not op:
        raise CircuitValidationError(f"Operation with ID '{op_id}' not found.")

    cand_targets = list(targets) if targets is not None else list(op.targets)
    cand_controls = list(controls) if controls is not None else list(op.controls)
    cand_clbits = list(clbits) if clbits is not None else list(op.clbits)

    candidate = Operation.create(
        gate_id=op.gate_id,
        targets=cand_targets,
        controls=cand_controls,
        control_states=op.control_states,
        clbits=cand_clbits,
        params=params,
        slot=op.slot,
        label=op.label,
        op_id=op.id,
    )
    validate_operation(candidate, doc.num_qubits, doc.num_clbits)

    op.params = params
    op.targets = cand_targets
    op.controls = cand_controls
    op.clbits = cand_clbits
    return op


def add_qubit(doc: CircuitDocument) -> int:
    """Add a new qubit wire to the circuit. Returns the new total qubit count."""
    if doc.num_qubits >= CONFIG.max_qubits:
        raise CircuitValidationError(f"Cannot add qubit: maximum limit of {CONFIG.max_qubits} reached.")
    doc.num_qubits += 1
    return doc.num_qubits


def remove_qubit(doc: CircuitDocument, qubit_idx: Optional[int] = None) -> int:
    """Remove a qubit wire (default last). Removes or re-indexes dependent operations."""
    if doc.num_qubits <= 1:
        raise CircuitValidationError("Cannot remove qubit: circuit must have at least 1 qubit.")

    target_idx = (doc.num_qubits - 1) if qubit_idx is None else qubit_idx
    if target_idx < 0 or target_idx >= doc.num_qubits:
        raise CircuitValidationError(f"Invalid qubit index {target_idx}.")

    # Remove any operations directly targeting or controlling this qubit
    doc.operations = [
        op for op in doc.operations
        if target_idx not in op.targets and target_idx not in op.controls
    ]

    # Shift indices of qubits above target_idx down by 1
    for op in doc.operations:
        op.targets = [q - 1 if q > target_idx else q for q in op.targets]
        op.controls = [q - 1 if q > target_idx else q for q in op.controls]

    doc.num_qubits -= 1
    if doc.alignment == "left":
        realign_circuit(doc, "left")
    return doc.num_qubits


def add_clbit(doc: CircuitDocument) -> int:
    """Add a new classical register bit."""
    if doc.num_clbits >= CONFIG.max_clbits:
        raise CircuitValidationError(f"Cannot add classical bit: limit {CONFIG.max_clbits} reached.")
    doc.num_clbits += 1
    return doc.num_clbits


def remove_clbit(doc: CircuitDocument, clbit_idx: Optional[int] = None) -> int:
    """Remove a classical bit."""
    if doc.num_clbits <= 0:
        raise CircuitValidationError("No classical bits to remove.")

    target_idx = (doc.num_clbits - 1) if clbit_idx is None else clbit_idx
    if target_idx < 0 or target_idx >= doc.num_clbits:
        raise CircuitValidationError(f"Invalid classical bit index {target_idx}.")

    # Remove measurement operations targeting this clbit
    doc.operations = [op for op in doc.operations if target_idx not in op.clbits]

    # Shift higher clbit indices down
    for op in doc.operations:
        op.clbits = [c - 1 if c > target_idx else c for c in op.clbits]

    doc.num_clbits -= 1
    return doc.num_clbits


def realign_circuit(doc: CircuitDocument, mode: str) -> None:
    """Realign operation slots according to mode ('left', 'freeform', 'layers')."""
    doc.alignment = mode
    if mode == "freeform":
        return

    # In 'left' and 'layers' modes, preserve causal order per wire
    # Sort operations by current slot, preserving relative ordering
    sorted_ops = sorted(doc.operations, key=lambda op: (op.slot, min(op.targets + op.controls) if (op.targets or op.controls) else 0))

    qubit_earliest_free_slot: Dict[int, int] = {q: 0 for q in range(doc.num_qubits)}

    for op in sorted_ops:
        involved = op.all_qubits()
        if not involved:
            target_slot = 0
        else:
            # Earliest slot where all involved qubits are free
            target_slot = max(qubit_earliest_free_slot[q] for q in involved)

        op.slot = target_slot
        next_slot = target_slot + 1
        for q in involved:
            qubit_earliest_free_slot[q] = next_slot

    doc.operations = sorted_ops


def calculate_default_operands(
    gate_id: str,
    primary_qubit: int,
    num_qubits: int,
    num_clbits: int,
) -> Tuple[List[int], List[int], List[int], Optional[str]]:
    """Determine controls, targets, clbits for a newly placed gate at primary_qubit.
    
    Returns (controls, targets, clbits, error_message).
    If valid, error_message is None.
    If invalid (e.g. insufficient qubits), error_message explains why.
    """
    if gate_id == "measure":
        targets = [primary_qubit]
        clbits = [min(primary_qubit, max(0, num_clbits - 1))] if num_clbits > 0 else []
        return [], targets, clbits, None

    gdef = get_gate_definition(gate_id)
    num_controls = gdef.num_controls if gdef else 0
    num_targets = gdef.num_targets if gdef else 1
    total_needed = num_controls + num_targets

    if total_needed > num_qubits:
        return (
            [],
            [],
            [],
            f"Gate '{gate_id.upper()}' requires {total_needed} qubits, but circuit has only {num_qubits}.",
        )

    if total_needed == 1:
        return [], [primary_qubit], [], None

    # Multi-qubit gates: allocate consecutive distinct wires
    if primary_qubit + total_needed <= num_qubits:
        chosen = list(range(primary_qubit, primary_qubit + total_needed))
    else:
        chosen = list(range(num_qubits - total_needed, num_qubits))

    controls = chosen[:num_controls]
    targets = chosen[num_controls:]
    return controls, targets, [], None


def calculate_moved_operands(
    op: Operation,
    new_primary_qubit: int,
    num_qubits: int,
) -> Tuple[List[int], List[int], Optional[str]]:
    """Compute new controls and targets when moving an existing operation to new_primary_qubit.
    
    Preserves gate arity, roles, and relative wire distances.
    Returns (new_controls, new_targets, error_message).
    """
    all_orig = op.controls + op.targets
    if not all_orig:
        return [], [new_primary_qubit], None

    anchor = op.controls[0] if op.controls else op.targets[0]
    delta = new_primary_qubit - anchor

    cand_controls = [c + delta for c in op.controls]
    cand_targets = [t + delta for t in op.targets]
    cand_all = cand_controls + cand_targets

    min_w = min(cand_all)
    max_w = max(cand_all)

    if min_w < 0:
        shift = -min_w
        cand_controls = [c + shift for c in cand_controls]
        cand_targets = [t + shift for t in cand_targets]
        cand_all = cand_controls + cand_targets
        max_w = max(cand_all)

    if max_w >= num_qubits:
        shift = max_w - (num_qubits - 1)
        cand_controls = [c - shift for c in cand_controls]
        cand_targets = [t - shift for t in cand_targets]
        cand_all = cand_controls + cand_targets
        min_w = min(cand_all)

    if min_w < 0:
        return (
            [],
            [],
            f"Operation '{op.gate_id.upper()}' span exceeds total available qubits ({num_qubits}).",
        )

    return cand_controls, cand_targets, None


def sanitize_circuit_name(name: Optional[str]) -> str:
    """Sanitize user-provided circuit name."""
    if not name:
        return "Untitled Circuit"
    stripped = name.strip()
    return stripped if stripped else "Untitled Circuit"


def sanitize_filename(name: Optional[str]) -> str:
    """Convert circuit name into safe filename format."""
    import re
    if not name:
        return "circuit"
    cleaned = re.sub(r"[^\w\-_.]", "_", name.strip()).strip("_")
    return cleaned.lower() if cleaned else "circuit"

