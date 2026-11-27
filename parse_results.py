import os
import sys
import re

def parse_stats(results_dir):
    print(f"{'Threads':<8} | {'opLat':<6} | {'issueLat':<9} | {'simTicks':<15} | {'IPC (Core 0)':<12} | {'Speedup':<8}")
    print("=" * 70)

    baseline_ticks = None

    for entry in sorted(os.listdir(results_dir)):
        run_dir = os.path.join(results_dir, entry)
        stats_file = os.path.join(run_dir, "stats.txt")

        if not os.path.isfile(stats_file):
            continue

        threads = re.search(r'threads_(\d+)', entry).group(1)
        op_lat  = re.search(r'op(\d+)', entry).group(1)
        issue   = re.search(r'issue(\d+)', entry).group(1)

        sim_ticks = None
        ipc = None

        with open(stats_file, 'r') as f:
            for line in f:
                if 'simTicks' in line:
                    parts = line.split()
                    sim_ticks = int(parts[1])
                elif 'system.cpu0.ipc' in line or 'system.cpu.ipc' in line:
                    parts = line.split()
                    ipc = float(parts[1])

        if baseline_ticks is None and sim_ticks:
            baseline_ticks = sim_ticks

        speedup = (baseline_ticks / sim_ticks) if (baseline_ticks and sim_ticks) else 1.0

        print(f"{threads:<8} | {op_lat:<6} | {issue:<9} | {sim_ticks or 0:<15} | {ipc or 0.0:<12.4f} | {speedup:<8.2f}x")

if __name__ == "__main__":
    res_dir = sys.argv[1] if len(sys.argv) > 1 else "results_tlp"
    parse_stats(res_dir)