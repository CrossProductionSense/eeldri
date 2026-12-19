"""Unit tests for circuit mutations, commands, validation, and history."""

import pytest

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
from quantum_studio.domain.history import HistoryManager
from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.domain.validation import CircuitValidationError, validate_circuit_document


def test_add_operation_valid():
    doc = CircuitDocument(num_qubits=2, num_clbits=2)
    op = add_operation(doc, "h", targets=[0], slot=0)
    assert len(doc.operations) == 1
    assert op.gate_id == "h"
    assert op.targets == [0]
    assert op.slot == 0


def test_add_controlled_operation():
    doc = CircuitDocument(num_qubits=3, num_clbits=0)
    op = add_operation(doc, "cx", targets=[2], controls=[0], slot=0)
    assert op.targets == [2]
    assert op.controls == [0]


def test_duplicate_operands_rejected():
    doc = CircuitDocument(num_qubits=2)
    with pytest.raises(CircuitValidationError):
        add_operation(doc, "cx", targets=[0], controls=[0], slot=0)


def test_out_of_range_qubits_rejected():
    doc = CircuitDocument(num_qubits=2)
    with pytest.raises(CircuitValidationError):
        add_operation(doc, "h", targets=[5], slot=0)


def test_slot_collision_auto_shifts_in_add():
    doc = CircuitDocument(num_qubits=2)
    op1 = add_operation(doc, "h", targets=[0], slot=0)
    op2 = add_operation(doc, "x", targets=[0], slot=0)
    assert op1.slot == 0
    assert op2.slot == 1


def test_delete_operation():
    doc = CircuitDocument(num_qubits=2)
    op = add_operation(doc, "h", targets=[0], slot=0)
    assert len(doc.operations) == 1
    deleted = delete_operation(doc, op.id)
    assert deleted is True
    assert len(doc.operations) == 0


def test_update_operation_params():
    doc = CircuitDocument(num_qubits=2)
    op = add_operation(doc, "rx", targets=[0], params=["π/4"], slot=0)
    assert op.params == ["π/4"]
    update_operation_params(doc, op.id, params=["π/2"])
    assert op.params == ["π/2"]


def test_add_and_remove_qubit():
    doc = CircuitDocument(num_qubits=2)
    add_qubit(doc)
    assert doc.num_qubits == 3

    # Add op on qubit 2
    op = add_operation(doc, "h", targets=[2], slot=0)
    assert len(doc.operations) == 1

    # Remove qubit 2 should remove dependent op
    remove_qubit(doc, 2)
    assert doc.num_qubits == 2
    assert len(doc.operations) == 0


def test_add_and_remove_clbit():
    doc = CircuitDocument(num_qubits=2, num_clbits=1)
    add_clbit(doc)
    assert doc.num_clbits == 2

    # Measure to clbit 1
    op = add_operation(doc, "measure", targets=[0], clbits=[1], slot=0)
    assert len(doc.operations) == 1

    remove_clbit(doc, 1)
    assert doc.num_clbits == 1
    assert len(doc.operations) == 0


def test_realign_circuit_left():
    doc = CircuitDocument(num_qubits=2)
    # Put op at slot 5
    op1 = Operation.create("h", targets=[0], slot=5)
    op2 = Operation.create("x", targets=[1], slot=8)
    op3 = Operation.create("cx", targets=[1], controls=[0], slot=12)
    doc.operations = [op1, op2, op3]

    realign_circuit(doc, "left")
    # Independent gates on q0 and q1 should pack to slot 0
    assert op1.slot == 0
    assert op2.slot == 0
    # CX depends on both q0 and q1, so it should move to slot 1
    assert op3.slot == 1


def test_history_manager_undo_redo():
    doc = CircuitDocument(num_qubits=2)
    history = HistoryManager()

    history.push(doc)
    add_operation(doc, "h", targets=[0], slot=0)
    assert len(doc.operations) == 1

    # Undo
    prev_doc = history.undo(doc)
    assert prev_doc is not None
    assert len(prev_doc.operations) == 0

    # Redo
    next_doc = history.redo(prev_doc)
    assert next_doc is not None
    assert len(next_doc.operations) == 1
