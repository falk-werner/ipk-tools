#!/usr/bin/env python3

import argparse
import subprocess
import tempfile
import os
import sys

def run(command: List[str]) -> str:
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return result.stdout

def tar_create(archive: str, dir: str):
    run(['tar', '-czf', archive, '--owner=root', '--group=root', '-C', dir, '.'])

def ar_create(archive: str, files: List[str]):
    command = ['ar', '-rD', archive]
    command.extend(files)
    run(command)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--control", type=str, required=False)
    parser.add_argument("filename", type=str)
    parser.add_argument("data", type=str)
    args = parser.parse_args()

    try:
        with tempfile.TemporaryDirectory() as temp:
            # debian-binary
            debian_binary = os.path.join(temp, 'debian-binary')
            with open(debian_binary, 'w', encoding='utf-8') as f:
                f.write('2.0\n')
            
            # control.tar.gz
            control = os.path.join(temp, 'control.tar.gz')
            if args.control:
                tar_create(control, args.control)
            else:
                raise RuntimeError("missing control")

            # data.tar.gz
            data = os.path.join(temp, 'data.tar.gz')
            tar_create(data, args.data)

            ar_create(args.filename, [debian_binary, control, data])
    except Exception as ex:
        print(f"error: {ex}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()