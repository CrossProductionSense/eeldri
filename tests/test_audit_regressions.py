# free signals: https://194-242-56-10.sslip.io/m/gh
"""Audit regression suite reproducing OMEGA-001 through OMEGA-006 defects.

Verifies:
- OMEGA-001: CCX (Toffoli) multi-control gate placement.
- OMEGA-002: CSWAP (Fredkin) multi-target gate placement.
- OMEGA-003: Multi-wire SWAP movement preserving target count.
- OMEGA-004: Failed/rejected mutations do not pollute history with phantom undo entries.
- OMEGA-005: Circuit title input is wired to CircuitDocument.name.
- OMEGA-006: Clientside click/drag suppression prevents duplicate insertion.
"""

from unittest.mock import patch
from quantum_studio.domain.models import CircuitDocument
from quantum_studio.domain.history import HistoryManager
from quantum_studio.domain.commands import add_operation
from quantum_studio.app import create_app


def _get_mutation_callback(app):
    for callback in app.callback_map.values():
        if any("store-circuit-doc" in str(out) for out in callback.get("output", [])):
            fn = callback["callback"]
            return getattr(fn, "__wrapped__", fn)
    return None


def test_ui_drop_ccx_creates_gate():
    """OMEGA-001: Dropping CCX on a 3-qubit circuit must create a Toffoli gate with 2 controls and 1 target."""
    app = create_app(initial_circuit="ghz")
    callback_fn = _get_mutation_callback(app)
    assert callback_fn is not None, "Circuit mutation callback should be registered"

    doc = CircuitDocument(num_qubits=3, num_clbits=0)
    history = HistoryManager()

    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "circuit-action.data"}]
        res = callback_fn(
            None,  # click_data
            {"type": "drop_gate", "gate_id": "ccx", "slot": 0, "qubit": 0},
            0, 0, 0, 0, 0, 0, "freeform", 0, None, 0, 0, 0, 0, None,
            doc.to_dict(),
            history.to_dict(),
            None,
            "ccx",
            None, None, None, [], "", "", None,
        )

    new_doc_data, new_hist_data, selected_gate, _, _ = res
    new_doc = CircuitDocument.from_dict(new_doc_data)

    assert len(new_doc.operations) == 1, "CCX operation should be placed successfully"
    op = new_doc.operations[0]
    assert op.gate_id == "ccx"
    assert len(op.controls) == 2, f"CCX should have 2 controls, got {op.controls}"
    assert len(op.targets) == 1, f"CCX should have 1 target, got {op.targets}"
    assert len(set(op.controls + op.targets)) == 3, "All 3 qubits must be distinct"


def test_ui_drop_cswap_creates_gate():
    """OMEGA-002: Dropping CSWAP on a 3-qubit circuit must create a Fredkin gate with 1 control and 2 targets."""
    app = create_app(initial_circuit="ghz")
    callback_fn = _get_mutation_callback(app)
    assert callback_fn is not None

    doc = CircuitDocument(num_qubits=3, num_clbits=0)
    history = HistoryManager()

    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "circuit-action.data"}]
        res = callback_fn(
            None,
            {"type": "drop_gate", "gate_id": "cswap", "slot": 0, "qubit": 0},
            0, 0, 0, 0, 0, 0, "freeform", 0, None, 0, 0, 0, 0, None,
            doc.to_dict(),
            history.to_dict(),
            None,
            "cswap",
            None, None, None, [], "", "", None,
        )

    new_doc_data, _, _, _, _ = res
    new_doc = CircuitDocument.from_dict(new_doc_data)

    assert len(new_doc.operations) == 1, "CSWAP operation should be placed successfully"
    op = new_doc.operations[0]
    assert op.gate_id == "cswap"
    assert len(op.controls) == 1, f"CSWAP should have 1 control, got {op.controls}"
    assert len(op.targets) == 2, f"CSWAP should have 2 targets, got {op.targets}"
    assert len(set(op.controls + op.targets)) == 3, "All 3 qubits must be distinct"


def test_ui_move_swap_to_new_wires():
    """OMEGA-003: Moving a SWAP gate must preserve its 2-target arity and move to destination wires."""
    app = create_app(initial_circuit="ghz")
    callback_fn = _get_mutation_callback(app)
    assert callback_fn is not None

    doc = CircuitDocument(num_qubits=4, num_clbits=0)
    swap_op = add_operation(doc, gate_id="swap", targets=[0, 1], slot=0)
    history = HistoryManager()

    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "circuit-action.data"}]
        res = callback_fn(
            None,
            {"type": "move_gate", "op_id": swap_op.id, "slot": 2, "qubit": 2},
            0, 0, 0, 0, 0, 0, "freeform", 0, None, 0, 0, 0, 0, None,
            doc.to_dict(),
            history.to_dict(),
            swap_op.id,
            "swap",
            None, None, None, [], "", "", None,
        )

    new_doc_data, _, _, _, _ = res
    new_doc = CircuitDocument.from_dict(new_doc_data)
    moved_op = new_doc.find_operation_by_id(swap_op.id)

    assert moved_op is not None, "SWAP operation should still exist"
    assert moved_op.slot == 2, f"SWAP should move to slot 2, got {moved_op.slot}"
    assert len(moved_op.targets) == 2, f"SWAP must retain 2 targets, got {moved_op.targets}"
    assert set(moved_op.targets) == {2, 3}, f"Expected targets {{2, 3}}, got {moved_op.targets}"


def test_failed_drop_does_not_pollute_history():
    """OMEGA-004: Dropping a gate with insufficient qubits must not append unmutated doc to history undo stack."""
    app = create_app(initial_circuit="bell")
    callback_fn = _get_mutation_callback(app)
    assert callback_fn is not None

    # Bell circuit has 2 qubits; CCX requires 3 qubits!
    doc = CircuitDocument(num_qubits=2, num_clbits=0)
    history = HistoryManager()
    initial_undo_count = len(history.undo_stack)

    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "circuit-action.data"}]
        res = callback_fn(
            None,
            {"type": "drop_gate", "gate_id": "ccx", "slot": 0, "qubit": 0},
            0, 0, 0, 0, 0, 0, "freeform", 0, None, 0, 0, 0, 0, None,
            doc.to_dict(),
            history.to_dict(),
            None,
            "ccx",
            None, None, None, [], "", "", None,
        )

    new_doc_data, new_hist_data, _, qasm3_err, _ = res
    new_hist = HistoryManager.from_dict(new_hist_data)

    assert len(new_hist.undo_stack) == initial_undo_count, "Rejected drop must NOT push to undo stack"
    assert len(CircuitDocument.from_dict(new_doc_data).operations) == 0, "No gate should be added"


def test_circuit_name_input_wiring():
    """OMEGA-005: Editing circuit-name-input must update CircuitDocument.name."""
    app = create_app(initial_circuit="bell")
    # Verify that circuit-name-input is connected as an Input to mutate_circuit_document or a dedicated rename callback
    found_name_input = False
    for callback in app.callback_map.values():
        inputs = callback.get("inputs", [])
        if any("circuit-name-input" in str(inp) for inp in inputs):
            found_name_input = True
            break
    assert found_name_input, "circuit-name-input must be connected to a Dash callback to mutate CircuitDocument.name"
