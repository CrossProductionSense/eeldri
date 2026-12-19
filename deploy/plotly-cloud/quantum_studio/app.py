# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Entry point and application factory for Quantum Circuit Studio."""

from __future__ import annotations

import argparse
import os

from dash import Dash
import dash_bootstrap_components as dbc

from quantum_studio.config import CONFIG
from quantum_studio.domain.models import CircuitDocument, Operation
from quantum_studio.engine.examples import get_example_circuit
from quantum_studio.ui.callbacks import register_callbacks
from quantum_studio.ui.layout import create_app_layout


def create_app(
    initial_circuit: str = "bell",
    host: str = CONFIG.host,
    port: int = CONFIG.port,
    debug: bool = CONFIG.debug,
    assets_folder: str | None = None,
) -> Dash:
    """Instantiate and configure the Dash application."""
    if assets_folder is None:
        candidate_parent = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
        candidate_adjacent = os.path.join(os.getcwd(), "assets")
        if os.path.isdir(candidate_adjacent):
            assets_folder = candidate_adjacent
        else:
            assets_folder = candidate_parent

    app = Dash(
        __name__,
        title="Quantum Circuit Studio",
        assets_folder=assets_folder,
        external_stylesheets=[dbc.themes.DARKLY],
        meta_tags=[
            {"name": "viewport", "content": "width=device-width, initial-scale=1, shrink-to-fit=no"},
            {"name": "description", "content": "Visual interactive quantum circuit composer with local Aer simulation."},
        ],
        suppress_callback_exceptions=True,
    )

    # Initialize with default Bell state circuit for instant visual feedback and verification
    try:
        initial_doc = get_example_circuit(initial_circuit)
    except Exception:
        initial_doc = CircuitDocument(name="Untitled Circuit", num_qubits=2, num_clbits=2)

    app.layout = create_app_layout(initial_doc)
    register_callbacks(app)

    return app


# Module-level instance for WSGI servers
app = create_app()
server = app.server


def main() -> None:
    """CLI runner entrypoint."""
    parser = argparse.ArgumentParser(description="Quantum Circuit Studio")
    parser.add_argument("--host", default=CONFIG.host, help=f"Binding host (default: {CONFIG.host})")
    parser.add_argument("--port", type=int, default=CONFIG.port, help=f"Binding port (default: {CONFIG.port})")
    parser.add_argument("--debug", action="store_true", default=CONFIG.debug, help="Run in debug mode")
    parser.add_argument("--example", default="bell", help="Initial template circuit (bell, ghz, superposition...)")
    args = parser.parse_args()

    local_app = create_app(initial_circuit=args.example, host=args.host, port=args.port, debug=args.debug)
    print(f"\n🚀 Launching Quantum Circuit Studio at http://{args.host}:{args.port}")
    print(f"   Ideal Statevector Previews + Local Qiskit Aer Simulation active\n")
    local_app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
