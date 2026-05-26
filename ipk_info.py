#!/usr/bin/env python3

"""Print information about an .ipk file."""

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

def tar_extract(archive: str, filename: str) -> str:
    return run(['tar', '-xOf', archive])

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
    parser.add_argument("filename")
    parser.add_argument("-c", "--control", action='store_true')
    parser.add_argument("-d", "--data", action='store_true')
    parser.add_argument("-v", "--verbose", action='store_true')
    args = parser.parse_args()
    ipk = args.filename
    try:
        check_tools()
        with tempfile.TemporaryDirectory() as temp:
            ar_extract(ipk, "control.tar.gz", temp)
            control = os.path.join(temp, "control.tar.gz")
            if not args.control and not args.data:
                print(tar_extract(control, "control"))
            if args.control:          
                for file in tar_list(control, args.verbose):
                    print(file)
            if args.data:
                ar_extract(ipk, "data.tar.gz", temp)
                data = os.path.join(temp, "data.tar.gz")
                for file in tar_list(data, args.verbose):
                    print(file)
    except Exception as ex:
        print(f"error: {ex}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()