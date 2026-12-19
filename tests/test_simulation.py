"""Tests for ideal statevector preview, Aer shot simulator, and quantum mathematics."""

import math
import numpy as np
import pytest

from quantum_studio.domain.commands import add_operation, update_operation_params
from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.engine.examples import get_example_circuit
from quantum_studio.engine.simulator import compute_ideal_preview, run_aer_simulation


def test_hadamard_single_qubit():
    doc = CircuitDocument(num_qubits=1, num_clbits=1)
    add_operation(doc, "h", targets=[0], slot=0)

    res = compute_ideal_preview(doc)
    assert res.success is True
    assert math.isclose(res.probabilities["0"], 0.5, abs_tol=1e-5)
    assert math.isclose(res.probabilities["1"], 0.5, abs_tol=1e-5)

    # Amplitudes should both be 1/sqrt(2)
    inv_sqrt2 = 1.0 / math.sqrt(2)
    assert math.isclose(res.amplitudes[0]["magnitude"], inv_sqrt2, abs_tol=1e-5)
    assert math.isclose(res.amplitudes[1]["magnitude"], inv_sqrt2, abs_tol=1e-5)


def test_pauli_x_and_z():
    # X on |0> gives |1>
    doc_x = CircuitDocument(num_qubits=1)
    add_operation(doc_x, "x", targets=[0], slot=0)
    res_x = compute_ideal_preview(doc_x)
    assert math.isclose(res_x.probabilities["1"], 1.0, abs_tol=1e-5)
    assert math.isclose(res_x.probabilities["0"], 0.0, abs_tol=1e-5)

    # Z on |0> stays |0>
    doc_z = CircuitDocument(num_qubits=1)
    add_operation(doc_z, "z", targets=[0], slot=0)
    res_z = compute_ideal_preview(doc_z)
    assert math.isclose(res_z.probabilities["0"], 1.0, abs_tol=1e-5)


def test_bell_state_ideal_and_aer():
    doc = get_example_circuit("bell")

    # 1. Ideal preview (pre-measurement pure statevector)
    ideal_res = compute_ideal_preview(doc)
    assert ideal_res.success is True
    assert ideal_res.is_pre_measurement is True
    assert math.isclose(ideal_res.probabilities["00"], 0.5, abs_tol=1e-5)
    assert math.isclose(ideal_res.probabilities["11"], 0.5, abs_tol=1e-5)
    assert math.isclose(ideal_res.probabilities.get("01", 0.0), 0.0, abs_tol=1e-5)
    assert math.isclose(ideal_res.probabilities.get("10", 0.0), 0.0, abs_tol=1e-5)

    # 2. Aer shot simulation
    aer_res = run_aer_simulation(doc, shots=2048, seed=42)
    assert aer_res.success is True
    # Bell state only produces '00' and '11'
    assert set(aer_res.counts.keys()) <= {"00", "11"}
    frac_00 = aer_res.probabilities["00"]
    frac_11 = aer_res.probabilities["11"]
    # 2048 shots: ~50% within +-5%
    assert 0.44 < frac_00 < 0.56
    assert 0.44 < frac_11 < 0.56


def test_ghz_3_qubit():
    doc = get_example_circuit("ghz")
    ideal_res = compute_ideal_preview(doc)
    assert math.isclose(ideal_res.probabilities["000"], 0.5, abs_tol=1e-5)
    assert math.isclose(ideal_res.probabilities["111"], 0.5, abs_tol=1e-5)

    aer_res = run_aer_simulation(doc, shots=1024, seed=42)
    assert set(aer_res.counts.keys()) <= {"000", "111"}


def test_nonadjacent_and_inverted_cx():
    # CX with control on q[2] and target on q[0]
    doc = CircuitDocument(num_qubits=3)
    add_operation(doc, "x", targets=[2], slot=0)  # q2 = 1
    add_operation(doc, "cx", targets=[0], controls=[2], slot=1)  # flips q0
    res = compute_ideal_preview(doc)
    # Binary state: |q2 q1 q0> = |101>
    assert math.isclose(res.probabilities["101"], 1.0, abs_tol=1e-5)


def test_rx_parameter_sweep():
    doc = CircuitDocument(num_qubits=1)
    op = add_operation(doc, "rx", targets=[0], params=["π"], slot=0)

    # Rx(pi)|0> = -i|1> -> prob(1) = 1.0
    res_pi = compute_ideal_preview(doc)
    assert math.isclose(res_pi.probabilities["1"], 1.0, abs_tol=1e-5)

    # Change parameter to pi/2 -> 50% |0> and 50% |1>
    update_operation_params(doc, op.id, params=["π/2"])
    res_half = compute_ideal_preview(doc)
    assert math.isclose(res_half.probabilities["0"], 0.5, abs_tol=1e-5)
    assert math.isclose(res_half.probabilities["1"], 0.5, abs_tol=1e-5)


def test_swap_and_ccx():
    # Prepare |100>: q0=0, q1=0, q2=1
    doc = CircuitDocument(num_qubits=3)
    add_operation(doc, "x", targets=[2], slot=0)
    # SWAP q2 and q1 -> state is |010>
    add_operation(doc, "swap", targets=[1, 2], slot=1)
    res_swap = compute_ideal_preview(doc)
    assert math.isclose(res_swap.probabilities["010"], 1.0, abs_tol=1e-5)

    # Prepare both q1 and q2 to 1, then CCX targeting q0
    add_operation(doc, "x", targets=[2], slot=2)  # now q1=1, q2=1
    add_operation(doc, "ccx", targets=[0], controls=[1, 2], slot=3)
    res_ccx = compute_ideal_preview(doc)
    assert math.isclose(res_ccx.probabilities["111"], 1.0, abs_tol=1e-5)


def test_entangled_subsystem_density_matrix():
    # In Bell state, individual qubits are maximally entangled (mixed reduced states)
    doc = get_example_circuit("bell")
    ideal_res = compute_ideal_preview(doc)

    b0 = ideal_res.bloch_vectors[0]
    b1 = ideal_res.bloch_vectors[1]

    assert b0["is_entangled"] is True
    assert b1["is_entangled"] is True
    assert math.isclose(b0["purity"], 0.5, abs_tol=1e-3)
    vec_len_0 = math.sqrt(b0["rx"]**2 + b0["ry"]**2 + b0["rz"]**2)
    assert vec_len_0 < 0.1  # length close to 0 for maximally mixed
