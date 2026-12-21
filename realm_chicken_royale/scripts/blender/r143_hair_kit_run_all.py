"""Drive r143_hair_kit_migrate.py over every entry of r143_hair_kit_specs.json (one background Blender each).

python r143_hair_kit_run_all.py <src_models_dir> <out_dir_or_INPLACE> [preview_dir] [filter_substring]
  src_models_dir: usually a pristine backup of assets/models (the pass is NOT idempotent: always run it
                  from the pre-R143 GLBs, never on already-migrated ones).
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
ASSETS = os.path.abspath(os.path.join(HERE, "..", "..", "assets", "models"))

src_dir, out_dir = sys.argv[1], sys.argv[2]
prev_dir = sys.argv[3] if len(sys.argv) > 3 else None
flt = sys.argv[4] if len(sys.argv) > 4 else ""
specs = json.load(open(os.path.join(HERE, "r143_hair_kit_specs.json"), encoding="utf-8"))
for rel, entry in specs.items():
    if rel.startswith("_") or flt not in rel:
        continue
    gender, mode, spec = entry
    src = os.path.join(src_dir, rel)
    dst = os.path.join(ASSETS, rel) if out_dir == "INPLACE" else os.path.join(out_dir, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".r143tmp.glb"
    cmd = [BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "r143_hair_kit_migrate.py"), "--",
           "--glb", src, "--gender", gender, "--mode", mode, "--spec", json.dumps(spec), "--out", tmp]
    if prev_dir:
        os.makedirs(prev_dir, exist_ok=True)
        cmd += ["--preview", os.path.join(prev_dir, rel.replace("/", "_")[:-4])]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    done = [l for l in r.stdout.splitlines() if l.startswith("R143_DONE")]
    if done and os.path.exists(tmp):
        shutil.move(tmp, dst)
        print("OK  ", rel, done[0][10:], flush=True)
    else:
        err = [l for l in (r.stdout + r.stderr).splitlines() if "Error" in l or "Traceback" in l or 'File "' in l][-6:]
        print("FAIL", rel, " | ".join(err), flush=True)
        if os.path.exists(tmp):
            os.remove(tmp)
