"""Launch the sealed runner once, keep a gzip receipt of the call, then write results/extension-run.json."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("../../toolkit"))

from prt import integrity  # noqa: E402

RUN = sys.argv[1] if len(sys.argv) > 1 else "results/run-1"
PY = os.path.join(PKG, "environment/.venv/bin/python")
RUNNER = os.path.join(PKG, "scripts/run_protocol.py")
RECEIPT = os.path.join(PKG, "results/receipts", os.path.basename(RUN) + ".json.gz")


def main():
    if integrity.check_seal(PKG):
        sys.exit("seal check failed")
    if os.path.exists(os.path.join(PKG, "results/extension-run.json")):
        sys.exit("results/extension-run.json already exists")
    cmd = [PY, RUNNER, RUN]
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    rec = integrity.run_with_receipt(cmd, RECEIPT, cwd=PKG, timeout=8 * 3600, inputs=[RUNNER])
    finished = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    outputs = [os.path.relpath(os.path.join(PKG, RUN, n), PKG)
               for n in ("per_image.jsonl", "progress.jsonl", "summary.json")
               if os.path.exists(os.path.join(PKG, RUN, n))]
    outputs.append(os.path.relpath(RECEIPT, PKG))
    out = {"ran": True, "command": " ".join(cmd), "started": started, "finished": finished,
           "exit_code": rec["returncode"], "timed_out": rec["timed_out"], "outputs": outputs, "receipts": 1}
    if rec["returncode"] != 0:
        out["failure_kept"] = True
    with integrity.open_new(os.path.join(PKG, "results/extension-run.json")) as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps(out, indent=1))
    return 0 if rec["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
