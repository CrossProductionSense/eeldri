# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Operations catalog and gate palette UI component."""

from __future__ import annotations

from typing import List

from dash import dcc, html

from quantum_studio.domain.gate_registry import GATE_DEFINITIONS, GateDefinition


def render_gate_tile(gdef: GateDefinition, is_selected: bool = False) -> html.Button:
    """Render a single compact colored gate tile."""
    selected_cls = " selected" if is_selected else ""
    return html.Button(
        id={"type": "gate-palette-btn", "gate_id": gdef.id},
        className=f"gate-tile draggable-gate{selected_cls}",
        children=[
            html.Span(gdef.symbol, style={"fontSize": "13px", "fontWeight": "bold", "lineHeight": "1"}),
            html.Span(gdef.id.upper(), style={"fontSize": "8px", "opacity": 0.85, "marginTop": "2px"}),
        ],
        style={
            "backgroundColor": gdef.color,
            "color": gdef.text_color,
        },
        title=f"{gdef.name} - {gdef.description}",
        **{
            "data-gate-id": gdef.id,
            "data-symbol": gdef.symbol,
            "data-color": gdef.color,
            "data-name": gdef.name,
        },
    )


def render_palette_panel(selected_gate_id: str = "h", search_query: str = "") -> html.Div:
    """Render full categorized operations palette."""
    query = search_query.strip().lower()

    def matches(g: GateDefinition) -> bool:
        if not query:
            return True
        return query in g.id.lower() or query in g.name.lower() or query in g.description.lower()

    single_gates = [g for g in GATE_DEFINITIONS if g.category == "single" and matches(g)]
    phase_gates = [g for g in GATE_DEFINITIONS if g.category == "phase" and matches(g)]
    multi_gates = [g for g in GATE_DEFINITIONS if g.category == "multi" and matches(g)]
    non_unitary_gates = [g for g in GATE_DEFINITIONS if g.category == "non_unitary" and matches(g)]

    return html.Div(
        className="palette-pane",
        children=[
            # Palette Header & Search
            html.Div(
                style={"marginBottom": "10px"},
                children=[
                    html.Div(
                        "OPERATIONS",
                        style={"fontSize": "11px", "fontWeight": "bold", "color": "var(--text-muted)", "marginBottom": "6px"},
                    ),
                    dcc.Input(
                        id="palette-search-input",
                        type="text",
                        placeholder="Search gates (H, CX, Rz...)",
                        value=search_query,
                        style={
                            "width": "100%",
                            "padding": "5px 8px",
                            "fontSize": "12px",
                            "borderRadius": "4px",
                            "border": "1px solid var(--border-color)",
                            "backgroundColor": "var(--bg-tertiary)",
                            "color": "var(--text-main)",
                        },
                    ),
                ],
            ),
            # Active selected gate indicator for click-to-place
            html.Div(
                id="palette-active-gate-badge",
                style={
                    "padding": "6px 8px",
                    "borderRadius": "4px",
                    "backgroundColor": "var(--bg-tertiary)",
                    "border": "1px solid var(--border-color)",
                    "fontSize": "11px",
                    "marginBottom": "10px",
                    "display": "flex",
                    "justifyContent": "space-between",
                    "alignItems": "center",
                },
                children=[
                    html.Span("Active placement:"),
                    html.Strong(
                        selected_gate_id.upper(),
                        style={"color": "#38bdf8", "fontSize": "12px"},
                    ),
                ],
            ),
            # Single-Qubit Gates
            html.Div("Single-Qubit", className="palette-category-title"),
            html.Div(
                className="palette-grid",
                children=[render_gate_tile(g, is_selected=(g.id == selected_gate_id)) for g in single_gates],
            ),
            # Phase / Rotations
            html.Div("Phase & Rotations", className="palette-category-title"),
            html.Div(
                className="palette-grid",
                children=[render_gate_tile(g, is_selected=(g.id == selected_gate_id)) for g in phase_gates],
            ),
            # Multi-Qubit Controlled Gates
            html.Div("Multi-Qubit / Controlled", className="palette-category-title"),
            html.Div(
                className="palette-grid",
                children=[render_gate_tile(g, is_selected=(g.id == selected_gate_id)) for g in multi_gates],
            ),
            # Non-Unitary / Measurements
            html.Div("Measurements & Directives", className="palette-category-title"),
            html.Div(
                className="palette-grid",
                children=[render_gate_tile(g, is_selected=(g.id == selected_gate_id)) for g in non_unitary_gates],
            ),
        ],
    )
