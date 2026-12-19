# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Application configuration settings for Quantum Circuit Studio."""

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class StudioConfig:
    """Global configuration settings and computational limits."""

    app_name: str = "Quantum Circuit Studio"
    version: str = "1.0.0"
    host: str = "127.0.0.1"
    port: int = 8050
    debug: bool = False

    # Circuit boundaries
    default_qubits: int = 2
    default_clbits: int = 2
    max_qubits: int = 16
    max_clbits: int = 16
    max_slots: int = 40

    # Computational limits for visualizations
    max_statevector_qubits: int = 10
    max_qsphere_qubits: int = 5
    max_statevector_bars_qubits: int = 6
    max_probabilities_qubits: int = 8
    max_shots_qubits: int = 20

    # Simulator defaults
    default_shots: int = 1024
    shot_options: List[int] = field(default_factory=lambda: [128, 512, 1024, 4096, 8192])
    default_seed: int = 42

    # Theme definitions
    dark_bg: str = "#121318"
    dark_surface: str = "#1a1c23"
    dark_wire: str = "#444b5a"
    dark_text: str = "#e2e8f0"

    light_bg: str = "#f8fafc"
    light_surface: str = "#ffffff"
    light_wire: str = "#cbd5e1"
    light_text: str = "#0f172a"


CONFIG = StudioConfig()
