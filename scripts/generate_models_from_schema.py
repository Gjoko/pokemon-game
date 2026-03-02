#!/usr/bin/env python3
"""
Generate Pydantic models from OpenAPI schema.

This script uses datamodel-code-generator to create Pydantic models
from the OpenAPI YAML schema. This is useful for frontend developers
who want to use the same data models in their TypeScript/JavaScript code
or for generating client SDKs.

Usage:
    # First, export the schema
    poetry run python scripts/export_openapi_schema.py
    
    # Then generate models
    poetry run python scripts/generate_models_from_schema.py
    
    # Or specify custom paths
    poetry run python scripts/generate_models_from_schema.py --input openapi.yaml --output generated_models.py
"""

import argparse
import subprocess
import sys
from pathlib import Path


def generate_models(
    input_schema: str = "openapi.yaml",
    output_file: str = "generated/client_models.py",
    class_name_prefix: str = "",
    use_standard_collections: bool = True
):
    """
    Generate Pydantic models from OpenAPI schema using datamodel-code-generator.
    
    Args:
        input_schema: Path to the OpenAPI schema file (YAML or JSON)
        output_file: Path where generated models will be saved
        class_name_prefix: Optional prefix for generated class names
        use_standard_collections: Use standard collections (list, dict) instead of typing
    """
    input_path = Path(input_schema)
    output_path = Path(output_file)
    
    # Check if input file exists
    if not input_path.exists():
        print(f"❌ Error: Input schema file not found: {input_path}")
        print(f"\n💡 Tip: Run 'poetry run python scripts/export_openapi_schema.py' first")
        sys.exit(1)
    
    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Build datamodel-codegen command
    cmd = [
        "datamodel-codegen",
        "--input", str(input_path),
        "--output", str(output_path),
        "--input-file-type", "openapi",
        "--output-model-type", "pydantic_v2.BaseModel",
        "--field-constraints",
        "--use-default-kwarg",
        "--use-annotated",
    ]

    if class_name_prefix:
        cmd.extend(["--class-name", class_name_prefix])

    if use_standard_collections:
        cmd.append("--use-standard-collections")
    
    print(f"🔧 Generating Pydantic models...")
    print(f"   Input: {input_path}")
    print(f"   Output: {output_path}")
    
    try:
        # Run datamodel-codegen
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        
        print(f"\n✅ Models generated successfully!")
        print(f"   File: {output_path}")
        print(f"   Size: {output_path.stat().st_size} bytes")
        
        # Count number of classes generated
        with open(output_path, "r") as f:
            content = f.read()
            class_count = content.count("class ")
        
        print(f"   Classes: {class_count}")
        
        return output_path
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error generating models:")
        print(e.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Generate Pydantic models from OpenAPI schema"
    )
    parser.add_argument(
        "-i", "--input",
        default="openapi.yaml",
        help="Input OpenAPI schema file (default: openapi.yaml)"
    )
    parser.add_argument(
        "-o", "--output",
        default="generated/client_models.py",
        help="Output Python file for generated models (default: generated/client_models.py)"
    )
    parser.add_argument(
        "-p", "--prefix",
        default="",
        help="Prefix for generated class names (optional)"
    )
    parser.add_argument(
        "--no-standard-collections",
        action="store_true",
        help="Use typing.List/Dict instead of list/dict"
    )
    
    args = parser.parse_args()
    
    try:
        generate_models(
            input_schema=args.input,
            output_file=args.output,
            class_name_prefix=args.prefix,
            use_standard_collections=not args.no_standard_collections
        )
        print("\n✨ Code generation completed successfully!")
        print(f"\n💡 You can now import these models in your client code:")
        print(f"   from generated.client_models import PokemonDetailResponse")
    except KeyboardInterrupt:
        print("\n\n⚠️  Generation cancelled by user")
        sys.exit(130)


if __name__ == "__main__":
    main()

