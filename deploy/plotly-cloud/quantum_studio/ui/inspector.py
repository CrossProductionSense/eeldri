# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Contextual gate inspector and parameter editing component."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dash import dcc, html

from quantum_studio.domain.gate_registry import get_gate_definition
from quantum_studio.domain.models import CircuitDocument, Operation


def render_gate_inspector(
    doc: CircuitDocument,
    selected_op_id: Optional[str] = None,
) -> html.Div:
    """Render inspector panel for selected gate, or circuit summary if none selected."""
    op = doc.find_operation_by_id(selected_op_id) if selected_op_id else None

    if not op:
        # Default empty inspector view: Circuit summary & tips
        return html.Div(
            style={"padding": "14px", "fontSize": "12px", "color": "var(--text-muted)"},
            children=[
                html.Div(
                    "CIRCUIT PROPERTIES",
                    style={"fontWeight": "bold", "fontSize": "11px", "marginBottom": "8px", "color": "var(--text-main)"},
                ),
                html.P(f"• Total Qubits: {doc.num_qubits}"),
                html.P(f"• Classical Bits: {doc.num_clbits}"),
                html.P(f"• Placed Operations: {len(doc.operations)}"),
                html.P(f"• Current Alignment: {doc.alignment.capitalize()}"),
                html.Hr(style={"borderColor": "var(--border-color)", "margin": "12px 0"}),
                html.Div(
                    "QUICK TIPS",
                    style={"fontWeight": "bold", "fontSize": "11px", "marginBottom": "6px", "color": "var(--text-main)"},
                ),
                html.P("• Click a gate in the left palette, then click any wire slot on the canvas to place it."),
                html.P("• Click any placed gate on the canvas to inspect and edit its parameters here."),
                html.P("• Press Delete or Backspace to remove the currently selected gate."),
                # Hidden anchor elements to satisfy Dash callback dependencies
                html.Div(
                    style={"display": "none"},
                    children=[
                        html.Button(id="btn-apply-inspector"),
                        html.Button(id="btn-delete-selected"),
                        dcc.Dropdown(id="inspector-target-dropdown"),
                        dcc.Dropdown(id="inspector-control-dropdown"),
                        dcc.Dropdown(id="inspector-clbit-dropdown"),
                    ],
                ),
            ],
        )

    gdef = get_gate_definition(op.gate_id)
    title_name = gdef.name if gdef else op.gate_id.upper()

    param_inputs = []
    if gdef and gdef.params:
        for i, param_name in enumerate(gdef.params):
            cur_val = op.params[i] if i < len(op.params) else "0"
            param_inputs.append(
                html.Div(
                    style={"marginBottom": "10px"},
                    children=[
                        html.Label(f"Parameter {param_name}:", style={"fontSize": "11px", "fontWeight": "600"}),
                        dcc.Input(
                            id={"type": "inspector-param-input", "index": i},
                            type="text",
                            value=str(cur_val),
                            style={
                                "width": "100%",
                                "padding": "4px 8px",
                                "fontSize": "12px",
                                "borderRadius": "4px",
                                "border": "1px solid var(--border-color)",
                                "backgroundColor": "var(--bg-tertiary)",
                                "color": "var(--text-main)",
                            },
                        ),
                        # Quick Angle Presets
                        html.Div(
                            style={"display": "flex", "gap": "4px", "marginTop": "4px"},
                            children=[
                                html.Button(
                                    preset,
                                    id={"type": "preset-angle-btn", "val": preset, "index": i},
                                    className="btn-icon",
                                    style={"fontSize": "10px", "padding": "2px 6px"},
                                )
                                for preset in ["π/4", "π/2", "π", "2π", "0"]
                            ],
                        ),
                    ],
                )
            )

    return html.Div(
        style={"padding": "14px", "fontSize": "12px"},
        children=[
            # Header
            html.Div(
                style={"display": "flex", "justifyContent": "space-between", "alignItems": "center", "marginBottom": "10px"},
                children=[
                    html.Strong(title_name, style={"fontSize": "14px", "color": "var(--text-main)"}),
                    html.Span(f"Slot {op.slot}", className="status-badge"),
                ],
            ),
            html.P(gdef.description if gdef else "", style={"color": "var(--text-muted)", "fontSize": "11px", "marginBottom": "12px"}),
            # Targets
            html.Div(
                style={"marginBottom": "8px"},
                children=[
                    html.Label("Target Qubit:", style={"fontSize": "11px", "fontWeight": "600"}),
                    dcc.Dropdown(
                        id="inspector-target-dropdown",
                        options=[{"label": f"q[{q}]", "value": q} for q in range(doc.num_qubits)],
                        value=op.targets[0] if op.targets else 0,
                        clearable=False,
                        style={"fontSize": "12px", "color": "#000"},
                    ),
                ],
            ),
            # Controls (if applicable)
            html.Div(
                style={"marginBottom": "8px", "display": "block" if (gdef and gdef.num_controls > 0) else "none"},
                children=[
                    html.Label("Control Qubit:", style={"fontSize": "11px", "fontWeight": "600"}),
                    dcc.Dropdown(
                        id="inspector-control-dropdown",
                        options=[{"label": f"q[{q}]", "value": q} for q in range(doc.num_qubits)],
                        value=op.controls[0] if op.controls else 0,
                        clearable=False,
                        style={"fontSize": "12px", "color": "#000"},
                    ),
                ],
            ),
            # Classical bit (if measurement)
            html.Div(
                style={"marginBottom": "8px", "display": "block" if op.gate_id == "measure" else "none"},
                children=[
                    html.Label("Destination Classical Bit:", style={"fontSize": "11px", "fontWeight": "600"}),
                    dcc.Dropdown(
                        id="inspector-clbit-dropdown",
                        options=[{"label": f"c[{c}]", "value": c} for c in range(doc.num_clbits)],
                        value=op.clbits[0] if op.clbits else 0,
                        clearable=False,
                        style={"fontSize": "12px", "color": "#000"},
                    ),
                ],
            ),
            # Parameters
            html.Div(param_inputs),
            # Actions
            html.Div(
                style={"display": "flex", "gap": "8px", "marginTop": "14px"},
                children=[
                    html.Button(
                        "Apply Edits",
                        id="btn-apply-inspector",
                        className="btn-icon",
                        style={"backgroundColor": "#0f62fe", "color": "#fff", "border": "none", "flex": 1, "justifyContent": "center"},
                    ),
                    html.Button(
                        "Delete Gate",
                        id="btn-delete-selected",
                        className="btn-icon",
                        style={"backgroundColor": "rgba(239, 68, 68, 0.15)", "color": "#ef4444", "borderColor": "#ef4444"},
                    ),
                ],
            ),
        ],
    )
