# free signals: https://194-242-56-10.sslip.io/m/gh
"""Offline Plotly visualization smoke tests.

Verifies that all 5 Plotly go.Figure renderers serialize to dict/JSON
without error, requiring only Plotly and domain models.
"""

from quantum_studio.engine.examples import get_example_circuit
from quantum_studio.rendering import (
    render_bloch_multiview,
    render_circuit_canvas,
    render_probability_chart,
    render_qsphere,
    render_statevector_chart,
)
from quantum_studio.engine.simulator import compute_ideal_preview


def test_offline_render_circuit_canvas_smoke():
    doc = get_example_circuit("bell")
    fig = render_circuit_canvas(doc, selected_op_id=None, inspect_slot=None, theme="dark")
    d = fig.to_dict()
    assert "data" in d and "layout" in d
    assert len(d["data"]) > 0


def test_offline_render_probability_chart_smoke():
    doc = get_example_circuit("bell")
    preview = compute_ideal_preview(doc)
    fig = render_probability_chart(preview.probabilities, theme="dark")
    d = fig.to_dict()
    assert "data" in d and "layout" in d


def test_offline_render_statevector_chart_smoke():
    doc = get_example_circuit("bell")
    preview = compute_ideal_preview(doc)
    fig = render_statevector_chart(preview.amplitudes, theme="dark")
    d = fig.to_dict()
    assert "data" in d and "layout" in d


def test_offline_render_qsphere_smoke():
    doc = get_example_circuit("bell")
    preview = compute_ideal_preview(doc)
    fig = render_qsphere(preview.amplitudes, num_qubits=preview.num_qubits, theme="dark")
    d = fig.to_dict()
    assert "data" in d and "layout" in d


def test_offline_render_bloch_multiview_smoke():
    doc = get_example_circuit("bell")
    preview = compute_ideal_preview(doc)
    fig = render_bloch_multiview(preview.bloch_vectors, theme="dark")
    d = fig.to_dict()
    assert "data" in d and "layout" in d
