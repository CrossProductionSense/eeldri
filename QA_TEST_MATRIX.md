# Quantum Circuit Studio (Omega) - QA Test Matrix

**Date:** 2026-11-01  
**Total Automated Tests:** 70 (48 Unit/Regression Pytest + 22 Playwright E2E Browser Interactions)  
**Pass Rate:** 100% (70/70 Passing)  
**Console / Page Errors:** 0  

---

## 1. Defect-to-Test Traceability Matrix

| Defect ID | Description | Severity | Primary Automated Verification Test(s) | Status |
|:---|:---|:---:|:---|:---:|
| **OMEGA-001** | CCX (Toffoli) Placement Arity | P1 | `tests/test_audit_regressions.py::test_ui_drop_ccx_creates_gate`<br>E2E Step 21 (`Multi-Qubit Gate Placement`) | **PASS** |
| **OMEGA-002** | CSWAP (Fredkin) Placement Arity | P1 | `tests/test_audit_regressions.py::test_ui_drop_cswap_creates_gate`<br>E2E Step 21 (`Multi-Qubit Gate Placement`) | **PASS** |
| **OMEGA-003** | Multi-Qubit Gate Move Collapsing Wires | P1 | `tests/test_audit_regressions.py::test_ui_move_swap_to_new_wires`<br>`tests/test_commands.py::test_add_controlled_operation` | **PASS** |
| **OMEGA-004** | Failed Drop Polluting Undo Stack | P2 | `tests/test_audit_regressions.py::test_failed_drop_does_not_pollute_history`<br>E2E Step 13 (`Undo and Redo Buttons`) | **PASS** |
| **OMEGA-005** | Circuit Title Renaming & Sanitization | P2 | `tests/test_audit_regressions.py::test_circuit_name_input_wiring`<br>E2E Step 20 (`Circuit Title Renaming Synchronization`) | **PASS** |
| **OMEGA-006** | Authoritative Canvas Dispatch Bridge | P1 | E2E Step 12 (`Palette Pointer Drag-and-Drop to Canvas`)<br>E2E Step 10 (`Palette Gate Click Selection`) | **PASS** |
| **OMEGA-007** | Aer Simulation Stale Provenance Check | P1 | `tests/test_simulation.py::test_bell_state_ideal_and_aer`<br>E2E Step 6 (`Run Circuit Button`) & Step 16 (`Sim Config`) | **PASS** |
| **OMEGA-008** | QASM 3 Draft Retention across Selection | P1 | E2E Step 10 (`QASM 3 Draft Retention across Gate Selection`) | **PASS** |
| **OMEGA-009** | Responsive Code Drawer on <=1024px | P2 | E2E Step 22 (`Responsive Right Drawer at <=1024px Viewport`)<br>Multi-viewport visual snapshots (1024x768, 768x1024, 390x844) | **PASS** |
| **OMEGA-010** | Non-Unitary Reset & Partial Trace | P1 | `tests/test_simulation.py::test_entangled_subsystem_density_matrix`<br>`tests/test_offline_render_smoke.py::test_offline_render_bloch_multiview_smoke` | **PASS** |
| **OMEGA-011** | Simulation Error Status Badge Accuracy | P2 | E2E Step 6 (`Run Circuit Button (Aer Simulator)`) | **PASS** |
| **OMEGA-012** | Dropdown Action Auto-Reset | P2 | E2E Step 18 (`Export Menu (OpenQASM 3 / QPY / JSON / CSV)`) | **PASS** |
| **OMEGA-013** | E2E Test Suite Hardening & Assertions | P2 | `scripts/e2e_browser_test.py` (22 comprehensive interactions) | **PASS** |

---

## 2. Unit and Integration Test Breakdown (48 Tests)

### Audit Regressions (`tests/test_audit_regressions.py`)
1. `test_ui_drop_ccx_creates_gate`: Verifies CCX drop computes 2 controls and 1 target cleanly without exceptions. [PASS]
2. `test_ui_drop_cswap_creates_gate`: Verifies CSWAP drop computes 1 control and 2 targets without exceptions. [PASS]
3. `test_ui_move_swap_to_new_wires`: Verifies moving a SWAP gate maintains both distinct target wires. [PASS]
4. `test_failed_drop_does_not_pollute_history`: Verifies rejected operations do not push unmutated docs to undo stack. [PASS]
5. `test_circuit_name_input_wiring`: Verifies `circuit-name-input` is properly connected to callback inputs. [PASS]

### Offline Rendering Smoke (`tests/test_offline_render_smoke.py`)
6. `test_offline_render_circuit_canvas_smoke`: Tests headless rendering of circuit canvas for Bell state. [PASS]
7. `test_offline_render_probability_chart_smoke`: Tests rendering of probability bar chart with ideal probabilities. [PASS]
8. `test_offline_render_statevector_chart_smoke`: Tests rendering of complex amplitude statevector chart. [PASS]
9. `test_offline_render_qsphere_smoke`: Tests rendering of 3D spherical phase-colored state representation. [PASS]
10. `test_offline_render_bloch_multiview_smoke`: Tests rendering of per-qubit Bloch vector multigraphs. [PASS]

### Domain Commands (`tests/test_commands.py`)
11. `test_add_operation_valid`: Verifies adding single-qubit gates. [PASS]
12. `test_add_controlled_operation`: Verifies adding CNOT and 2-wire gates. [PASS]
13. `test_duplicate_operands_rejected`: Rejects identical controls and targets on same qubit. [PASS]
14. `test_out_of_range_qubits_rejected`: Bounds checking on qubit register indices. [PASS]
15. `test_slot_collision_auto_shifts_in_add`: Verifies automatic horizontal shifting when slots collide. [PASS]
16. `test_delete_operation`: Deletes placed operations by ID. [PASS]
17. `test_update_operation_params`: Updates rotation gate parameters ($\theta, \phi, \lambda$). [PASS]
18. `test_add_and_remove_qubit`: Dynamic expansion and contraction of quantum register. [PASS]
19. `test_add_and_remove_clbit`: Dynamic expansion and contraction of classical register. [PASS]
20. `test_realign_circuit_left`: Tests left-alignment and freeform layout modes. [PASS]
21. `test_history_manager_undo_redo`: Full forward/backward state rewind verification. [PASS]

### Gate Registry (`tests/test_gate_registry.py`)
22. `test_registry_contains_required_gates`: Validates catalog of 20+ Clifford + T, rotation, and multi-qubit gates. [PASS]
23. `test_angle_parser_numeric`: Parses float strings (`"1.5708"`). [PASS]
24. `test_angle_parser_symbolic_pi`: Parses symbolic $\pi$ expressions (`"pi/2"`, `"-3*pi/4"`). [PASS]
25. `test_angle_parser_errors`: Handles invalid angle syntax gracefully without crashing. [PASS]
26. `test_format_angle`: Formats floats to symbolic $\pi$ fractions. [PASS]

### Qiskit Adapter (`tests/test_qiskit_adapter.py`)
27. `test_to_qiskit_bell_state`: Translates `CircuitDocument` into executable `QuantumCircuit`. [PASS]
28. `test_from_qiskit_roundtrip`: Ingests `QuantumCircuit` back into `CircuitDocument`. [PASS]
29. `test_qasm3_export_and_import`: OpenQASM 3 serialization and deserialization. [PASS]
30. `test_qasm2_export_and_import`: OpenQASM 2 compatibility serialization. [PASS]
31. `test_qpy_serialization_roundtrip`: Binary Qiskit QPY format roundtrip. [PASS]
32. `test_generate_qiskit_python_code`: Formats reproducible Python / Qiskit script. [PASS]

### Simulation Engine (`tests/test_simulation.py`)
33. `test_hadamard_single_qubit`: Verifies equal superposition $(|0\rangle + |1\rangle)/\sqrt{2}$. [PASS]
34. `test_pauli_x_and_z`: Verifies bit and phase flips. [PASS]
35. `test_bell_state_ideal_and_aer`: Compares ideal statevector with Aer shot sampler. [PASS]
36. `test_ghz_3_qubit`: Verifies 3-qubit entanglement $(|000\rangle + |111\rangle)/\sqrt{2}$. [PASS]
37. `test_nonadjacent_and_inverted_cx`: Verifies control/target across arbitrary non-adjacent wires. [PASS]
38. `test_rx_parameter_sweep`: Tests parametric continuous rotations. [PASS]
39. `test_swap_and_ccx`: Tests SWAP and Toffoli matrix evolution. [PASS]
40. `test_entangled_subsystem_density_matrix`: Tests partial trace and mixed state Bloch vector contraction. [PASS]

### Visualizations (`tests/test_visualizations.py`)
41. `test_render_circuit_canvas_bell`: Tests canvas figure generation. [PASS]
42. `test_render_probability_chart`: Tests bar chart trace generation. [PASS]
43. `test_render_statevector_chart`: Tests stem plot trace generation. [PASS]
44. `test_render_qsphere`: Tests 3D surface and marker generation. [PASS]
45. `test_render_bloch_multiview`: Tests 3D sphere wireframe and vector generation. [PASS]

### Browser Headless Smoke (`tests/test_browser.py`)
46. `test_app_creation_and_layout`: Creates Dash instance and validates DOM component trees. [PASS]
47. `test_bell_state_e2e_simulation_flow`: Full pipeline test from circuit definition to simulation. [PASS]
48. `test_all_examples_load_and_simulate`: Loads Bell, GHZ, Superposition, Teleportation, QFT, and Grover templates. [PASS]

---

## 3. Playwright E2E Headless Browser Test Suite (22 Checks)

Executed via `python scripts/e2e_browser_test.py` on real Chromium / Google Chrome headless:

| # | Interaction / Check | Verifies | Result |
|:---:|:---|:---|:---:|
| 1 | Layout Core Panes Visible | Palette, Canvas, Bottom Dock, and Right Pane DOM mounting | **PASS** |
| 2 | Bottom Dock Resize Controls | Minimize (`dock-minimized`), Normal, Maximize (`dock-maximized`) toggling | **PASS** |
| 3 | Right Sidebar Collapse/Expand Toggle | Off-canvas drawer open/close transition | **PASS** |
| 4 | Theme Toggle (Dark / Light) | Theme toggle button (`btn-toggle-theme`) updates layout styles | **PASS** |
| 5 | Register Steppers (+/- Qubit & Clbit) | Add/Remove qubit and classical bit wire incrementation | **PASS** |
| 6 | Run Circuit Button (Aer Simulator) | Aer simulation execution and latency badge reporting (`Sim: 1024 shots`) | **PASS** |
| 7 | Step-by-Step Inspect Mode Controls | Inspect mode slider, next step navigation, inspect controls container | **PASS** |
| 8 | Bottom Visualization Tabs | Statevector, 3D Q-Sphere, Bloch, Run Results, and Probabilities tab switching | **PASS** |
| 9 | Right Code/Inspector Tabs | QASM 2, Python, Inspector, and QASM 3 tab switching | **PASS** |
| 10 | QASM 3 Draft Retention across Gate Selection | Edits in QASM 3 textarea are preserved when selecting gates (OMEGA-008) | **PASS** |
| 11 | Palette Gate Selection Click | Palette tile click activates `.selected` state and updates active gate store | **PASS** |
| 12 | Palette Search & Filter | Filter query narrows gate tiles; clearing input restores full catalog | **PASS** |
| 13 | Palette Pointer Drag-and-Drop to Canvas | Eager pointer drop to canvas wire, updating circuit operation count | **PASS** |
| 14 | Undo and Redo Buttons | HistoryManager undo rolls back operation; redo restores it | **PASS** |
| 15 | New Circuit Creation | `btn-new-circuit` resets canvas to blank 2-qubit circuit | **PASS** |
| 16 | Load Example Circuit (GHZ State) | Template dropdown loads 3-qubit GHZ state with 6 operations | **PASS** |
| 17 | Simulation Configuration (4096 Shots + Noise) | Dropdown selection of 4096 shots + bit-flip noise model | **PASS** |
| 18 | Circuit Alignment Modes | Realigns circuit between Left and Freeform layout modes | **PASS** |
| 19 | Export Menu | OpenQASM 3, QPY, JSON, and CSV export callback handlers and auto-reset | **PASS** |
| 20 | Circuit Title Renaming Synchronization | Typing new title updates document metadata and export filenames | **PASS** |
| 21 | Multi-Qubit Gate Placement (CCX & CSWAP) | Drops 3-wire Toffoli and Fredkin gates with complete operand arity | **PASS** |
| 22 | Responsive Right Drawer at <=1024px Viewport | Off-canvas drawer accessible and styled properly across mobile/tablet widths | **PASS** |

---

## 4. Multi-Viewport Snapshot Matrix

The following visual snapshots were captured and verified during Playwright E2E execution:

| Viewport Resolution | Device Category | Output Artifact | Verification Note |
|:---:|:---:|:---|:---|
| **1440 × 900** | Desktop Standard | `qa/screenshots/viewport_1440x900.png` | 3-column desktop layout with full code pane |
| **1280 × 800** | Compact Laptop | `qa/screenshots/viewport_1280x800.png` | Compact desktop layout with visible dock & sidebar |
| **1024 × 768** | Tablet Landscape | `qa/screenshots/viewport_1024x768.png` | Off-canvas code drawer breakpoint active & accessible |
| **768 × 1024** | Tablet Portrait | `qa/screenshots/viewport_768x1024.png` | Stacked canvas and bottom dock layout |
| **390 × 844** | Mobile Phone | `qa/screenshots/viewport_390x844.png` | Mobile responsive header, touch-friendly controls |
| **Verified E2E** | Full App Test | `qa/screenshots/e2e_verified.png` | End-to-end circuit composition and simulation state |

---

## 5. Deployment Bundle Parity Verification

Execution of `python scripts/prepare_cloud.py` followed by recursive directory comparison (`filecmp.dircmp`) confirmed **zero divergence** between canonical source files and `deploy/plotly-cloud/`:
- `quantum_studio/` $\leftrightarrow$ `deploy/plotly-cloud/quantum_studio/`: **100% IDENTICAL**
- `assets/` $\leftrightarrow$ `deploy/plotly-cloud/assets/`: **100% IDENTICAL**
- Entrypoints `app.py`, `main.py`, `requirements.txt`: **100% IDENTICAL**
