#!/usr/bin/env python3

"""Extract IPK."""

import argparse
import subprocess
import tempfile
import sys
import os
from typing import List


def check_tool(tool: str):
    result = subprocess.run(["which", tool], check=False, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(f"missing required tool: {tool}")

def check_tools():
    check_tool("ar")
    check_tool("tar")

def run(command: List[str]) -> str:
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return result.stdout

def ar_extract(archive: str, filename: str, output_directory: str):
    run(['ar', '--output', output_directory, '-x', archive, filename])

def ar_list(filename: str) -> List[str]:
    result = run(["ar", "-t", filename])
    return result.split()

def tar_list(filename: str, verbose: bool) -> List[str]:
    tar_opts = '-tvf' if verbose else '-tf'
    result = run(["tar", tar_opts, filename])
    return result.splitlines()

def tar_extract(archive: str, dir: None | str, filenames: List[str]):
    command = ['tar', '-xf', archive]
    if dir:
        command.extend(['-C', dir])
    command.extend(filenames)
    run(command)

def check_ipk(filename):
    files = ar_list(filename)
    if "debian-binary" not in files:
        raise RuntimeError("invalid ipk: missing debian-binary")
    if "control.tar.gz" not in files:
        raise RuntimeError("invalid ipk: missing control.tar.gz")
    if "data.tar.gz" not in files:
        raise RuntimeError("invalid ipk: missing data.tar.gz")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive")
    parser.add_argument("filenames", nargs='*')
    parser.add_argument('-c', '--control', action='store_true')
    parser.add_argument('-o', '--output', type=str, required=False)
    args = parser.parse_args()
    try:
        check_tools()
        part = 'data.tar.gz' if not args.control else 'control.tar.gz'
        with tempfile.TemporaryDirectory() as temp:
            ar_extract(args.archive, part, temp)
            data = os.path.join(temp, part)
            tar_extract(data, args.output, args.filenames)
    except Exception as ex:
        print(f"error: {ex}", file=sys.stderr)
        sys.exit(1)



if __name__ == '__main__':
    main()
