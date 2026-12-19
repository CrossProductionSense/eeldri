# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Header chrome, toolbar, menus and run controls."""

from __future__ import annotations

from dash import dcc, html


def render_app_header() -> html.Div:
    """Render top application header bar."""
    return html.Div(
        className="app-header",
        children=[
            # Left: App Brand and Circuit Title
            html.Div(
                className="brand-section",
                children=[
                    html.Div("Ψ", className="brand-logo"),
                    html.Span("Quantum Studio", className="brand-title"),
                    dcc.Input(
                        id="circuit-name-input",
                        type="text",
                        value="Untitled Circuit",
                        className="circuit-title-input",
                    ),
                    html.Span("•", style={"color": "var(--border-color)", "fontSize": "10px"}),
                    html.Span("Aer Sim", className="badge-aer-live"),
                ],
            ),
            # Center: Examples & File Operations
            html.Div(
                className="tool-group header-actions-group",
                children=[
                    dcc.Dropdown(
                        id="example-circuits-dropdown",
                        placeholder="Load Example...",
                        options=[
                            {"label": "Bell State (|Φ+⟩)", "value": "bell"},
                            {"label": "GHZ State (3-Q)", "value": "ghz"},
                            {"label": "Superposition", "value": "superposition"},
                            {"label": "Teleportation", "value": "teleportation"},
                            {"label": "QFT (3-Q)", "value": "qft"},
                            {"label": "Grover's Search", "value": "grover"},
                        ],
                        clearable=True,
                        style={"width": "150px", "fontSize": "11px", "color": "#000"},
                    ),
                    html.Button("New", id="btn-new-circuit", className="btn-icon", title="Clear and create a blank circuit"),
                    dcc.Upload(
                        id="upload-circuit-file",
                        children=html.Button("Import", className="btn-icon", title="Import QASM (.qasm) or Project (.json)"),
                        multiple=False,
                    ),
                    dcc.Dropdown(
                        id="export-dropdown",
                        placeholder="Export...",
                        options=[
                            {"label": "OpenQASM 3 (.qasm)", "value": "qasm3"},
                            {"label": "OpenQASM 2 (.qasm)", "value": "qasm2"},
                            {"label": "Qiskit QPY (.qpy)", "value": "qpy"},
                            {"label": "Project JSON (.json)", "value": "json"},
                            {"label": "Probabilities CSV (.csv)", "value": "csv_prob"},
                            {"label": "Counts CSV (.csv)", "value": "csv_counts"},
                        ],
                        clearable=True,
                        style={"width": "130px", "fontSize": "11px", "color": "#000"},
                    ),
                ],
            ),
            # Right: Theme & Run execution controls
            html.Div(
                className="tool-group header-run-group",
                children=[
                    # Theme toggle
                    html.Button("☀/☾", id="btn-toggle-theme", className="btn-icon", title="Toggle Dark/Light theme"),
                    # Shots selector
                    html.Div(
                        className="param-stepper-box",
                        children=[
                            html.Span("Shots:"),
                            dcc.Dropdown(
                                id="run-shots-dropdown",
                                options=[
                                    {"label": "128", "value": 128},
                                    {"label": "512", "value": 512},
                                    {"label": "1024", "value": 1024},
                                    {"label": "4096", "value": 4096},
                                    {"label": "8192", "value": 8192},
                                ],
                                value=1024,
                                clearable=False,
                                style={"width": "68px", "fontSize": "11px", "color": "#000"},
                            ),
                        ],
                    ),
                    # Synthetic noise selector
                    html.Div(
                        className="param-stepper-box",
                        children=[
                            html.Span("Noise:"),
                            dcc.Dropdown(
                                id="run-noise-dropdown",
                                options=[
                                    {"label": "None", "value": "none"},
                                    {"label": "Bit-Flip", "value": "bit_flip"},
                                    {"label": "Depol.", "value": "depolarizing"},
                                    {"label": "Thermal", "value": "thermal"},
                                ],
                                value="none",
                                clearable=False,
                                style={"width": "86px", "fontSize": "11px", "color": "#000"},
                            ),
                        ],
                    ),
                    # Primary Run button
                    html.Button(
                        [html.Span("▶"), "Run circuit"],
                        id="btn-run-circuit",
                        className="btn-primary-run",
                        title="Simulate circuit locally using Qiskit Aer",
                    ),
                ],
            ),
        ],
    )


def render_secondary_toolbar() -> html.Div:
    """Render secondary toolbar under header for editing and inspecting."""
    return html.Div(
        className="sub-toolbar",
        children=[
            # Left: Undo / Redo & Register controls
            html.Div(
                className="tool-group",
                children=[
                    html.Button("↺", id="btn-undo", className="btn-icon", title="Undo (Ctrl+Z)"),
                    html.Button("↻", id="btn-redo", className="btn-icon", title="Redo (Ctrl+Y)"),
                    html.Span("|", className="toolbar-divider"),
                    html.Span("Align:", style={"fontSize": "11px", "color": "var(--text-muted)"}),
                    dcc.Dropdown(
                        id="alignment-dropdown",
                        options=[
                            {"label": "Left", "value": "left"},
                            {"label": "Freeform", "value": "freeform"},
                            {"label": "Layers", "value": "layers"},
                        ],
                        value="left",
                        clearable=False,
                        style={"width": "92px", "fontSize": "11px", "color": "#000"},
                    ),
                    html.Span("|", className="toolbar-divider"),
                    html.Div(
                        className="stepper-group",
                        children=[
                            html.Span(id="badge-num-qubits", children="Qubits: 2"),
                            html.Button("-", id="btn-remove-qubit", className="btn-stepper", title="Remove lowest qubit"),
                            html.Button("+", id="btn-add-qubit", className="btn-stepper", title="Add a qubit wire"),
                        ],
                    ),
                    html.Div(
                        className="stepper-group",
                        children=[
                            html.Span(id="badge-num-clbits", children="Clbits: 2"),
                            html.Button("-", id="btn-remove-clbit", className="btn-stepper", title="Remove a classical bit"),
                            html.Button("+", id="btn-add-clbit", className="btn-stepper", title="Add a classical bit"),
                        ],
                    ),
                ],
            ),
            # Center: Step-by-step Inspect Mode
            html.Div(
                className="tool-group",
                children=[
                    html.Button(
                        "🔍 Inspect",
                        id="btn-toggle-inspect",
                        className="btn-icon",
                        title="Toggle step-by-step circuit state inspection",
                    ),
                    html.Div(
                        id="inspect-controls-container",
                        style={"display": "none", "alignItems": "center", "gap": "2px"},
                        children=[
                            html.Button("|<", id="btn-inspect-first", className="btn-icon btn-tiny", title="First step"),
                            html.Button("<", id="btn-inspect-prev", className="btn-icon btn-tiny", title="Previous step"),
                            html.Span(
                                "0 / 0",
                                id="inspect-step-label",
                                style={"fontSize": "11px", "fontWeight": "600", "minWidth": "50px", "textAlign": "center"},
                            ),
                            html.Button(">", id="btn-inspect-next", className="btn-icon btn-tiny", title="Next step (Space)"),
                            html.Button(">|", id="btn-inspect-last", className="btn-icon btn-tiny", title="Final step"),
                        ],
                    ),
                ],
            ),
            # Right: Live Circuit Metrics
            html.Div(
                className="tool-group metrics-group",
                children=[
                    html.Span(id="badge-num-ops", className="status-badge", children="Ops: 0"),
                    html.Span(id="badge-depth", className="status-badge", children="Depth: 0"),
                    html.Span(id="badge-last-run", className="status-badge badge-success", children="Ready"),
                ],
            ),
        ],
    )
