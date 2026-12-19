# free signals: https://194-242-56-10.sslip.io/m/gh
"""Main application layout assembly."""

from __future__ import annotations

from dash import dcc, html

from quantum_studio.domain.models import CircuitDocument
from quantum_studio.engine.simulator import compute_ideal_preview
from quantum_studio.rendering.circuit_plotly import render_circuit_canvas
from quantum_studio.rendering.probability import render_probability_chart
from quantum_studio.ui.menus import render_app_header, render_secondary_toolbar
from quantum_studio.ui.palette import render_palette_panel


def create_app_layout(initial_doc: CircuitDocument) -> html.Div:
    """Create the full application DOM structure."""
    initial_preview = compute_ideal_preview(initial_doc)
    initial_canvas_fig = render_circuit_canvas(initial_doc, theme="dark")
    initial_prob_fig = render_probability_chart(initial_preview.probabilities, theme="dark")
    return html.Div(
        id="app-root",
        **{"data-theme": "dark"},
        children=[
            # State Stores
            dcc.Store(id="store-circuit-doc", data=initial_doc.to_dict()),
            dcc.Store(id="store-history", data={"undo_stack": [], "redo_stack": [], "max_depth": 50}),
            dcc.Store(id="store-selected-gate", data=None),
            dcc.Store(id="store-active-palette-gate", data="h"),
            dcc.Store(id="store-inspect-state", data={"active": False, "step": 0}),
            dcc.Store(id="store-aer-results", data=None),
            dcc.Store(id="store-theme", data="dark"),
            dcc.Store(id="circuit-action"),  # Pointer Drag-and-Drop and fast action bridge
            dcc.Store(id="store-code-synced-hash", data=""),
            dcc.Store(id="store-dock-size", data="normal"),  # "minimized", "normal", "maximized"
            dcc.Store(id="store-right-pane-state", data="open"),  # "open", "collapsed"
            dcc.Download(id="download-export-data"),

            # Chrome Header & Sub-toolbar
            render_app_header(),
            render_secondary_toolbar(),

            # Three-Pane Studio Layout
            html.Div(
                id="main-workspace-container",
                className="workspace-container",
                children=[
                    # Left: Operations Palette
                    html.Div(id="palette-container", className="palette-container-wrapper", children=render_palette_panel(selected_gate_id="h")),

                    # Center: Circuit Canvas + Visualizations Dock
                    html.Div(
                        className="center-viewport",
                        children=[
                            # Interactive Circuit Canvas
                            html.Div(
                                className="canvas-container",
                                children=[
                                    dcc.Graph(
                                        id="circuit-canvas",
                                        figure=initial_canvas_fig,
                                        config={
                                            "displayModeBar": False,
                                            "scrollZoom": False,
                                            "doubleClick": "reset",
                                            "responsive": True,
                                        },
                                        style={"width": "100%", "height": "100%"},
                                    ),
                                    # Visual drop target indicator
                                    html.Div(id="canvas-drop-indicator", className="canvas-drop-indicator"),
                                ],
                            ),

                            # Bottom Visualizations Dock
                            html.Div(
                                id="bottom-viz-dock",
                                className="bottom-viz-dock dock-normal",
                                children=[
                                    # Dock Tab Bar + Resize Controls
                                    html.Div(
                                        className="bottom-dock-header",
                                        children=[
                                            dcc.Tabs(
                                                id="bottom-viz-tabs",
                                                value="tab-prob",
                                                className="bottom-tabs-strip",
                                                colors={"border": "transparent", "primary": "#0f62fe", "background": "transparent"},
                                                children=[
                                                    dcc.Tab(label="Probabilities", value="tab-prob", className="dock-tab", selected_className="dock-tab-active"),
                                                    dcc.Tab(label="Statevector", value="tab-statevector", className="dock-tab", selected_className="dock-tab-active"),
                                                    dcc.Tab(label="3D Q-Sphere", value="tab-qsphere", className="dock-tab", selected_className="dock-tab-active"),
                                                    dcc.Tab(label="Bloch", value="tab-bloch", className="dock-tab", selected_className="dock-tab-active"),
                                                    dcc.Tab(label="Run Results", value="tab-results", className="dock-tab", selected_className="dock-tab-active"),
                                                ],
                                            ),
                                            html.Div(
                                                className="dock-size-controls",
                                                children=[
                                                    html.Button("—", id="btn-dock-minimize", className="btn-dock-tool", title="Minimize visualization panel"),
                                                    html.Button("↕", id="btn-dock-normal", className="btn-dock-tool", title="Standard dock height"),
                                                    html.Button("⛶", id="btn-dock-maximize", className="btn-dock-tool", title="Maximize visualization panel"),
                                                ],
                                            ),
                                        ],
                                    ),
                                    # Dock Chart Contents
                                    html.Div(
                                        id="bottom-viz-content",
                                        className="bottom-viz-content-box",
                                        children=[
                                            html.Div(
                                                id="panel-prob",
                                                style={"width": "100%", "height": "100%"},
                                                children=dcc.Graph(
                                                    id="viz-probabilities-graph",
                                                    figure=initial_prob_fig,
                                                    config={"displayModeBar": False, "responsive": True},
                                                    style={"height": "100%", "width": "100%"},
                                                ),
                                            ),
                                            html.Div(
                                                id="panel-statevector",
                                                style={"width": "100%", "height": "100%", "display": "none"},
                                                children=dcc.Graph(
                                                    id="viz-statevector-graph",
                                                    config={"displayModeBar": False, "responsive": True},
                                                    style={"height": "100%", "width": "100%"},
                                                ),
                                            ),
                                            html.Div(
                                                id="panel-qsphere",
                                                style={"width": "100%", "height": "100%", "display": "none"},
                                                children=dcc.Graph(
                                                    id="viz-qsphere-graph",
                                                    config={"displayModeBar": False, "responsive": True},
                                                    style={"height": "100%", "width": "100%"},
                                                ),
                                            ),
                                            html.Div(
                                                id="panel-bloch",
                                                style={"width": "100%", "height": "100%", "display": "none"},
                                                children=dcc.Graph(
                                                    id="viz-bloch-graph",
                                                    config={"displayModeBar": False, "responsive": True},
                                                    style={"height": "100%", "width": "100%"},
                                                ),
                                            ),
                                            html.Div(
                                                id="panel-results",
                                                style={"width": "100%", "height": "100%", "overflow": "auto", "padding": "10px", "display": "none"},
                                                children=html.Div(id="viz-run-results-content"),
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),

                    # Right: Code Synchronization & Context Inspector
                    html.Div(
                        id="right-pane-wrapper",
                        className="right-pane pane-open",
                        children=[
                            html.Div(
                                className="right-pane-header-strip",
                                children=[
                                    dcc.Tabs(
                                        id="right-tabs",
                                        value="tab-qasm3",
                                        className="right-tabs-strip",
                                        colors={"border": "transparent", "primary": "#0f62fe", "background": "transparent"},
                                        children=[
                                            dcc.Tab(label="QASM 3", value="tab-qasm3", className="pane-tab", selected_className="pane-tab-active"),
                                            dcc.Tab(label="QASM 2", value="tab-qasm2", className="pane-tab", selected_className="pane-tab-active"),
                                            dcc.Tab(label="Python", value="tab-python", className="pane-tab", selected_className="pane-tab-active"),
                                            dcc.Tab(label="Inspect", value="tab-inspector", className="pane-tab", selected_className="pane-tab-active"),
                                        ],
                                    ),
                                    html.Button("✕", id="btn-toggle-right-pane", className="btn-pane-toggle", title="Toggle Code / Inspector sidebar"),
                                ],
                            ),
                            # Pane contents container
                            html.Div(
                                id="right-pane-body",
                                className="right-pane-body",
                                children=[
                                    # QASM 3 Tab Pane
                                    html.Div(
                                        id="pane-qasm3",
                                        style={"flex": 1, "display": "flex", "flexDirection": "column", "overflow": "hidden"},
                                        children=[
                                            html.Div(
                                                className="code-toolbar",
                                                children=[
                                                    html.Span("OpenQASM 3.0", style={"fontSize": "11px", "color": "var(--text-muted)"}),
                                                    html.Button("Apply", id="btn-apply-qasm3", className="btn-icon btn-tiny"),
                                                ],
                                            ),
                                            dcc.Textarea(id="code-qasm3-textarea", className="code-textarea", spellCheck="false"),
                                            html.Div(id="qasm3-error-msg", style={"color": "#ef4444", "fontSize": "11px", "padding": "4px 8px"}),
                                        ],
                                    ),
                                    # QASM 2 Tab Pane
                                    html.Div(
                                        id="pane-qasm2",
                                        style={"flex": 1, "display": "none", "flexDirection": "column", "overflow": "hidden"},
                                        children=[
                                            html.Div(
                                                className="code-toolbar",
                                                children=[
                                                    html.Span("OpenQASM 2.0", style={"fontSize": "11px", "color": "var(--text-muted)"}),
                                                    html.Button("Apply", id="btn-apply-qasm2", className="btn-icon btn-tiny"),
                                                ],
                                            ),
                                            dcc.Textarea(id="code-qasm2-textarea", className="code-textarea", spellCheck="false"),
                                            html.Div(id="qasm2-error-msg", style={"color": "#ef4444", "fontSize": "11px", "padding": "4px 8px"}),
                                        ],
                                    ),
                                    # Python Tab Pane
                                    html.Div(
                                        id="pane-python",
                                        style={"flex": 1, "display": "none", "flexDirection": "column", "overflow": "hidden"},
                                        children=[
                                            html.Div(
                                                className="code-toolbar",
                                                children=[
                                                    html.Span("Qiskit 2.x Python", style={"fontSize": "11px", "color": "var(--text-muted)"}),
                                                ],
                                            ),
                                            dcc.Textarea(id="code-python-textarea", className="code-textarea", readOnly=True, spellCheck="false"),
                                        ],
                                    ),
                                    # Inspector Tab Pane
                                    html.Div(
                                        id="pane-inspector",
                                        style={"flex": 1, "display": "none", "overflow": "auto"},
                                        children=html.Div(id="inspector-content-container"),
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )
