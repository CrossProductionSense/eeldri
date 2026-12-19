# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Domain package for quantum circuits, gates and operations."""

from quantum_studio.domain.commands import (
    add_clbit,
    add_operation,
    add_qubit,
    delete_operation,
    move_operation,
    realign_circuit,
    remove_clbit,
    remove_qubit,
    update_operation_params,
)
from quantum_studio.domain.gate_registry import (
    GATE_DEFINITIONS,
    GateDefinition,
    format_angle,
    get_gate_definition,
    parse_angle_expr,
)
from quantum_studio.domain.history import HistoryManager
from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.domain.validation import CircuitValidationError, validate_circuit_document, validate_operation

__all__ = [
    "CircuitDocument",
    "Operation",
    "GateDefinition",
    "GATE_DEFINITIONS",
    "get_gate_definition",
    "parse_angle_expr",
    "format_angle",
    "validate_operation",
    "validate_circuit_document",
    "CircuitValidationError",
    "add_operation",
    "delete_operation",
    "move_operation",
    "update_operation_params",
    "add_qubit",
    "remove_qubit",
    "add_clbit",
    "remove_clbit",
    "realign_circuit",
    "HistoryManager",
]
