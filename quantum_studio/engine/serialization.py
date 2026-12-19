"""Persistence and export serializers for circuits and simulation datasets."""

from __future__ import annotations

import csv
import io
import json
from typing import Any, Dict, List, Optional

from quantum_studio.domain.models import CircuitDocument


def export_project_json(doc: CircuitDocument) -> str:
    """Serialize full project document with metadata to pretty JSON."""
    payload = {
        "app": "Quantum Circuit Studio",
        "schema_version": 1,
        "circuit": doc.to_dict(),
    }
    return json.dumps(payload, indent=2)


def import_project_json(json_str: str) -> CircuitDocument:
    """Parse and validate saved project JSON."""
    data = json.loads(json_str)
    if "circuit" in data:
        return CircuitDocument.from_dict(data["circuit"])
    # Direct document payload
    return CircuitDocument.from_dict(data)


def export_probabilities_csv(probabilities: Dict[str, float]) -> str:
    """Export probability distribution to CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["basis_state", "probability", "percent"])
    for basis, prob in sorted(probabilities.items()):
        writer.writerow([basis, f"{prob:.6f}", f"{prob * 100:.2f}%"])
    return output.getvalue()


def export_counts_csv(counts: Dict[str, int], total_shots: int) -> str:
    """Export Aer execution counts to CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["basis_state", "shots", "fraction", "percent"])
    for basis, count in sorted(counts.items()):
        frac = count / total_shots if total_shots > 0 else 0.0
        writer.writerow([basis, count, f"{frac:.6f}", f"{frac * 100:.2f}%"])
    return output.getvalue()
