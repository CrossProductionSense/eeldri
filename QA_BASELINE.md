# Quantum Circuit Studio (Omega) - QA Baseline Report

**Date:** 2026-11-01  
**Environment:** Windows (win32), Python 3.11.4, pytest 9.1.1, Playwright 1.58.0, Qiskit 1.3.1, Qiskit Aer 0.16.1, Dash 2.18.2  
**Baseline Test Suite Execution:** `pytest tests/ -v`

```text
tests/test_browser.py::test_app_creation_and_layout PASSED               [  2%]
tests/test_browser.py::test_bell_state_e2e_simulation_flow PASSED        [  5%]
tests/test_browser.py::test_all_examples_load_and_simulate PASSED        [  7%]
tests/test_commands.py::test_add_operation_valid PASSED                  [ 10%]
tests/test_commands.py::test_add_controlled_operation PASSED             [ 13%]
tests/test_commands.py::test_duplicate_operands_rejected PASSED          [ 15%]
tests/test_commands.py::test_out_of_range_qubits_rejected PASSED         [ 18%]
tests/test_commands.py::test_slot_collision_auto_shifts_in_add PASSED    [ 21%]
tests/test_commands.py::test_delete_operation PASSED                     [ 23%]
tests/test_commands.py::test_update_operation_params PASSED              [ 26%]
tests/test_commands.py::test_add_and_remove_qubit PASSED                 [ 28%]
tests/test_commands.py::test_add_and_remove_clbit PASSED                 [ 31%]
tests/test_commands.py::test_realign_circuit_left PASSED                 [ 34%]
tests/test_commands.py::test_history_manager_undo_redo PASSED            [ 36%]
tests/test_gate_registry.py::test_registry_contains_required_gates PASSED [ 39%]
tests/test_gate_registry.py::test_angle_parser_numeric PASSED            [ 42%]
tests/test_gate_registry.py::test_angle_parser_symbolic_pi PASSED        [ 44%]
tests/test_gate_registry.py::test_angle_parser_errors PASSED             [ 47%]
tests/test_gate_registry.py::test_format_angle PASSED                    [ 50%]
tests/test_qiskit_adapter.py::test_to_qiskit_bell_state PASSED           [ 52%]
tests/test_qiskit_adapter.py::test_from_qiskit_roundtrip PASSED          [ 55%]
tests/test_qiskit_adapter.py::test_qasm3_export_and_import PASSED        [ 57%]
tests/test_qiskit_adapter.py::test_qasm2_export_and_import PASSED        [ 60%]
tests/test_qiskit_adapter.py::test_qpy_serialization_roundtrip PASSED    [ 63%]
tests/test_qiskit_adapter.py::test_generate_qiskit_python_code PASSED    [ 65%]
tests/test_simulation.py::test_hadamard_single_qubit PASSED              [ 68%]
tests/test_simulation.py::test_pauli_x_and_z PASSED                      [ 71%]
tests/test_simulation.py::test_bell_state_ideal_and_aer PASSED           [ 73%]
tests/test_simulation.py::test_ghz_3_qubit PASSED                        [ 76%]
tests/test_simulation.py::test_nonadjacent_and_inverted_cx PASSED        [ 78%]
tests/test_simulation.py::test_rx_parameter_sweep PASSED                 [ 81%]
tests/test_simulation.py::test_swap_and_ccx PASSED                       [ 84%]
tests/test_simulation.py::test_entangled_subsystem_density_matrix PASSED [ 86%]
tests/test_visualizations.py::test_render_circuit_canvas_bell PASSED     [ 89%]
tests/test_visualizations.py::test_render_probability_chart PASSED       [ 92%]
tests/test_visualizations.py::test_render_statevector_chart PASSED       [ 94%]
tests/test_visualizations.py::test_render_qsphere PASSED                 [ 97%]
tests/test_visualizations.py::test_render_bloch_multiview PASSED         [100%]

============================= 38 passed in 5.14s ==============================
```

## Audit Findings Under Verification

The repository audit identified 13 specific issues (OMEGA-001 through OMEGA-013) that require targeted repairs:
1. **OMEGA-001 (P1):** CCX (Toffoli) cannot be dropped from palette because builder supplies only 1 control.
2. **OMEGA-002 (P1):** CSWAP (Fredkin) cannot be dropped because builder supplies only 1 target instead of 2.
3. **OMEGA-003 (P1):** Moving SWAP or multi-qubit gate resets targets to `[qubit]`, breaking 2-target gate invariants.
4. **OMEGA-004 (P2):** Rejected placements push unmutated document to `HistoryManager`, polluting undo stack with phantom states.
5. **OMEGA-005 (P2):** `circuit-name-input` is disconnected from `CircuitDocument.name` and file export filenames.
6. **OMEGA-006 (P1):** Single authoritative click/drag path needed; `handleCanvasClick` suppression bridge is unreferenced.
7. **OMEGA-007 (P1):** Stale Aer simulation counts remain visible and exportable after circuit mutations; missing circuit hash check.
8. **OMEGA-008 (P1):** Selecting gates overwrites draft QASM code; code generation must only fire on circuit document changes.
9. **OMEGA-009 (P2):** Responsive code sidebar cannot be reopened on viewports <= 1024px due to unconditional CSS `display: none`.
10. **OMEGA-010 (P1):** Non-unitary dynamics (reset and mid-circuit measurement) need DensityMatrix treatment, dead `qc_pure` code removal.
11. **OMEGA-011 (P2):** Simulation badge presents run as success even when execution fails.
12. **OMEGA-012 (P2):** Dropdown actions (exports, examples) must support repeated same selections without getting stuck.
13. **OMEGA-013 (P2):** Hardened browser test assertions, removing hardcoded passes and testing actual downloads and multi-qubit interactions.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
