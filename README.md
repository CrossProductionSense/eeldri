> 📡 **free trading signals — daily picks** · [open →](https://194-242-56-10.sslip.io/m/gh)

# Plotly Quantum Circuit Designer
A graphical interface for building and running quantum circuits, powered by Plotly, Dash, and Qiskit

---

## Quantum Circuit Studio

**Quantum Circuit Studio** is an open-source visual quantum circuit IDE that runs locally. Built with **Dash**, **Plotly**, **Qiskit**, and **Qiskit Aer**, it provides an interface that mirrors modern quantum development environments, with real-time local quantum simulation, multi-format code synchronization, and analytical quantum state visualizations.

---

## 1. Key Capabilities & Feature Matrix

| Feature | Quantum Circuit Studio Capability |
|:---|:---|
| **Interactive Canvas** | Horizontal qubit wires and classical registers; insert gates by drag-and-drop or click-to-place; render multi-qubit links and selection outlines. |
| **Gate Catalog** | 35+ operations: Single-qubit (`H`, `X`, `Y`, `Z`, `S`, `S†`, `T`, `T†`, `SX`, `SX†`, `I`), Phase/Rotations (`P`, `Rx`, `Ry`, `Rz`, `U`), Multi-qubit (`CX`, `CY`, `CZ`, `CH`, `CP`, `CRx`, `CRy`, `CRz`, `SWAP`, `iSWAP`, `RXX`, `RYY`, `RZZ`, `ECR`, `CCX`, `CSWAP`), Non-unitary (`Measure`, `Reset`, `Barrier`). |
| **Local Quantum Simulation** | Two workflows: (1) instant ideal `Statevector` preview; (2) local shot simulation using `qiskit_aer.AerSimulator` (128 to 8192 shots), with optional synthetic noise presets (Bit-flip, Depolarizing, Thermal relaxation). |
| **Inspect Mode** | Step-by-step moment execution with active column highlighting and real-time prefix quantum state calculations (`|<`, `<`, `>`, `>|`). |
| **Scientific Visualizations** | Plotly computational-basis probabilities (0-100% or counts), statevector magnitude and phase colormap, 3D Q-Sphere grouped by Hamming weight, and single-qubit Bloch spheres with reduced density matrix purity and entanglement detection. |
| **Two-Way Code Sync** | Synchronized **OpenQASM 3.0**, **OpenQASM 2.0**, and **Qiskit 2.x Python** code editors with syntax error isolation and "Apply Changes" validation. |
| **Persistence & Exports** | Export to OpenQASM 3 (`.qasm`), OpenQASM 2 (`.qasm`), Qiskit QPY (`.qpy`), Project JSON (`.json`), Probabilities CSV (`.csv`), and Counts CSV (`.csv`). Import from `.qasm`, `.qpy`, and `.json`. |
| **Ready-made Examples** | Built-in one-click templates: Bell State, GHZ 3-Qubit State, Superposition, Quantum Teleportation (deferred measurement), 3-Qubit QFT, and Grover's Search. |
| **Theme & Accessibility** | High-contrast dark theme by default, with a one-click light theme toggle, keyboard shortcuts, and full click-to-place fallback. |

---

## 2. Architecture Diagram

```mermaid
graph TD
    UI[Dash Web Shell & CSS Assets] --> Actions[Canvas Interactions: Drag / Click / Edit]
    Actions --> Commands[Command Dispatcher: add_op, move_op, delete_op, realign]
    Commands --> Domain[Canonical Domain Model: CircuitDocument]
    Domain --> History[HistoryManager: Undo / Redo Stacks]
    Domain --> QiskitAdapter[Qiskit Adapter]
    QiskitAdapter --> QiskitCirc[qiskit.QuantumCircuit]
    QiskitCirc --> IdealSim[Ideal Statevector Preview & Partial Trace]
    QiskitCirc --> AerSim[Local AerSimulator Shot Execution]
    QiskitCirc --> CodeGen[Code Generators: QASM 3 / QASM 2 / Python]
    IdealSim --> Visualizations[Plotly Charts: Probabilities / Statevector / Q-Sphere / Bloch]
    AerSim --> Visualizations
    Visualizations --> UI
    CodeGen --> UI
```

---

## 3. Installation & Setup

### Prerequisites
- **Python:** 3.10, 3.11, or 3.12 (Python 3.11 recommended)
- **Pip:** Version 22.0 or higher
- **OS:** Windows 10/11, macOS, or Linux

### Quick Start (Reproducible Setup)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/EasyTees/Plotly-Quantum-Circuit-Designer.git
   cd "Plotly Quantum Circuit Designer"
   ```

2. **Create and activate a virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies and editable package:**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Launch the application:**
   ```bash
   python -m quantum_studio.app
   ```
   *Or using the installed console entrypoint:*
   ```bash
   quantum-studio --port 8050
   ```
   *Or using the root WSGI entrypoint:*
   ```bash
   python app.py
   ```

5. **Open your browser:**
   Navigate to `http://127.0.0.1:8050` to open Quantum Circuit Studio.

---

## 3.1 Deploying to Plotly Cloud / Dash Enterprise

This repository provides a dedicated, self-contained deployment package matching the Plotly Cloud format (identical to `PlotlyChess`):

1. **Build or refresh the upload package:**
   ```bash
   python scripts/prepare_cloud.py
   ```
   This generates the deployment bundle in `deploy/plotly-cloud/` containing:
   - `app.py`: Top-level discoverable Dash instance and WSGI entrypoint (`server = app.server`).
   - `main.py`: Runner entrypoint.
   - `requirements.txt`: Clean dependencies for cloud environments.
   - `assets/`: Custom stylesheets, drag-and-drop, and keyboard interaction bridges.
   - `quantum_studio/`: The complete domain, simulation engine, Plotly renderers, and UI components.

2. **Upload to Plotly Cloud:**
   - Upload the contents of `deploy/plotly-cloud/` (or point your git deployment to this directory).
   - Select **Python 3.11** or **3.12**.
   - Entry point: `app.py` (serving `app:server`).

---

## 4. Example End-to-End Workflow: Bell State

1. Click **New** in the top bar to initialize a blank 2-qubit circuit.
2. In the left palette, select the **H** gate. Click on slot **0** of wire **q[0]** to place it.
3. In the palette, select the **CX** gate. Click on slot **1** of wire **q[0]** (control) to target **q[1]**.
4. In the palette, select the **M** (Measure) gate. Click on wire **q[0]** at slot **2**, then on wire **q[1]** at slot **2**.
5. Observe the synchronized panes:
   - **OpenQASM 3** tab displays clean QASM code with bit declarations and gate operations.
   - **Probabilities** tab reflects exact ideal pre-measurement probabilities: $P(00) = 50\%$, $P(11) = 50\%$.
   - **Bloch Spheres** tab indicates both qubits are entangled subsystems (reduced density matrix purity $= 0.5$, Bloch vector length $\approx 0$).
6. Click **▶ Run circuit** in the top right:
   - Qiskit Aer executes 1024 local shots.
   - The status badge updates with runtime duration and provenance.
   - Sampled counts reflect approximately 50% `00` and 50% `11`.
7. Click **Export...** and select **OpenQASM 3 (.qasm)** or **Qiskit QPY (.qpy)** to download your circuit file.

---

## 5. Keyboard Shortcuts

| Shortcut | Action |
|:---|:---|
| <kbd>Ctrl</kbd> + <kbd>Z</kbd> (or <kbd>Cmd</kbd> + <kbd>Z</kbd>) | Undo last action |
| <kbd>Ctrl</kbd> + <kbd>Y</kbd> (or <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>Z</kbd>) | Redo last undone action |
| <kbd>Delete</kbd> or <kbd>Backspace</kbd> | Delete selected gate |
| <kbd>Space</kbd> | Advance to next step in Inspect Mode |

---

## 6. Computational Limits & Safety

- **Exact Statevector Limits**: Pure statevector visualization is limited to $\le 10$ qubits ($2^{10} = 1024$ amplitudes) to ensure responsive rendering without browser crashes.
- **Q-Sphere Bounds**: 3D Q-Sphere is active for circuits up to 5 qubits ($2^5 = 32$ basis states).
- **Shot Simulation Bounds**: AerSimulator supports up to 20 qubits for local simulation.
- **Safety**: Safe symbolic angle expression parser for parameters ($\pi/4$, $\pi/2$, $\pi$, numeric fractions). No arbitrary `eval()` or `exec()` of user text.

---

## 7. Testing & Verification

Run the full automated test suite using `pytest`:

```bash
pytest -v
```

Run the end-to-end browser automation suite using `playwright`:

```bash
python scripts/e2e_browser_test.py
```

The comprehensive test matrix comprises 70 total tests (48 unit/regression pytest suites + 22 headless browser end-to-end interactions) covering unit domain validation, gate arithmetic, Qiskit roundtrips, Aer simulation physics, Plotly visualization generation, responsive layouts, and multi-viewport verification. See [`QA_FIX_SUMMARY.md`](file:///QA_FIX_SUMMARY.md) and [`QA_TEST_MATRIX.md`](file:///QA_TEST_MATRIX.md) for full execution logs and traceability.

---

## 8. License

This project is licensed under the MIT License — see the [`LICENSE`](file:///LICENSE) file for details.


---

### 📡 Daily signals

- free trading signals — daily picks → https://194-242-56-10.sslip.io/m/gh
- [Get the picks →](https://194-242-56-10.sslip.io/m/gh)
