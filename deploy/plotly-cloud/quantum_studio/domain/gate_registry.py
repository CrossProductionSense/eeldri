# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Gate registry and metadata for all supported quantum operations."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Union


def parse_angle_expr(expr: Union[float, int, str]) -> float:
    """Safely parse a mathematical angle expression without using arbitrary eval.
    
    Supports: numbers, 'pi', 'π', '-pi', 'pi/2', '3*pi/4', '3pi/2', '-0.5*pi', etc.
    """
    if isinstance(expr, (int, float)):
        return float(expr)

    s = str(expr).strip().lower().replace(" ", "").replace("π", "pi")
    if not s:
        return 0.0

    # Direct float conversion
    try:
        return float(s)
    except ValueError:
        pass

    # Safe regex parser for forms: [+-]?([0-9.]+)?(\*?pi)?(/[0-9.]+)?
    pattern = r"^([+-]?)([0-9.]*)(\*?pi)?(/([0-9.]+))?$"
    match = re.match(pattern, s)
    if not match:
        raise ValueError(f"Invalid angle expression: '{expr}'")

    sign_str, coeff_str, has_pi, _, div_str = match.groups()

    sign = -1.0 if sign_str == "-" else 1.0
    coeff = float(coeff_str) if coeff_str else 1.0
    div = float(div_str) if div_str else 1.0

    if div == 0.0:
        raise ZeroDivisionError("Division by zero in angle expression.")

    val = sign * coeff / div
    if has_pi:
        val *= math.pi

    return val


def format_angle(val: float) -> str:
    """Format a float angle nicely in terms of pi if close to common fractions."""
    for denom in [1, 2, 4, 8, 3, 6]:
        numerator = round(val / (math.pi / denom))
        if math.isclose(val, numerator * (math.pi / denom), abs_tol=1e-5):
            if numerator == 0:
                return "0"
            sign = "-" if numerator < 0 else ""
            num_abs = abs(numerator)
            if denom == 1:
                return f"{sign}π" if num_abs == 1 else f"{sign}{num_abs}π"
            else:
                num_part = "" if num_abs == 1 else str(num_abs)
                return f"{sign}{num_part}π/{denom}"
    return f"{val:.4f}".rstrip("0").rstrip(".")


@dataclass(frozen=True)
class GateDefinition:
    """Specification of a gate type."""

    id: str
    name: str
    category: str  # "single", "phase", "multi", "non_unitary"
    symbol: str
    num_targets: int = 1
    num_controls: int = 0
    num_clbits: int = 0
    params: List[str] = field(default_factory=list)
    default_params: List[str] = field(default_factory=list)
    description: str = ""
    matrix_latex: str = ""
    color: str = "#0f62fe"  # UI background color
    text_color: str = "#ffffff"
    is_unitary: bool = True


GATE_DEFINITIONS: List[GateDefinition] = [
    # --- Standard Single Qubit Gates ---
    GateDefinition(
        id="h",
        name="Hadamard",
        category="single",
        symbol="H",
        description="Creates an equal superposition state: |0⟩ → (|0⟩+|1⟩)/√2, |1⟩ → (|0⟩-|1⟩)/√2.",
        matrix_latex=r"\frac{1}{\sqrt{2}}\begin{pmatrix}1 & 1\\1 & -1\end{pmatrix}",
        color="#0f62fe",
    ),
    GateDefinition(
        id="x",
        name="Pauli-X",
        category="single",
        symbol="X",
        description="Bit-flip operation (quantum NOT): |0⟩ ↔ |1⟩.",
        matrix_latex=r"\begin{pmatrix}0 & 1\\1 & 0\end{pmatrix}",
        color="#0072c3",
    ),
    GateDefinition(
        id="y",
        name="Pauli-Y",
        category="single",
        symbol="Y",
        description="Bit and phase flip: |0⟩ → i|1⟩, |1⟩ → -i|0⟩.",
        matrix_latex=r"\begin{pmatrix}0 & -i\\i & 0\end{pmatrix}",
        color="#0072c3",
    ),
    GateDefinition(
        id="z",
        name="Pauli-Z",
        category="single",
        symbol="Z",
        description="Phase flip operation: |0⟩ → |0⟩, |1⟩ → -|1⟩.",
        matrix_latex=r"\begin{pmatrix}1 & 0\\0 & -1\end{pmatrix}",
        color="#0072c3",
    ),
    GateDefinition(
        id="s",
        name="S (Phase π/2)",
        category="single",
        symbol="S",
        description="Applies a π/2 relative phase: |1⟩ → i|1⟩. Equivalent to √Z.",
        matrix_latex=r"\begin{pmatrix}1 & 0\\0 & i\end{pmatrix}",
        color="#6929c4",
    ),
    GateDefinition(
        id="sdg",
        name="S† (Conjugate Transpose)",
        category="single",
        symbol="S†",
        description="Applies a -π/2 relative phase: |1⟩ → -i|1⟩.",
        matrix_latex=r"\begin{pmatrix}1 & 0\\0 & -i\end{pmatrix}",
        color="#6929c4",
    ),
    GateDefinition(
        id="t",
        name="T (Phase π/4)",
        category="single",
        symbol="T",
        description="Applies a π/4 relative phase: |1⟩ → e^{iπ/4}|1⟩.",
        matrix_latex=r"\begin{pmatrix}1 & 0\\0 & e^{i\pi/4}\end{pmatrix}",
        color="#6929c4",
    ),
    GateDefinition(
        id="tdg",
        name="T† (Conjugate Transpose)",
        category="single",
        symbol="T†",
        description="Applies a -π/4 relative phase: |1⟩ → e^{-iπ/4}|1⟩.",
        matrix_latex=r"\begin{pmatrix}1 & 0\\0 & e^{-i\pi/4}\end{pmatrix}",
        color="#6929c4",
    ),
    GateDefinition(
        id="sx",
        name="√X (Square Root of X)",
        category="single",
        symbol="√X",
        description="Square root of NOT gate: (SX)² = X.",
        matrix_latex=r"\frac{1}{2}\begin{pmatrix}1+i & 1-i\\1-i & 1+i\end{pmatrix}",
        color="#0072c3",
    ),
    GateDefinition(
        id="sxdg",
        name="√X†",
        category="single",
        symbol="√X†",
        description="Conjugate transpose of √X.",
        matrix_latex=r"\frac{1}{2}\begin{pmatrix}1-i & 1+i\\1+i & 1-i\end{pmatrix}",
        color="#0072c3",
    ),
    GateDefinition(
        id="id",
        name="Identity (I)",
        category="single",
        symbol="I",
        description="Identity operation: preserves state without modification.",
        matrix_latex=r"\begin{pmatrix}1 & 0\\0 & 1\end{pmatrix}",
        color="#525252",
    ),

    # --- Phase and Rotation Gates ---
    GateDefinition(
        id="p",
        name="Phase Gate P(λ)",
        category="phase",
        symbol="P",
        params=["λ"],
        default_params=["π/2"],
        description="Arbitrary relative phase rotation around Z axis.",
        matrix_latex=r"\begin{pmatrix}1 & 0\\0 & e^{i\lambda}\end{pmatrix}",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="rx",
        name="Rotation Rx(θ)",
        category="phase",
        symbol="Rx",
        params=["θ"],
        default_params=["π/2"],
        description="Single-qubit rotation around X-axis of Bloch sphere by angle θ.",
        matrix_latex=r"\begin{pmatrix}\cos(\theta/2) & -i\sin(\theta/2)\\-i\sin(\theta/2) & \cos(\theta/2)\end{pmatrix}",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="ry",
        name="Rotation Ry(θ)",
        category="phase",
        symbol="Ry",
        params=["θ"],
        default_params=["π/2"],
        description="Single-qubit rotation around Y-axis of Bloch sphere by angle θ.",
        matrix_latex=r"\begin{pmatrix}\cos(\theta/2) & -\sin(\theta/2)\\\sin(\theta/2) & \cos(\theta/2)\end{pmatrix}",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="rz",
        name="Rotation Rz(θ)",
        category="phase",
        symbol="Rz",
        params=["θ"],
        default_params=["π/2"],
        description="Single-qubit rotation around Z-axis of Bloch sphere by angle θ.",
        matrix_latex=r"\begin{pmatrix}e^{-i\theta/2} & 0\\0 & e^{i\theta/2}\end{pmatrix}",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="u",
        name="Generic Unitary U(θ, φ, λ)",
        category="phase",
        symbol="U",
        params=["θ", "φ", "λ"],
        default_params=["π/2", "0", "π"],
        description="Universal single-qubit unitary rotation parameterised by Euler angles.",
        matrix_latex=r"\begin{pmatrix}\cos(\theta/2) & -e^{i\lambda}\sin(\theta/2)\\e^{i\phi}\sin(\theta/2) & e^{i(\phi+\lambda)}\cos(\theta/2)\end{pmatrix}",
        color="#8a3ffc",
    ),

    # --- Multi-Qubit Controlled Gates ---
    GateDefinition(
        id="cx",
        name="Controlled-NOT (CX / CNOT)",
        category="multi",
        symbol="⊕",
        num_targets=1,
        num_controls=1,
        description="Flips target qubit if and only if control qubit is in |1⟩ state.",
        matrix_latex=r"\begin{pmatrix}1 & 0 & 0 & 0\\0 & 1 & 0 & 0\\0 & 0 & 0 & 1\\0 & 0 & 1 & 0\end{pmatrix}",
        color="#0043ce",
    ),
    GateDefinition(
        id="cy",
        name="Controlled-Y (CY)",
        category="multi",
        symbol="CY",
        num_targets=1,
        num_controls=1,
        description="Applies Pauli-Y to target when control is |1⟩.",
        color="#0043ce",
    ),
    GateDefinition(
        id="cz",
        name="Controlled-Z (CZ)",
        category="multi",
        symbol="CZ",
        num_targets=1,
        num_controls=1,
        description="Applies Pauli-Z phase flip to target when control is |1⟩.",
        color="#0043ce",
    ),
    GateDefinition(
        id="ch",
        name="Controlled-Hadamard (CH)",
        category="multi",
        symbol="CH",
        num_targets=1,
        num_controls=1,
        description="Applies Hadamard to target when control is |1⟩.",
        color="#0043ce",
    ),
    GateDefinition(
        id="cp",
        name="Controlled-Phase (CP)",
        category="multi",
        symbol="CP",
        num_targets=1,
        num_controls=1,
        params=["λ"],
        default_params=["π/2"],
        description="Applies phase rotation P(λ) to target when control is |1⟩.",
        color="#6929c4",
    ),
    GateDefinition(
        id="crx",
        name="Controlled-Rx (CRx)",
        category="multi",
        symbol="CRx",
        num_targets=1,
        num_controls=1,
        params=["θ"],
        default_params=["π/2"],
        description="Applies Rx(θ) rotation to target when control is |1⟩.",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="cry",
        name="Controlled-Ry (CRy)",
        category="multi",
        symbol="CRy",
        num_targets=1,
        num_controls=1,
        params=["θ"],
        default_params=["π/2"],
        description="Applies Ry(θ) rotation to target when control is |1⟩.",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="crz",
        name="Controlled-Rz (CRz)",
        category="multi",
        symbol="CRz",
        num_targets=1,
        num_controls=1,
        params=["θ"],
        default_params=["π/2"],
        description="Applies Rz(θ) rotation to target when control is |1⟩.",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="swap",
        name="SWAP",
        category="multi",
        symbol="SWAP",
        num_targets=2,
        num_controls=0,
        description="Swaps the states of two quantum registers: |ψ⟩|ϕ⟩ → |ϕ⟩|ψ⟩.",
        color="#0043ce",
    ),
    GateDefinition(
        id="iswap",
        name="iSWAP",
        category="multi",
        symbol="iSWAP",
        num_targets=2,
        num_controls=0,
        description="Swaps states of two qubits and applies a relative phase of i to |01⟩ and |10⟩.",
        color="#0043ce",
    ),
    GateDefinition(
        id="rxx",
        name="Two-Qubit RXX(θ)",
        category="multi",
        symbol="RXX",
        num_targets=2,
        num_controls=0,
        params=["θ"],
        default_params=["π/2"],
        description="Parametric 2-qubit XX rotation.",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="ryy",
        name="Two-Qubit RYY(θ)",
        category="multi",
        symbol="RYY",
        num_targets=2,
        num_controls=0,
        params=["θ"],
        default_params=["π/2"],
        description="Parametric 2-qubit YY rotation.",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="rzz",
        name="Two-Qubit RZZ(θ)",
        category="multi",
        symbol="RZZ",
        num_targets=2,
        num_controls=0,
        params=["θ"],
        default_params=["π/2"],
        description="Parametric 2-qubit ZZ rotation.",
        color="#8a3ffc",
    ),
    GateDefinition(
        id="ecr",
        name="Echoed Cross-Resonance (ECR)",
        category="multi",
        symbol="ECR",
        num_targets=2,
        num_controls=0,
        description="Native cross-resonance gate on superconducting architectures.",
        color="#0043ce",
    ),
    GateDefinition(
        id="ccx",
        name="Toffoli (CCX)",
        category="multi",
        symbol="CCX",
        num_targets=1,
        num_controls=2,
        description="Flips target qubit if and only if both control qubits are |1⟩.",
        color="#002d9c",
    ),
    GateDefinition(
        id="cswap",
        name="Fredkin (CSWAP)",
        category="multi",
        symbol="CSWAP",
        num_targets=2,
        num_controls=1,
        description="Swaps two target qubits if and only if control qubit is |1⟩.",
        color="#002d9c",
    ),

    # --- Non-Unitary and Circuit Directives ---
    GateDefinition(
        id="measure",
        name="Measurement",
        category="non_unitary",
        symbol="M",
        num_targets=1,
        num_controls=0,
        num_clbits=1,
        description="Measures target qubit in computational basis and records 0 or 1 into designated classical bit.",
        color="#4b5563",
        is_unitary=False,
    ),
    GateDefinition(
        id="reset",
        name="Reset |0⟩",
        category="non_unitary",
        symbol="|0⟩",
        num_targets=1,
        num_controls=0,
        description="Resets the quantum state of the target qubit back to pure |0⟩.",
        color="#374151",
        is_unitary=False,
    ),
    GateDefinition(
        id="barrier",
        name="Barrier",
        category="non_unitary",
        symbol="||",
        num_targets=1,
        num_controls=0,
        description="Prevents compiler optimizations across this point and visually structures circuits.",
        color="#6b7280",
        is_unitary=False,
    ),
]

REGISTRY_MAP: Dict[str, GateDefinition] = {g.id: g for g in GATE_DEFINITIONS}


def get_gate_definition(gate_id: str) -> Optional[GateDefinition]:
    """Retrieve gate definition by its identifier."""
    return REGISTRY_MAP.get(gate_id.lower())
