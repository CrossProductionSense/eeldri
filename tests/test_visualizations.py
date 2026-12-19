# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Tests for Plotly rendering functions and chart figures."""

import plotly.graph_objects as go

from quantum_studio.engine.examples import get_example_circuit
from quantum_studio.engine.simulator import compute_ideal_preview
from quantum_studio.rendering.bloch import render_bloch_multiview
from quantum_studio.rendering.circuit_plotly import render_circuit_canvas
from quantum_studio.rendering.probability import render_probability_chart
from quantum_studio.rendering.qsphere import render_qsphere
from quantum_studio.rendering.statevector import render_statevector_chart


def test_render_circuit_canvas_bell():
    doc = get_example_circuit("bell")
    fig = render_circuit_canvas(doc, theme="dark")
    assert isinstance(fig, go.Figure)
    assert len(fig.data) > 0
    assert len(fig.layout.shapes) > 0


def test_render_probability_chart():
    doc = get_example_circuit("bell")
    preview = compute_ideal_preview(doc)
    fig = render_probability_chart(preview.probabilities, theme="dark")
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    assert fig.data[0].type == "bar"


def test_render_statevector_chart():
    doc = get_example_circuit("bell")
    preview = compute_ideal_preview(doc)
    fig = render_statevector_chart(preview.amplitudes, theme="dark")
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    assert fig.data[0].type == "bar"


def test_render_qsphere():
    doc = get_example_circuit("bell")
    preview = compute_ideal_preview(doc)
    fig = render_qsphere(preview.amplitudes, num_qubits=2, theme="dark")
    assert isinstance(fig, go.Figure)
    assert len(fig.data) >= 2


def test_render_bloch_multiview():
    doc = get_example_circuit("bell")
    preview = compute_ideal_preview(doc)
    fig = render_bloch_multiview(preview.bloch_vectors, theme="dark", selected_qubit=0)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) > 0
