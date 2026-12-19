# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Integration and callback workflow tests simulating interactive browser sessions."""

import pytest
from dash._callback_context import context_value
from dash._utils import AttributeDict

from quantum_studio.app import create_app
from quantum_studio.domain.models import CircuitDocument
from quantum_studio.engine.examples import get_example_circuit
from quantum_studio.engine.simulator import run_aer_simulation


def test_app_creation_and_layout():
    app = create_app(initial_circuit="bell")
    assert app.title == "Quantum Circuit Studio"
    assert app.layout is not None


def test_bell_state_e2e_simulation_flow():
    """Verify complete vertical slice workflow: Bell circuit -> Qiskit -> Aer -> 50/50 counts."""
    doc = get_example_circuit("bell")
    assert doc.num_qubits == 2

    # Run local Aer simulator
    res = run_aer_simulation(doc, shots=1024, seed=42)
    assert res.success is True
    assert "00" in res.counts
    assert "11" in res.counts
    assert "01" not in res.counts
    assert "10" not in res.counts

    # Verify probability distribution
    p00 = res.probabilities["00"]
    p11 = res.probabilities["11"]
    assert 0.40 < p00 < 0.60
    assert 0.40 < p11 < 0.60
    assert (p00 + p11) == pytest.approx(1.0, abs=1e-5)


def test_all_examples_load_and_simulate():
    """Ensure every built-in template circuit loads and executes properly."""
    example_names = ["bell", "ghz", "superposition", "teleportation", "qft", "grover"]
    for name in example_names:
        doc = get_example_circuit(name)
        assert doc.num_qubits >= 1
        res = run_aer_simulation(doc, shots=256, seed=42)
        assert res.success is True, f"Failed execution for example circuit '{name}': {res.message}"
        assert len(res.counts) > 0
