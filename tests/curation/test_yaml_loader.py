"""The registry's YAML loader: the pure-Python strict loader decides every
parse, duplicate keys fail, identical content is parsed once, and cached
parses never leak one caller's edits into another's."""

from __future__ import annotations

import uuid
from unittest import mock

import pytest
import yaml

from curation.registry import loaders, steps

DUPLICATE = "a: 1\nb: 2\na: 3\n"


def test_strict_load_rejects_duplicate_key() -> None:
    with pytest.raises(yaml.constructor.ConstructorError, match="duplicate key 'a'"):
        loaders.load_yaml(DUPLICATE)


def test_non_strict_load_keeps_last_duplicate_like_safe_load() -> None:
    assert loaders.load_yaml(DUPLICATE, strict=False) == yaml.safe_load(DUPLICATE)


def test_a_tab_after_a_key_is_refused_in_playbook_metadata() -> None:
    # libyaml accepts this; the pure-Python loader the registry uses does not.
    text = "---\ntrigger:\tPlanning.\nsteps: []\n---\n# P\n"
    with pytest.raises(ValueError, match="cannot start any token"):
        steps.parse_playbook("p", "p.md", text)


def test_identical_content_is_parsed_once() -> None:
    text = f"parsed-once-probe-{uuid.uuid4().hex}:\n  items: [1, 2]\n"
    with mock.patch.object(loaders.yaml, "load", wraps=yaml.load) as load:
        first = loaders.load_yaml(text)
        second = loaders.load_yaml(text)
    assert first == second
    assert list(first.values()) == [{"items": [1, 2]}]
    assert load.call_count == 1


def test_cached_parse_is_copied_per_caller() -> None:
    text = "k:\n  items: [1, 2]\n"
    first = loaders.load_yaml(text)
    first["k"]["items"].append(3)
    assert loaders.load_yaml(text) == {"k": {"items": [1, 2]}}
