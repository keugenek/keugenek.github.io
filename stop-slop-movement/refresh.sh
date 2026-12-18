#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/engine"
end=${1:-$(date -u -d yesterday +%F)}
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export CLUB_CACHE="$work/cache" GIT_TERMINAL_PROMPT=0 PYTHONDONTWRITEBYTECODE=1
g++ -std=c++17 -shared -O3 -fPIC delta.cpp -o "$work/lines.so"
python3 test.py "$end"
python3 discover.py "$end"
python3 pipeline.py "$end"
python3 identify.py "$end"
python3 resolve.py "$end"
python3 build.py "$end"
