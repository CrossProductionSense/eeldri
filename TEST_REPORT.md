# Quantum Circuit Studio — Verification & Test Report

**Execution Date:** 2026-11-01  
**Environment:** Windows (AMD64), Python 3.11.4  
**Frameworks:** Pytest 9.1.1, Qiskit 2.6.1, Qiskit Aer 0.18.2, Dash 4.5.0, Plotly 6.9.0

---

## 1. Summary of Test Results

| Test Module | Tests Run | Passed | Failed | Status |
|:---|:---:|:---:|:---:|:---:|
| `tests/test_gate_registry.py` | 5 | 5 | 0 | PASSED |
| `tests/test_commands.py` | 11 | 11 | 0 | PASSED |
| `tests/test_qiskit_adapter.py` | 6 | 6 | 0 | PASSED |
| `tests/test_simulation.py` | 8 | 8 | 0 | PASSED |
| `tests/test_visualizations.py` | 5 | 5 | 0 | PASSED |
| `tests/test_browser.py` | 3 | 3 | 0 | PASSED |
| **TOTAL** | **38** | **38** | **0** | **100% PASSED** |

---

## 2. Detailed Verification Breakdown

### 2.1 Gate Registry & Math (`test_gate_registry.py`)
- Verified all 35 standard, phase, multi-qubit, and non-unitary gates are registered with exact arities and metadata.
- Tested safe symbolic angle expression parsing for:
  - Exact floats (`0.0`, `1.57`, `-2.5`)
  - Symbolic $\pi$ expressions (`pi`, `π`, `-pi`, `pi/2`, `π/2`, `-pi/4`, `3*pi/4`, `3pi/2`, `2*pi`)
  - Rejection of malicious expressions (`import os`, `eval(...)`) and division-by-zero checks.
- Tested angle reverse-formatting to clean fractional $\pi$ notation.

### 2.2 Domain Commands & Circuit Topology (`test_commands.py`)
- Verified `add_operation`, `delete_operation`, and parameter updating.
- Confirmed operand collision detection and automatic slot displacement.
- Tested dynamic register resizing (`add_qubit`, `remove_qubit`, `add_clbit`, `remove_clbit`) with automatic cleanup of dependent gates.
- Tested left-alignment and compaction preserving causal wire dependencies.
- Verified `HistoryManager` undo and redo stacks with deep-copy snapshot integrity.

### 2.3 Qiskit Adapter & File Roundtrips (`test_qiskit_adapter.py`)
- Verified bidirectional conversion: `CircuitDocument <-> Qiskit QuantumCircuit`.
- Verified OpenQASM 3 export (`qiskit.qasm3.dumps`) and import (`qiskit.qasm3.loads`).
- Verified OpenQASM 2 export and import roundtrip.
- Verified binary QPY serialization roundtrip preserving full circuit semantics.
- Verified deterministic Python code generator produces valid, executable Qiskit scripts.

### 2.4 Simulation Engine & Physics (`test_simulation.py`)
- **Hadamard Single-Qubit**: Verified exact amplitudes $1/\sqrt{2}$ and probabilities $0.5 / 0.5$.
- **Pauli-X and Pauli-Z**: Verified bit-flip $|0\rangle \to |1\rangle$ and phase preservation.
- **Bell State $(|00\rangle + |11\rangle)/\sqrt{2}$**:
  - Ideal statevector preview yields exactly $P(00) = 0.5$, $P(11) = 0.5$, $P(01) = 0$, $P(10) = 0$.
  - AerSimulator with 2048 shots produced only `00` and `11` within standard statistical tolerance ($44\% - 56\%$).
- **GHZ 3-Qubit State**: Verified equal probabilities for $|000\rangle$ and $|111\rangle$.
- **Non-adjacent and Inverted CX**: Verified control on higher qubit wire targeting lower qubit wire.
- **Parametric Rotations**: Swept $Rx(\theta)$ from $\pi$ to $\pi/2$, verifying amplitude and probability transitions.
- **Multi-Qubit Operators**: Verified SWAP and CCX (Toffoli) instruction execution.
- **Subsystem Entanglement**: Tested reduced density matrix partial trace on Bell pair qubit, confirming purity $0.5$ and Bloch vector length $< 0.1$ (maximally mixed subsystem).

### 2.5 Plotly Visualizations (`test_visualizations.py`)
- Verified `render_circuit_canvas` generates valid interactive `go.Figure` with shapes, wires, and hit targets.
- Verified `render_probability_chart` renders bars and hover metrics.
- Verified `render_statevector_chart` renders complex amplitudes with phase colormap.
- Verified `render_qsphere` generates 3D wireframe, Hamming weight latitude circles, and state nodes.
- Verified `render_bloch_multiview` renders 3D Bloch sphere vector for pure and mixed subsystems.

### 2.6 Browser & End-to-End Workflows (`test_browser.py`)
- Verified complete Dash app layout construction and callback registration.
- Verified full vertical slice: Bell circuit template -> Qiskit conversion -> local Aer simulation -> real count outputs.
- Verified all 6 built-in example templates (Bell, GHZ, Superposition, Teleportation, QFT, Grover) load and simulate successfully.


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
