"""Reactive Dash callbacks connecting all circuit studio interactions."""

from __future__ import annotations

import base64
import json
from typing import Any, Dict, List, Optional, Tuple

import dash
from dash import ALL, MATCH, Dash, Input, Output, State, dcc, html, no_update
import plotly.graph_objects as go

from quantum_studio.config import CONFIG
from quantum_studio.domain.commands import (
    add_clbit,
    add_operation,
    add_qubit,
    calculate_default_operands,
    calculate_moved_operands,
    delete_operation,
    move_operation,
    realign_circuit,
    remove_clbit,
    remove_qubit,
    sanitize_circuit_name,
    sanitize_filename,
    update_operation_params,
)
from quantum_studio.domain.gate_registry import format_angle, get_gate_definition, parse_angle_expr
from quantum_studio.domain.history import HistoryManager
from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.engine.examples import get_example_circuit
from quantum_studio.engine.qiskit_adapter import (
    generate_qasm2,
    generate_qasm3,
    generate_qiskit_python,
    load_from_qasm,
    load_from_qpy,
    to_qiskit,
    to_qpy,
)
from quantum_studio.engine.serialization import (
    export_counts_csv,
    export_probabilities_csv,
    export_project_json,
    import_project_json,
)
from quantum_studio.engine.simulator import (
    AerExecutionResult,
    IdealPreviewResult,
    compute_ideal_preview,
    run_aer_simulation,
)
from quantum_studio.engine.snapshots import get_inspection_steps_count, inspect_circuit_at_step
from quantum_studio.rendering.bloch import render_bloch_multiview
from quantum_studio.rendering.circuit_plotly import render_circuit_canvas
from quantum_studio.rendering.probability import render_probability_chart
from quantum_studio.rendering.qsphere import render_qsphere
from quantum_studio.rendering.statevector import render_statevector_chart
from quantum_studio.ui.inspector import render_gate_inspector
from quantum_studio.ui.palette import render_palette_panel


def register_callbacks(app: Dash) -> None:
    """Register all Dash callbacks on the given app instance."""

    # 1. Palette Gate Selection & Search Filtering
    @app.callback(
        Output("store-active-palette-gate", "data"),
        Output("palette-container", "children"),
        Input({"type": "gate-palette-btn", "gate_id": ALL}, "n_clicks"),
        Input("palette-search-input", "value"),
        State("store-active-palette-gate", "data"),
        prevent_initial_call=True,
    )
    def update_palette_selection(n_clicks_list, search_val, current_gate):
        ctx = dash.callback_context
        if not ctx.triggered:
            return no_update, no_update

        trigger_id_str = ctx.triggered[0]["prop_id"].split(".")[0]
        selected_gate = current_gate or "h"

        if "gate-palette-btn" in trigger_id_str:
            try:
                data = json.loads(trigger_id_str)
                selected_gate = data.get("gate_id", "h")
            except Exception:
                pass

        search_query = search_val or ""
        new_palette_dom = render_palette_panel(selected_gate_id=selected_gate, search_query=search_query)
        return selected_gate, new_palette_dom

    # 2. Main Circuit Document Mutations (Canvas clicks, Pointer Drag/Drop, Undo/Redo, Toolbar, Examples, Imports, Delete)
    @app.callback(
        Output("store-circuit-doc", "data"),
        Output("store-history", "data"),
        Output("store-selected-gate", "data"),
        Output("qasm3-error-msg", "children"),
        Output("qasm2-error-msg", "children"),
        Input("circuit-canvas", "clickData"),
        Input("circuit-action", "data"),
        Input("btn-undo", "n_clicks"),
        Input("btn-redo", "n_clicks"),
        Input("btn-add-qubit", "n_clicks"),
        Input("btn-remove-qubit", "n_clicks"),
        Input("btn-add-clbit", "n_clicks"),
        Input("btn-remove-clbit", "n_clicks"),
        Input("alignment-dropdown", "value"),
        Input("btn-new-circuit", "n_clicks"),
        Input("example-circuits-dropdown", "value"),
        Input("btn-delete-selected", "n_clicks"),
        Input("btn-apply-inspector", "n_clicks"),
        Input("btn-apply-qasm3", "n_clicks"),
        Input("btn-apply-qasm2", "n_clicks"),
        Input("upload-circuit-file", "contents"),
        State("store-circuit-doc", "data"),
        State("store-history", "data"),
        State("store-selected-gate", "data"),
        State("store-active-palette-gate", "data"),
        State("inspector-target-dropdown", "value"),
        State("inspector-control-dropdown", "value"),
        State("inspector-clbit-dropdown", "value"),
        State({"type": "inspector-param-input", "index": ALL}, "value"),
        State("code-qasm3-textarea", "value"),
        State("code-qasm2-textarea", "value"),
        State("upload-circuit-file", "filename"),
        prevent_initial_call=True,
    )
    def mutate_circuit_document(
        click_data,
        action_data,
        n_undo,
        n_redo,
        n_add_q,
        n_rem_q,
        n_add_c,
        n_rem_c,
        alignment_val,
        n_new,
        example_val,
        n_del,
        n_apply_insp,
        n_apply_q3,
        n_apply_q2,
        upload_contents,
        doc_data,
        history_data,
        selected_gate_id,
        active_palette_gate,
        insp_target,
        insp_control,
        insp_clbit,
        insp_params,
        qasm3_text,
        qasm2_text,
        upload_filename,
    ):
        ctx = dash.callback_context
        try:
            triggered = ctx.triggered if ctx else None
        except Exception:
            triggered = None

        if not triggered:
            return no_update, no_update, no_update, "", ""

        trigger = triggered[0]["prop_id"].split(".")[0]
        doc = CircuitDocument.from_dict(doc_data) if doc_data else CircuitDocument()
        if trigger != "alignment-dropdown" and alignment_val and doc.alignment != alignment_val:
            doc.alignment = alignment_val
        history = HistoryManager.from_dict(history_data) if history_data else HistoryManager()

        new_selected_gate = selected_gate_id
        qasm3_err = ""
        qasm2_err = ""

        # A1. Fast Pointer Drag and Drop Action (from board.js / circuit_interactions.js)
        if trigger == "circuit-action" and action_data:
            act_type = action_data.get("type")
            if act_type == "drop_gate":
                gate_id = action_data.get("gate_id", "h")
                slot = int(action_data.get("slot", 0))
                qubit = int(action_data.get("qubit", 0))

                controls, targets, clbits, err = calculate_default_operands(
                    gate_id, qubit, doc.num_qubits, doc.num_clbits
                )
                if err:
                    qasm3_err = f"Placement Error: {err}"
                else:
                    try:
                        cand = doc.clone()
                        new_op = add_operation(
                            cand,
                            gate_id=gate_id,
                            targets=targets,
                            controls=controls,
                            clbits=clbits,
                            slot=slot,
                        )
                        history.push(doc)
                        doc = cand
                        new_selected_gate = new_op.id
                    except Exception as e:
                        qasm3_err = f"Placement failed: {e}"

            elif act_type == "move_gate":
                op_id = action_data.get("op_id")
                slot = int(action_data.get("slot", 0))
                qubit = int(action_data.get("qubit", 0))
                op = doc.find_operation_by_id(op_id)
                if op:
                    cand_ctrls, cand_tgts, err = calculate_moved_operands(op, qubit, doc.num_qubits)
                    if err:
                        qasm3_err = f"Move Error: {err}"
                    else:
                        try:
                            cand = doc.clone()
                            move_operation(
                                cand,
                                op_id=op_id,
                                new_slot=slot,
                                new_targets=cand_tgts,
                                new_controls=cand_ctrls,
                            )
                            history.push(doc)
                            doc = cand
                            new_selected_gate = op_id
                        except Exception as e:
                            qasm3_err = f"Move failed: {e}"

        # A2. Canvas Click (Click-to-place fallback)
        elif trigger == "circuit-canvas" and click_data:
            points = click_data.get("points", [])
            if points:
                pt_data = points[0].get("customdata", {})
                pt_type = pt_data.get("type")

                if pt_type == "slot":
                    slot = int(pt_data.get("slot", 0))
                    qubit = int(pt_data.get("qubit", 0))
                    gate_id = active_palette_gate or "h"

                    controls, targets, clbits, err = calculate_default_operands(
                        gate_id, qubit, doc.num_qubits, doc.num_clbits
                    )
                    if err:
                        qasm3_err = f"Placement Error: {err}"
                    else:
                        try:
                            cand = doc.clone()
                            new_op = add_operation(
                                cand,
                                gate_id=gate_id,
                                targets=targets,
                                controls=controls,
                                clbits=clbits,
                                slot=slot,
                            )
                            history.push(doc)
                            doc = cand
                            new_selected_gate = new_op.id
                        except Exception as e:
                            qasm3_err = f"Placement failed: {e}"

                elif pt_type in ("gate", "operation"):
                    new_selected_gate = pt_data.get("op_id")
                    return no_update, no_update, new_selected_gate, "", ""

        # B. Undo
        elif trigger == "btn-undo":
            prev_doc = history.undo(doc)
            if prev_doc:
                return prev_doc.to_dict(), history.to_dict(), None, "", ""

        # C. Redo
        elif trigger == "btn-redo":
            next_doc = history.redo(doc)
            if next_doc:
                return next_doc.to_dict(), history.to_dict(), None, "", ""

        # D. Add / Remove Registers
        elif trigger == "btn-add-qubit":
            cand = doc.clone()
            add_qubit(cand)
            history.push(doc)
            doc = cand
        elif trigger == "btn-remove-qubit":
            try:
                cand = doc.clone()
                remove_qubit(cand)
                history.push(doc)
                doc = cand
                new_selected_gate = None
            except Exception as e:
                qasm3_err = str(e)
        elif trigger == "btn-add-clbit":
            cand = doc.clone()
            add_clbit(cand)
            history.push(doc)
            doc = cand
        elif trigger == "btn-remove-clbit":
            try:
                cand = doc.clone()
                remove_clbit(cand)
                history.push(doc)
                doc = cand
            except Exception as e:
                qasm3_err = str(e)

        # E. Alignment Mode
        elif trigger == "alignment-dropdown" and alignment_val:
            if doc.alignment != alignment_val:
                cand = doc.clone()
                realign_circuit(cand, alignment_val)
                history.push(doc)
                doc = cand

        # F. New Circuit
        elif trigger == "btn-new-circuit":
            history.push(doc)
            doc = CircuitDocument(name="Untitled Circuit", num_qubits=2, num_clbits=2)
            new_selected_gate = None

        # G. Load Example
        elif trigger == "example-circuits-dropdown" and example_val:
            cand = get_example_circuit(example_val)
            history.push(doc)
            doc = cand
            new_selected_gate = None

        # H. Delete Selected Gate (OMEGA-V2-003: guard against ghost undo on nonexistent/stale id)
        elif trigger == "btn-delete-selected":
            if not selected_gate_id:
                return no_update, no_update, no_update, "", ""
            try:
                cand = doc.clone()
                deleted = delete_operation(cand, selected_gate_id)
                if deleted:
                    history.push(doc)
                    doc = cand
                new_selected_gate = None
            except Exception as e:
                qasm3_err = str(e)

        # I. Apply Inspector Edits (OMEGA-V2-004: guard against ghost undo on unchanged parameters/operands)
        elif trigger == "btn-apply-inspector":
            if not n_apply_insp or not selected_gate_id:
                return no_update, no_update, no_update, "", ""
            op = doc.find_operation_by_id(selected_gate_id)
            if op:
                gdef = get_gate_definition(op.gate_id)
                new_t = [insp_target] if (gdef and gdef.num_targets == 1 and insp_target is not None) else op.targets
                new_c = [insp_control] if (gdef and gdef.num_controls == 1 and insp_control is not None) else op.controls
                new_cb = [insp_clbit] if (op.gate_id == "measure" and insp_clbit is not None) else op.clbits
                new_p = list(insp_params) if insp_params is not None else op.params
                if new_t == op.targets and new_c == op.controls and new_cb == op.clbits and new_p == op.params:
                    return no_update, no_update, no_update, "", ""

                try:
                    cand = doc.clone()
                    update_operation_params(
                        cand,
                        op_id=selected_gate_id,
                        params=new_p,
                        targets=new_t,
                        controls=new_c,
                        clbits=new_cb,
                    )
                    history.push(doc)
                    doc = cand
                except Exception as e:
                    qasm3_err = f"Inspector error: {e}"

        # J. Apply QASM 3 text changes
        elif trigger == "btn-apply-qasm3":
            if not n_apply_q3 or not qasm3_text:
                return no_update, no_update, no_update, "", ""
            try:
                new_doc = load_from_qasm(qasm3_text)
                history.push(doc)
                return new_doc.to_dict(), history.to_dict(), None, "", ""
            except Exception as e:
                qasm3_err = f"Parse Error: {e}"
                return no_update, no_update, no_update, qasm3_err, ""

        # K. Apply QASM 2 text changes
        elif trigger == "btn-apply-qasm2":
            if not n_apply_q2 or not qasm2_text:
                return no_update, no_update, no_update, "", ""
            try:
                new_doc = load_from_qasm(qasm2_text)
                history.push(doc)
                return new_doc.to_dict(), history.to_dict(), None, "", ""
            except Exception as e:
                qasm2_err = f"Parse Error: {e}"
                return no_update, no_update, no_update, "", qasm2_err

        # L. File Upload
        elif trigger == "upload-circuit-file" and upload_contents:
            try:
                content_type, content_string = upload_contents.split(",")
                decoded = base64.b64decode(content_string)
                filename = (upload_filename or "").lower()

                if filename.endswith(".json"):
                    new_doc = import_project_json(decoded.decode("utf-8"))
                elif filename.endswith(".qpy"):
                    new_doc = load_from_qpy(decoded)
                else:  # Assume .qasm
                    new_doc = load_from_qasm(decoded.decode("utf-8"))

                history.push(doc)
                return new_doc.to_dict(), history.to_dict(), None, "", ""
            except Exception as e:
                qasm3_err = f"Import failed: {e}"
                return no_update, no_update, no_update, qasm3_err, ""

        new_doc_dict = doc.to_dict()
        new_hist_dict = history.to_dict()
        if (
            new_doc_dict == doc_data
            and new_hist_dict == history_data
            and new_selected_gate == selected_gate_id
            and not qasm3_err
            and not qasm2_err
        ):
            return no_update, no_update, no_update, "", ""

        return new_doc_dict, new_hist_dict, new_selected_gate, qasm3_err, qasm2_err

    # 2B. Circuit Name Input synchronization (OMEGA-005 & OMEGA-V2-008)
    @app.callback(
        Output("store-circuit-doc", "data", allow_duplicate=True),
        Input("circuit-name-input", "value"),
        State("store-circuit-doc", "data"),
        prevent_initial_call=True,
    )
    def handle_circuit_rename(name_val, doc_data):
        if not doc_data:
            return no_update
        doc = CircuitDocument.from_dict(doc_data)
        clean_name = sanitize_circuit_name(name_val)
        if doc.name != clean_name:
            doc.name = clean_name
            return doc.to_dict()
        return no_update

    # Two-way sync: document name -> circuit-name-input on example load, undo, import (OMEGA-V2-008)
    @app.callback(
        Output("circuit-name-input", "value"),
        Input("store-circuit-doc", "data"),
        State("circuit-name-input", "value"),
    )
    def sync_circuit_name_from_doc(doc_data, current_input_val):
        if not doc_data:
            return no_update
        doc_name = doc_data.get("name", "Untitled Circuit")
        if current_input_val != doc_name:
            return doc_name
        return no_update

    # 3A. Synchronize Code Editors ONLY when Circuit Structure changes (OMEGA-V2-007: preserves user drafts)
    @app.callback(
        Output("code-qasm3-textarea", "value"),
        Output("code-qasm2-textarea", "value"),
        Output("code-python-textarea", "value"),
        Output("store-code-synced-hash", "data"),
        Input("store-circuit-doc", "data"),
        State("store-code-synced-hash", "data"),
    )
    def sync_code_views(doc_data, last_hash):
        if not doc_data:
            return no_update, no_update, no_update, no_update
        doc = CircuitDocument.from_dict(doc_data)
        curr_hash = doc.compute_circuit_hash()
        if last_hash and curr_hash == last_hash:
            return no_update, no_update, no_update, no_update

        qasm3_code = generate_qasm3(doc)
        try:
            qasm2_code = generate_qasm2(doc)
        except Exception:
            qasm2_code = "// OpenQASM 2 does not support all operations in this circuit."

        python_code = generate_qiskit_python(doc)
        return qasm3_code, qasm2_code, python_code, curr_hash

    # 3B. Synchronize Inspector & Badges on Document or Gate Selection changes
    @app.callback(
        Output("inspector-content-container", "children"),
        Output("badge-num-qubits", "children"),
        Output("badge-num-clbits", "children"),
        Output("badge-num-ops", "children"),
        Output("badge-depth", "children"),
        Input("store-circuit-doc", "data"),
        Input("store-selected-gate", "data"),
    )
    def sync_inspector_and_stats(doc_data, selected_gate_id):
        doc = CircuitDocument.from_dict(doc_data) if doc_data else CircuitDocument()
        qc = to_qiskit(doc)
        inspector_dom = render_gate_inspector(doc, selected_op_id=selected_gate_id)

        qubits_badge = f"Qubits: {doc.num_qubits}"
        clbits_badge = f"Clbits: {doc.num_clbits}"
        ops_badge = f"Ops: {len(doc.operations)}"
        depth_badge = f"Depth: {qc.depth()}"

        return (
            inspector_dom,
            qubits_badge,
            clbits_badge,
            ops_badge,
            depth_badge,
        )

    # 4. Angle Presets in Inspector
    @app.callback(
        Output({"type": "inspector-param-input", "index": MATCH}, "value"),
        Input({"type": "preset-angle-btn", "val": ALL, "index": MATCH}, "n_clicks"),
        State({"type": "preset-angle-btn", "val": ALL, "index": MATCH}, "id"),
        prevent_initial_call=True,
    )
    def apply_angle_preset(n_clicks_list, ids):
        ctx = dash.callback_context
        if not ctx.triggered or not any(n_clicks_list):
            return no_update
        trigger_str = ctx.triggered[0]["prop_id"].split(".")[0]
        try:
            btn_id = json.loads(trigger_str)
            return btn_id.get("val", "π/2")
        except Exception:
            return no_update

    # 5. Inspect Mode Toggle & Stepping
    @app.callback(
        Output("store-inspect-state", "data"),
        Output("inspect-controls-container", "style"),
        Output("inspect-step-label", "children"),
        Input("btn-toggle-inspect", "n_clicks"),
        Input("btn-inspect-first", "n_clicks"),
        Input("btn-inspect-prev", "n_clicks"),
        Input("btn-inspect-next", "n_clicks"),
        Input("btn-inspect-last", "n_clicks"),
        State("store-inspect-state", "data"),
        State("store-circuit-doc", "data"),
        prevent_initial_call=True,
    )
    def handle_inspect_mode(n_toggle, n_first, n_prev, n_next, n_last, inspect_state, doc_data):
        ctx = dash.callback_context
        if not ctx.triggered:
            return no_update, no_update, no_update

        trigger = ctx.triggered[0]["prop_id"].split(".")[0]
        state = dict(inspect_state or {"active": False, "step": 0})
        doc = CircuitDocument.from_dict(doc_data) if doc_data else CircuitDocument()
        total_steps = get_inspection_steps_count(doc)

        if trigger == "btn-toggle-inspect":
            state["active"] = not state["active"]
            if state["active"]:
                state["step"] = 0

        elif state["active"]:
            if trigger == "btn-inspect-first":
                state["step"] = 0
            elif trigger == "btn-inspect-prev":
                state["step"] = max(0, state["step"] - 1)
            elif trigger == "btn-inspect-next":
                state["step"] = min(total_steps - 1, state["step"] + 1)
            elif trigger == "btn-inspect-last":
                state["step"] = total_steps - 1

        style = {"display": "flex", "alignItems": "center", "gap": "4px"} if state["active"] else {"display": "none"}
        label = f"Step {state['step']} / {total_steps - 1}"
        return state, style, label

    # 6. Canvas & Visualizations Rendering (Circuit canvas, Probabilities, Statevector, Q-sphere, Bloch)
    @app.callback(
        Output("circuit-canvas", "figure"),
        Output("viz-probabilities-graph", "figure"),
        Output("viz-statevector-graph", "figure"),
        Output("viz-qsphere-graph", "figure"),
        Output("viz-bloch-graph", "figure"),
        Input("store-circuit-doc", "data"),
        Input("store-selected-gate", "data"),
        Input("store-inspect-state", "data"),
        Input("store-theme", "data"),
        Input("store-aer-results", "data"),
    )
    def render_all_visualizations(doc_data, selected_gate_id, inspect_state, theme_val, aer_data):
        doc = CircuitDocument.from_dict(doc_data) if doc_data else CircuitDocument()
        theme = theme_val or "dark"

        inspect_info = inspect_state or {"active": False, "step": 0}
        inspect_slot = inspect_info["step"] if inspect_info.get("active") else None

        # 1. Circuit Canvas
        circuit_fig = render_circuit_canvas(
            doc,
            selected_op_id=selected_gate_id,
            inspect_slot=inspect_slot,
            theme=theme,
        )

        # 2. Quantum State (Prefix in inspect mode, full ideal preview in regular mode)
        if inspect_info.get("active"):
            step_obj = inspect_circuit_at_step(doc, inspect_info.get("step", 0))
            preview_dict = step_obj.preview
        else:
            preview_res = compute_ideal_preview(doc)
            preview_dict = preview_res.to_dict()

        probs = preview_dict.get("probabilities", {})
        amplitudes = preview_dict.get("amplitudes", [])
        bloch_vectors = preview_dict.get("bloch_vectors", [])
        num_qubits = preview_dict.get("num_qubits", doc.num_qubits)

        # Merge Aer counts ONLY if provenance matches current circuit hash
        current_hash = doc.compute_circuit_hash()
        is_aer_valid = False
        if aer_data and isinstance(aer_data, dict):
            if aer_data.get("circuit_hash") == current_hash and aer_data.get("success", False):
                is_aer_valid = True

        aer_counts = aer_data.get("counts") if is_aer_valid else None
        aer_shots = aer_data.get("shots") if is_aer_valid else None

        # Render Charts
        prob_fig = render_probability_chart(
            probabilities=probs,
            counts=aer_counts,
            total_shots=aer_shots,
            theme=theme,
        )
        statevector_fig = render_statevector_chart(amplitudes, theme=theme)
        qsphere_fig = render_qsphere(amplitudes, num_qubits=num_qubits, theme=theme)
        bloch_fig = render_bloch_multiview(bloch_vectors, theme=theme)

        return circuit_fig, prob_fig, statevector_fig, qsphere_fig, bloch_fig

    # 7. Aer Simulator Execution & Stale Result Provenance (OMEGA-V2-009)
    @app.callback(
        Output("store-aer-results", "data"),
        Input("btn-run-circuit", "n_clicks"),
        State("store-circuit-doc", "data"),
        State("run-shots-dropdown", "value"),
        State("run-noise-dropdown", "value"),
        prevent_initial_call=True,
    )
    def execute_aer_run(n_clicks, doc_data, shots_val, noise_val):
        doc = CircuitDocument.from_dict(doc_data) if doc_data else CircuitDocument()
        shots = shots_val or 1024
        noise = noise_val or "none"
        result = run_aer_simulation(doc, shots=shots, seed=42, noise_preset=noise)
        return result.to_dict()

    @app.callback(
        Output("badge-last-run", "children"),
        Output("badge-last-run", "className"),
        Output("viz-run-results-content", "children"),
        Input("store-circuit-doc", "data"),
        Input("store-aer-results", "data"),
    )
    def sync_aer_results_and_badge(doc_data, aer_data):
        doc = CircuitDocument.from_dict(doc_data) if doc_data else CircuitDocument()
        curr_hash = doc.compute_circuit_hash()

        if not aer_data or not isinstance(aer_data, dict):
            return (
                "Ready",
                "status-badge badge-success",
                html.P("No simulation run yet. Click 'Run' to execute with Aer.", style={"color": "var(--text-muted)", "fontSize": "12px", "padding": "8px"}),
            )

        is_stale = (aer_data.get("circuit_hash") != curr_hash)
        success = aer_data.get("success", False)
        shots = aer_data.get("shots", 1024)
        exec_ms = aer_data.get("execution_time_sec", 0.0) * 1000

        if is_stale:
            badge_text = "Sim: Stale (Circuit edited)"
            badge_cls = "status-badge badge-warning"
            stale_notice = html.Div(
                "⚠️ Stale Results: The circuit has been edited since this simulation was run. Click 'Run' to update.",
                className="stale-results-banner",
                style={
                    "background": "rgba(245, 158, 11, 0.15)",
                    "border": "1px solid rgba(245, 158, 11, 0.4)",
                    "color": "#f59e0b",
                    "padding": "8px 12px",
                    "borderRadius": "4px",
                    "marginBottom": "10px",
                    "fontWeight": "600",
                    "fontSize": "12px",
                },
            )
        else:
            if success:
                badge_text = f"Sim: {shots} shots ({exec_ms:.0f}ms)"
                badge_cls = "status-badge badge-success"
            else:
                badge_text = f"Sim Error: {aer_data.get('message', '')[:20]}"
                badge_cls = "status-badge badge-danger"
            stale_notice = None

        counts = aer_data.get("counts", {})
        msg = aer_data.get("message", "")
        depth = aer_data.get("depth", 0)
        noise_model = aer_data.get("noise_model", "none")

        results_dom = html.Div([
            stale_notice,
            html.H5("Local Aer Simulation Provenance", style={"marginBottom": "8px"}),
            html.P(msg, style={"color": "#10b981" if success else "#ef4444", "fontWeight": "600"}),
            html.Div(
                style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)", "gap": "8px", "marginBottom": "12px"},
                children=[
                    html.Div(className="status-badge", children=[html.Span("Shots: "), html.Strong(str(shots))]),
                    html.Div(className="status-badge", children=[html.Span("Execution Time: "), html.Strong(f"{exec_ms:.1f} ms")]),
                    html.Div(className="status-badge", children=[html.Span("Circuit Depth: "), html.Strong(str(depth))]),
                    html.Div(className="status-badge", children=[html.Span("Noise Model: "), html.Strong(noise_model.capitalize())]),
                ],
            ),
            html.H6("Sampled Counts & Fractions:", style={"marginTop": "8px"}),
            html.Table(
                style={"width": "100%", "fontSize": "12px", "borderCollapse": "collapse"},
                children=[
                    html.Tr([
                        html.Th("Basis State", style={"textAlign": "left", "padding": "4px"}),
                        html.Th("Counts", style={"textAlign": "right", "padding": "4px"}),
                        html.Th("Sampled %", style={"textAlign": "right", "padding": "4px"}),
                    ]),
                ] + [
                    html.Tr([
                        html.Td(f"|{basis}⟩", style={"padding": "4px", "fontWeight": "bold"}),
                        html.Td(str(cnt), style={"textAlign": "right", "padding": "4px"}),
                        html.Td(f"{(cnt/shots)*100:.2f}%", style={"textAlign": "right", "padding": "4px"}),
                    ])
                    for basis, cnt in sorted(counts.items())
                ],
            ),
        ])

        return badge_text, badge_cls, results_dom

    # 8. File Exports (with dropdown reset to allow re-exporting same type)
    @app.callback(
        Output("download-export-data", "data"),
        Output("export-dropdown", "value"),
        Input("export-dropdown", "value"),
        State("store-circuit-doc", "data"),
        State("store-aer-results", "data"),
        prevent_initial_call=True,
    )
    def handle_exports(export_type, doc_data, aer_data):
        if not export_type:
            return no_update, no_update
        doc = CircuitDocument.from_dict(doc_data) if doc_data else CircuitDocument()
        name_clean = sanitize_filename(doc.name)

        payload = None
        if export_type == "qasm3":
            payload = dict(content=generate_qasm3(doc), filename=f"{name_clean}.qasm")
        elif export_type == "qasm2":
            payload = dict(content=generate_qasm2(doc), filename=f"{name_clean}_v2.qasm")
        elif export_type == "qpy":
            qpy_bytes = to_qpy(doc)
            payload = dcc.send_bytes(qpy_bytes, filename=f"{name_clean}.qpy")
        elif export_type == "json":
            payload = dict(content=export_project_json(doc), filename=f"{name_clean}.json")
        elif export_type == "csv_prob":
            preview = compute_ideal_preview(doc)
            payload = dict(content=export_probabilities_csv(preview.probabilities), filename=f"{name_clean}_probabilities.csv")
        elif export_type == "csv_counts":
            current_hash = doc.compute_circuit_hash()
            if aer_data and isinstance(aer_data, dict) and aer_data.get("circuit_hash") == current_hash and aer_data.get("success", False):
                counts = aer_data.get("counts", {})
                shots = aer_data.get("shots", 1024)
                payload = dict(content=export_counts_csv(counts, shots), filename=f"{name_clean}_counts.csv")

        if payload is not None:
            return payload, None
        return no_update, None

    # 9. Tab Switching Visibility
    @app.callback(
        Output("panel-prob", "style"),
        Output("panel-statevector", "style"),
        Output("panel-qsphere", "style"),
        Output("panel-bloch", "style"),
        Output("panel-results", "style"),
        Input("bottom-viz-tabs", "value"),
    )
    def switch_bottom_tabs(tab_val):
        hidden = {"display": "none"}
        visible = {"width": "100%", "height": "100%"}
        scroll_visible = {"width": "100%", "height": "100%", "overflow": "auto", "padding": "12px"}

        return (
            visible if tab_val == "tab-prob" else hidden,
            visible if tab_val == "tab-statevector" else hidden,
            visible if tab_val == "tab-qsphere" else hidden,
            visible if tab_val == "tab-bloch" else hidden,
            scroll_visible if tab_val == "tab-results" else hidden,
        )

    @app.callback(
        Output("pane-qasm3", "style"),
        Output("pane-qasm2", "style"),
        Output("pane-python", "style"),
        Output("pane-inspector", "style"),
        Input("right-tabs", "value"),
    )
    def switch_right_tabs(tab_val):
        hidden = {"display": "none"}
        flex_visible = {"flex": 1, "display": "flex", "flexDirection": "column", "overflow": "hidden"}
        scroll_visible = {"flex": 1, "display": "block", "overflow": "auto"}

        return (
            flex_visible if tab_val == "tab-qasm3" else hidden,
            flex_visible if tab_val == "tab-qasm2" else hidden,
            flex_visible if tab_val == "tab-python" else hidden,
            scroll_visible if tab_val == "tab-inspector" else hidden,
        )

    # 10. Theme Toggle
    @app.callback(
        Output("store-theme", "data"),
        Output("app-root", "data-theme"),
        Input("btn-toggle-theme", "n_clicks"),
        State("store-theme", "data"),
        prevent_initial_call=True,
    )
    def toggle_theme(n_clicks, current_theme):
        new_theme = "light" if current_theme == "dark" else "dark"
        return new_theme, new_theme

    # 11. Dock Sizing Controls (Minimize / Normal / Maximize)
    @app.callback(
        Output("store-dock-size", "data"),
        Output("bottom-viz-dock", "className"),
        Input("btn-dock-minimize", "n_clicks"),
        Input("btn-dock-normal", "n_clicks"),
        Input("btn-dock-maximize", "n_clicks"),
        State("store-dock-size", "data"),
        prevent_initial_call=True,
    )
    def update_dock_size(n_min, n_norm, n_max, current_size):
        ctx = dash.callback_context
        if not ctx.triggered:
            return no_update, no_update
        trig = ctx.triggered[0]["prop_id"].split(".")[0]
        if trig == "btn-dock-minimize":
            return "minimized", "bottom-viz-dock dock-minimized"
        elif trig == "btn-dock-maximize":
            return "maximized", "bottom-viz-dock dock-maximized"
        else:
            return "normal", "bottom-viz-dock dock-normal"

    # 12. Right Sidebar Toggle (Collapse / Open)
    @app.callback(
        Output("store-right-pane-state", "data"),
        Output("right-pane-wrapper", "className"),
        Output("main-workspace-container", "className"),
        Output("btn-toggle-right-pane", "children"),
        Output("btn-toggle-right-pane", "title"),
        Input("btn-toggle-right-pane", "n_clicks"),
        State("store-right-pane-state", "data"),
        prevent_initial_call=True,
    )
    def toggle_right_pane(n_clicks, current_state):
        new_state = "collapsed" if current_state == "open" else "open"
        pane_cls = "right-pane pane-open" if new_state == "open" else "right-pane pane-collapsed"
        ws_cls = "workspace-container" if new_state == "open" else "workspace-container right-collapsed"
        btn_char = "✕" if new_state == "open" else "◀"
        btn_title = "Collapse Code / Inspector sidebar" if new_state == "open" else "Expand Code / Inspector sidebar"
        return new_state, pane_cls, ws_cls, btn_char, btn_title
