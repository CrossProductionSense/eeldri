# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""3D Q-Sphere multi-qubit pure state visualizer using Plotly Scatter3d."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import plotly.graph_objects as go

from quantum_studio.config import CONFIG


def generate_sphere_wireframe(theme: str = "dark") -> List[go.Scatter3d]:
    """Generate subtle latitude and longitude circle outlines for the 3D sphere."""
    is_dark = theme == "dark"
    wire_color = "rgba(100, 116, 139, 0.25)" if is_dark else "rgba(148, 163, 184, 0.35)"
    traces = []

    # Latitudes: Equator and 2 intermediate parallels
    phi_steps = np.linspace(0, 2 * np.pi, 60)
    for theta in [np.pi / 4, np.pi / 2, 3 * np.pi / 4]:
        r = np.sin(theta)
        z = np.cos(theta)
        x = r * np.cos(phi_steps)
        y = r * np.sin(phi_steps)
        z_arr = np.full_like(x, z)
        traces.append(
            go.Scatter3d(
                x=x,
                y=y,
                z=z_arr,
                mode="lines",
                line=dict(color=wire_color, width=1.5),
                hoverinfo="none",
                showlegend=False,
            )
        )

    # Longitudes: 4 great meridian circles
    theta_steps = np.linspace(0, np.pi, 40)
    for phi in [0, np.pi / 4, np.pi / 2, 3 * np.pi / 4]:
        x = np.sin(theta_steps) * np.cos(phi)
        y = np.sin(theta_steps) * np.sin(phi)
        z = np.cos(theta_steps)
        traces.append(
            go.Scatter3d(
                x=x,
                y=y,
                z=z,
                mode="lines",
                line=dict(color=wire_color, width=1.5),
                hoverinfo="none",
                showlegend=False,
            )
        )

    # Central axis (North to South pole)
    traces.append(
        go.Scatter3d(
            x=[0, 0],
            y=[0, 0],
            z=[-1.1, 1.1],
            mode="lines",
            line=dict(color="rgba(148, 163, 184, 0.4)", width=2, dash="dash"),
            hoverinfo="none",
            showlegend=False,
        )
    )

    return traces


def render_qsphere(
    amplitudes: List[Dict[str, Any]],
    num_qubits: int,
    theme: str = "dark",
) -> go.Figure:
    """Render the statevector on an N-qubit Q-sphere."""
    is_dark = theme == "dark"
    bg_color = CONFIG.dark_surface if is_dark else CONFIG.light_surface
    text_color = CONFIG.dark_text if is_dark else CONFIG.light_text

    fig = go.Figure()

    if num_qubits > CONFIG.max_qsphere_qubits:
        # Show explanatory message for system > max_qsphere_qubits
        fig.add_annotation(
            text=(
                f"<b>Q-Sphere is hidden for {num_qubits} qubits.</b><br>"
                f"Exact 3D Q-sphere visualization is bounded to {CONFIG.max_qsphere_qubits} qubits "
                f"({2**CONFIG.max_qsphere_qubits} basis states)."
            ),
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(color=text_color, size=13),
        )
        fig.update_layout(
            plot_bgcolor=bg_color,
            paper_bgcolor=bg_color,
            height=280,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        return fig

    if not amplitudes:
        for trace in generate_sphere_wireframe(theme=theme):
            fig.add_trace(trace)
        fig.update_layout(
            paper_bgcolor=bg_color,
            autosize=True,
            margin=dict(l=5, r=5, t=5, b=5),
            scene=dict(
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
                zaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
                bgcolor=bg_color,
                annotations=[
                    dict(
                        text="Q-Sphere requires a pure quantum statevector.<br>Refer to Probabilities and Bloch Multiview.",
                        x=0,
                        y=0,
                        z=0,
                        showarrow=False,
                        font=dict(color=text_color, size=11),
                        bgcolor="rgba(20, 24, 33, 0.75)" if is_dark else "rgba(255, 255, 255, 0.85)",
                    )
                ],
            ),
        )
        return fig

    # Add sphere wireframes
    for trace in generate_sphere_wireframe(theme=theme):
        fig.add_trace(trace)

    # Group basis states by Hamming weight
    by_weight: Dict[int, List[Dict[str, Any]]] = {}
    for a in amplitudes:
        w = a["basis"].count("1")
        by_weight.setdefault(w, []).append(a)

    node_xs: List[float] = []
    node_ys: List[float] = []
    node_zs: List[float] = []
    node_sizes: List[float] = []
    node_colors: List[float] = []
    hover_texts: List[str] = []

    spoke_xs: List[Optional[float]] = []
    spoke_ys: List[Optional[float]] = []
    spoke_zs: List[Optional[float]] = []

    for w in range(num_qubits + 1):
        states_in_weight = by_weight.get(w, [])
        if not states_in_weight:
            continue

        # Latitude polar angle
        theta = (math.pi * w / num_qubits) if num_qubits > 0 else 0.0
        m = len(states_in_weight)

        for j, a in enumerate(states_in_weight):
            if w == 0:
                # North pole
                x, y, z = 0.0, 0.0, 1.0
            elif w == num_qubits:
                # South pole
                x, y, z = 0.0, 0.0, -1.0
            else:
                phi = (2.0 * math.pi * j / m)
                r_xy = math.sin(theta)
                x = r_xy * math.cos(phi)
                y = r_xy * math.sin(phi)
                z = math.cos(theta)

            prob = a["probability"]
            mag = a["magnitude"]
            phase = a["phase_rad"] if mag > 1e-9 else 0.0

            # Scale marker size with probability: zero-prob points are small dim dots, active states are prominent
            marker_size = max(4.0, math.sqrt(prob) * 26.0)

            node_xs.append(x)
            node_ys.append(y)
            node_zs.append(z)
            node_sizes.append(marker_size)
            node_colors.append(phase)

            re = a["real"]
            im = a["imag"]
            sign = "+" if im >= 0 else "-"
            complex_str = f"{re:.4f} {sign} {abs(im):.4f}i"
            phase_str = f"{a['phase_rad']:.3f} rad ({a['phase_deg']:.1f}°)" if mag > 1e-9 else "Undefined (|a| ≈ 0)"

            hover_texts.append(
                f"<b>Basis: |{a['basis']}⟩</b><br>"
                f"Amplitude: {complex_str}<br>"
                f"Probability: {prob*100:.2f}%<br>"
                f"Magnitude: {mag:.4f}<br>"
                f"Phase: {phase_str}<br>"
                f"Weight (1s): {w}"
            )

            # Draw radial spoke from center to node if probability is notable (> 0.005)
            if prob > 0.005:
                spoke_xs.extend([0.0, x, None])
                spoke_ys.extend([0.0, y, None])
                spoke_zs.extend([0.0, z, None])

    # Add spokes trace
    if spoke_xs:
        fig.add_trace(
            go.Scatter3d(
                x=spoke_xs,
                y=spoke_ys,
                z=spoke_zs,
                mode="lines",
                line=dict(color="rgba(148, 163, 184, 0.5)", width=2),
                hoverinfo="none",
                showlegend=False,
            )
        )

    # Add state nodes
    fig.add_trace(
        go.Scatter3d(
            x=node_xs,
            y=node_ys,
            z=node_zs,
            mode="markers",
            marker=dict(
                size=node_sizes,
                color=node_colors,
                colorscale="Twilight",
                cmin=-math.pi,
                cmax=math.pi,
                opacity=0.92,
                colorbar=dict(
                    title=dict(text="Phase", font=dict(color=text_color, size=10)),
                    tickvals=[-math.pi, -math.pi / 2, 0, math.pi / 2, math.pi],
                    ticktext=["-π", "-π/2", "0", "π/2", "π"],
                    tickfont=dict(color=text_color, size=9),
                    len=0.75,
                    thickness=12,
                ),
                line=dict(color="#ffffff" if is_dark else "#0f172a", width=1),
            ),
            hoverinfo="text",
            hovertext=hover_texts,
            name="States",
            showlegend=False,
        )
    )

    # Polar labels
    fig.add_trace(
        go.Scatter3d(
            x=[0, 0],
            y=[0, 0],
            z=[1.15, -1.15],
            mode="text",
            text=[f"|{'0'*num_qubits}⟩", f"|{'1'*num_qubits}⟩"],
            textfont=dict(color=text_color, size=11),
            hoverinfo="none",
            showlegend=False,
        )
    )

    fig.update_layout(
        paper_bgcolor=bg_color,
        autosize=True,
        margin=dict(l=5, r=5, t=5, b=5),
        scene=dict(
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
            zaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
            bgcolor=bg_color,
            camera=dict(
                eye=dict(x=1.35, y=1.35, z=0.85),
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
