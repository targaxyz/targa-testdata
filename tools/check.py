#!/usr/bin/env python3
"""Check every corpus in this repository against its schema and the manifest.

    python3 tools/check.py            # validate; exit 1 on any problem
    python3 tools/check.py --write    # after editing a corpus: rewrite count,
                                      # sha256 and languages in manifest.json

For each corpus in manifest.json it checks that the file exists, parses as
JSON, matches its JSON Schema, holds `count` entries, has the `sha256` given,
and (where entries carry `lang`) uses exactly the languages listed. Image
corpora also have every image file checked against the checksum in the
corpus, and no image may be left over. Every corpus file in a tool directory
must be listed in the manifest.

Standard library only. The schema checker below covers the JSON Schema
keywords the schemas in schemas/ use: type, enum, const, properties,
required, additionalProperties (true or false), items, minItems,
uniqueItems, minLength, pattern, minimum, anyOf and $ref to "#/$defs/...".
An unknown keyword is an error, so a schema cannot ask for more than is
checked.
"""

import argparse
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest.json"

KINDS = {"negative", "positive"}
SPLITS = {"tuning", "held_out"}
ANNOTATIONS = {"$schema", "$id", "$defs", "title", "description"}
KEYWORDS = {
    "type", "enum", "const", "properties", "required", "additionalProperties",
    "items", "minItems", "uniqueItems", "minLength", "pattern", "minimum",
    "anyOf", "$ref",
} | ANNOTATIONS

TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


class Schema:
    """A small JSON Schema checker for the keywords listed above."""

    def __init__(self, document):
        self.document = document

    def resolve(self, ref):
        if not ref.startswith("#/"):
            raise ValueError(f"only local references are supported: {ref}")
        node = self.document
        for part in ref[2:].split("/"):
            node = node[part]
        return node

    def errors(self, schema, value, path="$"):
        if schema is True:
            return
        if schema is False:
            yield f"{path}: not allowed"
            return
        unknown = set(schema) - KEYWORDS
        if unknown:
            raise ValueError(f"schema keyword(s) not supported: {sorted(unknown)}")
        if "$ref" in schema:
            yield from self.errors(self.resolve(schema["$ref"]), value, path)
        if "type" in schema:
            wanted = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
            if not any(TYPES[t](value) for t in wanted):
                yield f"{path}: expected {' or '.join(wanted)}, got {type(value).__name__}"
                return
        if "enum" in schema and value not in schema["enum"]:
            yield f"{path}: {value!r} is not one of {schema['enum']}"
        if "const" in schema and value != schema["const"]:
            yield f"{path}: {value!r} is not {schema['const']!r}"
        if isinstance(value, str):
            if len(value) < schema.get("minLength", 0):
                yield f"{path}: shorter than {schema['minLength']}"
            if "pattern" in schema and not re.search(schema["pattern"], value):
                yield f"{path}: {value!r} does not match {schema['pattern']}"
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if "minimum" in schema and value < schema["minimum"]:
                yield f"{path}: {value} is below {schema['minimum']}"
        if isinstance(value, list):
            if len(value) < schema.get("minItems", 0):
                yield f"{path}: fewer than {schema['minItems']} items"
            if schema.get("uniqueItems"):
                seen = [json.dumps(v, sort_keys=True) for v in value]
                if len(seen) != len(set(seen)):
                    yield f"{path}: items are not unique"
            if "items" in schema:
                for i, item in enumerate(value):
                    yield from self.errors(schema["items"], item, f"{path}[{i}]")
        if isinstance(value, dict):
            for key in schema.get("required", []):
                if key not in value:
                    yield f"{path}: missing {key!r}"
            properties = schema.get("properties", {})
            for key, item in value.items():
                if key in properties:
                    yield from self.errors(properties[key], item, f"{path}.{key}")
                elif schema.get("additionalProperties") is False:
                    yield f"{path}: unexpected key {key!r}"
        if "anyOf" in schema:
            if not any(not list(self.errors(s, value, path)) for s in schema["anyOf"]):
                yield f"{path}: matches none of anyOf"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entries(data, key):
    return data if key is None else data[key]


def languages(rows):
    """The sorted `lang` values of the entries, or None if they carry none."""
    langs = {row["lang"] for row in rows if isinstance(row, dict) and "lang" in row}
    return sorted(langs) or None


def check_corpus(name, spec, write):
    problems = []
    path = ROOT / spec["file"]
    if not path.is_file():
        return [f"{name}: {spec['file']} is missing"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return [f"{name}: {spec['file']} is not valid JSON: {error}"]

    schema_file, _, pointer = spec["schema"].partition("#")
    schema = Schema(json.loads((ROOT / schema_file).read_text(encoding="utf-8")))
    target = schema.resolve("#" + pointer) if pointer else schema.document
    for error in schema.errors(target, data):
        problems.append(f"{name}: {error}")
        if len(problems) > 20:
            problems.append(f"{name}: (more errors not shown)")
            return problems

    rows = entries(data, spec.get("entries"))
    found = {"count": len(rows), "sha256": sha256(path)}
    langs = languages(rows)
    if langs is not None:
        found["languages"] = langs
    if write:
        spec.update(found)
    for key, value in found.items():
        if spec.get(key) != value:
            problems.append(f"{name}: manifest {key} is {spec.get(key)!r}, the file gives {value!r}")

    for field, allowed in (("kind", KINDS), ("split", SPLITS)):
        if spec.get(field) not in allowed:
            problems.append(f"{name}: {field} must be one of {sorted(allowed)}")
    if spec.get("tool") != spec["file"].split("/")[0]:
        problems.append(f"{name}: tool {spec.get('tool')!r} does not match the directory of {spec['file']}")

    if "images" in spec:
        base = path.parent
        listed = set()
        for row in rows:
            image = base / row["file"]
            listed.add(image.resolve())
            if not image.is_file():
                problems.append(f"{name}: {row['file']} is missing")
            elif sha256(image) != row["sha256"]:
                problems.append(f"{name}: {row['file']} does not match its sha256")
        folder = ROOT / spec["images"]
        extra = sorted(p.name for p in folder.iterdir() if p.is_file() and p.resolve() not in listed)
        if extra:
            problems.append(f"{name}: images not in the corpus: {extra}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--write", action="store_true", help="rewrite count, sha256 and languages in manifest.json")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    problems = []
    listed = set()
    for name, spec in manifest["corpora"].items():
        listed.add(spec["file"])
        problems += check_corpus(name, spec, args.write)
        rows = spec.get("count")
        print(f"{name:32} {rows!s:>5}  {spec.get('kind', '?'):8} {spec.get('split', '?')}")

    tools = {spec["tool"] for spec in manifest["corpora"].values()}
    for tool in sorted(tools):
        for path in sorted((ROOT / tool).glob("*.json")):
            rel = path.relative_to(ROOT).as_posix()
            if rel not in listed:
                problems.append(f"{rel} is not listed in manifest.json")

    if args.write:
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("manifest.json written")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"{len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(f"{len(manifest['corpora'])} corpora, all valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
