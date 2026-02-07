#!/usr/bin/env bash
set -euo pipefail
cmake -S . -B builds/linux -DCMAKE_BUILD_TYPE=Release
cmake --build builds/linux -j
