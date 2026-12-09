#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Ошибка запуска: python3 не найден в PATH" >&2
    exit 127
fi

cd "$ROOT_DIR"

python3 -m src.prac_1.task_1.main "$@"
