# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Statevector complex amplitude and phase visualizer."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

import numpy as np
import plotly.graph_objects as go

from quantum_studio.config import CONFIG


def render_statevector_chart(
    amplitudes: List[Dict[str, Any]],
    theme: str = "dark",
    max_bars: int = 64,
) -> go.Figure:
    """Render statevector amplitudes as a bar chart where height is magnitude and color is phase."""
    is_dark = theme == "dark"
    bg_color = CONFIG.dark_surface if is_dark else CONFIG.light_surface
    text_color = CONFIG.dark_text if is_dark else CONFIG.light_text
    grid_color = "#2a2e39" if is_dark else "#e2e8f0"

    if not amplitudes:
        fig = go.Figure()
        fig.add_annotation(
            text="Pure-state amplitudes are undefined for mixed quantum states.<br>Refer to Probabilities and Bloch Multiview for ensemble state.",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=12, color=text_color),
        )
        fig.update_layout(
            plot_bgcolor=bg_color,
            paper_bgcolor=bg_color,
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            margin=dict(l=20, r=20, t=20, b=20),
        )
        return fig

    # Filter or truncate if system has many states
    display_amps = amplitudes[:max_bars]

    x_labels = [f"|{a['basis']}⟩" for a in display_amps]
    magnitudes = [a["magnitude"] for a in display_amps]
    phases = [a["phase_rad"] if a["magnitude"] > 1e-9 else 0.0 for a in display_amps]

    hover_texts = []
    for a in display_amps:
        mag = a["magnitude"]
        prob = a["probability"]
        re = a["real"]
        im = a["imag"]
        sign = "+" if im >= 0 else "-"
        abs_im = abs(im)
        complex_str = f"{re:.4f} {sign} {abs_im:.4f}i"

        if mag > 1e-9:
            phase_str = f"{a['phase_rad']:.3f} rad ({a['phase_deg']:.1f}°)"
        else:
            phase_str = "Undefined (|a| ≈ 0)"

        hover_texts.append(
            f"<b>State: |{a['basis']}⟩</b><br>"
            f"Amplitude: {complex_str}<br>"
            f"Magnitude |a|: {mag:.4f}<br>"
            f"Probability |a|²: {prob:.4f} ({prob*100:.1f}%)<br>"
            f"Phase: {phase_str}"
        )

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=x_labels,
            y=magnitudes,
            marker=dict(
                color=phases,
                colorscale="Twilight",
                cmin=-math.pi,
                cmax=math.pi,
                colorbar=dict(
                    title=dict(text="Phase", font=dict(color=text_color, size=10)),
                    tickvals=[-math.pi, -math.pi / 2, 0, math.pi / 2, math.pi],
                    ticktext=["-π", "-π/2", "0", "π/2", "π"],
                    tickfont=dict(color=text_color, size=9),
                    len=0.85,
                    thickness=12,
                ),
                line=dict(color="rgba(255,255,255,0.2)" if is_dark else "rgba(0,0,0,0.2)", width=1),
            ),
            hoverinfo="text",
            hovertext=hover_texts,
            name="Amplitude",
        )
    )

    fig.update_layout(
        plot_bgcolor=bg_color,
        paper_bgcolor=bg_color,
        margin=dict(l=40, r=15, t=10, b=30),
        autosize=True,
        xaxis=dict(
            title=dict(text="Basis State", font=dict(color=text_color, size=11)),
            color=text_color,
            gridcolor=grid_color,
            tickangle=-45 if len(x_labels) > 8 else 0,
            tickfont=dict(size=11, color=text_color),
        ),
        yaxis=dict(
            title=dict(text="Magnitude |a|", font=dict(color=text_color, size=11)),
            range=[0, 1.05],
            color=text_color,
            gridcolor=grid_color,
            tickfont=dict(size=11, color=text_color),
        ),
        hoverlabel=dict(
            bgcolor="#1e222d" if is_dark else "#ffffff",
            font_size=12,
            font_color=text_color,
        ),
    )

    return fig
