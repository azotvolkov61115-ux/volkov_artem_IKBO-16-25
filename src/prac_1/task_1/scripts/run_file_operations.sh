#!/bin/bash

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPOSITORY_ROOT="$(cd -- "$SCRIPT_DIR/../../../.." && pwd)"
cd "$REPOSITORY_ROOT"
exec python3 -m src.prac_1.task_1.main \
    --vfs "$SCRIPT_DIR/../data/vfs_sample.json" \
    --script "$SCRIPT_DIR/demo_file_operations.txt"
