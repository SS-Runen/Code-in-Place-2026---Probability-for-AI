"""Scratch: SIMULATED. Seconds per world of part C at 2,000 placebo series, through the tool's own stream and function, for worlds 0 to 4 of seed 20261211 (each timed alone)."""
import importlib.util, sys, time
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("tool_by_path", sys.argv[1])
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
program = tool.load_check_program(sys.argv[2])
seconds = []
for world in range(5):
    start = time.perf_counter()
    numbers = program.part_c_results(tool.stream(20261211, tool.WORLDS_OF_PART_C_STREAM, world), placebo_series=2000)
    seconds.append(time.perf_counter() - start)
    print("world", world, "seconds", round(seconds[-1], 3), "entries", len(numbers))
print("mean_seconds_per_world_over_5_worlds", round(sum(seconds) / len(seconds), 3), "min", round(min(seconds), 3), "max", round(max(seconds), 3))
