"""Manual, bounded native RADV worker comparison. Never installs a wrapper."""
import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

# The developer checkout owns the experimental engine. Do not bundle legacy
# wrapper installation code into the portable manager.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import adaptive_engine as engine

def compare(source, *, confirmed=False, stock=6, candidate=8, timeout=10):
    if not confirmed:
        raise ValueError("Explicit benchmark consent required")
    hw = engine.detect_hardware()
    if not 1 <= stock < candidate <= hw["threads"] or candidate > 16 or not 1 <= timeout <= 60:
        raise ValueError("Worker count or deadline outside the safe comparison budget")
    if len(hw["gpu"]) != 1 or hw["gpu"][0]["driver"] != "amdgpu":
        raise ValueError("This preview supports single AMD RADV GPUs only")
    source = Path(source)
    match = engine.CACHE_PATTERN.search(str(source.resolve()))
    if not match or source.suffix != ".foz":
        raise ValueError("Select a local Steam pipeline database")
    from compiler_probe import find_compiler
    binary = find_compiler(Path.home())
    icd = Path("/usr/share/vulkan/icd.d/radeon_icd.x86_64.json")
    if binary is None or not icd.is_file() or engine.file_hash(engine.owned_file(binary)) != engine.SUPPORTED:
        raise ValueError("Compiler or graphics driver not validated for this benchmark")
    guard = lambda: engine.safety(engine.training_busy)
    if reason := guard():
        return {"state":"deferred","reason":reason,"results":[],"winner":None}
    before = engine.file_hash(source)
    results = []
    req = engine.Request(match.group(1),(str(source),),stock,timeout,0,0)
    # Use the user's Steam filesystem for scratch space, not /tmp RAM.
    with tempfile.TemporaryDirectory(prefix="aurora-worker-benchmark-",dir=Path.home()) as tmp:
        root = Path(tmp); inputs = root/"inputs";inputs.mkdir()
        copied = engine.snapshot_inputs(req,inputs,guard)
        compiler = root/"fossilize_replay";shutil.copy2(binary,compiler);compiler.chmod(0o500)
        if engine.file_hash(compiler) != engine.SUPPORTED:
            raise ValueError("Compiler copy changed")
        for index, workers in enumerate((stock,candidate,candidate,stock)):
            try:engine.wait_for_headroom(engine.training_busy)
            except engine.TrainingDeferred:break
            result = engine.benchmark_one(compiler,copied,root/f"run-{index}",workers,timeout,workers==stock,icd,guard,limit=60)
            results.append(result)
            if result.get("stopped") or result.get("exit") != 0 or result.get("compiled",0)<=0:break
    unchanged = engine.file_hash(source)==before and engine.file_hash(binary)==engine.SUPPORTED
    return {"state":"complete" if len(results)==4 and unchanged else "incomplete","source_unchanged":unchanged,
            "results":results,"winner":engine.evidence_winner(results) if unchanged else None}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--confirm",action="store_true")
    parser.add_argument("--stock",type=int,default=6)
    parser.add_argument("--candidate",type=int,default=8)
    args=parser.parse_args()
    print(json.dumps(compare(args.source,confirmed=args.confirm,stock=args.stock,candidate=args.candidate),indent=2))
