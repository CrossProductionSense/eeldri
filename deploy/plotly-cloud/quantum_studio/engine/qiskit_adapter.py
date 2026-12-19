# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Bidirectional adapter between canonical CircuitDocument and Qiskit QuantumCircuit."""

from __future__ import annotations

import io
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from qiskit import QuantumCircuit, qasm2, qasm3, qpy

from quantum_studio.domain.gate_registry import format_angle, get_gate_definition, parse_angle_expr
from quantum_studio.domain.models import CircuitDocument, Operation


def append_operation(qc: QuantumCircuit, op: Operation) -> None:
    """Append a single domain Operation to a Qiskit QuantumCircuit."""
    gid = op.gate_id.lower()
    targets = op.targets
    controls = op.controls
    clbits = op.clbits
    parsed_params = [parse_angle_expr(p) for p in op.params]

    # Single qubit gates
    if gid == "h":
        qc.h(targets[0])
    elif gid == "x":
        qc.x(targets[0])
    elif gid == "y":
        qc.y(targets[0])
    elif gid == "z":
        qc.z(targets[0])
    elif gid == "s":
        qc.s(targets[0])
    elif gid == "sdg":
        qc.sdg(targets[0])
    elif gid == "t":
        qc.t(targets[0])
    elif gid == "tdg":
        qc.tdg(targets[0])
    elif gid == "sx":
        qc.sx(targets[0])
    elif gid == "sxdg":
        qc.sxdg(targets[0])
    elif gid == "id":
        qc.id(targets[0])

    # Phase / Rotation gates
    elif gid == "p":
        qc.p(parsed_params[0], targets[0])
    elif gid == "rx":
        qc.rx(parsed_params[0], targets[0])
    elif gid == "ry":
        qc.ry(parsed_params[0], targets[0])
    elif gid == "rz":
        qc.rz(parsed_params[0], targets[0])
    elif gid == "u":
        qc.u(parsed_params[0], parsed_params[1], parsed_params[2], targets[0])

    # Multi-qubit controlled gates
    elif gid == "cx":
        qc.cx(controls[0], targets[0])
    elif gid == "cy":
        qc.cy(controls[0], targets[0])
    elif gid == "cz":
        qc.cz(controls[0], targets[0])
    elif gid == "ch":
        qc.ch(controls[0], targets[0])
    elif gid == "cp":
        qc.cp(parsed_params[0], controls[0], targets[0])
    elif gid == "crx":
        qc.crx(parsed_params[0], controls[0], targets[0])
    elif gid == "cry":
        qc.cry(parsed_params[0], controls[0], targets[0])
    elif gid == "crz":
        qc.crz(parsed_params[0], controls[0], targets[0])
    elif gid == "swap":
        qc.swap(targets[0], targets[1])
    elif gid == "iswap":
        qc.iswap(targets[0], targets[1])
    elif gid == "rxx":
        qc.rxx(parsed_params[0], targets[0], targets[1])
    elif gid == "ryy":
        qc.ryy(parsed_params[0], targets[0], targets[1])
    elif gid == "rzz":
        qc.rzz(parsed_params[0], targets[0], targets[1])
    elif gid == "ecr":
        qc.ecr(targets[0], targets[1])
    elif gid == "ccx":
        qc.ccx(controls[0], controls[1], targets[0])
    elif gid == "cswap":
        qc.cswap(controls[0], targets[0], targets[1])

    # Non-unitary operations
    elif gid == "measure":
        if clbits and len(clbits) > 0 and len(qc.clbits) > clbits[0]:
            qc.measure(targets[0], clbits[0])
        else:
            qc.measure(targets[0], targets[0] if len(qc.clbits) > targets[0] else 0)
    elif gid == "reset":
        qc.reset(targets[0])
    elif gid == "barrier":
        qc.barrier(targets)
    else:
        raise ValueError(f"Unsupported gate '{gid}' for Qiskit circuit conversion.")


def to_qiskit(doc: CircuitDocument) -> QuantumCircuit:
    """Build an authoritative Qiskit QuantumCircuit from a CircuitDocument."""
    qc = QuantumCircuit(doc.num_qubits, doc.num_clbits, name=doc.name)

    # Sort operations by slot, then by target/control index to guarantee determinism
    sorted_ops = sorted(
        doc.operations,
        key=lambda op: (op.slot, min(op.targets + op.controls) if (op.targets or op.controls) else 0),
    )

    for op in sorted_ops:
        append_operation(qc, op)

    return qc


def from_qiskit(qc: QuantumCircuit, alignment: str = "left") -> CircuitDocument:
    """Parse a Qiskit QuantumCircuit into our canonical CircuitDocument."""
    doc = CircuitDocument(
        name=qc.name or "Imported Circuit",
        num_qubits=qc.num_qubits,
        num_clbits=qc.num_clbits,
        alignment=alignment,
    )

    qubit_earliest_slot: Dict[int, int] = {q: 0 for q in range(qc.num_qubits)}

    for ci in qc.data:
        op = ci.operation
        name = op.name.lower()
        qs = [qc.find_bit(q).index for q in ci.qubits]
        cs = [qc.find_bit(c).index for c in ci.clbits]
        raw_params = list(op.params)

        formatted_params = [
            format_angle(float(p)) if isinstance(p, (int, float, np.floating)) else str(p)
            for p in raw_params
        ]

        targets: List[int] = []
        controls: List[int] = []
        clbits: List[int] = list(cs)
        gate_id = name

        # Aliases
        if name in ("cnot",):
            gate_id = "cx"
        elif name in ("toffoli",):
            gate_id = "ccx"
        elif name in ("fredkin",):
            gate_id = "cswap"

        # Classification
        if gate_id in ("h", "x", "y", "z", "s", "sdg", "t", "tdg", "sx", "sxdg", "id", "p", "rx", "ry", "rz", "u", "reset"):
            targets = [qs[0]]
        elif gate_id in ("cx", "cy", "cz", "ch", "cp", "crx", "cry", "crz"):
            controls = [qs[0]]
            targets = [qs[1]]
        elif gate_id in ("swap", "iswap", "rxx", "ryy", "rzz", "ecr"):
            targets = [qs[0], qs[1]]
        elif gate_id == "ccx":
            controls = [qs[0], qs[1]]
            targets = [qs[2]]
        elif gate_id == "cswap":
            controls = [qs[0]]
            targets = [qs[1], qs[2]]
        elif gate_id == "measure":
            targets = [qs[0]]
        elif gate_id == "barrier":
            targets = list(qs)
        else:
            # Fallback for unknown gates
            targets = list(qs)

        all_qs = set(targets) | set(controls)
        slot = max((qubit_earliest_slot[q] for q in all_qs), default=0)
        for q in all_qs:
            qubit_earliest_slot[q] = slot + 1

        doc.operations.append(
            Operation.create(
                gate_id=gate_id,
                targets=targets,
                controls=controls,
                clbits=clbits,
                params=formatted_params,
                slot=slot,
            )
        )

    return doc


def generate_qiskit_python(doc: CircuitDocument) -> str:
    """Generate clean, idiomatic Python Qiskit 2.x source code."""
    lines = [
        "# Generated by Quantum Circuit Studio",
        "import numpy as np",
        "from qiskit import QuantumCircuit",
        "",
        f"# Initialize circuit with {doc.num_qubits} qubits and {doc.num_clbits} classical bits",
        f"qc = QuantumCircuit({doc.num_qubits}, {doc.num_clbits}, name={doc.name!r})",
        "",
    ]

    sorted_ops = sorted(
        doc.operations,
        key=lambda op: (op.slot, min(op.targets + op.controls) if (op.targets or op.controls) else 0),
    )

    for op in sorted_ops:
        gid = op.gate_id.lower()
        t = op.targets
        c = op.controls
        cb = op.clbits
        p = [f"np.pi*{float(parse_angle_expr(param)/np.pi):.4g}" if ("pi" in str(param) or "π" in str(param)) else str(param) for param in op.params]

        if gid in ("h", "x", "y", "z", "s", "sdg", "t", "tdg", "sx", "sxdg", "id"):
            lines.append(f"qc.{gid}({t[0]})")
        elif gid in ("rx", "ry", "rz", "p"):
            lines.append(f"qc.{gid}({p[0]}, {t[0]})")
        elif gid == "u":
            lines.append(f"qc.u({p[0]}, {p[1]}, {p[2]}, {t[0]})")
        elif gid in ("cx", "cy", "cz", "ch"):
            lines.append(f"qc.{gid}({c[0]}, {t[0]})")
        elif gid in ("cp", "crx", "cry", "crz"):
            lines.append(f"qc.{gid}({p[0]}, {c[0]}, {t[0]})")
        elif gid in ("swap", "iswap", "ecr"):
            lines.append(f"qc.{gid}({t[0]}, {t[1]})")
        elif gid in ("rxx", "ryy", "rzz"):
            lines.append(f"qc.{gid}({p[0]}, {t[0]}, {t[1]})")
        elif gid == "ccx":
            lines.append(f"qc.ccx({c[0]}, {c[1]}, {t[0]})")
        elif gid == "cswap":
            lines.append(f"qc.cswap({c[0]}, {t[0]}, {t[1]})")
        elif gid == "measure":
            lines.append(f"qc.measure({t[0]}, {cb[0]})")
        elif gid == "reset":
            lines.append(f"qc.reset({t[0]})")
        elif gid == "barrier":
            lines.append(f"qc.barrier({t})")

    lines.append("")
    lines.append("# Draw circuit in terminal if executed as script")
    lines.append("if __name__ == '__main__':")
    lines.append("    print(qc.draw(output='text'))")
    return "\n".join(lines)


def generate_qasm3(doc: CircuitDocument) -> str:
    """Generate OpenQASM 3.0 representation."""
    qc = to_qiskit(doc)
    return qasm3.dumps(qc)


def generate_qasm2(doc: CircuitDocument) -> str:
    """Generate OpenQASM 2.0 representation."""
    qc = to_qiskit(doc)
    return qasm2.dumps(qc)


def load_from_qasm(qasm_text: str) -> CircuitDocument:
    """Safely parse OpenQASM 3 or 2 string into CircuitDocument."""
    text = qasm_text.strip()
    if not text:
        raise ValueError("QASM source text cannot be empty.")

    # Check header version
    if "OPENQASM 3" in text or "OPENQASM 3." in text:
        try:
            qc = qasm3.loads(text)
            return from_qiskit(qc)
        except Exception as e:
            raise ValueError(f"OpenQASM 3 parse error: {e}")
    else:
        # Default or OpenQASM 2
        try:
            qc = qasm2.loads(text)
            return from_qiskit(qc)
        except Exception as e:
            # Fallback attempt with qasm3 if qasm2 rejected it
            try:
                qc = qasm3.loads(text)
                return from_qiskit(qc)
            except Exception:
                raise ValueError(f"OpenQASM parse error: {e}")


def to_qpy(doc: CircuitDocument) -> bytes:
    """Serialize circuit to Qiskit QPY binary format."""
    qc = to_qiskit(doc)
    buf = io.BytesIO()
    qpy.dump(qc, buf)
    return buf.getvalue()


def load_from_qpy(data: bytes) -> CircuitDocument:
    """Deserialize circuit from Qiskit QPY binary format."""
    buf = io.BytesIO(data)
    circuits = qpy.load(buf)
    if not circuits:
        raise ValueError("No circuit found in QPY binary data.")
    return from_qiskit(circuits[0])
