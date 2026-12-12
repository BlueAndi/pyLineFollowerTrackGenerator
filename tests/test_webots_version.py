"""Verify generated worlds target the supported Webots release."""

import importlib.util
import os
from email.message import Message
from pathlib import Path
import subprocess
import sys

import pytest

from pyLineFollowerTrackGenerator.base.code_format import CodeFormat
from pyLineFollowerTrackGenerator.nodes.ContactProperties import ContactProperties
from pyLineFollowerTrackGenerator.nodes.ImmersionProperties import ImmersionProperties
from pyLineFollowerTrackGenerator.nodes.LinearMotor import LinearMotor
from pyLineFollowerTrackGenerator.nodes.RotationalMotor import RotationalMotor
from pyLineFollowerTrackGenerator.version import init_from_metadata, init_from_toml


@pytest.mark.parametrize("command", ["simple", "etrack", "grid"])
def test_generated_world_targets_r2027a(tmp_path, command):
    world = tmp_path / f"{command}.wbt"
    args = [
        sys.executable, "-m", "pyLineFollowerTrackGenerator", command,
        str(world), "-is", "256", "-mg", "cardboard", "-mr", "rubber",
    ]
    if command == "grid":
        args.append(str(Path(__file__).resolve().parents[1] / "examples" / "grid" / "grid_points.json"))

    subprocess.run(args, check=True, env={**os.environ, "MPLBACKEND": "Agg"})

    text = world.read_text(encoding="utf-8")
    assert text.startswith("#VRML_SIM R2027a utf8\n")
    assert text.count("EXTERNPROTO ") == 3
    assert text.count("webots/R2027a/projects/objects/") == 3
    assert text.count("webots/R2027a/projects/default/worlds/sounds/") == 3
    assert "webots/R2025a/" not in text
    assert world.with_suffix(".png").is_file()


def test_generated_contact_properties_preserve_multifloat_defaults():
    text = ContactProperties().export(CodeFormat())
    assert "coulombFriction [ 1 ]" in text
    assert "forceDependentSlip [ 0 ]" in text


@pytest.mark.parametrize(("node_type", "field"), [
    (ImmersionProperties, 'referenceArea "immersed area"'),
    (LinearMotor, 'name "linear motor"'),
    (RotationalMotor, 'name "rotational motor"'),
])
def test_generated_nodes_preserve_string_defaults(node_type, field):
    assert field in node_type().export(CodeFormat())


def test_node_generator_handles_single_multifloat_values():
    script = Path(__file__).resolve().parents[1] / "scripts" / "generate.py"
    module_spec = importlib.util.spec_from_file_location("node_generator", script)
    generator = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(generator)
    assert generator.get_fields_from_code("  MFFloat coulombFriction 1 # default") == [
        ("MFFloat", "coulombFriction", "[ 1 ]")
    ]


def test_installed_metadata_with_combined_author_email(monkeypatch):
    metadata = Message()
    metadata["Version"] = "1.0"
    metadata["Author-email"] = "Example Author <author@example.com>"
    metadata["Project-URL"] = "documentation, https://example.com/docs"
    metadata["Project-URL"] = "repository, https://example.com/repo"
    metadata["License-Expression"] = "MIT"
    monkeypatch.setattr("pyLineFollowerTrackGenerator.version.meta.metadata", lambda _: metadata)
    assert init_from_metadata() == (
        "1.0", "Example Author", "author@example.com", "https://example.com/repo", "MIT"
    )


def test_source_metadata_uses_license_expression():
    assert init_from_toml()[-1] == "MIT"
