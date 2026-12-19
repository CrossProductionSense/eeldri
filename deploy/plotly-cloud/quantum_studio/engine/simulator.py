# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Simulation engine supporting ideal statevector preview and local Aer shot execution."""

from __future__ import annotations

import math
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Operator, Statevector, partial_trace
from qiskit_aer import AerSimulator
import qiskit_aer.noise as aer_noise

from quantum_studio.config import CONFIG
from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.engine.qiskit_adapter import append_operation, to_qiskit


@dataclass
class AmplitudeData:
    basis: str
    real: float
    imag: float
    magnitude: float
    probability: float
    phase_rad: float
    phase_deg: float


@dataclass
class BlochData:
    qubit: int
    rx: float
    ry: float
    rz: float
    purity: float
    is_entangled: bool
    prob_0: float
    prob_1: float
    phase_angle: Optional[float]


@dataclass
class IdealPreviewResult:
    success: bool
    message: str = ""
    is_pre_measurement: bool = False
    num_qubits: int = 0
    basis_states: List[str] = field(default_factory=list)
    amplitudes: List[Dict[str, Any]] = field(default_factory=list)
    probabilities: Dict[str, float] = field(default_factory=dict)
    bloch_vectors: List[Dict[str, Any]] = field(default_factory=list)
    representation_type: str = "pure_statevector"
    purity: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AerExecutionResult:
    success: bool
    message: str = ""
    counts: Dict[str, int] = field(default_factory=dict)
    probabilities: Dict[str, float] = field(default_factory=dict)
    shots: int = 1024
    seed: int = 42
    execution_time_sec: float = 0.0
    circuit_hash: str = ""
    depth: int = 0
    num_qubits: int = 0
    num_clbits: int = 0
    num_operations: int = 0
    noise_model: str = "none"
    has_measurements: bool = True
    auto_measured: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _evolve_circuit_density_matrix(num_qubits: int, ops_to_run: List[Operation]) -> DensityMatrix:
    """Evolve density matrix through operations including intermediate nonselective measurements and resets."""
    dm = DensityMatrix.from_label("0" * num_qubits)
    op0 = Operator([[1, 0], [0, 0]])
    op1 = Operator([[0, 0], [0, 1]])

    current_qc: Optional[QuantumCircuit] = None

    def flush_qc():
        nonlocal current_qc, dm
        if current_qc is not None and len(current_qc.data) > 0:
            dm = dm.evolve(current_qc)
            current_qc = None

    for op in ops_to_run:
        gid = op.gate_id.lower()
        if gid == "barrier":
            continue
        elif gid == "reset":
            flush_qc()
            for t in op.targets:
                dm = dm.reset([t])
        elif gid == "measure":
            flush_qc()
            for t in op.targets:
                dm = DensityMatrix(dm.evolve(op0, [t]).data + dm.evolve(op1, [t]).data)
        else:
            if current_qc is None:
                current_qc = QuantumCircuit(num_qubits)
            append_operation(current_qc, op)

    flush_qc()
    return dm


def compute_ideal_preview(doc: CircuitDocument) -> IdealPreviewResult:
    """Compute exact Statevector or DensityMatrix, probabilities, phases, and reduced Bloch vectors.
    
    If circuit contains terminal measurements, evaluates the pre-measurement state.
    Intermediate measurements evolve via nonselective projective channels into statistical mixtures.
    """
    n_q = doc.num_qubits
    if n_q > CONFIG.max_statevector_qubits:
        return IdealPreviewResult(
            success=False,
            message=(
                f"Circuit has {n_q} qubits. Exact statevector visualization is limited to "
                f"{CONFIG.max_statevector_qubits} qubits (2^{CONFIG.max_statevector_qubits} amplitudes)."
            ),
            num_qubits=n_q,
            representation_type="unsupported_dynamic",
        )

    # Check for conditional execution (dynamic feed-forward)
    has_condition = any(getattr(op, "condition", None) is not None for op in doc.operations)
    if has_condition:
        return IdealPreviewResult(
            success=False,
            message=(
                "Dynamic circuits with classical feed-forward conditions are not supported in ideal preview. "
                "Use Aer shot simulation to observe conditional execution."
            ),
            num_qubits=n_q,
            representation_type="unsupported_dynamic",
        )

    # Sort operations by slot and qubits
    sorted_ops = sorted(
        doc.operations,
        key=lambda op: (op.slot, min(op.targets + op.controls) if (op.targets or op.controls) else 0),
    )

    # Classify operations:
    # A measurement is terminal if NO subsequent non-barrier quantum operation (gate or reset) acts afterwards
    quantum_op_indices = [
        i for i, op in enumerate(sorted_ops)
        if op.gate_id.lower() not in ("measure", "barrier")
    ]
    has_reset = any(op.gate_id.lower() == "reset" for op in sorted_ops)

    if not quantum_op_indices:
        last_quantum_op_idx = -1
    else:
        last_quantum_op_idx = max(quantum_op_indices)

    has_intermediate_measure = any(
        op.gate_id.lower() == "measure" for i, op in enumerate(sorted_ops) if i < last_quantum_op_idx
    )
    has_terminal_measure = any(
        op.gate_id.lower() == "measure" for i, op in enumerate(sorted_ops) if i > last_quantum_op_idx
    )

    # If the circuit has intermediate measurements or resets, evolve via DensityMatrix
    if has_intermediate_measure or has_reset:
        try:
            ops_to_run = sorted_ops[: last_quantum_op_idx + 1] if last_quantum_op_idx >= 0 else []
            dm = _evolve_circuit_density_matrix(n_q, ops_to_run)
            purity = float(dm.purity().real)
            is_mixed = purity < 0.999

            basis_states = [format(i, f"0{n_q}b") for i in range(2**n_q)]
            probs_dict = dm.probabilities_dict()
            prob_map = {b: float(probs_dict.get(b, 0.0)) for b in basis_states}

            bloch_vectors: List[Dict[str, Any]] = []
            for q in range(n_q):
                trace_indices = [k for k in range(n_q) if k != q]
                dm_q = partial_trace(dm, trace_indices) if trace_indices else dm
                rho = dm_q.data

                rx = float(2.0 * rho[0, 1].real)
                ry = float(2.0 * rho[1, 0].imag)
                rz = float((rho[0, 0] - rho[1, 1]).real)
                purity_q = float(np.trace(rho @ rho).real)
                is_entangled = (purity_q < 0.999) and not is_mixed
                prob_0 = float(rho[0, 0].real)
                prob_1 = float(rho[1, 1].real)
                phase_angle = float(np.angle(rho[0, 1])) if abs(rho[0, 1]) > 1e-6 else None

                bloch_vectors.append({
                    "qubit": q,
                    "rx": rx,
                    "ry": ry,
                    "rz": rz,
                    "purity": purity_q,
                    "is_entangled": is_entangled,
                    "prob_0": prob_0,
                    "prob_1": prob_1,
                    "phase_angle": phase_angle,
                })

            if is_mixed:
                # OMEGA-V2-006: Mixed states have no unique pure statevector; suppress amplitudes!
                amplitudes: List[Dict[str, Any]] = []
                representation_type = "mixed_density_matrix"
                msg = (
                    f"Mixed quantum state (purity = {purity:.4f}) computed via DensityMatrix "
                    f"due to intermediate nonselective measurement or reset."
                )
            else:
                # Pure state from DensityMatrix
                vals, vecs = np.linalg.eigh(dm.data)
                idx = int(np.argmax(vals))
                psi = vecs[:, idx]
                for c in psi:
                    if abs(c) > 1e-6:
                        psi = psi * np.exp(-1j * np.angle(c))
                        break
                amplitudes = []
                for i in range(2**n_q):
                    b_str = basis_states[i]
                    amp = psi[i]
                    mag = float(np.abs(amp))
                    prob = float(np.abs(amp) ** 2)
                    phase_rad = float(np.angle(amp)) if mag > 1e-9 else 0.0
                    phase_deg = float(np.degrees(phase_rad))
                    amplitudes.append({
                        "basis": b_str,
                        "real": float(amp.real),
                        "imag": float(amp.imag),
                        "magnitude": mag,
                        "probability": prob,
                        "phase_rad": phase_rad,
                        "phase_deg": phase_deg,
                    })
                representation_type = "pure_statevector"
                msg = "Pure quantum state computed via DensityMatrix."

            return IdealPreviewResult(
                success=True,
                message=msg,
                is_pre_measurement=has_terminal_measure,
                num_qubits=n_q,
                basis_states=basis_states,
                amplitudes=amplitudes,
                probabilities=prob_map,
                bloch_vectors=bloch_vectors,
                representation_type=representation_type,
                purity=purity,
            )
        except Exception as e:
            return IdealPreviewResult(
                success=False,
                message=f"DensityMatrix computation failed: {e}",
                num_qubits=n_q,
                representation_type="mixed_density_matrix",
            )

    # Pure unitary circuit (with optional terminal measurements)
    qc_clean = QuantumCircuit(n_q)
    for op in sorted_ops:
        if op.gate_id.lower() in ("measure", "barrier"):
            continue
        append_operation(qc_clean, op)

    try:
        sv = Statevector.from_instruction(qc_clean)
    except Exception as e:
        return IdealPreviewResult(
            success=False,
            message=f"Statevector computation failed: {e}",
            num_qubits=n_q,
            representation_type="pure_statevector",
        )

    probs_dict = sv.probabilities_dict()
    data = sv.data
    dim = len(data)

    amplitudes = []
    basis_states = []

    for i in range(dim):
        basis_str = format(i, f"0{n_q}b")
        basis_states.append(basis_str)

        amp = data[i]
        real_part = float(amp.real)
        imag_part = float(amp.imag)
        mag = float(np.abs(amp))
        prob = float(np.abs(amp) ** 2)

        if mag > 1e-9:
            phase_rad = float(np.angle(amp))
            phase_deg = float(np.degrees(phase_rad))
        else:
            phase_rad = 0.0
            phase_deg = 0.0

        amplitudes.append({
            "basis": basis_str,
            "real": real_part,
            "imag": imag_part,
            "magnitude": mag,
            "probability": prob,
            "phase_rad": phase_rad,
            "phase_deg": phase_deg,
        })

    prob_map = {basis: float(probs_dict.get(basis, 0.0)) for basis in basis_states}

    bloch_vectors = []
    for q in range(n_q):
        trace_indices = [k for k in range(n_q) if k != q]
        dm = partial_trace(sv, trace_indices) if trace_indices else DensityMatrix(sv)
        rho = dm.data

        rx = float(2.0 * rho[0, 1].real)
        ry = float(2.0 * rho[1, 0].imag)
        rz = float((rho[0, 0] - rho[1, 1]).real)
        purity = float(np.trace(rho @ rho).real)
        is_entangled = purity < 0.999
        prob_0 = float(rho[0, 0].real)
        prob_1 = float(rho[1, 1].real)
        phase_angle = float(np.angle(rho[0, 1])) if abs(rho[0, 1]) > 1e-6 else None

        bloch_vectors.append({
            "qubit": q,
            "rx": rx,
            "ry": ry,
            "rz": rz,
            "purity": purity,
            "is_entangled": is_entangled,
            "prob_0": prob_0,
            "prob_1": prob_1,
            "phase_angle": phase_angle,
        })

    msg = ""
    if has_terminal_measure:
        msg = "Showing pre-measurement pure statevector. Terminal measurements are evaluated in the local simulator."

    return IdealPreviewResult(
        success=True,
        message=msg or "Exact pure statevector computed successfully.",
        is_pre_measurement=has_terminal_measure,
        num_qubits=n_q,
        basis_states=basis_states,
        amplitudes=amplitudes,
        probabilities=prob_map,
        bloch_vectors=bloch_vectors,
        representation_type="pure_statevector",
        purity=1.0,
    )


def create_synthetic_noise_model(preset: str) -> Optional[aer_noise.NoiseModel]:
    """Create synthetic noise model for educational exploration."""
    if preset == "bit_flip":
        nm = aer_noise.NoiseModel()
        err = aer_noise.pauli_error([("X", 0.05), ("I", 0.95)])
        nm.add_all_qubit_quantum_error(err, ["h", "x", "y", "z", "s", "t", "rx", "ry", "rz", "u"])
        err2 = aer_noise.pauli_error([("X", 0.05), ("I", 0.95)]).tensor(
            aer_noise.pauli_error([("X", 0.05), ("I", 0.95)])
        )
        nm.add_all_qubit_quantum_error(err2, ["cx", "cz", "swap"])
        return nm
    elif preset == "depolarizing":
        nm = aer_noise.NoiseModel()
        err1 = aer_noise.depolarizing_error(0.03, 1)
        err2 = aer_noise.depolarizing_error(0.08, 2)
        nm.add_all_qubit_quantum_error(err1, ["h", "x", "y", "z", "s", "t", "rx", "ry", "rz", "u"])
        nm.add_all_qubit_quantum_error(err2, ["cx", "cz", "swap"])
        return nm
    elif preset == "thermal":
        nm = aer_noise.NoiseModel()
        # Simulated thermal relaxation
        t1, t2 = 50e-6, 70e-6
        time_u2 = 50e-9
        time_cx = 300e-9
        err1 = aer_noise.thermal_relaxation_error(t1, t2, time_u2)
        err2 = aer_noise.thermal_relaxation_error(t1, t2, time_cx).expand(
            aer_noise.thermal_relaxation_error(t1, t2, time_cx)
        )
        nm.add_all_qubit_quantum_error(err1, ["h", "x", "y", "z", "s", "t", "rx", "ry", "rz", "u"])
        nm.add_all_qubit_quantum_error(err2, ["cx", "cz", "swap"])
        return nm
    return None


def run_aer_simulation(
    doc: CircuitDocument,
    shots: int = 1024,
    seed: int = 42,
    noise_preset: str = "none",
) -> AerExecutionResult:
    """Execute local circuit simulation using Qiskit Aer."""
    if doc.num_qubits > CONFIG.max_shots_qubits:
        return AerExecutionResult(
            success=False,
            message=f"Shot simulation limited to {CONFIG.max_shots_qubits} qubits.",
            shots=shots,
            seed=seed,
            circuit_hash=doc.compute_circuit_hash(),
        )

    qc = to_qiskit(doc)
    has_measurements = any(op.gate_id == "measure" for op in doc.operations)
    auto_measured = False

    # If no measurements exist in circuit, add terminal measurements to a copy
    if not has_measurements:
        qc_run = qc.copy()
        qc_run.measure_all()
        auto_measured = True
    else:
        qc_run = qc

    noise_model = create_synthetic_noise_model(noise_preset)
    sim = AerSimulator(noise_model=noise_model) if noise_model else AerSimulator()

    start_t = time.perf_counter()
    try:
        job = sim.run(qc_run, shots=shots, seed_simulator=seed)
        result = job.result()
        raw_counts = result.get_counts()
    except Exception as e:
        return AerExecutionResult(
            success=False,
            message=f"Aer execution error: {e}",
            shots=shots,
            seed=seed,
            circuit_hash=doc.compute_circuit_hash(),
        )
    elapsed = time.perf_counter() - start_t

    # In Qiskit, counts keys are bitstrings. Convert to standard dict of int
    counts: Dict[str, int] = {}
    if isinstance(raw_counts, dict):
        for k, v in raw_counts.items():
            # Clean string key
            clean_k = str(k).replace(" ", "")
            counts[clean_k] = int(v)

    total_shots = sum(counts.values()) or shots
    probabilities = {k: v / total_shots for k, v in counts.items()}

    msg = f"Completed in {elapsed*1000:.1f}ms on local AerSimulator ({shots} shots)."
    if auto_measured:
        msg += " Auto-measured all qubits (circuit has no explicit measurement gates)."
    if noise_preset != "none":
        msg += f" Synthetic noise '{noise_preset}' applied."

    return AerExecutionResult(
        success=True,
        message=msg,
        counts=counts,
        probabilities=probabilities,
        shots=shots,
        seed=seed,
        execution_time_sec=elapsed,
        circuit_hash=doc.compute_circuit_hash(),
        depth=qc.depth(),
        num_qubits=doc.num_qubits,
        num_clbits=doc.num_clbits,
        num_operations=len(doc.operations),
        noise_model=noise_preset,
        has_measurements=has_measurements,
        auto_measured=auto_measured,
    )
