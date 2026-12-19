# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Probability distribution and shot count histogram visualizer."""

from __future__ import annotations

from typing import Dict, List, Optional

import plotly.graph_objects as go

from quantum_studio.config import CONFIG


def render_probability_chart(
    probabilities: Dict[str, float],
    counts: Optional[Dict[str, int]] = None,
    total_shots: Optional[int] = None,
    theme: str = "dark",
    filter_zero: bool = False,
) -> go.Figure:
    """Render probabilities or execution counts as interactive bar chart."""
    is_dark = theme == "dark"
    bg_color = CONFIG.dark_surface if is_dark else CONFIG.light_surface
    text_color = CONFIG.dark_text if is_dark else CONFIG.light_text
    grid_color = "#2a2e39" if is_dark else "#e2e8f0"
    bar_color = "#38bdf8" if is_dark else "#0284c7"  # Sky blue

    sorted_keys = sorted(probabilities.keys())
    if filter_zero and len(sorted_keys) > 8:
        sorted_keys = [k for k in sorted_keys if probabilities.get(k, 0.0) > 1e-4]

    x_vals = [f"|{k}⟩" for k in sorted_keys]
    y_vals = [probabilities[k] * 100.0 for k in sorted_keys]

    hover_texts = []
    for k in sorted_keys:
        p = probabilities[k]
        text = f"<b>Basis: |{k}⟩</b><br>Probability: {p:.4f} ({p*100:.1f}%)"
        if counts and k in counts:
            shots_for_state = counts[k]
            tot = total_shots or sum(counts.values())
            text += f"<br>Aer Counts: {shots_for_state} / {tot} shots"
        hover_texts.append(text)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=x_vals,
            y=y_vals,
            marker=dict(
                color=bar_color,
                line=dict(color="#0284c7", width=1),
                opacity=0.9,
            ),
            hoverinfo="text",
            hovertext=hover_texts,
            name="Probability",
        )
    )

    fig.update_layout(
        plot_bgcolor=bg_color,
        paper_bgcolor=bg_color,
        margin=dict(l=40, r=15, t=10, b=30),
        autosize=True,
        xaxis=dict(
            title=dict(text="Computational Basis State", font=dict(color=text_color, size=11)),
            color=text_color,
            gridcolor=grid_color,
            tickangle=-45 if len(x_vals) > 8 else 0,
            tickfont=dict(size=11, color=text_color),
        ),
        yaxis=dict(
            title=dict(text="Probability (%)", font=dict(color=text_color, size=11)),
            range=[0, max(105, (max(y_vals) * 1.15) if y_vals else 100)],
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
