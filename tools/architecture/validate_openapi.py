#!/usr/bin/env python3
"""Validate draft OpenAPI against canonical JSON Schema without duplicating stored types.

The on-disk OpenAPI has relative external $refs to alina-core-draft.schema.json.
Some validators cannot resolve local file refs with default registry settings.
For validation only, create an in-memory bundled copy using the canonical $defs,
rewrite nested refs to local OpenAPI components/schemas, and validate OpenAPI 3.1.
No generation output is committed, and canonical schema stays the single source.
"""
from pathlib import Path
import copy
import json
import yaml
from openapi_spec_validator import validate_spec
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[2]
DIRECTORY=ROOT/"docs"/"architecture"/"contracts"

def bundle():
    canonical=json.loads((DIRECTORY/"alina-core-draft.schema.json").read_text(encoding="utf8"))
    Draft202012Validator.check_schema(canonical)
    api=yaml.safe_load((DIRECTORY/"alina-architecture.openapi.yaml").read_text(encoding="utf8"))
    expected=api["components"]["schemas"]
    for name, ref in expected.items():
        assert ref=={"$ref":f"./alina-core-draft.schema.json#/$defs/{name}"}, (name,ref)
        assert name in canonical["$defs"],name
    def transform(obj):
        if isinstance(obj,dict):
            return {k: (v.replace("#/$defs/","#/components/schemas/")
                       if k=="$ref" and isinstance(v,str) else transform(v))
                    for k,v in obj.items()}
        if isinstance(obj,list): return [transform(x) for x in obj]
        return obj
    bundled=copy.deepcopy(api)
    # ALL canonical defs included (even those referenced by nested schemas)
    bundled["components"]["schemas"]={
        k:transform(v) for k,v in canonical["$defs"].items()
    }
    return bundled

def main():
    api=bundle()
    validate_spec(api)
    print(f"VALIDATED OpenAPI {api['openapi']} with {len(api['components']['schemas'])} bundled canonical JSON schemas")

if __name__=="__main__":
    main()
