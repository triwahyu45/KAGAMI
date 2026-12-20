#!/usr/bin/env python3
"""Inspect a GLB 2.0 or VRM avatar without loading external resources."""

import argparse
import json
import os
from pathlib import Path
import struct

HEADER = struct.Struct("<4sII")
CHUNK = struct.Struct("<I4s")
MAX_JSON_BYTES = 64 * 1024 * 1024
VRM1_BONES = ("hips", "spine", "head") + tuple(
    side + part for side in ("left", "right")
    for part in ("UpperLeg", "LowerLeg", "Foot", "UpperArm", "LowerArm", "Hand")
)
VRM0_BONES = VRM1_BONES + ("chest", "neck")


def read_document(stream, result):
    size = result["byte_size"]
    header = stream.read(HEADER.size)
    if len(header) != HEADER.size:
        raise ValueError("truncated GLB header")
    magic, version, length = HEADER.unpack(header)
    result.update(magic_valid=magic == b"glTF", gltf_version=version, version_valid=version == 2)
    if magic != b"glTF" or version != 2 or length != size:
        raise ValueError("invalid GLB magic, version, or declared size")
    result["header_valid"] = True
    data = None
    chunk_index = 0
    while stream.tell() < size:
        start = stream.tell()
        header = stream.read(CHUNK.size)
        if len(header) != CHUNK.size:
            raise ValueError("truncated GLB chunk header")
        length, kind = CHUNK.unpack(header)
        end = start + CHUNK.size + length
        if length % 4 or end > size:
            raise ValueError("unaligned or truncated GLB chunk")
        if chunk_index == 0:
            if kind != b"JSON" or not 0 < length <= MAX_JSON_BYTES:
                raise ValueError("first chunk must contain JSON of at most 64 MiB")
            data = json.loads(stream.read(length).decode("utf-8"))
        else:
            if kind == b"JSON" or kind == b"BIN\0" and chunk_index != 1:
                raise ValueError("unexpected JSON or BIN chunk")
            stream.seek(end)
        chunk_index += 1
    if not isinstance(data, dict) or mapping(data.get("asset")).get("version") != "2.0":
        raise ValueError("missing glTF 2.0 asset JSON")
    return data


def mapping(value):
    return value if isinstance(value, dict) else {}


def array(value):
    return value if isinstance(value, list) else []


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def inspect(path: Path) -> dict:
    result = {"byte_size": None, "header_valid": False, "magic_valid": False,
              "gltf_version": None, "version_valid": False, "errors": [], "strict_issues": []}
    try:
        with path.open("rb") as stream:
            result["byte_size"] = os.fstat(stream.fileno()).st_size
            data = read_document(stream, result)
    except (OSError, ValueError, RecursionError) as error:
        result["errors"].append(str(error))
        return result

    for key in ("meshes", "materials", "images", "nodes"):
        result[key] = len(array(data.get(key)))
    result.update(vrm_version="GLB", required_bones_present=[], required_bones_missing=[],
                  expression_count=0, morph_target_count=0, meta_present=False,
                  author_present=False, license_present=False)
    for mesh in array(data.get("meshes")):
        # Each primitive of one mesh uses the same set of targets.
        primitives = array(mapping(mesh).get("primitives"))
        result["morph_target_count"] += max(
            (len(array(mapping(p).get("targets"))) for p in primitives), default=0
        )
    extensions = mapping(data.get("extensions"))
    if "VRMC_vrm" in extensions:
        result["vrm_version"] = "1.0"
        vrm = mapping(extensions["VRMC_vrm"])
        bones = mapping(mapping(vrm.get("humanoid")).get("humanBones"))
        bindings = {name: mapping(binding).get("node") for name, binding in bones.items()}
        required = VRM1_BONES
        expressions = mapping(vrm.get("expressions"))
        result["expression_count"] = sum(len(mapping(expressions.get(key))) for key in ("preset", "custom"))
    elif "VRM" in extensions:
        result["vrm_version"] = "0.0"
        vrm = mapping(extensions["VRM"])
        bones = array(mapping(vrm.get("humanoid")).get("humanBones"))
        bindings = {bone.get("bone"): bone.get("node") for bone in bones
                    if isinstance(bone, dict) and isinstance(bone.get("bone"), str)}
        required = VRM0_BONES
        result["expression_count"] = len(array(mapping(vrm.get("blendShapeMaster")).get("blendShapeGroups")))
    else:
        return result

    meta = mapping(vrm.get("meta"))
    result["meta_present"] = bool(meta)
    result["author_present"] = has_text(meta.get("author")) or any(map(has_text, array(meta.get("authors"))))
    result["license_present"] = any(has_text(meta.get(key)) for key in ("licenseName", "licenseUrl", "otherLicenseUrl"))
    for name in sorted(required):
        node = bindings.get(name)
        key = "required_bones_present" if type(node) is int and 0 <= node < result["nodes"] else "required_bones_missing"
        result[key].append(name)
    if result["required_bones_missing"]:
        result["strict_issues"].append("missing required humanoid bone bindings")
    if not result["meta_present"]:
        result["strict_issues"].append("missing VRM meta")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    result = inspect(args.file)
    result["passed"] = not (result["errors"] or args.strict and result["strict_issues"])
    print(json.dumps(result) if args.json else "\n".join(f"{key}: {value}" for key, value in result.items()))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
