# Quantum Circuit Studio — Architecture & Technical Design

## 1. System Overview

**Quantum Circuit Studio** is an open-source, locally runnable visual quantum circuit IDE. It provides an intuitive graphical interface for creating, modifying, inspecting, and simulating quantum circuits without requiring remote cloud accounts, proprietary APIs, or paid hardware access.

```mermaid
graph TD
    UI[Dash Web Shell & Assets] --> Actions[User Interaction: Click / Drag / Shortcuts]
    Actions --> Dispatcher[Dash Callbacks & Command Dispatcher]
    Dispatcher --> Domain[Canonical Domain Model: CircuitDocument & Operations]
    Domain --> History[HistoryManager: Undo / Redo Stacks]
    Domain --> Adapter[Qiskit Adapter]
    Adapter --> QC[qiskit.QuantumCircuit]
    QC --> IdealSim[Ideal Preview: Statevector & Partial Trace]
    QC --> AerSim[Local Simulation: Qiskit AerSimulator]
    QC --> CodeSync[Code Generators: OpenQASM 3 / 2 / Python / QPY]
    IdealSim --> PlotlyViz[Plotly Renderers: Probabilities / Statevector / Q-Sphere / Bloch]
    AerSim --> PlotlyViz
    PlotlyViz --> UI
    CodeSync --> UI
```

---

## 2. Core Subsystems

### 2.1 Canonical Domain Layer (`quantum_studio/domain/`)
- **Authoritative Single Source of Truth**: Application state is held strictly in `CircuitDocument` and typed `Operation` records, not in UI components, Plotly figures, or code text.
- **Operations**: Each operation maintains a stable UUID, gate identifier, ordered target and control qubit indices, classical destination bits, parameters, time slot, and optional control states.
- **Pure Command Mutators** (`commands.py`): All circuit mutations (`add_operation`, `move_operation`, `delete_operation`, `realign_circuit`, etc.) validate constraints before applying changes and produce deterministic outcomes.
- **Validation Engine** (`validation.py`): Enforces gate arity, checks operand bounds against registered registers, prevents illegal multi-operation collisions per qubit slot, and strictly parses parameter expressions.
- **History Management** (`history.py`): In-memory stack managing deep-copy snapshots of `CircuitDocument` states for unbounded or configurable undo/redo histories.

### 2.2 Quantum Engine & Qiskit Adapter (`quantum_studio/engine/`)
- **Qiskit Adapter** (`qiskit_adapter.py`):
  - Bridges the canonical document to modern **Qiskit 2.x** `QuantumCircuit`.
  - Supports 35+ quantum gates across single-qubit, rotation, multi-qubit, and non-unitary operations.
  - Implements reversible parsing (`from_qiskit`) to map existing circuits and imported code back into the visual layout.
  - Generates idiomatic, executable Python code with safety checks (preventing arbitrary code execution).
  - Handles OpenQASM 3.0 via `qiskit.qasm3` and OpenQASM 2.0 via `qiskit.qasm2`.
  - Supports native binary project persistence via `qiskit.qpy`.
- **Simulation Engine** (`simulator.py`):
  - **Ideal Pure Preview**: Computes exact `Statevector` using `qiskit.quantum_info`. For circuits with terminal measurements, extracts pre-measurement statevector with an explicit label. Computes exact computational-basis probabilities, amplitude magnitudes, and complex phase angles.
  - **Local Aer Execution**: Executes shot simulations locally via `qiskit_aer.AerSimulator` with user-selectable shot counts (128–8192), deterministic seeds, and optional synthetic noise models (bit-flip, depolarizing, thermal relaxation).
  - **Subsystem Reduced Density Matrices**: Traces out environment qubits using `partial_trace` to compute reduced density matrix $\rho$, purity $\text{Tr}(\rho^2)$, and authentic Bloch vectors for entangled qubits.
- **Step-by-Step Inspector** (`snapshots.py`):
  - Evaluates circuit prefixes step-by-step from moment $0$ to $k$, enabling users to step forward/backward through execution and inspect evolving quantum states at each time column.

### 2.3 Scientific Visualizations (`quantum_studio/rendering/`)
- **Interactive Circuit Canvas** (`circuit_plotly.py`):
  - Renders quantum wires, classical bus lines, colored operation tiles, vertical multi-qubit links, control dots, targets ($\oplus$), and measurement dials.
  - Embeds transparent hit-test points with `customdata` for click-to-place and gate selection.
  - Displays selected gate focus outlines and inspect mode active slot column highlights.
- **Probabilities Histogram** (`probability.py`):
  - Renders computational basis probabilities with optional Aer count overlays and percentage toggles.
- **Statevector Chart** (`statevector.py`):
  - Plots complex amplitude magnitudes $|a_k|$ colored according to their quantum phase $\arg(a_k)$ on a circular Twilight colormap with phase legend.
- **3D Q-Sphere** (`qsphere.py`):
  - Implements genuine multi-qubit Q-sphere geometry using Plotly `Scatter3d`.
  - Groups basis states by Hamming weight (latitude circles from North pole $|00\dots0\rangle$ to South pole $|11\dots1\rangle$).
  - Node diameters reflect basis state probability $|a_k|^2$; hues reflect complex phase angles.
- **Single-Qubit Bloch Spheres** (`bloch.py`):
  - Visualizes Bloch vectors inside unit spheres for individual qubits, correctly detecting and indicating mixed/entangled states ($|\vec{r}| \le 1$).

### 2.4 User Interface & Client-Side Bridge (`quantum_studio/ui/`, `assets/`)
- Built on **Dash** and **Plotly** with custom modular CSS in `assets/styles.css`.
- High-contrast, dark-mode default theme inspired by modern quantum development environments, with light theme switching.
- Native HTML5 drag-and-drop listener and click-to-place fallback bridge in `assets/circuit_interactions.js`.
- Keyboard navigation (Ctrl+Z, Ctrl+Y, Delete, Space) in `assets/keyboard_shortcuts.js`.

---

## 3. Security & Invariant Guarantees

1. **No Arbitrary Code Execution**: Code panes use explicit, sandboxed parsers (`qiskit.qasm3`, `qiskit.qasm2`, JSON schema validation). The application does not use Python `eval()` or `exec()` for user input.
2. **Safe Angle Parsing**: Math expressions (`pi/2`, `3*pi/4`, `-π/3`) are evaluated using a strict regex and arithmetic tokenizer, rejecting malicious strings.
3. **Session Isolation**: User circuit states are encapsulated in client browser sessions via `dcc.Store`, avoiding shared global mutable state on multi-user servers.
4. **Computational Bounds**: Visualization of exact statevectors is bounded to $\le 10$ qubits and Q-sphere to $\le 5$ qubits to prevent memory exhaustion and browser freezes.
