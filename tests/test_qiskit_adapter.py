# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Tests for Qiskit adapter, QASM 3, QASM 2, Python generator, and QPY serialization."""

import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.engine.examples import get_example_circuit
from quantum_studio.engine.qiskit_adapter import (
    from_qiskit,
    generate_qasm2,
    generate_qasm3,
    generate_qiskit_python,
    load_from_qasm,
    load_from_qpy,
    to_qiskit,
    to_qpy,
)


def test_to_qiskit_bell_state():
    doc = get_example_circuit("bell")
    qc = to_qiskit(doc)
    assert qc.num_qubits == 2
    assert qc.num_clbits == 2
    assert len(qc.data) == 4  # h, cx, measure, measure


def test_from_qiskit_roundtrip():
    qc = QuantumCircuit(3, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.ccx(0, 1, 2)
    qc.measure(0, 0)

    doc = from_qiskit(qc)
    assert doc.num_qubits == 3
    assert doc.num_clbits == 2
    assert len(doc.operations) == 4

    op_names = [op.gate_id for op in doc.operations]
    assert op_names == ["h", "cx", "ccx", "measure"]


def test_qasm3_export_and_import():
    doc = get_example_circuit("bell")
    qasm3_str = generate_qasm3(doc)
    assert "OPENQASM 3" in qasm3_str
    assert "h q[0];" in qasm3_str

    imported_doc = load_from_qasm(qasm3_str)
    assert imported_doc.num_qubits == 2
    assert imported_doc.num_clbits == 2
    assert len(imported_doc.operations) == 4


def test_qasm2_export_and_import():
    doc = get_example_circuit("bell")
    qasm2_str = generate_qasm2(doc)
    assert "OPENQASM 2.0" in qasm2_str

    imported_doc = load_from_qasm(qasm2_str)
    assert imported_doc.num_qubits == 2
    assert len(imported_doc.operations) == 4


def test_qpy_serialization_roundtrip():
    doc = get_example_circuit("ghz")
    qpy_bytes = to_qpy(doc)
    assert len(qpy_bytes) > 0

    restored_doc = load_from_qpy(qpy_bytes)
    assert restored_doc.num_qubits == 3
    assert restored_doc.num_clbits == 3
    assert len(restored_doc.operations) == len(doc.operations)


def test_generate_qiskit_python_code():
    doc = get_example_circuit("bell")
    code = generate_qiskit_python(doc)
    assert "from qiskit import QuantumCircuit" in code
    assert "qc.h(0)" in code
    assert "qc.cx(0, 1)" in code

    # Execute generated python code safely in restricted namespace to verify syntax
    ns = {}
    exec(code, ns)
    assert "qc" in ns
    gen_qc = ns["qc"]
    assert gen_qc.num_qubits == 2
