# free signals: https://194-242-56-10.sslip.io/m/gh
"""Plotly-based interactive quantum circuit canvas renderer."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set, Tuple

import plotly.graph_objects as go

from quantum_studio.config import CONFIG
from quantum_studio.domain.gate_registry import get_gate_definition
from quantum_studio.domain.models import CircuitDocument, Operation


def render_circuit_canvas(
    doc: CircuitDocument,
    selected_op_id: Optional[str] = None,
    inspect_slot: Optional[int] = None,
    theme: str = "dark",
    min_slots: int = 12,
) -> go.Figure:
    """Construct an interactive Plotly figure representing the quantum circuit canvas."""
    is_dark = theme == "dark"

    bg_color = CONFIG.dark_surface if is_dark else CONFIG.light_surface
    canvas_bg = CONFIG.dark_bg if is_dark else CONFIG.light_bg
    wire_color = "#3d4453" if is_dark else "#cbd5e1"
    clwire_color = "#4a5568" if is_dark else "#94a3b8"
    text_color = "#f8fafc" if is_dark else "#0f172a"
    subtext_color = "#94a3b8" if is_dark else "#64748b"
    grid_slot_color = "#1e222d" if is_dark else "#f1f5f9"
    select_border_color = "#fbbf24"  # bright amber gold
    inspect_band_color = "rgba(59, 130, 246, 0.18)" if is_dark else "rgba(37, 99, 235, 0.12)"

    num_qubits = doc.num_qubits
    num_clbits = doc.num_clbits
    total_wires = num_qubits + (1 if num_clbits > 0 else 0)

    # Calculate horizontal span
    max_used_slot = doc.get_max_slot()
    total_slots = max(min_slots, max_used_slot + 4)

    fig = go.Figure()

    # Wire vertical coordinates:
    # Qubit 0 at y = 0, Qubit 1 at y = -1, ... Qubit (n-1) at y = -(n-1)
    # Classical register at y = -num_qubits (with offset)
    def q_to_y(q: int) -> float:
        return -float(q)

    cl_wire_y = -float(num_qubits) - 0.3 if num_clbits > 0 else None

    # 1. Background slot column bands for inspection mode
    if inspect_slot is not None:
        fig.add_shape(
            type="rect",
            x0=inspect_slot - 0.45,
            x1=inspect_slot + 0.45,
            y0=q_to_y(num_qubits - 1) - 0.6 if cl_wire_y is None else cl_wire_y - 0.4,
            y1=0.6,
            fillcolor=inspect_band_color,
            line=dict(color="#3b82f6", width=2, dash="dot"),
            layer="below",
        )

    # 2. Draw vertical slot guidelines (light dashes)
    for s in range(total_slots):
        bottom_y = cl_wire_y - 0.3 if cl_wire_y is not None else q_to_y(num_qubits - 1) - 0.4
        fig.add_shape(
            type="line",
            x0=s,
            x1=s,
            y0=bottom_y,
            y1=0.4,
            line=dict(color=grid_slot_color, width=1, dash="dot"),
            layer="below",
        )

    # 3. Horizontal Qubit wires
    for q in range(num_qubits):
        y = q_to_y(q)
        fig.add_shape(
            type="line",
            x0=-0.6,
            x1=total_slots - 0.4,
            y0=y,
            y1=y,
            line=dict(color=wire_color, width=2),
            layer="below",
        )

    # 4. Classical register wire (double line)
    if cl_wire_y is not None:
        for offset in [-0.03, 0.03]:
            fig.add_shape(
                type="line",
                x0=-0.6,
                x1=total_slots - 0.4,
                y0=cl_wire_y + offset,
                y1=cl_wire_y + offset,
                line=dict(color=clwire_color, width=1.5),
                layer="below",
            )

    # 5. Interactive empty slot click targets (transparent scatter points)
    empty_slot_xs: List[float] = []
    empty_slot_ys: List[float] = []
    empty_slot_customdata: List[Dict[str, Any]] = []

    occupied_map: Dict[Tuple[int, int], str] = {}
    for op in doc.operations:
        for q in op.all_qubits():
            occupied_map[(op.slot, q)] = op.id

    for s in range(total_slots):
        for q in range(num_qubits):
            if (s, q) not in occupied_map:
                empty_slot_xs.append(s)
                empty_slot_ys.append(q_to_y(q))
                empty_slot_customdata.append({
                    "type": "slot",
                    "slot": s,
                    "qubit": q,
                })

    if empty_slot_xs:
        fig.add_trace(
            go.Scatter(
                x=empty_slot_xs,
                y=empty_slot_ys,
                mode="markers",
                marker=dict(
                    size=22,
                    color="rgba(255, 255, 255, 0.001)",
                    line=dict(color="rgba(100, 116, 139, 0.15)", width=1),
                ),
                customdata=empty_slot_customdata,
                hoverinfo="text",
                hovertext=[f"Slot {d['slot']} on q[{d['qubit']}] (click or drop gate)" for d in empty_slot_customdata],
                name="drop_targets",
                showlegend=False,
            )
        )

    # 6. Render Operations
    gate_click_xs: List[float] = []
    gate_click_ys: List[float] = []
    gate_click_customdata: List[Dict[str, Any]] = []
    gate_hover_texts: List[str] = []

    for op in doc.operations:
        s = op.slot
        gid = op.gate_id.lower()
        gdef = get_gate_definition(gid)
        is_selected = (op.id == selected_op_id)
        border_w = 3 if is_selected else 1.5
        border_c = select_border_color if is_selected else ("#ffffff" if is_dark else "#0f172a")

        gate_color = gdef.color if gdef else "#475569"
        symbol = gdef.symbol if gdef else gid.upper()

        # Format parameter text
        param_str = ""
        if op.params:
            param_str = f"({', '.join(str(p) for p in op.params)})"

        # Multi-qubit vertical connectors
        all_qubits = op.all_qubits()
        if len(all_qubits) > 1:
            min_q = min(all_qubits)
            max_q = max(all_qubits)
            fig.add_shape(
                type="line",
                x0=s,
                x1=s,
                y0=q_to_y(min_q),
                y1=q_to_y(max_q),
                line=dict(color=gate_color, width=2.5),
                layer="below",
            )

        # Control dots
        for c in op.controls:
            cy = q_to_y(c)
            fig.add_shape(
                type="circle",
                x0=s - 0.14,
                x1=s + 0.14,
                y0=cy - 0.14,
                y1=cy + 0.14,
                fillcolor=gate_color,
                line=dict(color=border_c, width=1.5),
            )
            # Add hit target on control dot too
            gate_click_xs.append(s)
            gate_click_ys.append(cy)
            gate_click_customdata.append({
                "type": "gate",
                "op_id": op.id,
                "gate_id": op.gate_id,
                "slot": s,
                "qubit": c,
            })
            gate_hover_texts.append(f"{gdef.name if gdef else gid.upper()} (Control) on q[{c}]")

        # Targets / Gates
        for t in op.targets:
            ty = q_to_y(t)

            if gid == "cx" and op.controls:
                # Circled plus for CX target
                fig.add_shape(
                    type="circle",
                    x0=s - 0.24,
                    x1=s + 0.24,
                    y0=ty - 0.24,
                    y1=ty + 0.24,
                    fillcolor=gate_color,
                    line=dict(color=border_c, width=border_w),
                )
                fig.add_shape(
                    type="line",
                    x0=s - 0.18,
                    x1=s + 0.18,
                    y0=ty,
                    y1=ty,
                    line=dict(color="#ffffff", width=2),
                )
                fig.add_shape(
                    type="line",
                    x0=s,
                    x1=s,
                    y0=ty - 0.18,
                    y1=ty + 0.18,
                    line=dict(color="#ffffff", width=2),
                )
            elif gid == "cz" and op.controls:
                # Solid control dot for CZ target as well
                fig.add_shape(
                    type="circle",
                    x0=s - 0.18,
                    x1=s + 0.18,
                    y0=ty - 0.18,
                    y1=ty + 0.18,
                    fillcolor=gate_color,
                    line=dict(color=border_c, width=border_w),
                )
            elif gid == "swap":
                # Cross marks for SWAP
                for d in [-0.15, 0.15]:
                    fig.add_shape(
                        type="line",
                        x0=s - 0.15,
                        x1=s + 0.15,
                        y0=ty - 0.15,
                        y1=ty + 0.15,
                        line=dict(color=gate_color, width=2.5),
                    )
                    fig.add_shape(
                        type="line",
                        x0=s - 0.15,
                        x1=s + 0.15,
                        y0=ty + 0.15,
                        y1=ty - 0.15,
                        line=dict(color=gate_color, width=2.5),
                    )
            elif gid == "barrier":
                # Barrier stroke
                fig.add_shape(
                    type="rect",
                    x0=s - 0.08,
                    x1=s + 0.08,
                    y0=ty - 0.45,
                    y1=ty + 0.45,
                    fillcolor="rgba(148, 163, 184, 0.4)",
                    line=dict(color="#94a3b8", width=1.5, dash="dash"),
                )
            elif gid == "measure":
                # Measurement box
                fig.add_shape(
                    type="rect",
                    x0=s - 0.36,
                    x1=s + 0.36,
                    y0=ty - 0.34,
                    y1=ty + 0.34,
                    fillcolor=gate_color,
                    line=dict(color=border_c, width=border_w),
                )
                # Meter arc + needle inside box
                fig.add_annotation(
                    x=s,
                    y=ty,
                    text="⏱",  # Dial symbol or M
                    showarrow=False,
                    font=dict(color="#ffffff", size=16),
                )
                # Line connecting to classical register wire
                if cl_wire_y is not None and op.clbits:
                    cb = op.clbits[0]
                    fig.add_shape(
                        type="line",
                        x0=s,
                        x1=s,
                        y0=ty - 0.34,
                        y1=cl_wire_y,
                        line=dict(color=clwire_color, width=1.5, dash="dot"),
                        layer="below",
                    )
                    # Arrowhead or small circle on classical wire
                    fig.add_shape(
                        type="circle",
                        x0=s - 0.08,
                        x1=s + 0.08,
                        y0=cl_wire_y - 0.08,
                        y1=cl_wire_y + 0.08,
                        fillcolor=clwire_color,
                        line=dict(color=clwire_color, width=1),
                    )
            else:
                # Standard box gate
                fig.add_shape(
                    type="rect",
                    x0=s - 0.36,
                    x1=s + 0.36,
                    y0=ty - 0.34,
                    y1=ty + 0.34,
                    fillcolor=gate_color,
                    line=dict(color=border_c, width=border_w),
                )
                label_text = f"<b>{symbol}</b>"
                if param_str:
                    label_text += f"<br><span style='font-size:9px;'>{param_str}</span>"

                fig.add_annotation(
                    x=s,
                    y=ty,
                    text=label_text,
                    showarrow=False,
                    font=dict(color="#ffffff", size=13),
                )

            # Hit testing scatter marker for target
            gate_click_xs.append(s)
            gate_click_ys.append(ty)
            gate_click_customdata.append({
                "type": "gate",
                "op_id": op.id,
                "gate_id": op.gate_id,
                "slot": s,
                "qubit": t,
            })
            op_desc = f"<b>{gdef.name if gdef else gid.upper()}</b> {param_str}"
            if op.controls:
                op_desc += f"<br>Control: q[{', '.join(str(c) for c in op.controls)}]"
            op_desc += f"<br>Target: q[{t}]<br>Slot: {s}"
            if op.clbits:
                op_desc += f"<br>Classical bit: c[{op.clbits[0]}]"
            gate_hover_texts.append(op_desc)

    # Add interactive markers for all operations
    if gate_click_xs:
        fig.add_trace(
            go.Scatter(
                x=gate_click_xs,
                y=gate_click_ys,
                mode="markers",
                marker=dict(
                    size=32,
                    color="rgba(0, 0, 0, 0.001)",
                    line=dict(color="rgba(0,0,0,0)", width=0),
                ),
                customdata=gate_click_customdata,
                hoverinfo="text",
                hovertext=gate_hover_texts,
                name="operations",
                showlegend=False,
            )
        )

    # 7. Wire labels on Y axis
    y_ticks: List[float] = [q_to_y(q) for q in range(num_qubits)]
    y_labels: List[str] = [f"<b>q[{q}]</b> |0⟩" for q in range(num_qubits)]

    if cl_wire_y is not None:
        y_ticks.append(cl_wire_y)
        y_labels.append(f"<b>c[{num_clbits}]</b> /")

    # X axis slot ticks
    x_ticks = list(range(total_slots))
    x_labels = [f"<b>{s}</b>" for s in range(total_slots)]

    # Layout configuration
    total_height = max(180, 52 * total_wires + 50)

    fig.update_layout(
        plot_bgcolor=bg_color,
        paper_bgcolor=bg_color,
        height=total_height,
        autosize=True,
        margin=dict(l=68, r=20, t=16, b=16),
        xaxis=dict(
            tickmode="array",
            tickvals=x_ticks,
            ticktext=x_labels,
            range=[-0.8, total_slots - 0.2],
            showgrid=False,
            zeroline=False,
            color=subtext_color,
            tickfont=dict(size=11, color=subtext_color),
            fixedrange=False,
        ),
        yaxis=dict(
            tickmode="array",
            tickvals=y_ticks,
            ticktext=y_labels,
            range=[(cl_wire_y - 0.6) if cl_wire_y is not None else q_to_y(num_qubits - 1) - 0.6, 0.6],
            showgrid=False,
            zeroline=False,
            color=text_color,
            tickfont=dict(size=13, color=text_color),
            fixedrange=True,
        ),
        hovermode="closest",
        hoverlabel=dict(
            bgcolor="#1e222d" if is_dark else "#ffffff",
            font_size=12,
            font_family="Inter, -apple-system, sans-serif",
            font_color="#f8fafc" if is_dark else "#0f172a",
        ),
        dragmode=False,
        clickmode="event+select",
    )

    return fig
