"""Price a 20-cycle edit-test loop from listed rates read Dec 18, 2026.
Floo exec sum is measured (results.json). Competitor figures are listed/
documented, never measured. Think gaps are a labeled model."""
EXEC_SUM_S = 10.347   # measured sum of 20 exec walls, keep-warm 0
CYCLES = 20

def price(think_s):
    wall = EXEC_SUM_S + (CYCLES - 1) * think_s
    # Floo small (1 vCPU, 512 MiB), listed $0.045/vCPU-hour + $0.015/GiB-hour,
    # per second while a machine is attached; exec wall is an upper bound.
    floo = EXEC_SUM_S * (0.045 + 0.5 * 0.015) / 3600
    # Modal Sandbox, listed $0.00003942/core-second + $0.00000667/GiB-second
    # (non-preemptible). 0.5 core = 1 vCPU equivalent, 0.5 GiB. A running
    # sandbox bills its request for its whole lifetime, think time included.
    modal = wall * (0.5 * 0.00003942 + 0.5 * 0.00000667)
    # Fly shared-cpu-1x 512MB, listed $3.69/month (Ashburn), billed per second
    # while running. Autostop is proxy/traffic driven and its stop loop runs
    # every few minutes (documented), so an exec loop holds the Machine for
    # the session; rootfs at $0.15/GB-month while stopped is excluded.
    fly = wall * (3.69 / 720 / 3600)
    return wall, floo, modal, fly

if __name__ == "__main__":
    for think in (3, 15, 30):
        wall, floo, modal, fly = price(think)
        print(f"think {think:>2}s  wall {wall:6.1f}s  Floo ${floo:.6f}  "
              f"Modal ${modal:.6f} ({modal/floo:.1f}x)  Fly ${fly:.6f} ({fly/floo:.1f}x)")
