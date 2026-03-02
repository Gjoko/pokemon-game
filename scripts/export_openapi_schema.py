#!/usr/bin/env python3
"""
Export OpenAPI schema from FastAPI application to YAML file.

This script extracts the OpenAPI schema from the FastAPI application
and saves it as a YAML file that can be used by frontend developers
or for code generation.

Usage:
    poetry run python scripts/export_openapi_schema.py
    poetry run python scripts/export_openapi_schema.py --output custom_path.yaml
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

# Add parent directory to path to import pokemonapp
sys.path.insert(0, str(Path(__file__).parent.parent))

from pokemonapp.api.main import app


def export_openapi_schema(output_path: str = "openapi.yaml", format: str = "yaml"):
    """
    Export OpenAPI schema from FastAPI app.
    
    Args:
        output_path: Path where the schema file will be saved
        format: Output format ('yaml' or 'json')
    """
    # Get OpenAPI schema from FastAPI app
    openapi_schema = app.openapi()
    
    output_file = Path(output_path)
    
    # Ensure output directory exists
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Write schema to file
    if format.lower() == "yaml":
        with open(output_file, "w") as f:
            yaml.dump(
                openapi_schema,
                f,
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True
            )
        print(f"✅ OpenAPI schema exported to: {output_file}")
        print(f"   Format: YAML")
    elif format.lower() == "json":
        with open(output_file, "w") as f:
            json.dump(openapi_schema, f, indent=2)
        print(f"✅ OpenAPI schema exported to: {output_file}")
        print(f"   Format: JSON")
    else:
        raise ValueError(f"Unsupported format: {format}. Use 'yaml' or 'json'")
    
    # Print schema info
    print(f"\n📊 Schema Information:")
    print(f"   Title: {openapi_schema.get('info', {}).get('title')}")
    print(f"   Version: {openapi_schema.get('info', {}).get('version')}")
    print(f"   OpenAPI Version: {openapi_schema.get('openapi')}")
    print(f"   Endpoints: {len(openapi_schema.get('paths', {}))}")
    print(f"   Schemas: {len(openapi_schema.get('components', {}).get('schemas', {}))}")
    
    return output_file


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Export OpenAPI schema from FastAPI application"
    )
    parser.add_argument(
        "-o", "--output",
        default="openapi.yaml",
        help="Output file path (default: openapi.yaml)"
    )
    parser.add_argument(
        "-f", "--format",
        choices=["yaml", "json"],
        default="yaml",
        help="Output format (default: yaml)"
    )
    
    args = parser.parse_args()
    
    try:
        export_openapi_schema(args.output, args.format)
        print("\n✨ Schema export completed successfully!")
    except Exception as e:
        print(f"\n❌ Error exporting schema: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

