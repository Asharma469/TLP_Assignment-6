#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

GEM5_BIN="${GEM5_BIN:-gem5.opt}"
CONFIG_SCRIPT="tlp_gem5_config.py"
BENCHMARK="./tlp_image_bench"
RESULTS_DIR="results_tlp"

mkdir -p "$RESULTS_DIR"

# Define latency pairs (opLat + issueLat = 7)
LATENCY_PAIRS=(
    "1 6"
    "2 5"
    "3 4"
    "4 3"
    "5 2"
    "6 1"
)

# Thread counts to test
THREAD_COUNTS=(1 2 4 8)

echo "=== Starting Assignment 6 TLP Latency Sweeps ==="

for threads in "${THREAD_COUNTS[@]}"; do
    for pair in "${LATENCY_PAIRS[@]}"; do
        read -r opLat issueLat <<< "$pair"
        run_name="threads_${threads}_op${opLat}_issue${issueLat}"
        out_path="${RESULTS_DIR}/${run_name}"

        echo "Running: Threads=${threads}, opLat=${opLat}, issueLat=${issueLat} -> ${out_path}"

        "$GEM5_BIN" -d "$out_path" "$CONFIG_SCRIPT" \
            --num_cpus="$threads" \
            --op_lat="$opLat" \
            --issue_lat="$issueLat" \
            --cmd="$BENCHMARK" \
            --options="$threads 20"
    done
done

echo "=== All TLP Sweeps Completed Successfully ==="
