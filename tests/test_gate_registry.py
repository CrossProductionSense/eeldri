"""Unit tests for gate definitions and angle arithmetic parser."""

import math
import pytest

from quantum_studio.domain.gate_registry import (
    GATE_DEFINITIONS,
    format_angle,
    get_gate_definition,
    parse_angle_expr,
)


def test_registry_contains_required_gates():
    expected_gates = [
        "h", "x", "y", "z", "s", "sdg", "t", "tdg", "sx", "sxdg", "id",
        "p", "rx", "ry", "rz", "u",
        "cx", "cy", "cz", "ch", "cp", "crx", "cry", "crz", "swap", "iswap",
        "rxx", "ryy", "rzz", "ecr", "ccx", "cswap",
        "measure", "reset", "barrier",
    ]
    for gid in expected_gates:
        gdef = get_gate_definition(gid)
        assert gdef is not None, f"Expected gate '{gid}' missing from registry."
        assert gdef.id == gid


def test_angle_parser_numeric():
    assert parse_angle_expr(0) == 0.0
    assert parse_angle_expr("0") == 0.0
    assert parse_angle_expr(1.57) == 1.57
    assert parse_angle_expr("-2.5") == -2.5


def test_angle_parser_symbolic_pi():
    assert math.isclose(parse_angle_expr("pi"), math.pi)
    assert math.isclose(parse_angle_expr("π"), math.pi)
    assert math.isclose(parse_angle_expr("-pi"), -math.pi)
    assert math.isclose(parse_angle_expr("pi/2"), math.pi / 2)
    assert math.isclose(parse_angle_expr("π/2"), math.pi / 2)
    assert math.isclose(parse_angle_expr("-pi/4"), -math.pi / 4)
    assert math.isclose(parse_angle_expr("3*pi/4"), 3 * math.pi / 4)
    assert math.isclose(parse_angle_expr("3pi/2"), 3 * math.pi / 2)
    assert math.isclose(parse_angle_expr("2*pi"), 2 * math.pi)


def test_angle_parser_errors():
    with pytest.raises(ValueError):
        parse_angle_expr("import os; os.system('echo bad')")
    with pytest.raises(ValueError):
        parse_angle_expr("eval('bad')")
    with pytest.raises(ZeroDivisionError):
        parse_angle_expr("pi/0")


def test_format_angle():
    assert format_angle(0.0) == "0"
    assert format_angle(math.pi) == "π"
    assert format_angle(-math.pi) == "-π"
    assert format_angle(math.pi / 2) == "π/2"
    assert format_angle(-math.pi / 4) == "-π/4"
    assert format_angle(3 * math.pi / 4) == "3π/4"
    assert format_angle(2 * math.pi) == "2π"
