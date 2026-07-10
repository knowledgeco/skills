#!/usr/bin/env python3
"""Validate Airworthiness control files and resolve execution envelopes.

The tool is deliberately read-only: it parses local YAML/JSON, validates against
the repository's bundled schemas, performs cross-field semantic checks, and
optionally prints an effective execution envelope. It never fetches schemas or
rewrites operator-authored files.
"""

from __future__ import annotations

import argparse
import copy
import fnmatch
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

try:
    import yaml
    from jsonschema import Draft202012Validator
    from jsonschema.exceptions import SchemaError
except ImportError as exc:  # pragma: no cover - exercised by CLI before dependencies install
    print(
        "Missing validator dependency: "
        f"{exc.name}. Install with `python3 -m pip install -r requirements.txt`.",
        file=sys.stderr,
    )
    raise SystemExit(2) from exc


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
SUPPORTED_SUFFIXES = {".json", ".yaml", ".yml"}
SKIPPED_DIRS = {".git", ".venv", "__pycache__"}

SCHEMA_BY_KIND = {
    "execution-envelope": "execution-envelope.schema.json",
    "delegated-child-contract": "execution-envelope.schema.json",
    "surface-constitution": "surface-constitution.schema.json",
    "surface-genealogy": "surface-genealogy.schema.json",
    "state-manifest": "state-manifest.schema.json",
    "voice-constitution": "voice-constitution.schema.json",
    "surface-audit": "surface-audit.schema.json",
}

CONTROL_FAMILIES = ("autonomy", "fidelity", "granularity", "deviation", "evidence")
ZONE_DIMENSIONS = {"path", "component", "workflow", "domain"}
REQUIRED_CHILD_RETURN = {
    "changed_artifacts",
    "verification_evidence",
    "deviations",
    "unresolved_assumptions",
    "confidence",
}
REQUIRED_CHILD_NONNEGOTIABLES = {
    "fidelity.product_behavior",
    "fidelity.public_api",
    "deviation.data_loss",
}
BUILTIN_CONVERGENCE_TESTS = {
    "logo-swap",
    "monochrome",
    "thumbnail",
    "component-library-residue",
    "mobile-mutation",
    "copy-substitution",
    "state",
    "exception",
    "distinctiveness-budget",
}


class DuplicateKeyError(ValueError):
    """Raised when YAML or JSON contains a duplicate mapping key."""


class UniqueKeyLoader(yaml.SafeLoader):
    """PyYAML loader that rejects keys which would otherwise be overwritten."""


def _construct_unique_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False) -> dict[str, Any]:
    loader.flatten_mapping(node)
    result: dict[str, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise DuplicateKeyError(f"duplicate key {key!r} at line {key_node.start_mark.line + 1}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_unique_mapping,
)


def _construct_unique_json(pairs: Sequence[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate key {key!r}")
        result[key] = value
    return result


@dataclass(frozen=True)
class Issue:
    path: str
    message: str
    source: str = "semantic"


@dataclass
class ValidationResult:
    path: Path
    kind: str | None
    data: Any = None
    issues: list[Issue] | None = None
    skipped: bool = False

    @property
    def passed(self) -> bool:
        return not self.skipped and not self.issues


def parse_control_file(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text, object_pairs_hook=_construct_unique_json)
    return yaml.load(text, Loader=UniqueKeyLoader)


def load_schemas() -> dict[str, Mapping[str, Any]]:
    schemas: dict[str, Mapping[str, Any]] = {}
    for filename in sorted(set(SCHEMA_BY_KIND.values())):
        path = SCHEMA_DIR / filename
        if not path.is_file():
            raise FileNotFoundError(f"required schema is missing: {path}")
        schema = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_construct_unique_json)
        Draft202012Validator.check_schema(schema)
        schemas[filename] = schema
    return schemas


def discover_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    if not target.is_dir():
        raise FileNotFoundError(f"path does not exist: {target}")
    files: list[Path] = []
    for path in target.rglob("*"):
        if any(part in SKIPPED_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES:
            files.append(path)
    return sorted(files)


def json_path(parts: Iterable[Any]) -> str:
    value = "$"
    for part in parts:
        if isinstance(part, int):
            value += f"[{part}]"
        elif isinstance(part, str) and part.replace("_", "a").replace("-", "a").isalnum():
            value += f".{part}"
        else:
            value += f"[{json.dumps(part)}]"
    return value


def _schema_for_document(data: Any, schema: Mapping[str, Any]) -> Mapping[str, Any]:
    if not isinstance(data, Mapping) or schema.get("$id") != "https://knowledgeco.github.io/skills/schemas/execution-envelope.schema.json":
        return schema
    definition = {
        "execution-envelope": "executionEnvelope",
        "delegated-child-contract": "delegatedChildContract",
    }.get(data.get("kind"))
    if definition is None:
        return schema
    return {
        "$schema": schema["$schema"],
        "$ref": f"#/$defs/{definition}",
        "$defs": schema["$defs"],
    }


def _leaf_validation_errors(error: Any) -> list[Any]:
    if not error.context:
        return [error]
    leaves = [leaf for child in error.context for leaf in _leaf_validation_errors(child)]
    deepest = max(len(leaf.absolute_path) for leaf in leaves)
    return [leaf for leaf in leaves if len(leaf.absolute_path) == deepest]


def schema_issues(data: Any, schema: Mapping[str, Any]) -> list[Issue]:
    validator = Draft202012Validator(_schema_for_document(data, schema))
    leaves = [leaf for error in validator.iter_errors(data) for leaf in _leaf_validation_errors(error)]
    issues = [Issue(json_path(error.absolute_path), error.message, "schema") for error in leaves]
    return sorted(set(issues), key=lambda issue: (issue.path, issue.message))


def _walk_objects(value: Any, path: tuple[Any, ...] = ()) -> Iterable[tuple[tuple[Any, ...], Mapping[str, Any]]]:
    if isinstance(value, Mapping):
        yield path, value
        for key, child in value.items():
            yield from _walk_objects(child, path + (key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk_objects(child, path + (index,))


def operator_ownership_issues(data: Any) -> list[Issue]:
    issues: list[Issue] = []
    for path, obj in _walk_objects(data):
        status = obj.get("status")
        if status in {"decided", "approved", "selected"}:
            decided_by = obj.get("decided_by")
            if decided_by != "operator":
                issues.append(
                    Issue(
                        json_path(path + ("decided_by",)),
                        f"status {status!r} requires explicit decided_by: operator",
                    )
                )
    return issues


def _flatten_controls(value: Mapping[str, Any], prefix: str = "") -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, child in value.items():
        path = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(child, Mapping):
            result.update(_flatten_controls(child, path))
        else:
            result[path] = child
    return result


def _strictness_tables(schema: Mapping[str, Any]) -> Mapping[str, Any]:
    metadata = schema.get("x-knowledgeco-strictness", {})
    if not isinstance(metadata, Mapping):
        return {}
    tables = metadata.get("ordered_low_to_high", metadata)
    return tables if isinstance(tables, Mapping) else {}


def _profile_defaults(schema: Mapping[str, Any]) -> Mapping[str, Any]:
    profiles = schema.get("x-knowledgeco-profile-defaults", {})
    return profiles if isinstance(profiles, Mapping) else {}


def _table_for_path(tables: Mapping[str, Any], path: str) -> Sequence[Any] | None:
    if path in tables and isinstance(tables[path], list):
        return tables[path]
    suffix = path.rsplit(".", 1)[-1]
    candidates: list[tuple[int, Sequence[Any]]] = []
    for pattern, table in tables.items():
        if not isinstance(pattern, str) or not isinstance(table, list):
            continue
        if fnmatch.fnmatchcase(path, pattern) or pattern.endswith(f".{suffix}"):
            candidates.append((len(pattern), table))
    if not candidates:
        return None
    return max(candidates, key=lambda item: item[0])[1]


def _rank_value(table: Sequence[Any] | None, value: Any) -> int | None:
    if table is None or isinstance(value, (list, dict)):
        return None
    for index, entry in enumerate(table):
        aliases = entry if isinstance(entry, list) else [entry]
        if value in aliases:
            return index
    return None


def _table_for_comparison(tables: Mapping[str, Any], path: str, left: Any, right: Any) -> Sequence[Any] | None:
    direct = _table_for_path(tables, path)
    if _rank_value(direct, left) is not None and _rank_value(direct, right) is not None:
        return direct
    candidates: list[Sequence[Any]] = []
    for table in tables.values():
        if not isinstance(table, list):
            continue
        if _rank_value(table, left) is not None and _rank_value(table, right) is not None:
            candidates.append(table)
    if not candidates:
        return None
    rank_pairs = {(_rank_value(table, left), _rank_value(table, right)) for table in candidates}
    return candidates[0] if len(rank_pairs) == 1 else None


def _stable_union(left: Any, right: Any) -> list[Any]:
    left_values = left if isinstance(left, list) else ([] if left is None else [left])
    right_values = right if isinstance(right, list) else ([] if right is None else [right])
    result: list[Any] = []
    for value in [*left_values, *right_values]:
        if value not in result:
            result.append(copy.deepcopy(value))
    return result


def _deep_replace(base: Mapping[str, Any], overlay: Mapping[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(dict(base))
    for key, value in overlay.items():
        if isinstance(value, Mapping) and isinstance(result.get(key), Mapping):
            result[key] = _deep_replace(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def _strict_merge(
    base: Mapping[str, Any],
    overlay: Mapping[str, Any],
    tables: Mapping[str, Any],
    prefix: str = "",
) -> tuple[dict[str, Any], list[Issue]]:
    result = copy.deepcopy(dict(base))
    issues: list[Issue] = []
    for key, value in overlay.items():
        path = f"{prefix}.{key}" if prefix else str(key)
        if key not in result:
            result[key] = copy.deepcopy(value)
            continue
        current = result[key]
        if isinstance(current, Mapping) and isinstance(value, Mapping):
            merged, nested = _strict_merge(current, value, tables, path)
            result[key] = merged
            issues.extend(nested)
            continue
        if current == value:
            continue
        if path == "escalate_on" or path.startswith("evidence."):
            result[key] = _stable_union(current, value)
            continue
        table = _table_for_path(tables, path)
        current_rank = _rank_value(table, current)
        incoming_rank = _rank_value(table, value)
        if current_rank is None or incoming_rank is None:
            issues.append(Issue(json_path(path.split(".")), f"incomparable constraints {current!r} and {value!r}"))
            continue
        if incoming_rank > current_rank:
            result[key] = copy.deepcopy(value)
        elif incoming_rank == current_rank and isinstance(current, str) and isinstance(value, str):
            result[key] = min(current, value)
    return result, issues


def _normalize_match_token(value: str, dimension: str) -> str:
    if not value or "\x00" in value:
        raise ValueError(f"{dimension} match value must be non-empty and contain no NUL")
    if dimension == "path":
        normalized = value.replace("\\", "/")
        if normalized.startswith("./"):
            normalized = normalized[2:]
        if normalized.startswith("/") or _has_drive_prefix(normalized):
            raise ValueError("path match values must be repository-root-relative")
        segments = normalized.split("/")
        if any(segment in {"", ".."} for segment in segments):
            raise ValueError("path match values may not contain empty or '..' segments")
        return normalized
    if "/" in value or "\\" in value:
        raise ValueError(f"{dimension} labels may not contain path separators")
    if value != value.lower():
        raise ValueError(f"{dimension} labels and patterns must be lowercase canonical strings")
    return value


def _has_drive_prefix(value: str) -> bool:
    return len(value) >= 3 and value[0].isalpha() and value[1:3] == ":/"


def _segment_glob_match(value: str, pattern: str) -> bool:
    cache: dict[tuple[int, int], bool] = {}

    def matches(pattern_index: int, value_index: int) -> bool:
        key = (pattern_index, value_index)
        if key in cache:
            return cache[key]
        if pattern_index == len(pattern):
            result = value_index == len(value)
        elif pattern[pattern_index] == "*":
            result = matches(pattern_index + 1, value_index) or (
                value_index < len(value) and matches(pattern_index, value_index + 1)
            )
        elif value_index == len(value):
            result = False
        elif pattern[pattern_index] == "?" or pattern[pattern_index] == value[value_index]:
            result = matches(pattern_index + 1, value_index + 1)
        else:
            result = False
        cache[key] = result
        return result

    return matches(0, 0)


def _anchored_segment_glob(value: str, pattern: str) -> bool:
    value_segments = value.split("/")
    pattern_segments = pattern.split("/")

    def matches(pattern_index: int, value_index: int) -> bool:
        if pattern_index == len(pattern_segments):
            return value_index == len(value_segments)
        segment = pattern_segments[pattern_index]
        if segment == "**":
            return matches(pattern_index + 1, value_index) or (
                value_index < len(value_segments) and matches(pattern_index, value_index + 1)
            )
        return (
            value_index < len(value_segments)
            and _segment_glob_match(value_segments[value_index], segment)
            and matches(pattern_index + 1, value_index + 1)
        )

    return matches(0, 0)


def _pattern_match(value: str, pattern: str, dimension: str = "path") -> bool:
    try:
        normalized = _normalize_match_token(value, dimension)
        normalized_pattern = _normalize_match_token(pattern, dimension)
    except ValueError:
        return False
    return _anchored_segment_glob(normalized, normalized_pattern)


def zone_matches(match: Any, context: Mapping[str, str | None]) -> bool:
    if isinstance(match, str):
        target = context.get("path")
        return bool(target and _pattern_match(target, match, "path"))
    if not isinstance(match, Mapping) or not match:
        return False
    for dimension, patterns in match.items():
        actual = context.get(str(dimension))
        if actual is None:
            return False
        allowed = patterns if isinstance(patterns, list) else [patterns]
        if not any(isinstance(pattern, str) and _pattern_match(actual, pattern, str(dimension)) for pattern in allowed):
            return False
    return True


def zone_match_issues(match: Any, base_path: str) -> list[Issue]:
    issues: list[Issue] = []
    dimensions = {"path": match} if isinstance(match, str) else match
    if not isinstance(dimensions, Mapping):
        return [Issue(base_path, "zone match must be a path pattern or match object")]
    for dimension, raw_patterns in dimensions.items():
        dimension = str(dimension)
        if dimension not in ZONE_DIMENSIONS:
            issues.append(Issue(f"{base_path}.{dimension}", "unsupported match dimension without a repository matcher"))
            continue
        patterns = raw_patterns if isinstance(raw_patterns, list) else [raw_patterns]
        for index, pattern in enumerate(patterns):
            path = f"{base_path}.{dimension}" + (f"[{index}]" if isinstance(raw_patterns, list) else "")
            if not isinstance(pattern, str):
                issues.append(Issue(path, "match pattern must be a string"))
                continue
            try:
                _normalize_match_token(pattern, dimension)
            except ValueError as exc:
                issues.append(Issue(path, str(exc)))
    return issues


def _contains_glob(pattern: str) -> bool:
    return "*" in pattern or "?" in pattern


def _glob_patterns_may_overlap(left: str, right: str, dimension: str) -> bool:
    try:
        left = _normalize_match_token(left, dimension)
        right = _normalize_match_token(right, dimension)
    except ValueError:
        return True
    if not _contains_glob(left):
        return _pattern_match(left, right, dimension)
    if not _contains_glob(right):
        return _pattern_match(right, left, dimension)

    left_segments = left.split("/")
    right_segments = right.split("/")
    for left_segment, right_segment in zip(left_segments, right_segments):
        if left_segment == "**" or right_segment == "**":
            return True
        left_glob = _contains_glob(left_segment)
        right_glob = _contains_glob(right_segment)
        if not left_glob and not right_glob and left_segment != right_segment:
            return False
        if not left_glob and right_glob and not _segment_glob_match(left_segment, right_segment):
            return False
        if left_glob and not right_glob and not _segment_glob_match(right_segment, left_segment):
            return False
        if left_glob and right_glob:
            return True
    if len(left_segments) == len(right_segments):
        return True
    longer = left_segments if len(left_segments) > len(right_segments) else right_segments
    return all(segment == "**" for segment in longer[min(len(left_segments), len(right_segments)):])


def _selector_dimensions(match: Any) -> Mapping[str, list[str]]:
    source = {"path": match} if isinstance(match, str) else match
    if not isinstance(source, Mapping):
        return {}
    result: dict[str, list[str]] = {}
    for dimension, raw_patterns in source.items():
        patterns = raw_patterns if isinstance(raw_patterns, list) else [raw_patterns]
        result[str(dimension)] = [pattern for pattern in patterns if isinstance(pattern, str)]
    return result


def zone_selectors_may_overlap(left: Any, right: Any) -> bool:
    left_dimensions = _selector_dimensions(left)
    right_dimensions = _selector_dimensions(right)
    for dimension in set(left_dimensions) & set(right_dimensions):
        if dimension not in ZONE_DIMENSIONS:
            return True
        if not any(
            _glob_patterns_may_overlap(left_pattern, right_pattern, dimension)
            for left_pattern in left_dimensions[dimension]
            for right_pattern in right_dimensions[dimension]
        ):
            return False
    return True


def _record_provenance(
    provenance: dict[str, list[dict[str, Any]]],
    controls: Mapping[str, Any],
    source: str,
    effect: str,
) -> None:
    for path, value in _flatten_controls(controls).items():
        provenance.setdefault(path, []).append(
            {"source": source, "value": copy.deepcopy(value), "effect": effect}
        )


def _render_provenance(
    effective: Mapping[str, Any],
    provenance: Mapping[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    flat_effective = _flatten_controls(effective)
    return {
        path: {
            "effective": copy.deepcopy(flat_effective.get(path)),
            "sources": copy.deepcopy(sources),
        }
        for path, sources in sorted(provenance.items())
    }


def _machine_override_issues(
    defaults: Mapping[str, Any],
    explicit: Mapping[str, Any],
    tables: Mapping[str, Any],
) -> list[Issue]:
    issues: list[Issue] = []
    default_flat = _flatten_controls(defaults)
    explicit_flat = _flatten_controls(explicit)
    for path, value in explicit_flat.items():
        if path not in default_flat or value == default_flat[path]:
            continue
        if path == "escalate_on" or path.startswith("evidence."):
            continue
        table = _table_for_comparison(tables, path, default_flat[path], value)
        default_rank = _rank_value(table, default_flat[path])
        explicit_rank = _rank_value(table, value)
        if default_rank is None or explicit_rank is None:
            issues.append(Issue(json_path(path.split(".")), f"incomparable machine/parent override {value!r} against profile value {default_flat[path]!r}"))
        elif explicit_rank < default_rank:
            issues.append(Issue(json_path(path.split(".")), "machine/parent authority may tighten this profile value but may not loosen it"))
    return issues


def resolve_execution_envelope(
    data: Mapping[str, Any],
    schema: Mapping[str, Any],
    context: Mapping[str, str | None] | None = None,
) -> tuple[dict[str, Any], list[Issue]]:
    """Expand a profile, apply explicit overrides, and monotonically merge zones."""

    if data.get("kind") != "execution-envelope":
        return {}, [Issue("$.kind", "effective resolution requires kind: execution-envelope")]
    profile = data.get("profile")
    defaults = _profile_defaults(schema)
    custom_profile_issues = _custom_profile_completeness_issues(data, schema)
    if custom_profile_issues:
        return {}, custom_profile_issues
    if profile in defaults:
        effective = copy.deepcopy(defaults[profile])
        provenance: dict[str, list[dict[str, Any]]] = {}
        _record_provenance(provenance, effective, f"profile:{profile}", "base")
    elif isinstance(profile, str) and profile.startswith("x-") and all(
        field in data for field in (*CONTROL_FAMILIES, "escalate_on")
    ):
        effective = {}
        provenance = {}
    else:
        return {}, [Issue("$.profile", f"profile {profile!r} has no bundled defaults; an x-* profile must declare every control family and escalate_on")]
    explicit = {key: data[key] for key in CONTROL_FAMILIES if key in data}
    if "escalate_on" in data:
        explicit["escalate_on"] = data["escalate_on"]
    tables = _strictness_tables(schema)
    issues: list[Issue] = []
    authority_origin = data.get("authority", {}).get("origin") if isinstance(data.get("authority"), Mapping) else None
    if authority_origin in {"machine", "parent"} and profile in defaults:
        issues.extend(_machine_override_issues(defaults[profile], explicit, tables))
        effective, root_merge_issues = _strict_merge(effective, explicit, tables)
        issues.extend(root_merge_issues)
        _record_provenance(provenance, explicit, f"root:{authority_origin}", "monotonic-constraint")
    else:
        effective = _deep_replace(effective, explicit)
        _record_provenance(provenance, explicit, f"root:{authority_origin or 'unknown'}", "override")

    applied_zones: list[str] = []
    context = context or {}
    normalized_context: dict[str, str | None] = dict(context)
    for dimension, value in context.items():
        if value is None:
            continue
        try:
            normalized_context[dimension] = _normalize_match_token(value, dimension)
        except ValueError as exc:
            issues.append(Issue(f"$.context.{dimension}", str(exc)))
    if issues:
        # Root constraint issues retain a safely merged effective result for
        # diagnostics. Invalid task context cannot be resolved at all.
        if any(issue.path.startswith("$.context") for issue in issues):
            return {}, issues
    for index, zone in enumerate(data.get("zones", [])):
        match = zone.get("match")
        declared_match_issues = zone_match_issues(match, f"$.zones[{index}].match")
        if declared_match_issues:
            issues.extend(declared_match_issues)
            continue
        if not zone_matches(match, normalized_context):
            continue
        overlay = {key: zone[key] for key in (*CONTROL_FAMILIES, "escalate_on") if key in zone}
        effective, zone_issues = _strict_merge(effective, overlay, tables)
        for issue in zone_issues:
            issues.append(Issue(f"$.zones[{index}]{issue.path[1:]}", issue.message))
        zone_name = str(zone.get("name", f"zone-{index}"))
        applied_zones.append(zone_name)
        _record_provenance(provenance, overlay, f"zone:{zone_name}", "monotonic-constraint")

    return {
        "kind": "effective-execution-envelope",
        "version": 1,
        "profile": profile,
        "authority": copy.deepcopy(data.get("authority")),
        "context": {key: value for key, value in normalized_context.items() if value is not None},
        "applied_zones": applied_zones,
        "controls": effective,
        "provenance": _render_provenance(effective, provenance),
    }, issues


def _known_control_paths(schema: Mapping[str, Any]) -> set[str]:
    paths: set[str] = set()
    for profile in _profile_defaults(schema).values():
        if isinstance(profile, Mapping):
            paths.update(path for path in _flatten_controls(profile) if path != "escalate_on")
    return paths


def _custom_profile_completeness_issues(
    data: Mapping[str, Any],
    schema: Mapping[str, Any],
) -> list[Issue]:
    profile = data.get("profile")
    if not isinstance(profile, str) or not profile.startswith("x-"):
        return []
    explicit = {key: data[key] for key in CONTROL_FAMILIES if key in data}
    actual_paths = set(_flatten_controls(explicit))
    missing_paths = sorted(_known_control_paths(schema) - actual_paths)
    issues = [
        Issue(
            "$.profile",
            f"custom profile {profile!r} must declare every control family and portable control; missing {path!r}",
        )
        for path in missing_paths
    ]
    if "escalate_on" not in data:
        issues.append(
            Issue(
                "$.profile",
                f"custom profile {profile!r} must declare every control family, portable control, and escalate_on",
            )
        )
    return issues


def _canonical_constraint_key(key: str, schema: Mapping[str, Any]) -> str:
    known = _known_control_paths(schema)
    if key in known or key.startswith("x-"):
        return key
    if "." in key:
        return key
    matches = sorted(path for path in known if path.endswith(f".{key}"))
    return matches[0] if len(matches) == 1 else key


def _canonical_map(
    mapping: Any,
    schema: Mapping[str, Any],
    base_path: str,
) -> tuple[dict[str, tuple[str, Any]], list[Issue]]:
    result: dict[str, tuple[str, Any]] = {}
    issues: list[Issue] = []
    if not isinstance(mapping, Mapping):
        return result, issues
    for raw_key, value in mapping.items():
        key = _canonical_constraint_key(str(raw_key), schema)
        if key in result:
            issues.append(Issue(f"{base_path}.{raw_key}", f"aliases the already declared constraint {result[key][0]!r}"))
        else:
            result[key] = (str(raw_key), value)
    return result, issues


def _parent_reference_path(source_path: Path, reference: str) -> tuple[Path | None, str | None]:
    if "\x00" in reference:
        return None, "parent envelope reference may not contain NUL"
    normalized = reference.replace("\\", "/")
    candidate = Path(normalized)
    if candidate.is_absolute() or _has_drive_prefix(normalized):
        return None, "parent envelope reference must be relative"
    if ".." in candidate.parts:
        return None, "parent envelope reference may not traverse to a parent directory"
    base = source_path.parent.resolve()
    resolved = (base / candidate).resolve()
    try:
        resolved.relative_to(base)
    except ValueError:
        return None, "parent envelope reference must stay beneath the child contract directory"
    return resolved, None


def _resolved_parent_controls(
    child: Mapping[str, Any],
    schema: Mapping[str, Any],
    source_path: Path | None,
) -> tuple[Mapping[str, Any] | None, list[Issue]]:
    parent_spec = child.get("parent_envelope")
    if not isinstance(parent_spec, Mapping):
        return None, [Issue("$.parent_envelope", "active child contract requires a verifiable local parent envelope reference")]
    if source_path is None:
        return None, [Issue("$.parent_envelope", "source path is required to verify the parent envelope")]
    reference = parent_spec.get("ref")
    if not isinstance(reference, str):
        return None, [Issue("$.parent_envelope.ref", "parent envelope ref must be a string")]
    parent_path, error = _parent_reference_path(source_path, reference)
    if error:
        return None, [Issue("$.parent_envelope.ref", error)]
    assert parent_path is not None
    if not parent_path.is_file():
        return None, [Issue("$.parent_envelope.ref", f"parent envelope does not exist: {reference}")]
    try:
        parent = parse_control_file(parent_path)
    except (OSError, ValueError, yaml.YAMLError, json.JSONDecodeError) as exc:
        return None, [Issue("$.parent_envelope.ref", f"parent envelope parse error: {exc}")]
    if not isinstance(parent, Mapping) or parent.get("kind") != "execution-envelope":
        return None, [Issue("$.parent_envelope.ref", "parent reference must resolve to kind: execution-envelope")]
    parent_schema_issues = schema_issues(parent, schema)
    if parent_schema_issues:
        return None, [Issue("$.parent_envelope.ref", f"parent envelope is invalid: {parent_schema_issues[0].path} {parent_schema_issues[0].message}")]
    parent_semantic = execution_semantic_issues(parent, schema, parent_path)
    if parent_semantic:
        return None, [Issue("$.parent_envelope.ref", f"parent envelope has semantic errors: {parent_semantic[0].path} {parent_semantic[0].message}")]
    context = parent_spec.get("context", {})
    effective, resolution_issues = resolve_execution_envelope(parent, schema, context if isinstance(context, Mapping) else {})
    if resolution_issues:
        return None, [Issue("$.parent_envelope.context", f"parent resolution failed: {resolution_issues[0].path} {resolution_issues[0].message}")]
    return effective["controls"], []


def execution_semantic_issues(
    data: Mapping[str, Any],
    schema: Mapping[str, Any],
    source_path: Path | None = None,
) -> list[Issue]:
    kind = data.get("kind")
    tables = _strictness_tables(schema)
    issues: list[Issue] = []

    if kind == "execution-envelope":
        profile = data.get("profile")
        defaults = _profile_defaults(schema)
        issues.extend(_custom_profile_completeness_issues(data, schema))
        authority_origin = data.get("authority", {}).get("origin") if isinstance(data.get("authority"), Mapping) else None
        explicit = {key: data[key] for key in CONTROL_FAMILIES if key in data}
        if "escalate_on" in data:
            explicit["escalate_on"] = data["escalate_on"]
        if profile in defaults and authority_origin in {"machine", "parent"}:
            issues.extend(_machine_override_issues(defaults[profile], explicit, tables))
            base, base_conflicts = _strict_merge(defaults[profile], explicit, tables)
            issues.extend(base_conflicts)
        elif profile in defaults:
            base = _deep_replace(defaults[profile], explicit)
        else:
            base = explicit

        zones = data.get("zones", [])
        names: dict[str, int] = {}
        for index, zone in enumerate(zones):
            name = zone.get("name")
            if isinstance(name, str):
                if name in names:
                    issues.append(Issue(f"$.zones[{index}].name", f"duplicate zone name {name!r}; first declared at zones[{names[name]}]"))
                else:
                    names[name] = index
            issues.extend(zone_match_issues(zone.get("match"), f"$.zones[{index}].match"))
            overlay = {key: zone[key] for key in (*CONTROL_FAMILIES, "escalate_on") if key in zone}
            _, base_zone_conflicts = _strict_merge(base, overlay, tables)
            for conflict in base_zone_conflicts:
                issues.append(Issue(f"$.zones[{index}]{conflict.path[1:]}", f"conflicts with effective profile/root controls: {conflict.message}"))

        for left_index, left in enumerate(zones):
            for right_index in range(left_index + 1, len(zones)):
                right = zones[right_index]
                if not zone_selectors_may_overlap(left.get("match"), right.get("match")):
                    continue
                left_controls = {key: left[key] for key in (*CONTROL_FAMILIES, "escalate_on") if key in left}
                right_controls = {key: right[key] for key in (*CONTROL_FAMILIES, "escalate_on") if key in right}
                _, conflicts = _strict_merge(left_controls, right_controls, tables)
                for conflict in conflicts:
                    issues.append(Issue(f"$.zones[{right_index}]{conflict.path[1:]}", f"potentially overlapping zones conflict with zones[{left_index}]: {conflict.message}"))

    if kind == "delegated-child-contract":
        inherited = data.get("inherited_nonnegotiables", {})
        freedom = data.get("local_freedom", {})
        tightened = data.get("tightened_constraints", {})
        inherited_map, inherited_alias_issues = _canonical_map(inherited, schema, "$.inherited_nonnegotiables")
        freedom_map, freedom_alias_issues = _canonical_map(freedom, schema, "$.local_freedom")
        tightened_map, tightened_alias_issues = _canonical_map(tightened, schema, "$.tightened_constraints")
        issues.extend(inherited_alias_issues + freedom_alias_issues + tightened_alias_issues)

        for missing in sorted(REQUIRED_CHILD_NONNEGOTIABLES - set(inherited_map)):
            issues.append(Issue("$.inherited_nonnegotiables", f"missing portable child non-negotiable {missing!r}"))

        for key in sorted(set(freedom_map) & (set(inherited_map) | set(tightened_map))):
            raw_key = freedom_map[key][0]
            issues.append(Issue(f"$.local_freedom.{raw_key}", f"local freedom may not overlap inherited or tightened constraint {key!r}"))
        for key in sorted(set(tightened_map) - set(inherited_map)):
            raw_key = tightened_map[key][0]
            issues.append(Issue(f"$.tightened_constraints.{raw_key}", "a tightened constraint must name an inherited non-negotiable"))
        for key in sorted(set(tightened_map) & set(inherited_map)):
            raw_key, child_value = tightened_map[key]
            parent_value = inherited_map[key][1]
            table = _table_for_comparison(tables, key, parent_value, child_value)
            parent_rank = _rank_value(table, parent_value)
            child_rank = _rank_value(table, child_value)
            if child_value == parent_value:
                continue
            if parent_rank is None or child_rank is None:
                issues.append(Issue(f"$.tightened_constraints.{raw_key}", f"cannot prove {child_value!r} is tighter than inherited {parent_value!r}"))
            elif child_rank < parent_rank:
                issues.append(Issue(f"$.tightened_constraints.{raw_key}", f"{child_value!r} loosens inherited {parent_value!r}"))

        parent_controls, parent_issues = _resolved_parent_controls(data, schema, source_path)
        issues.extend(parent_issues)
        if parent_controls is not None:
            parent_flat = _flatten_controls(parent_controls)
            for key in sorted(set(parent_flat) - {"escalate_on"} - set(inherited_map)):
                issues.append(
                    Issue(
                        "$.inherited_nonnegotiables",
                        f"missing resolved parent constraint {key!r}; delegated contracts must carry the complete effective parent control set",
                    )
                )
            for key, (raw_key, value) in inherited_map.items():
                if key not in parent_flat:
                    issues.append(Issue(f"$.inherited_nonnegotiables.{raw_key}", f"constraint {key!r} does not exist in the resolved parent"))
                elif value != parent_flat[key]:
                    issues.append(Issue(f"$.inherited_nonnegotiables.{raw_key}", f"{value!r} does not equal resolved parent {key} value {parent_flat[key]!r}"))

            for key, (raw_key, value) in freedom_map.items():
                if key in parent_flat and value != parent_flat[key]:
                    issues.append(Issue(
                        f"$.local_freedom.{raw_key}",
                        f"local freedom {value!r} does not equal resolved parent {key} value {parent_flat[key]!r}; parent controls cannot be omitted and reintroduced as freedom",
                    ))

            parent_escalations = set(parent_flat.get("escalate_on", []))
            child_escalations = set(data.get("escalate_on", []))
            for missing in sorted(parent_escalations - child_escalations):
                issues.append(
                    Issue(
                        "$.escalate_on",
                        f"missing parent escalation {missing!r}; child escalation obligations accumulate and may not be discarded",
                    )
                )

            work_limit = data.get("work_limit", {}) if isinstance(data.get("work_limit"), Mapping) else {}
            completion_unit = work_limit.get("completion_unit")
            for parent_path in ("granularity.execution_batch", "granularity.subagent_task"):
                parent_value = parent_flat.get(parent_path)
                if completion_unit is None or parent_value is None or completion_unit == parent_value:
                    continue
                table = _table_for_comparison(tables, parent_path, parent_value, completion_unit)
                parent_rank = _rank_value(table, parent_value)
                child_rank = _rank_value(table, completion_unit)
                if parent_rank is None or child_rank is None:
                    issues.append(Issue("$.work_limit.completion_unit", f"cannot prove completion unit {completion_unit!r} is no broader than parent {parent_path} {parent_value!r}"))
                elif child_rank < parent_rank:
                    issues.append(Issue("$.work_limit.completion_unit", f"completion unit {completion_unit!r} is broader than parent {parent_path} {parent_value!r}"))

            scope = work_limit.get("scope")
            parent_scope = parent_flat.get("granularity.diff_scope")
            if scope is not None and parent_scope is not None and scope != parent_scope:
                table = _table_for_comparison(tables, "granularity.diff_scope", parent_scope, scope)
                parent_rank = _rank_value(table, parent_scope)
                child_rank = _rank_value(table, scope)
                if parent_rank is None or child_rank is None:
                    issues.append(Issue("$.work_limit.scope", f"cannot prove scope {scope!r} is no broader than parent granularity.diff_scope {parent_scope!r}"))
                elif child_rank < parent_rank:
                    issues.append(Issue("$.work_limit.scope", f"scope {scope!r} is broader than parent granularity.diff_scope {parent_scope!r}"))

            files = work_limit.get("files")
            issues.extend(zone_match_issues({"path": files}, "$.work_limit.files"))
            if isinstance(files, list) and scope != "repository":
                for index, pattern in enumerate(files):
                    try:
                        normalized_pattern = _normalize_match_token(pattern, "path") if isinstance(pattern, str) else ""
                    except ValueError:
                        normalized_pattern = ""
                    first_segment = normalized_pattern.split("/", 1)[0] if normalized_pattern else ""
                    if not first_segment or _contains_glob(first_segment):
                        issues.append(
                            Issue(
                                f"$.work_limit.files[{index}]",
                                f"repository-wide pattern or unrooted glob {pattern!r} contradicts narrower scope {scope!r}; declare a literal repository-root prefix",
                            )
                        )
                if scope in {"one_file", "one_symbol"} and (
                    len(files) != 1
                    or not isinstance(files[0], str)
                    or _contains_glob(files[0])
                ):
                    issues.append(
                        Issue(
                            "$.work_limit.files",
                            f"scope {scope!r} requires exactly one non-glob file path",
                        )
                    )

        required_return = set(data.get("required_return", []))
        for missing in sorted(REQUIRED_CHILD_RETURN - required_return):
            issues.append(Issue("$.required_return", f"missing required child return item {missing!r}"))

    return issues


def voice_semantic_issues(data: Mapping[str, Any]) -> list[Issue]:
    issues: list[Issue] = []
    terms = data.get("terms", [])
    preferred: dict[str, int] = {}
    displays: dict[str, int] = {}
    for index, term in enumerate(terms):
        if not isinstance(term, Mapping):
            continue
        key = term.get("preferred")
        display = term.get("display")
        if key in preferred:
            issues.append(Issue(f"$.terms[{index}].preferred", f"duplicates terms[{preferred[key]}].preferred"))
        elif isinstance(key, str):
            preferred[key] = index
        if isinstance(display, str):
            folded = display.casefold()
            if folded in displays:
                issues.append(Issue(f"$.terms[{index}].display", f"duplicates terms[{displays[folded]}].display ignoring case"))
            else:
                displays[folded] = index
    for index, term in enumerate(terms):
        if not isinstance(term, Mapping):
            continue
        for alternative in term.get("prohibited_alternatives", []):
            if isinstance(alternative, str) and alternative.casefold() in displays:
                owner = displays[alternative.casefold()]
                issues.append(Issue(f"$.terms[{index}].prohibited_alternatives", f"alternative {alternative!r} is the display form of terms[{owner}]"))
    protected_language = data.get("protected_language", [])
    for protected_index, protected in enumerate(protected_language):
        if not isinstance(protected, Mapping) or protected.get("match") not in {"exact", "case-sensitive", "protected-span"}:
            continue
        protected_text = protected.get("text")
        protected_scopes = set(protected.get("scopes", []))
        if not isinstance(protected_text, str):
            continue
        term_ref = protected.get("term_ref")
        term_index = preferred.get(term_ref) if isinstance(term_ref, str) else None
        if term_index is None:
            issues.append(
                Issue(
                    f"$.protected_language[{protected_index}].term_ref",
                    f"protected exact language {protected_text!r} does not resolve to a canonical term",
                )
            )
            continue
        term = terms[term_index]
        if not isinstance(term, Mapping):
            continue
        display = term.get("display")
        contexts = set(term.get("contexts", []))
        missing_scopes = sorted(protected_scopes - contexts)
        if missing_scopes:
            issues.append(
                Issue(
                    f"$.terms[{term_index}].contexts",
                    f"canonical term for protected exact language {protected_text!r} is missing protected scopes {missing_scopes!r}",
                )
            )
        if protected_text != display:
            issues.append(
                Issue(
                    f"$.terms[{term_index}].display",
                    f"display {display!r} conflicts with protected exact language {protected_text!r}",
                )
            )
        capitalization = term.get("capitalization")
        if not isinstance(capitalization, str) or not ({"exact", "protected"} & set(capitalization.casefold().replace("-", " ").split())):
            issues.append(
                Issue(
                    f"$.terms[{term_index}].capitalization",
                    f"capitalization must preserve protected exact language {protected_text!r}",
                )
            )
        plural = term.get("plural")
        if isinstance(plural, str) and not plural.startswith(protected_text):
            issues.append(
                Issue(
                    f"$.terms[{term_index}].plural",
                    f"plural must preserve the capitalization of protected exact language {protected_text!r}",
                )
            )
        migration = term.get("migration")
        if isinstance(migration, str) and migration.strip():
            issues.append(
                Issue(
                    f"$.terms[{term_index}].migration",
                    f"migration cannot replace protected exact language {protected_text!r} while its status is protected",
                )
            )
    return issues


def audit_semantic_issues(data: Mapping[str, Any]) -> list[Issue]:
    issues: list[Issue] = []
    witness = data.get("witness", {})
    if isinstance(witness, Mapping):
        independence = witness.get("independence")
        maker_relation = witness.get("maker_relation")
        if isinstance(independence, str) and independence.startswith("x-"):
            issues.append(
                Issue(
                    "$.witness.independence",
                    "custom independence values fail closed without a validated local maker-relation compatibility registry",
                )
            )
        compatible_independence = {
            "not-the-maker": {"different-instrument", "fresh-context", "different-method", "artifact-floor"},
            "same-maker-different-method": {"different-method", "artifact-floor"},
            "same-maker": {"self-reviewed-only"},
        }
        allowed = compatible_independence.get(maker_relation)
        if allowed is not None and isinstance(independence, str) and not independence.startswith("x-") and independence not in allowed:
            issues.append(
                Issue(
                    "$.witness.independence",
                    f"independence {independence!r} is incompatible with maker_relation {maker_relation!r}",
                )
            )
    checks = data.get("checks", [])
    issues.extend(_unique_id_issues(checks, "$.checks"))
    seen_tests: dict[str, int] = {}
    for index, check in enumerate(checks if isinstance(checks, list) else []):
        if not isinstance(check, Mapping):
            continue
        test_name = check.get("test")
        if test_name not in BUILTIN_CONVERGENCE_TESTS:
            continue
        if test_name in seen_tests:
            issues.append(
                Issue(
                    f"$.checks[{index}].test",
                    f"duplicate built-in convergence test {test_name!r}; first accounted for at checks[{seen_tests[test_name]}]",
                )
            )
        else:
            seen_tests[test_name] = index
    for missing in sorted(BUILTIN_CONVERGENCE_TESTS - set(seen_tests)):
        issues.append(Issue("$.checks", f"missing built-in convergence test {missing!r}; record a result or an explicit not-testable omission"))
    allowed_grades = {
        "no-finding": {"pass"},
        "suspected": {"advisory", "human-verdict-required"},
        "confirmed": {"finding", "blocker"},
        "withdrawn": {"pass", "advisory"},
        "not-testable": {"not-testable"},
        "not-applicable": {"not-applicable"},
    }
    confirming_classes = {"rendered-artifact", "interaction-execution", "implementation-trace", "constitution-mismatch"}
    visual_tests = {"logo-swap", "monochrome", "thumbnail", "component-library-residue", "copy-substitution", "exception", "distinctiveness-budget"}
    interaction_tests = {"mobile-mutation", "state"}
    for index, check in enumerate(checks):
        if not isinstance(check, Mapping):
            continue
        finding = check.get("finding", {})
        evidence = check.get("evidence", [])
        classes = {item.get("class") for item in evidence if isinstance(item, Mapping)}
        if isinstance(finding, Mapping):
            status = finding.get("status")
            grade = finding.get("grade")
            test_name = check.get("test")
            if status in allowed_grades and grade not in allowed_grades[status]:
                issues.append(Issue(f"$.checks[{index}].finding.grade", f"grade {grade!r} contradicts finding status {status!r}"))
            if finding.get("grade") == "human-verdict-required" and check.get("human_verdict") is None:
                issues.append(Issue(f"$.checks[{index}].human_verdict", "human-verdict-required grade needs a pending or operator-decided verdict object"))
            if status == "not-testable" and "not-testable" not in classes:
                issues.append(Issue(f"$.checks[{index}].evidence", "not-testable finding requires not-testable evidence"))
            if status == "not-applicable" and "not-applicable" not in classes:
                issues.append(Issue(f"$.checks[{index}].evidence", "not-applicable finding requires not-applicable evidence with a reason"))
            if "not-applicable" in classes and (
                status != "not-applicable"
                or grade != "not-applicable"
                or classes != {"not-applicable"}
            ):
                issues.append(Issue(f"$.checks[{index}].evidence", "not-applicable evidence requires an exclusively not-applicable finding status, grade, and evidence set"))
            if "not-testable" in classes and (
                status != "not-testable"
                or grade != "not-testable"
                or classes != {"not-testable"}
            ):
                issues.append(Issue(f"$.checks[{index}].evidence", "not-testable evidence requires an exclusively not-testable finding status, grade, and evidence set"))
            if status == "not-applicable":
                if check.get("decision_route") != "not-applicable":
                    issues.append(Issue(f"$.checks[{index}].decision_route", "not-applicable finding requires decision_route: not-applicable"))
                if check.get("remediation") is not None:
                    issues.append(Issue(f"$.checks[{index}].remediation", "not-applicable finding requires remediation: null"))
                if check.get("human_verdict") is not None:
                    issues.append(Issue(f"$.checks[{index}].human_verdict", "not-applicable finding requires human_verdict: null"))
            if status in {"confirmed", "no-finding"} and not (classes & confirming_classes):
                issues.append(Issue(f"$.checks[{index}].evidence", f"{status} requires artifact, execution, implementation, or constitution evidence"))
            if grade == "blocker" and not (classes & {"interaction-execution", "constitution-mismatch"}):
                issues.append(Issue(f"$.checks[{index}].evidence", "blocker grade requires executed interaction or constitution-mismatch evidence"))
            counterevidence = check.get("counterevidence", [])
            if status == "withdrawn" and not any(isinstance(item, str) and item.strip() for item in counterevidence):
                issues.append(Issue(f"$.checks[{index}].counterevidence", "withdrawn finding requires counterevidence"))
            if "constitution-mismatch" in classes and not check.get("affected_rules"):
                issues.append(Issue(f"$.checks[{index}].affected_rules", "constitution-mismatch evidence requires at least one affected rule"))
            makes_positive_claim = status in {"no-finding", "confirmed"} or grade == "human-verdict-required"
            if makes_positive_claim and test_name in visual_tests and "rendered-artifact" not in classes:
                issues.append(Issue(f"$.checks[{index}].evidence", f"{test_name} requires rendered-artifact evidence; implementation trace cannot certify visible behavior alone"))
            if makes_positive_claim and test_name in interaction_tests and "interaction-execution" not in classes:
                issues.append(Issue(f"$.checks[{index}].evidence", f"{test_name} requires interaction-execution evidence; a static artifact cannot certify behavior alone"))
    return issues


def _unique_id_issues(items: Any, base_path: str) -> list[Issue]:
    issues: list[Issue] = []
    seen: dict[str, int] = {}
    if not isinstance(items, list):
        return issues
    for index, item in enumerate(items):
        if not isinstance(item, Mapping) or not isinstance(item.get("id"), str):
            continue
        identifier = item["id"]
        if identifier in seen:
            issues.append(Issue(f"{base_path}[{index}].id", f"duplicates {base_path}[{seen[identifier]}].id {identifier!r}"))
        else:
            seen[identifier] = index
    return issues


def genealogy_semantic_issues(data: Mapping[str, Any]) -> list[Issue]:
    issues: list[Issue] = []
    for field in ("components", "default_debt", "exceptions", "pending_operator_decisions"):
        issues.extend(_unique_id_issues(data.get(field, []), f"$.{field}"))
    for index, component in enumerate(data.get("components", [])):
        if not isinstance(component, Mapping):
            continue
        for field in ("rejected_options", "lineage"):
            issues.extend(_unique_id_issues(component.get(field, []), f"$.components[{index}].{field}"))
    return issues


def surface_constitution_semantic_issues(data: Mapping[str, Any]) -> list[Issue]:
    decisions = data.get("operator_decisions", [])
    issues = _unique_id_issues(decisions, "$.operator_decisions")
    if not isinstance(decisions, list):
        return issues
    for decision_index, decision in enumerate(decisions):
        if not isinstance(decision, Mapping):
            continue
        options = decision.get("options", [])
        seen_options: dict[str, int] = {}
        for option_index, option in enumerate(options if isinstance(options, list) else []):
            if not isinstance(option, Mapping) or not isinstance(option.get("id"), str):
                continue
            option_id = option["id"]
            if option_id in seen_options:
                issues.append(
                    Issue(
                        f"$.operator_decisions[{decision_index}].options[{option_index}].id",
                        f"duplicate option id {option_id!r}; first declared at options[{seen_options[option_id]}]",
                    )
                )
            else:
                seen_options[option_id] = option_index
        recommendation = decision.get("machine_recommendation")
        if isinstance(recommendation, Mapping):
            option_id = recommendation.get("option_id")
            if option_id not in seen_options:
                issues.append(
                    Issue(
                        f"$.operator_decisions[{decision_index}].machine_recommendation.option_id",
                        f"machine recommendation does not resolve to an option id: {option_id!r}",
                    )
                )
        operator_choice = decision.get("operator_choice")
        if operator_choice is not None and operator_choice not in seen_options:
            issues.append(
                Issue(
                    f"$.operator_decisions[{decision_index}].operator_choice",
                    f"operator choice does not resolve to an option id: {operator_choice!r}",
                )
            )
    return issues


def state_semantic_issues(data: Mapping[str, Any]) -> list[Issue]:
    issues = _unique_id_issues(data.get("states", []), "$.states")
    states = data.get("states", [])
    state_ids = {
        state.get("id")
        for state in states
        if isinstance(state, Mapping) and isinstance(state.get("id"), str)
    }
    completion = data.get("completion", {})
    if isinstance(completion, Mapping):
        for index, identifier in enumerate(completion.get("blocking_state_ids", [])):
            if identifier not in state_ids:
                issues.append(Issue(f"$.completion.blocking_state_ids[{index}]", f"does not resolve to a state id: {identifier!r}"))
        if completion.get("status") == "complete":
            for index, state in enumerate(states):
                if not isinstance(state, Mapping) or state.get("applicability") != "required":
                    continue
                implementation = state.get("implementation", {})
                if not isinstance(implementation, Mapping) or implementation.get("status") != "implemented":
                    issues.append(Issue(f"$.states[{index}].implementation.status", "a required state must be implemented before completion.status can be complete"))
                    continue
                evidence = state.get("evidence", [])
                evidence_items = [item for item in evidence if isinstance(item, Mapping)]
                nonpassing = [item for item in evidence_items if item.get("result") != "passed"]
                if nonpassing:
                    issues.append(Issue(f"$.states[{index}].evidence", "all required evidence must pass before workflow completion"))
                bindings = state.get("test_bindings", [])
                evidence_class_for_binding = {
                    "acceptance_test": "acceptance_test",
                    "component_story": "component_story",
                    "visual_fixture": "visual_regression",
                    "integration_test": "integration_test",
                    "manual_review": "manual_review",
                }
                for binding_index, binding in enumerate(bindings if isinstance(bindings, list) else []):
                    if not isinstance(binding, Mapping):
                        continue
                    expected_class = evidence_class_for_binding.get(binding.get("kind"))
                    matched = any(
                        item.get("class") == expected_class
                        and item.get("ref") == binding.get("ref")
                        and item.get("result") == "passed"
                        for item in evidence_items
                    )
                    if not matched:
                        issues.append(
                            Issue(
                                f"$.states[{index}].test_bindings[{binding_index}]",
                                f"test binding {binding.get('ref')!r} needs matching passed evidence before workflow completion",
                            )
                        )
    return issues


def semantic_issues(
    data: Mapping[str, Any],
    schema: Mapping[str, Any],
    source_path: Path | None = None,
) -> list[Issue]:
    issues = operator_ownership_issues(data)
    kind = data.get("kind")
    if kind in {"execution-envelope", "delegated-child-contract"}:
        issues.extend(execution_semantic_issues(data, schema, source_path))
    elif kind == "surface-constitution":
        issues.extend(surface_constitution_semantic_issues(data))
    elif kind == "voice-constitution":
        issues.extend(voice_semantic_issues(data))
    elif kind == "surface-audit":
        issues.extend(audit_semantic_issues(data))
    elif kind == "surface-genealogy":
        issues.extend(genealogy_semantic_issues(data))
    elif kind == "state-manifest":
        issues.extend(state_semantic_issues(data))
    return issues


def validate_path(path: Path, schemas: Mapping[str, Mapping[str, Any]], strict: bool, explicit: bool) -> ValidationResult:
    try:
        data = parse_control_file(path)
    except (OSError, ValueError, yaml.YAMLError, json.JSONDecodeError) as exc:
        return ValidationResult(path, None, issues=[Issue("$", f"parse error: {exc}", "parse")])

    if not isinstance(data, Mapping):
        if explicit or strict:
            return ValidationResult(path, None, data=data, issues=[Issue("$", "control file must contain a top-level mapping")])
        return ValidationResult(path, None, data=data, skipped=True)

    kind = data.get("kind")
    if kind not in SCHEMA_BY_KIND:
        if explicit or strict:
            return ValidationResult(path, str(kind) if kind is not None else None, data=data, issues=[Issue("$.kind", f"unsupported or missing control kind {kind!r}")])
        return ValidationResult(path, str(kind) if kind is not None else None, data=data, skipped=True)

    schema = schemas[SCHEMA_BY_KIND[str(kind)]]
    issues = schema_issues(data, schema)
    issues.extend(semantic_issues(data, schema, path))
    deduplicated = list(dict.fromkeys(issues))
    return ValidationResult(path, str(kind), data=data, issues=deduplicated)


def _display_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path.resolve())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate Airworthiness YAML/JSON control files without rewriting them.")
    parser.add_argument("path", type=Path, help="Control file or directory to discover recursively")
    parser.add_argument("--strict", action="store_true", help="Fail YAML/JSON files with an unsupported or missing kind")
    parser.add_argument("--show-effective", action="store_true", help="Print the resolved controls for one valid execution envelope")
    parser.add_argument("--target", help="Root-relative POSIX path used for execution-envelope zone matching")
    parser.add_argument("--component", help="Component selector used for execution-envelope zone matching")
    parser.add_argument("--workflow", help="Workflow selector used for execution-envelope zone matching")
    parser.add_argument("--domain", help="Domain selector used for execution-envelope zone matching")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        schemas = load_schemas()
        files = discover_files(args.path)
    except (FileNotFoundError, DuplicateKeyError, json.JSONDecodeError, SchemaError) as exc:
        print(f"Validator setup failed: {exc}", file=sys.stderr)
        return 2

    if not files:
        print(f"No YAML or JSON files found under {_display_path(args.path)}.", file=sys.stderr)
        return 2

    explicit = args.path.is_file()
    results = [validate_path(path, schemas, args.strict, explicit) for path in files]
    passed = failed = skipped = 0
    for result in results:
        label = _display_path(result.path)
        if result.skipped:
            skipped += 1
            if args.strict:
                print(f"FAIL {label}")
            continue
        if result.issues:
            failed += 1
            print(f"FAIL {label} ({result.kind or 'unknown'})")
            for issue in result.issues:
                print(f"  {issue.path}: {issue.message} [{issue.source}]")
        else:
            passed += 1
            print(f"PASS {label} ({result.kind})")

    print(f"Validated {passed + failed} control file(s): {passed} passed, {failed} failed, {skipped} skipped.")

    if args.show_effective:
        supported = [result for result in results if not result.skipped]
        if len(supported) != 1 or supported[0].kind != "execution-envelope":
            print("--show-effective requires exactly one execution-envelope file.", file=sys.stderr)
            return 2
        if supported[0].issues:
            print("Effective controls are not shown for an invalid envelope.", file=sys.stderr)
            return 1
        context = {
            "path": args.target,
            "component": args.component,
            "workflow": args.workflow,
            "domain": args.domain,
        }
        schema = schemas[SCHEMA_BY_KIND["execution-envelope"]]
        effective, issues = resolve_execution_envelope(supported[0].data, schema, context)
        if issues:
            print("Effective resolution failed:", file=sys.stderr)
            for issue in issues:
                print(f"  {issue.path}: {issue.message}", file=sys.stderr)
            return 1
        print(json.dumps(effective, indent=2, sort_keys=True))

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
