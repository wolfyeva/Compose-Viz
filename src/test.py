"""Validate the full Compose fixture suite, or specific files supplied on the CLI."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys


def suite():
    directory = Path(__file__).resolve().parents[1] / "testfiles"
    # Keep all 63 non-empty combinations and the user example mandatory.
    required = {directory / f"{n:06b}.yaml" for n in range(1, 64)}
    required.add(directory / "docker-compose.yaml")
    return sorted(required.union(directory.glob("*.yaml")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path, help="Compose YAML files")
    files = parser.parse_args().files or suite()

    if shutil.which("docker"):
        compose = ["docker", "compose"]
    elif shutil.which("docker-compose"):
        compose = ["docker-compose"]
    else:
        parser.error("Install Docker Compose to validate these files.")

    failed = 0
    for path in files:
        if not path.is_file():
            print(f"Missing file: {path}", file=sys.stderr)
            failed += 1
            continue
        result = subprocess.run([*compose, "-f", str(path), "config", "--quiet"])
        if result.returncode:
            print(f"Invalid Compose configuration: {path}", file=sys.stderr)
            failed += 1

    print(f"Compose validation: {len(files) - failed}/{len(files)} passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
