# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Canonical domain models for Quantum Circuit Studio."""

from __future__ import annotations

import copy
import hashlib
import json
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Set, Union


@dataclass
class Operation:
    """An individual quantum gate, measurement, reset or barrier placed on the circuit."""

    id: str
    gate_id: str
    targets: List[int] = field(default_factory=list)
    controls: List[int] = field(default_factory=list)
    control_states: Optional[str] = None  # e.g. "10" for 2 controls
    clbits: List[int] = field(default_factory=list)
    params: List[Union[float, str]] = field(default_factory=list)
    slot: int = 0
    label: Optional[str] = None
    condition: Optional[Dict[str, Any]] = None

    @classmethod
    def create(
        cls,
        gate_id: str,
        targets: List[int],
        controls: Optional[List[int]] = None,
        control_states: Optional[str] = None,
        clbits: Optional[List[int]] = None,
        params: Optional[List[Union[float, str]]] = None,
        slot: int = 0,
        label: Optional[str] = None,
        condition: Optional[Dict[str, Any]] = None,
        op_id: Optional[str] = None,
    ) -> Operation:
        """Create a new Operation with a stable UUID."""
        return cls(
            id=op_id or uuid.uuid4().hex,
            gate_id=gate_id.lower(),
            targets=list(targets),
            controls=list(controls) if controls is not None else [],
            control_states=control_states,
            clbits=list(clbits) if clbits is not None else [],
            params=list(params) if params is not None else [],
            slot=slot,
            label=label,
            condition=condition,
        )

    def all_qubits(self) -> Set[int]:
        """Return all distinct qubit indices directly acted upon by this operation."""
        return set(self.targets) | set(self.controls)

    def spanned_qubits(self) -> Set[int]:
        """Return the range of qubit wires between min and max involved qubits (inclusive)."""
        qubits = self.all_qubits()
        if not qubits:
            return set()
        min_q = min(qubits)
        max_q = max(qubits)
        return set(range(min_q, max_q + 1))

    def to_dict(self) -> Dict[str, Any]:
        """Convert operation to JSON-serializable dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Operation:
        """Construct operation from dictionary."""
        return cls(
            id=data.get("id", uuid.uuid4().hex),
            gate_id=data.get("gate_id", "").lower(),
            targets=list(data.get("targets", [])),
            controls=list(data.get("controls", [])),
            control_states=data.get("control_states"),
            clbits=list(data.get("clbits", [])),
            params=list(data.get("params", [])),
            slot=int(data.get("slot", 0)),
            label=data.get("label"),
            condition=data.get("condition"),
        )


@dataclass
class CircuitDocument:
    """Authoritative canonical circuit document representation."""

    schema_version: int = 1
    name: str = "Untitled Circuit"
    num_qubits: int = 2
    num_clbits: int = 2
    operations: List[Operation] = field(default_factory=list)
    alignment: str = "left"  # "left", "freeform", "layers"
    metadata: Dict[str, Any] = field(default_factory=dict)

    def clone(self) -> CircuitDocument:
        """Create a deep copy of this document."""
        return copy.deepcopy(self)

    def find_operation_by_id(self, op_id: str) -> Optional[Operation]:
        """Find an operation by its unique ID."""
        for op in self.operations:
            if op.id == op_id:
                return op
        return None

    def get_max_slot(self) -> int:
        """Return the highest slot index currently occupied, or 0."""
        if not self.operations:
            return 0
        return max(op.slot for op in self.operations)

    def get_slot_operations(self, slot: int) -> List[Operation]:
        """Return all operations positioned in a given time slot."""
        return [op for op in self.operations if op.slot == slot]

    def get_qubit_operations(self, qubit: int) -> List[Operation]:
        """Return all operations involving the specified qubit, ordered by slot."""
        return sorted(
            [op for op in self.operations if qubit in op.all_qubits()],
            key=lambda op: op.slot,
        )

    def occupied_qubits_at_slot(
        self, slot: int, exclude_op_id: Optional[str] = None
    ) -> Set[int]:
        """Return all qubit indices occupied by operations at the given slot."""
        occupied: Set[int] = set()
        for op in self.operations:
            if exclude_op_id and op.id == exclude_op_id:
                continue
            if op.slot == slot:
                occupied.update(op.all_qubits())
        return occupied

    def compute_circuit_hash(self) -> str:
        """Compute deterministic SHA256 hash of the circuit topology."""
        raw = {
            "num_qubits": self.num_qubits,
            "num_clbits": self.num_clbits,
            "alignment": self.alignment,
            "operations": [
                {
                    "gate_id": op.gate_id,
                    "targets": op.targets,
                    "controls": op.controls,
                    "control_states": op.control_states,
                    "clbits": op.clbits,
                    "params": [str(p) for p in op.params],
                    "slot": op.slot,
                }
                for op in sorted(self.operations, key=lambda x: (x.slot, x.targets, x.controls))
            ],
        }
        encoded = json.dumps(raw, sort_keys=True).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        """Serialize document to JSON-compatible dictionary."""
        return {
            "schema_version": self.schema_version,
            "name": self.name,
            "num_qubits": self.num_qubits,
            "num_clbits": self.num_clbits,
            "operations": [op.to_dict() for op in self.operations],
            "alignment": self.alignment,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CircuitDocument:
        """Deserialize document from dictionary."""
        ops = [Operation.from_dict(o) for o in data.get("operations", [])]
        return cls(
            schema_version=data.get("schema_version", 1),
            name=data.get("name", "Untitled Circuit"),
            num_qubits=int(data.get("num_qubits", 2)),
            num_clbits=int(data.get("num_clbits", 2)),
            operations=ops,
            alignment=data.get("alignment", "left"),
            metadata=dict(data.get("metadata", {})),
        )
