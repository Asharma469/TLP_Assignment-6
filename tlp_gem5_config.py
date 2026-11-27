import m5
from m5.objects import *
from m5.objects.X86CPU import X86MinorCPU
import argparse

# Command-line argument parser
parser = argparse.ArgumentParser(description="gem5 TLP Simulation Driver")
parser.add_argument("--num_cpus", type=int, default=1, help="number of MinorCPU cores")
parser.add_argument("--op_lat", type=int, default=3, help="FloatSimdFU execution latency")
parser.add_argument("--issue_lat", type=int, default=4, help="FloatSimdFU issue latency")
parser.add_argument("--cmd", type=str, required=True, help="binary workload executable")
parser.add_argument("--options", type=str, default="", help="workload command-line options")
args = parser.parse_args()

# System and Clock Domain Setup
system = System()
system.clk_domain = SrcClockDomain(
    clock="1GHz",
    voltage_domain=VoltageDomain()
)
system.mem_mode = "timing"
system.mem_ranges = [AddrRange("512MiB")]

# Multi-core MinorCPU Setup
system.cpu = [X86MinorCPU(cpu_id=i) for i in range(args.num_cpus)]

# Configure FloatSimdFU for each CPU
for cpu in system.cpu:
    for fu in cpu.executeFuncUnits.funcUnits:
        fu_name = fu.path().split(".")[-1]
        if "FloatSimd" in fu_name or "Float" in str(fu):
            fu.opLat = args.op_lat
            fu.issueLat = args.issue_lat

if args.op_lat + args.issue_lat != 7:
    print(
        f"[Warning] opLat ({args.op_lat}) + issueLat ({args.issue_lat}) "
        f"!= 7 cycles."
    )

# Custom L1 Cache Subclasses
class L1ICache(Cache):
    size = "32KiB"
    assoc = 2
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 4
    tgts_per_mshr = 20


class L1DCache(Cache):
    size = "32KiB"
    assoc = 4
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 8
    tgts_per_mshr = 20


# Crossbar, Cache, and Interrupt Connections
system.membus = SystemXBar()
for cpu in system.cpu:
    cpu.icache = L1ICache()
    cpu.dcache = L1DCache()

    cpu.icache.cpu_side = cpu.icache_port
    cpu.icache.mem_side = system.membus.cpu_side_ports
    cpu.dcache.cpu_side = cpu.dcache_port
    cpu.dcache.mem_side = system.membus.cpu_side_ports

    cpu.createInterruptController()
    for interrupt in cpu.interrupts:
        interrupt.pio = system.membus.mem_side_ports
        interrupt.int_requestor = system.membus.cpu_side_ports
        interrupt.int_responder = system.membus.mem_side_ports

system.system_port = system.membus.cpu_side_ports

# Memory Controller Setup (DDR3)
system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8()
system.mem_ctrl.dram.range = system.mem_ranges[0]
system.mem_ctrl.port = system.membus.mem_side_ports

# Workload Process Setup
process = Process()
cmd_args = [args.cmd]
if args.options:
    cmd_args.extend(args.options.split())
process.cmd = cmd_args

for cpu in system.cpu:
    cpu.workload = process
    cpu.createThreads()

system.workload = SEWorkload.init_compatible(args.cmd)

# Root Simulation Control
root = Root(full_system=False, system=system)
m5.instantiate()

print(
    f"Starting TLP simulation: Cores={args.num_cpus}, Binary={args.cmd}, "
    f"opLat={args.op_lat}, issueLat={args.issue_lat}"
)
exit_event = m5.simulate()
print(f"Exiting @ tick {m5.curTick()} because {exit_event.getCause()}")
