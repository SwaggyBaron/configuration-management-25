"""Command-line interface for YAML translation."""
import argparse
import sys
from pathlib import Path

import yaml
from lark.exceptions import LarkError

from src.compiler import compile_config


def main():
    """Read stdin, translate, and write YAML to the requested file."""
    parser = argparse.ArgumentParser(description="Variant 25: config to YAML")
    parser.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = compile_config(sys.stdin.read())
        output = yaml.safe_dump(data, allow_unicode=True, sort_keys=False)
        args.output.write_text(output, encoding="utf-8")
    except (LarkError, ValueError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
