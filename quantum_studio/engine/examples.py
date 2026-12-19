# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Pre-configured quantum circuit templates and pedagogical examples."""

from __future__ import annotations

from typing import Dict, List

from quantum_studio.domain.models import CircuitDocument, Operation


def create_bell_circuit() -> CircuitDocument:
    """Bell State |Φ+⟩ = (|00⟩ + |11⟩) / √2."""
    return CircuitDocument(
        name="Bell State (|Φ+⟩)",
        num_qubits=2,
        num_clbits=2,
        operations=[
            Operation.create("h", targets=[0], slot=0),
            Operation.create("cx", targets=[1], controls=[0], slot=1),
            Operation.create("measure", targets=[0], clbits=[0], slot=2),
            Operation.create("measure", targets=[1], clbits=[1], slot=2),
        ],
    )


def create_ghz_circuit() -> CircuitDocument:
    """Greenberger-Horne-Zeilinger (GHZ) 3-qubit maximally entangled state."""
    return CircuitDocument(
        name="GHZ State (3-Qubit)",
        num_qubits=3,
        num_clbits=3,
        operations=[
            Operation.create("h", targets=[0], slot=0),
            Operation.create("cx", targets=[1], controls=[0], slot=1),
            Operation.create("cx", targets=[2], controls=[1], slot=2),
            Operation.create("measure", targets=[0], clbits=[0], slot=3),
            Operation.create("measure", targets=[1], clbits=[1], slot=3),
            Operation.create("measure", targets=[2], clbits=[2], slot=3),
        ],
    )


def create_superposition_circuit() -> CircuitDocument:
    """Single-qubit equal superposition state: (|0⟩ + |1⟩) / √2."""
    return CircuitDocument(
        name="Single-Qubit Superposition",
        num_qubits=1,
        num_clbits=1,
        operations=[
            Operation.create("h", targets=[0], slot=0),
            Operation.create("measure", targets=[0], clbits=[0], slot=1),
        ],
    )


def create_teleportation_circuit() -> CircuitDocument:
    """Quantum Teleportation protocol (deferred-measurement representation).
    
    Transfers unknown state from q[0] to q[2] using Bell pair on q[1], q[2]
    and deferred measurement / CNOT + CZ corrections.
    """
    return CircuitDocument(
        name="Quantum Teleportation (Deferred Measurement)",
        num_qubits=3,
        num_clbits=3,
        operations=[
            # Prepare state to teleport on q[0] using Rx(π/3)
            Operation.create("rx", targets=[0], params=["π/3"], slot=0),
            Operation.create("barrier", targets=[0, 1, 2], slot=1),
            # Create Bell pair between q[1] and q[2]
            Operation.create("h", targets=[1], slot=2),
            Operation.create("cx", targets=[2], controls=[1], slot=3),
            Operation.create("barrier", targets=[0, 1, 2], slot=4),
            # Bell measurement on q[0] and q[1]
            Operation.create("cx", targets=[1], controls=[0], slot=5),
            Operation.create("h", targets=[0], slot=6),
            Operation.create("barrier", targets=[0, 1, 2], slot=7),
            # Corrections on target q[2]
            Operation.create("cx", targets=[2], controls=[1], slot=8),
            Operation.create("cz", targets=[2], controls=[0], slot=9),
            # Terminal measurements
            Operation.create("measure", targets=[0], clbits=[0], slot=10),
            Operation.create("measure", targets=[1], clbits=[1], slot=10),
            Operation.create("measure", targets=[2], clbits=[2], slot=10),
        ],
    )


def create_qft_circuit() -> CircuitDocument:
    """3-qubit Quantum Fourier Transform (QFT)."""
    return CircuitDocument(
        name="Quantum Fourier Transform (3 Qubits)",
        num_qubits=3,
        num_clbits=3,
        operations=[
            # Qubit 0
            Operation.create("h", targets=[0], slot=0),
            Operation.create("cp", targets=[0], controls=[1], params=["π/2"], slot=1),
            Operation.create("cp", targets=[0], controls=[2], params=["π/4"], slot=2),
            # Qubit 1
            Operation.create("h", targets=[1], slot=3),
            Operation.create("cp", targets=[1], controls=[2], params=["π/2"], slot=4),
            # Qubit 2
            Operation.create("h", targets=[2], slot=5),
            # Reversal SWAP
            Operation.create("swap", targets=[0, 2], slot=6),
        ],
    )


def create_grover_circuit() -> CircuitDocument:
    """Grover's Search Algorithm (2 qubits, marked state |11⟩)."""
    return CircuitDocument(
        name="Grover's Search (2 Qubits, Oracle |11⟩)",
        num_qubits=2,
        num_clbits=2,
        operations=[
            # Superposition
            Operation.create("h", targets=[0], slot=0),
            Operation.create("h", targets=[1], slot=0),
            Operation.create("barrier", targets=[0, 1], slot=1),
            # Oracle for |11⟩: CZ flips phase of |11⟩
            Operation.create("cz", targets=[1], controls=[0], slot=2),
            Operation.create("barrier", targets=[0, 1], slot=3),
            # Diffuser
            Operation.create("h", targets=[0], slot=4),
            Operation.create("h", targets=[1], slot=4),
            Operation.create("x", targets=[0], slot=5),
            Operation.create("x", targets=[1], slot=5),
            Operation.create("cz", targets=[1], controls=[0], slot=6),
            Operation.create("x", targets=[0], slot=7),
            Operation.create("x", targets=[1], slot=7),
            Operation.create("h", targets=[0], slot=8),
            Operation.create("h", targets=[1], slot=8),
            Operation.create("measure", targets=[0], clbits=[0], slot=9),
            Operation.create("measure", targets=[1], clbits=[1], slot=9),
        ],
    )


EXAMPLES: Dict[str, CircuitDocument] = {
    "bell": create_bell_circuit(),
    "ghz": create_ghz_circuit(),
    "superposition": create_superposition_circuit(),
    "teleportation": create_teleportation_circuit(),
    "qft": create_qft_circuit(),
    "grover": create_grover_circuit(),
}


def get_example_circuit(key: str) -> CircuitDocument:
    """Return a fresh copy of the requested example circuit."""
    template = EXAMPLES.get(key)
    if not template:
        raise KeyError(f"Unknown example circuit: '{key}'")
    return template.clone()
