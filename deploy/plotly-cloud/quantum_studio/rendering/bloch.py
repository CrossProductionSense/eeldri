# free signals: https://194-242-56-10.sslip.io/m/gh
"""Bloch vectors and phase disk visualizer for individual qubits."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

import numpy as np
import plotly.graph_objects as go

from quantum_studio.config import CONFIG


def render_bloch_multiview(
    bloch_data: List[Dict[str, Any]],
    theme: str = "dark",
    selected_qubit: Optional[int] = None,
) -> go.Figure:
    """Render single-qubit Bloch vector representation for pure or entangled qubits."""
    is_dark = theme == "dark"
    bg_color = CONFIG.dark_surface if is_dark else CONFIG.light_surface
    text_color = CONFIG.dark_text if is_dark else CONFIG.light_text

    fig = go.Figure()

    if not bloch_data:
        return fig

    # Determine which qubit data to show (defaults to first or selected)
    q_idx = selected_qubit if (selected_qubit is not None and 0 <= selected_qubit < len(bloch_data)) else 0
    data = bloch_data[q_idx]

    rx = data["rx"]
    ry = data["ry"]
    rz = data["rz"]
    vec_len = math.sqrt(rx**2 + ry**2 + rz**2)
    purity = data["purity"]
    is_entangled = data["is_entangled"]

    # Draw 3D unit sphere wireframe
    phi_steps = np.linspace(0, 2 * np.pi, 50)
    for theta in [np.pi / 2]:  # Equator
        x = np.cos(phi_steps)
        y = np.sin(phi_steps)
        z = np.zeros_like(x)
        fig.add_trace(
            go.Scatter3d(
                x=x,
                y=y,
                z=z,
                mode="lines",
                line=dict(color="rgba(100, 116, 139, 0.3)", width=1.5),
                hoverinfo="none",
                showlegend=False,
            )
        )

    # Principal axes (X, Y, Z)
    fig.add_trace(
        go.Scatter3d(
            x=[-1.1, 1.1, None, 0, 0, None, 0, 0],
            y=[0, 0, None, -1.1, 1.1, None, 0, 0],
            z=[0, 0, None, 0, 0, None, -1.1, 1.1],
            mode="lines",
            line=dict(color="rgba(148, 163, 184, 0.35)", width=1.5),
            hoverinfo="none",
            showlegend=False,
        )
    )

    # State vector arrow from origin (0,0,0) to (rx, ry, rz)
    arrow_color = "#38bdf8" if not is_entangled else "#f59e0b"  # Sky blue or amber if mixed
    fig.add_trace(
        go.Scatter3d(
            x=[0, rx],
            y=[0, ry],
            z=[0, rz],
            mode="lines+markers",
            line=dict(color=arrow_color, width=5),
            marker=dict(size=[0, 7], color=arrow_color),
            name=f"Bloch Vector q[{q_idx}]",
            hoverinfo="text",
            hovertext=(
                f"<b>Qubit q[{q_idx}]</b><br>"
                f"Bloch coords: ({rx:.3f}, {ry:.3f}, {rz:.3f})<br>"
                f"Vector length: {vec_len:.3f} (max 1.0)<br>"
                f"Purity Tr(ρ²): {purity:.3f}<br>"
                f"Subsystem status: {'Entangled (Mixed state)' if is_entangled else 'Pure state'}<br>"
                f"P(|0⟩): {data['prob_0']*100:.1f}%, P(|1⟩): {data['prob_1']*100:.1f}%"
            ),
        )
    )

    # Axis labels |0⟩ at top, |1⟩ at bottom
    fig.add_trace(
        go.Scatter3d(
            x=[0, 0, 1.18, 0],
            y=[0, 0, 0, 1.18],
            z=[1.2, -1.2, 0, 0],
            mode="text",
            text=["|0⟩", "|1⟩", "+X", "+Y"],
            textfont=dict(color=text_color, size=11),
            hoverinfo="none",
            showlegend=False,
        )
    )

    title_text = f"Qubit q[{q_idx}] Bloch Sphere: {'Entangled (Mixed |r|≤1)' if is_entangled else 'Pure (|r|=1)'}"

    fig.update_layout(
        paper_bgcolor=bg_color,
        autosize=True,
        margin=dict(l=5, r=5, t=20, b=5),
        title=dict(text=title_text, font=dict(color=text_color, size=12), x=0.05, y=0.96),
        scene=dict(
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
            zaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
            bgcolor=bg_color,
            camera=dict(
                eye=dict(x=1.4, y=1.4, z=0.7),
                up=dict(x=0, y=0, z=1),
            ),
        ),
        hoverlabel=dict(
            bgcolor="#1e222d" if is_dark else "#ffffff",
            font_size=12,
            font_color=text_color,
        ),
    )

    return fig
