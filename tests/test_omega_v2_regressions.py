# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Comprehensive regression test suite for Omega v2 repairs (OMEGA-V2-001 through OMEGA-V2-009).

Verifies:
- OMEGA-V2-001: Alignment dropdown transactionally realigns gate slots.
- OMEGA-V2-002: Undo after alignment change restores previous freeform layout and slots.
- OMEGA-V2-003: Deleting a nonexistent or stale gate ID does not push ghost Undo entries.
- OMEGA-V2-004: Applying unchanged Inspector parameters does not push ghost Undo entries.
- OMEGA-V2-005: Mid-circuit measurement evolves via nonselective projective channels (H -> M -> H).
- OMEGA-V2-006: Mixed states gatekeeping: suppresses pure-state amplitudes, reports purity & representation type.
- OMEGA-V2-007: QASM draft text in textareas survives rename and no-op mutations.
- OMEGA-V2-008: Two-way circuit title synchronization from document to header input.
- OMEGA-V2-009: Stale Run Results badge and banner when circuit hash diverges from simulation hash.
"""

from __future__ import annotations

import math
from unittest.mock import patch
import dash
from dash import no_update

from quantum_studio.app import create_app
from quantum_studio.domain.commands import add_operation, realign_circuit
from quantum_studio.domain.history import HistoryManager
from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.engine.simulator import compute_ideal_preview, run_aer_simulation


def _get_mutation_callback(app):
    for callback in app.callback_map.values():
        if any("store-circuit-doc" in str(out) for out in callback.get("output", [])):
            fn = callback["callback"]
            return getattr(fn, "__wrapped__", fn)
    return None


def _get_callback_by_output(app, target_id):
    for callback in app.callback_map.values():
        outputs = callback.get("output")
        if not isinstance(outputs, (list, tuple)):
            outputs = [outputs]
        if any(target_id in str(out) for out in outputs if out is not None):
            fn = callback["callback"]
            return getattr(fn, "__wrapped__", fn)
    return None


# ---------------------------------------------------------------------------
# OMEGA-V2-001 & OMEGA-V2-002: Alignment Realign & Undo/Redo
# ---------------------------------------------------------------------------

def test_alignment_realigns():
    """OMEGA-V2-001: Changing alignment dropdown from freeform to left must realign slots."""
    app = create_app(initial_circuit="bell")
    callback_fn = _get_mutation_callback(app)
    assert callback_fn is not None

    doc = CircuitDocument(num_qubits=2, num_clbits=0, alignment="freeform")
    add_operation(doc, gate_id="h", targets=[0], slot=5)
    history = HistoryManager()

    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "alignment-dropdown.value"}]
        res = callback_fn(
            None, None, 0, 0, 0, 0, 0, 0,
            "left",  # alignment_val
            0, None, 0, 0, 0, 0, None,
            doc.to_dict(),
            history.to_dict(),
            None, "h", None, None, None, [], "", "", None,
        )

    new_doc_data, new_hist_data, _, _, _ = res
    new_doc = CircuitDocument.from_dict(new_doc_data)

    assert new_doc.alignment == "left", "Alignment should be set to 'left'"
    assert len(new_doc.operations) == 1
    op = new_doc.operations[0]
    assert op.slot == 0, f"H gate at freeform slot 5 should realign to slot 0, got {op.slot}"


def test_alignment_undo_preserves_state():
    """OMEGA-V2-002: Undo after alignment change must restore previous freeform slot positions."""
    app = create_app(initial_circuit="bell")
    callback_fn = _get_mutation_callback(app)
    assert callback_fn is not None

    doc = CircuitDocument(num_qubits=2, num_clbits=0, alignment="freeform")
    add_operation(doc, gate_id="h", targets=[0], slot=5)
    history = HistoryManager()

    # 1. Switch to left
    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "alignment-dropdown.value"}]
        res = callback_fn(
            None, None, 0, 0, 0, 0, 0, 0,
            "left",
            0, None, 0, 0, 0, 0, None,
            doc.to_dict(),
            history.to_dict(),
            None, "h", None, None, None, [], "", "", None,
        )
    left_doc_data, left_hist_data, _, _, _ = res
    left_doc = CircuitDocument.from_dict(left_doc_data)
    assert left_doc.operations[0].slot == 0

    # 2. Trigger Undo
    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "btn-undo.n_clicks"}]
        res_undo = callback_fn(
            None, None, 1, 0, 0, 0, 0, 0,
            "left",
            0, None, 0, 0, 0, 0, None,
            left_doc_data,
            left_hist_data,
            None, "h", None, None, None, [], "", "", None,
        )
    restored_doc_data, restored_hist_data, _, _, _ = res_undo
    restored_doc = CircuitDocument.from_dict(restored_doc_data)

    assert restored_doc.alignment == "freeform", "Undo should restore 'freeform' alignment"
    assert restored_doc.operations[0].slot == 5, f"Undo should restore slot 5, got {restored_doc.operations[0].slot}"

    # 3. Trigger Redo
    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "btn-redo.n_clicks"}]
        res_redo = callback_fn(
            None, None, 1, 1, 0, 0, 0, 0,
            "freeform",
            0, None, 0, 0, 0, 0, None,
            restored_doc_data,
            restored_hist_data,
            None, "h", None, None, None, [], "", "", None,
        )
    redo_doc_data, _, _, _, _ = res_redo
    redo_doc = CircuitDocument.from_dict(redo_doc_data)
    assert redo_doc.alignment == "left"
    assert redo_doc.operations[0].slot == 0


# ---------------------------------------------------------------------------
# OMEGA-V2-003 & OMEGA-V2-004: Ghost Undo Guards
# ---------------------------------------------------------------------------

def test_delete_no_selected_history():
    """OMEGA-V2-003: Triggering delete on nonexistent/stale op ID must NOT push to undo stack."""
    app = create_app(initial_circuit="bell")
    callback_fn = _get_mutation_callback(app)
    assert callback_fn is not None

    doc = CircuitDocument(num_qubits=2, num_clbits=0)
    history = HistoryManager()

    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "btn-delete-selected.n_clicks"}]
        res = callback_fn(
            None, None, 0, 0, 0, 0, 0, 0, "freeform", 0, None, 1, 0, 0, 0, None,
            doc.to_dict(),
            history.to_dict(),
            "stale-nonexistent-op-id",  # stale ID
            "h", None, None, None, [], "", "", None,
        )

    new_doc_data, new_hist_data, sel_gate, _, _ = res
    new_hist = HistoryManager.from_dict(new_hist_data) if new_hist_data else history
    assert len(new_hist.undo_stack) == 0, f"Ghost undo created on invalid delete! Stack size: {len(new_hist.undo_stack)}"


def test_inspector_noop_history():
    """OMEGA-V2-004: Applying unchanged Inspector parameters must NOT push to undo stack."""
    app = create_app(initial_circuit="bell")
    callback_fn = _get_mutation_callback(app)
    assert callback_fn is not None

    doc = CircuitDocument(num_qubits=2, num_clbits=0)
    h_op = add_operation(doc, gate_id="h", targets=[0], slot=0)
    history = HistoryManager()

    with patch("dash.callback_context") as mock_ctx:
        mock_ctx.triggered = [{"prop_id": "btn-apply-inspector.n_clicks"}]
        res = callback_fn(
            None, None, 0, 0, 0, 0, 0, 0, "freeform", 0, None, 0,
            1,  # n_apply_insp
            0, 0, None,
            doc.to_dict(),
            history.to_dict(),
            h_op.id,
            "h",
            0,     # insp_target unchanged
            None,  # insp_control
            None,  # insp_clbit
            [],    # insp_params unchanged
            "", "", None,
        )

    # When unchanged, callback returns no_update
    if res[1] != no_update:
        new_hist = HistoryManager.from_dict(res[1])
        assert len(new_hist.undo_stack) == 0, f"Ghost undo created on unchanged inspector apply! Stack size: {len(new_hist.undo_stack)}"


# ---------------------------------------------------------------------------
# OMEGA-V2-005 & OMEGA-V2-006: Quantum Physics Verification
# ---------------------------------------------------------------------------

def test_physics_hadamard_measure_hadamard():
    """OMEGA-V2-005: Intermediate measurement in H -> M(0) -> H yields P(0)=0.5, P(1)=0.5, purity=0.5."""
    doc = CircuitDocument(num_qubits=1, num_clbits=1)
    add_operation(doc, "h", targets=[0], slot=0)
    add_operation(doc, "measure", targets=[0], clbits=[0], slot=1)
    add_operation(doc, "h", targets=[0], slot=2)

    res = compute_ideal_preview(doc)

    assert res.success is True
    assert res.representation_type == "mixed_density_matrix"
    assert math.isclose(res.purity, 0.5, abs_tol=1e-4)
    assert math.isclose(res.probabilities["0"], 0.5, abs_tol=1e-4)
    assert math.isclose(res.probabilities["1"], 0.5, abs_tol=1e-4)
    # Amplitudes must be empty for mixed state to avoid inventing false phases
    assert len(res.amplitudes) == 0


def test_physics_reset_entangled_bell_state():
    """OMEGA-V2-006: Resetting one qubit of an entangled pair collapses it to a statistical mixture."""
    doc = CircuitDocument(num_qubits=2, num_clbits=0)
    add_operation(doc, "h", targets=[0], slot=0)
    add_operation(doc, "cx", targets=[1], controls=[0], slot=1)
    add_operation(doc, "reset", targets=[0], slot=2)

    res = compute_ideal_preview(doc)

    assert res.success is True
    assert res.representation_type == "mixed_density_matrix"
    assert math.isclose(res.purity, 0.5, abs_tol=1e-4)
    assert math.isclose(res.probabilities["00"], 0.5, abs_tol=1e-4)
    assert math.isclose(res.probabilities["10"], 0.5, abs_tol=1e-4)
    assert math.isclose(res.probabilities.get("01", 0.0), 0.0, abs_tol=1e-4)
    assert math.isclose(res.probabilities.get("11", 0.0), 0.0, abs_tol=1e-4)
    assert len(res.amplitudes) == 0


def test_physics_dynamic_circuit_gatekeeping():
    """Dynamic circuits with classical feed-forward conditions fail visibly with unsupported_dynamic."""
    doc = CircuitDocument(num_qubits=2, num_clbits=1)
    op = add_operation(doc, "x", targets=[1], slot=0)
    op.condition = {"clbit": 0, "val": 1}

    res = compute_ideal_preview(doc)
    assert res.success is False
    assert res.representation_type == "unsupported_dynamic"
    assert "feed-forward" in res.message.lower() or "dynamic" in res.message.lower()


# ---------------------------------------------------------------------------
# OMEGA-V2-007 & OMEGA-V2-008: Document Integrity & Two-way Title Sync
# ---------------------------------------------------------------------------

def test_two_way_circuit_title_sync():
    """OMEGA-V2-008: Title input updates from loaded document on import or example load."""
    app = create_app(initial_circuit="bell")
    sync_title_fn = _get_callback_by_output(app, "circuit-name-input")
    assert sync_title_fn is not None

    doc = CircuitDocument(name="Bell State Superposition", num_qubits=2)

    # When current input differs from doc.name, updates to doc.name
    res = sync_title_fn(doc.to_dict(), "Untitled Circuit")
    assert res == "Bell State Superposition"

    # When current input already equals doc.name, returns no_update
    res_noop = sync_title_fn(doc.to_dict(), "Bell State Superposition")
    assert res_noop == no_update


def test_qasm_draft_retention_on_rename():
    """OMEGA-V2-007: Renaming circuit does not clobber code editor drafts when hash matches."""
    app = create_app(initial_circuit="bell")
    sync_code_fn = _get_callback_by_output(app, "code-qasm3-textarea")
    assert sync_code_fn is not None

    doc = CircuitDocument(name="Original Name", num_qubits=2)
    doc_hash = doc.compute_circuit_hash()

    # 1. Initial load generates code and stores hash
    q3, q2, py, synced_hash = sync_code_fn(doc.to_dict(), "")
    assert synced_hash == doc_hash
    assert "OPENQASM" in q3

    # 2. Renaming doc changes doc.name, but compute_circuit_hash remains identical!
    doc.name = "Renamed Circuit"
    assert doc.compute_circuit_hash() == synced_hash

    # sync_code_views must return no_update so it does not overwrite user's draft!
    res = sync_code_fn(doc.to_dict(), synced_hash)
    assert res == (no_update, no_update, no_update, no_update)


# ---------------------------------------------------------------------------
# OMEGA-V2-009: Stale Simulation Results
# ---------------------------------------------------------------------------

def test_stale_aer_results_indicator():
    """OMEGA-V2-009: Editing circuit after Aer execution marks results and badge as stale."""
    app = create_app(initial_circuit="bell")
    sync_aer_fn = _get_callback_by_output(app, "badge-last-run")
    assert sync_aer_fn is not None

    doc = CircuitDocument(num_qubits=2)
    add_operation(doc, "h", targets=[0], slot=0)
    aer_res = run_aer_simulation(doc, shots=1024, seed=42)

    # 1. Unmodified circuit: badge shows fresh sim
    badge_text, badge_cls, dom = sync_aer_fn(doc.to_dict(), aer_res.to_dict())
    assert "Sim: 1024 shots" in badge_text
    assert "badge-success" in badge_cls

    # 2. Circuit is edited (e.g. add X gate)
    add_operation(doc, "x", targets=[1], slot=1)
    stale_badge_text, stale_badge_cls, stale_dom = sync_aer_fn(doc.to_dict(), aer_res.to_dict())

    assert "Stale" in stale_badge_text
    assert "badge-warning" in stale_badge_cls
    # DOM contains stale banner
    assert any("stale-results-banner" in str(getattr(c, "className", "")) for c in stale_dom.children if c)
