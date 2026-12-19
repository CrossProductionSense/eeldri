# Quantum Circuit Studio — Omega v2 Comprehensive Test Matrix

**Execution Date:** 2026-11-01  
**Test Harnesses:** Pytest 9.1.1, Playwright 1.58.0 (Google Chrome headless)  
**Total Pytest Tests:** 58 / 58 PASS  
**Total E2E Browser Interactions:** 23 / 23 PASS  
**Console / Page Errors:** 0  

---

## 1. Pytest Unit & Regression Suite (`pytest tests/ -v`)

| Test File | Test Identifier | Target Capability | Result | Execution Time |
|:---|:---|:---|:---:|:---:|
| `tests/test_omega_v2_regressions.py` | `test_alignment_realigns` | OMEGA-V2-001: Alignment dropdown realigns gates transactionally | **PASS** | 0.08s |
| `tests/test_omega_v2_regressions.py` | `test_alignment_undo_preserves_state` | OMEGA-V2-002: Alignment undo/redo roundtrip preserves wire slots | **PASS** | 0.07s |
| `tests/test_omega_v2_regressions.py` | `test_delete_no_selected_history` | OMEGA-V2-003: No ghost history push on stale gate deletion | **PASS** | 0.07s |
| `tests/test_omega_v2_regressions.py` | `test_inspector_noop_history` | OMEGA-V2-004: Inspector Apply without changes is a no-op | **PASS** | 0.07s |
| `tests/test_omega_v2_regressions.py` | `test_physics_hadamard_measure_hadamard` | OMEGA-V2-005 & 006: Nonselective mid-circuit measurement collapse & purity | **PASS** | 0.15s |
| `tests/test_omega_v2_regressions.py` | `test_physics_reset_entangled_bell_state` | OMEGA-V2-005 & 006: Mid-circuit reset density matrix evolution | **PASS** | 0.12s |
| `tests/test_omega_v2_regressions.py` | `test_physics_dynamic_circuit_gatekeeping` | OMEGA-V2-005: Unsupported dynamic circuit detection and flagging | **PASS** | 0.06s |
| `tests/test_omega_v2_regressions.py` | `test_two_way_circuit_title_sync` | OMEGA-V2-008: Two-way sync from document to title input | **PASS** | 0.07s |
| `tests/test_omega_v2_regressions.py` | `test_qasm_draft_retention_on_rename` | OMEGA-V2-007: Rename circuit preserves unsaved QASM draft code | **PASS** | 0.08s |
| `tests/test_omega_v2_regressions.py` | `test_stale_aer_results_indicator` | OMEGA-V2-009: Aer results provenance tracking & stale badge | **PASS** | 0.08s |
| `tests/test_audit_regressions.py` | `test_ui_drop_ccx_creates_gate` | CCX 3-qubit gate drag-and-drop registration | **PASS** | 0.08s |
| `tests/test_audit_regressions.py` | `test_ui_drop_cswap_creates_gate` | CSWAP Fredkin gate drag-and-drop registration | **PASS** | 0.07s |
| `tests/test_audit_regressions.py` | `test_ui_move_swap_to_new_wires` | Freeform SWAP repositioning across qubit wires | **PASS** | 0.07s |
| `tests/test_audit_regressions.py` | `test_failed_drop_does_not_pollute_history` | Rejected gate drop leaves history stack clean | **PASS** | 0.08s |
| `tests/test_audit_regressions.py` | `test_circuit_name_input_wiring` | Title input callback wiring verification | **PASS** | 0.07s |
| `tests/test_commands.py` | `test_add_operation_valid` | Adding valid single-qubit gates | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_add_controlled_operation` | Controlled gate target/control assignment | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_duplicate_operands_rejected` | Duplicate operand validation gatekeeping | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_out_of_range_qubits_rejected` | Out-of-bounds target qubit rejection | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_slot_collision_auto_shifts_in_add` | Left-alignment collision shifting | **PASS** | 0.07s |
| `tests/test_commands.py` | `test_delete_operation` | Operation removal from circuit document | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_update_operation_params` | Parameter updating on rotation gates | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_add_and_remove_qubit` | Qubit register resizing and boundary checks | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_add_and_remove_clbit` | Classical bit register resizing | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_realign_circuit_left` | Left compaction algorithm | **PASS** | 0.06s |
| `tests/test_commands.py` | `test_history_manager_undo_redo` | Undo and redo document transitions | **PASS** | 0.06s |
| `tests/test_gate_registry.py` | `test_registry_contains_required_gates` | Complete 25+ IBM-style gate registry validation | **PASS** | 0.05s |
| `tests/test_gate_registry.py` | `test_angle_parser_numeric` | Decimal angle parser evaluation | **PASS** | 0.05s |
| `tests/test_gate_registry.py` | `test_angle_parser_symbolic_pi` | Symbolic pi parsing (e.g. `pi/2`, `3*pi/4`) | **PASS** | 0.05s |
| `tests/test_gate_registry.py` | `test_angle_parser_errors` | Malformed angle error handling | **PASS** | 0.05s |
| `tests/test_gate_registry.py` | `test_format_angle` | Pretty-printed angle formatting | **PASS** | 0.05s |
| `tests/test_offline_render_smoke.py` | `test_offline_render_circuit_canvas_smoke` | Plotly circuit canvas rendering smoke test | **PASS** | 0.12s |
| `tests/test_offline_render_smoke.py` | `test_offline_render_probability_chart_smoke`| Probability bar chart rendering smoke test | **PASS** | 0.08s |
| `tests/test_offline_render_smoke.py` | `test_offline_render_statevector_chart_smoke`| Statevector bar chart rendering smoke test | **PASS** | 0.07s |
| `tests/test_offline_render_smoke.py` | `test_offline_render_qsphere_smoke` | 3D Q-Sphere surface rendering smoke test | **PASS** | 0.10s |
| `tests/test_offline_render_smoke.py` | `test_offline_render_bloch_multiview_smoke` | Multi-qubit Bloch sphere multiview smoke test | **PASS** | 0.09s |
| `tests/test_qiskit_adapter.py` | `test_to_qiskit_bell_state` | Qiskit `QuantumCircuit` Bell state compilation | **PASS** | 0.08s |
| `tests/test_qiskit_adapter.py` | `test_from_qiskit_roundtrip` | Qiskit round-trip serialization | **PASS** | 0.09s |
| `tests/test_qiskit_adapter.py` | `test_qasm3_export_and_import` | OpenQASM 3.0 export and import fidelity | **PASS** | 0.11s |
| `tests/test_qiskit_adapter.py` | `test_qasm2_export_and_import` | OpenQASM 2.0 export and import fidelity | **PASS** | 0.10s |
| `tests/test_qiskit_adapter.py` | `test_qpy_serialization_roundtrip` | QPY binary round-trip serialization | **PASS** | 0.11s |
| `tests/test_qiskit_adapter.py` | `test_generate_qiskit_python_code` | Executable Qiskit Python code generation | **PASS** | 0.08s |
| `tests/test_simulation.py` | `test_hadamard_single_qubit` | Analytical Hadamard simulation ($|+\rangle$) | **PASS** | 0.08s |
| `tests/test_simulation.py` | `test_pauli_x_and_z` | Analytical Pauli X & Z simulation | **PASS** | 0.07s |
| `tests/test_simulation.py` | `test_bell_state_ideal_and_aer` | Bell state ideal preview + Aer shots simulation | **PASS** | 0.22s |
| `tests/test_simulation.py` | `test_ghz_3_qubit` | 3-qubit GHZ state generation & simulation | **PASS** | 0.14s |
| `tests/test_simulation.py` | `test_nonadjacent_and_inverted_cx` | Inverted control CX gate simulation | **PASS** | 0.08s |
| `tests/test_simulation.py` | `test_rx_parameter_sweep` | $R_x(\theta)$ parameter sweep simulation | **PASS** | 0.09s |
| `tests/test_simulation.py` | `test_swap_and_ccx` | SWAP and CCX gate simulation | **PASS** | 0.12s |
| `tests/test_simulation.py` | `test_entangled_subsystem_density_matrix` | Partial trace density matrix computation | **PASS** | 0.14s |
| `tests/test_visualizations.py` | `test_render_circuit_canvas_bell` | Bell state circuit canvas elements validation | **PASS** | 0.10s |
| `tests/test_visualizations.py` | `test_render_probability_chart` | Probability distribution chart assertions | **PASS** | 0.08s |
| `tests/test_visualizations.py` | `test_render_statevector_chart` | Statevector phase and amplitude assertions | **PASS** | 0.08s |
| `tests/test_visualizations.py` | `test_render_qsphere` | 3D Q-Sphere coordinate layout assertions | **PASS** | 0.11s |
| `tests/test_visualizations.py` | `test_render_bloch_multiview` | Bloch vector $(x, y, z)$ projections assertions | **PASS** | 0.09s |
| `tests/test_browser.py` | `test_app_creation_and_layout` | Full Dash layout component tree smoke test | **PASS** | 0.12s |
| `tests/test_browser.py` | `test_bell_state_e2e_simulation_flow` | End-to-end simulation callback flow | **PASS** | 0.21s |
| `tests/test_browser.py` | `test_all_examples_load_and_simulate` | Iterative loading of all 6 preconfigured examples | **PASS** | 0.45s |

**Pytest Summary:** 58 Passed, 0 Failed, 0 Skipped (9.28s)

---

## 2. Playwright End-to-End Browser Test Suite (`scripts/e2e_browser_test.py`)

| Check # | Test Name | Specific Assertion / Action Verified | Result | Output Detail |
|:---:|:---|:---|:---:|:---|
| 1 | Layout Core Panes Visible | `#circuit-canvas`, `.palette-pane`, `#bottom-viz-dock`, `#right-pane-wrapper` | **PASS** | All 4 core UI sections present |
| 2 | Bottom Dock Resize Controls | Minimize, maximize, normal dock height classes applied | **PASS** | Classes toggled correctly |
| 3 | Right Sidebar Collapse Toggle | `#right-pane-wrapper` toggles between `pane-collapsed` and `pane-open` | **PASS** | Drawer state updated |
| 4 | Dark/Light Theme Toggle | `#app-root[data-theme]` flips between `"light"` and `"dark"` | **PASS** | Theme attribute verified |
| 5 | Register Steppers | Add/remove qubit and classical bit wire badges update dynamically | **PASS** | Q: 2→3→2, C: 2→3→2 |
| 6 | Run Circuit Button | Aer simulator executes on Bell circuit and reports latency in ms | **PASS** | Badge: `'Sim: 1024 shots (11ms)'` |
| 7 | Step Inspect Mode Controls | Inspect stepper opens, advances step index, and closes cleanly | **PASS** | Step indicator incremented |
| 8 | Bottom Visualization Tabs | Tab switching for Statevector, Q-Sphere, Bloch, Results, Probabilities | **PASS** | All 5 tab panels render |
| 9 | Right Code Pane Tabs | Tab switching for QASM 2, Python, Inspect, QASM 3 | **PASS** | All 4 editor views render |
| 10 | QASM Draft Retention | Editing QASM 3 code survives gate selection without text overwrite | **PASS** | Draft comment intact |
| 10B| Palette Gate Click Selection | Clicking gate tile applies active border and selection class | **PASS** | Gate `x` selected |
| 11 | Palette Search & Filter | Typing `"hadamard"` isolates `H` tile; clearing restores full palette | **PASS** | Search filter responsive |
| 12 | Pointer Drag-and-Drop | Dragging `x` from palette to wire registers gate placement | **PASS** | Ops badge updated to 5 |
| 13 | Undo & Redo Buttons | Undo decrements ops count; redo restores added operation | **PASS** | Ops: 5→4→5 |
| 14 | New Circuit Button | Clears canvas to blank state with 0 operations | **PASS** | Ops badge: `'Ops: 0'` |
| 15 | Load Example (GHZ State) | Selecting GHZ configures 3 qubits and 6 operations | **PASS** | Qubits: 3, Ops: 6 |
| 16 | Simulation Configuration | Setting 4096 shots + bit-flip noise executes Aer accurately | **PASS** | Badge reflects run completion |
| 17 | Alignment Modes + Undo | Selecting `layers` alignment updates layout and undoes safely | **PASS** | Align: `layers` |
| 18 | Export Menu Download | Dispatches file download; validates `.qasm` extension and file size > 0 | **PASS** | File: `ghz_state__3-qubit.qasm` (161 bytes) |
| 19 | Title Renaming Synchronization | Editing circuit title syncs across DOM input and document state | **PASS** | Title: `'Omega Bell Benchmark'` |
| 21 | Multi-Qubit Gate Placement | CCX (arity 3) and CSWAP (arity 3) placed on 3 qubits; verified in QASM 3 | **PASS** | CCX: True, CSWAP: True, Ops: 8 |
| 22 | Responsive Right Drawer (1024px)| Drawer toggles and expands over canvas at $\le 1024\text{px}$ width | **PASS** | Drawer body visible |
| 22B| Stale Results Provenance | Circuit modification after simulation flags badge as stale | **PASS** | Badge: `'Sim: Stale (Circuit edited)'` |

**Browser E2E Summary:** 23 Passed, 0 Failed (Exit Code 0). Zero JavaScript page/console errors.

---

## 3. Visual & Viewport Verification Matrix

| Viewport | Dimensions | Target Layout Area | Screenshot Evidence | Verification Check |
|:---:|:---:|:---|:---|:---:|
| Desktop Widescreen | 1440 × 900 | Full UI, 3-qubit circuit canvas, bottom dock, code pane | `qa/evidence/viewport_1440x900.png` | **PASS** (Zero clipping, full contrast) |
| Laptop Standard | 1280 × 800 | Full UI proportional scaling | `qa/evidence/viewport_1280x800.png` | **PASS** (Panes balanced) |
| Tablet Landscape | 1024 × 768 | Responsive slide-out drawer mode | `qa/evidence/viewport_1024x768.png` | **PASS** (Drawer overlay operates smoothly) |
| Tablet Portrait | 768 × 1024 | Stacked layout and toolbar wrapping | `qa/evidence/viewport_768x1024.png` | **PASS** (Toolbar scrolls horizontally, no cutoffs) |
| Mobile Screen | 390 × 844 | Mobile header, compact buttons, secondary toolbar | `qa/evidence/viewport_390x844.png` | **PASS** (Title & controls fully accessible) |

---

## 4. Quantum Simulation Physics Verification Matrix

| Physical Scenario | Test Method | Theoretical Expected State | Simulated State | Result |
|:---|:---|:---|:---|:---:|
| Ideal Bell State $|\Phi^+\rangle$ | Analytical & Aer | $\frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$, Purity = 1.000 | Amplitudes: $\{00: 0.707, 11: 0.707\}$, Purity = 1.000 | **PASS** |
| Mid-Circuit Nonselective Measurement ($H \to M \to H$) | Projective Density Matrix $\Pi_0 \rho \Pi_0 + \Pi_1 \rho \Pi_1$ | $\rho = \frac{1}{2}I_2$, $P(0)=0.5, P(1)=0.5$, Purity = 0.500 | Amplitudes: `[]` (Suppressed), Probabilities: $\{0: 0.5, 1: 0.5\}$, Purity = 0.500 | **PASS** |
| Entangled Subsystem Reset ($|\Phi^+\rangle$ with $q[0]$ Reset) | Density Matrix `dm.reset([0])` | $\rho = |0\rangle\langle0| \otimes \frac{1}{2}I$, $P(00)=0.5, P(01)=0.5$, Purity = 0.500 | Amplitudes: `[]` (Suppressed), Bloch $q[0] = (0, 0, 1)$, Bloch $q[1] = (0, 0, 0)$ | **PASS** |
| Dynamic Conditional Operations | Guard check on `op.condition` | Representation unsupported for real-time statevector | Metadata: `representation_type = "unsupported_dynamic"`, `success = False` | **PASS** |
| 3-Qubit GHZ State | Analytical | $\frac{1}{\sqrt{2}}(|000\rangle + |111\rangle)$, Purity = 1.000 | $P(000) = 0.5, P(111) = 0.5$, Purity = 1.000 | **PASS** |


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
