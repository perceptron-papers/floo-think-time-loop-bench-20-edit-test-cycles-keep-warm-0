"""20 edit-test cycles in one Floo sandbox, keep-warm 0, 3s think gap between cycles.
Files must persist across exec calls while no machine is attached between them.
Requires floo CLI, active org floo-org. Zero model calls."""
import json, os, statistics, subprocess, time
FLOO = os.path.expanduser("~/.local/bin/floo")
APP = "perceptron-comparisons-1218"
CYCLES = 20
THINK_S = 3.0

def run(args, timeout=180):
    t0 = time.perf_counter()
    p = subprocess.run([FLOO, "--json"] + args, capture_output=True, text=True, timeout=timeout)
    return round(time.perf_counter() - t0, 3), p

def main():
    _, p = run(["orgs", "list"])
    cur = [o for o in json.loads(p.stdout)["data"]["orgs"] if o["current"]][0]
    assert cur["slug"] == "floo-org", cur["slug"]
    dt, p = run(["sandboxes", "create", "--app", APP, "--size", "small",
                 "--timeout", "900", "--keep-warm", "0", "--tag", "task=thinktime-1218"])
    data = json.loads(p.stdout); assert data.get("success"), data
    sb = data["data"]["id"]; create_s = dt
    print(f"created {sb} in {create_s}s", flush=True)
    code = (
        "import json,os\n"
        "os.makedirs('/work',exist_ok=True)\n"
        "n=0\n"
        "if os.path.exists('/work/counter.txt'): n=int(open('/work/counter.txt').read())\n"
        "n+=1\n"
        "open('/work/counter.txt','w').write(str(n))\n"
        "open('/work/app.py','w').write(f'def value():\\n    return {n}\\n')\n"
        "ns={}; exec(open('/work/app.py').read(),ns)\n"
        "assert ns['value']()==n\n"
        "with open('/work/log.txt','a') as f: f.write(f'cycle {n} ok\\n')\n"
        "print(json.dumps({'cycle':n,'log_lines':len(open('/work/log.txt').readlines())}))\n"
    )
    rows = []
    t_start = time.perf_counter()
    for i in range(1, CYCLES + 1):
        if i > 1:
            time.sleep(THINK_S)  # model think time: no command running
        dt, p = run(["sandboxes", "exec", sb, "--", "python3", "-c", code])
        out = json.loads(p.stdout)
        stdout = out["data"]["stdout"].strip()
        rows.append({"cycle": i, "exec_wall_s": dt, "rc": p.returncode, "stdout": stdout})
        print(i, dt, stdout, flush=True)
    wall = round(time.perf_counter() - t_start, 3)
    dt_ls, p = run(["sandboxes", "ls", sb, "/work"])
    ls_out = p.stdout.strip()[-500:]
    dt, p = run(["sandboxes", "terminate", "--yes-i-know-this-destroys-data", sb])
    walls = [r["exec_wall_s"] for r in rows]
    out = {"org": "floo-org", "app": APP, "size": "small (1 vCPU, 512 MiB)", "keep_warm_s": 0,
           "cycles": CYCLES, "think_gap_s": THINK_S, "create_s": create_s,
           "exec_walls_s": walls, "exec_sum_s": round(sum(walls), 3),
           "exec_median_s": round(statistics.median(walls), 3),
           "exec_min_s": min(walls), "exec_max_s": max(walls),
           "total_wall_s": wall, "ls_s": dt_ls, "ls_out": ls_out,
           "rows": rows, "terminate_s": dt}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(out, open(os.path.join(here, "results.json"), "w"), indent=2)
    print(json.dumps({k: out[k] for k in ("create_s","exec_sum_s","exec_median_s","exec_min_s","exec_max_s","total_wall_s","ls_s")}, indent=2))

if __name__ == "__main__":
    main()
