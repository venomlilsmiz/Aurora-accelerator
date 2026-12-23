#!/usr/bin/env python3
"""Aurora 2.0 development engine. No production mutation unless explicitly installed."""
import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, asdict

VERSION = "2.0.0-dev.3"
SUPPORTED = "5c5ec667c526bda3ec4cebd4c9db3a0559f7d10620f18174d51a1aa0db561805"
MIB = 1024**2
MAX_BYTES = 2 * 1024**3
MAX_WORKERS = 16
CACHE_PATTERN = re.compile(r"/steamapps/shadercache/([1-9][0-9]{0,14})/")
PROGRESS = re.compile(r"Compile graphics (\d+) / (\d+), skipped (\d+), cached (\d+)")
ROOT_REL = ".local/share/aurora-adaptive-engine"
ORIGINAL_NAME = "fossilize_replay.aurora-adaptive-original"
OWN_BENCHMARK_GROUP = None

def file_hash(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else _hash(f)

def _hash(f):
    h = hashlib.sha256()
    for chunk in iter(lambda: f.read(MIB), b""):
        h.update(chunk)
    return h.hexdigest()

def text(p, default=""):
    try:
        return p.read_text().strip()
    except OSError:
        return default

def load(p, default=None):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return default

def atomic(p, data, mode=0o600):
    fd, name = tempfile.mkstemp(prefix=".aurora-", dir=p.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fchmod(f.fileno(), mode)
            os.fsync(f.fileno())
        os.replace(name, p)
        dfd = os.open(p.parent, os.O_RDONLY | os.O_DIRECTORY)
        try: os.fsync(dfd)
        finally: os.close(dfd)
    finally:
        if os.path.exists(name): os.unlink(name)

def save(p, obj):
    atomic(p, json.dumps(obj, indent=2, sort_keys=True).encode())

def private_root(home):
    root = home / ROOT_REL
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    if root.is_symlink() or root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        raise RuntimeError("Unsafe private state directory")
    return root

def owned_file(p):
    if p.is_symlink() or not p.is_file() or p.stat().st_uid != os.getuid():
        raise RuntimeError("Unsafe or missing file: " + str(p))
    return p

def available_memory():
    m = re.search(r"^MemAvailable:\s+(\d+)",text(Path("/proc/meminfo")),re.M)
    return int(m.group(1)) // 1024 if m else 0

def cpu_list(value):
    result=set()
    try:
        for part in value.strip().split(","):
            ends=part.split("-")
            lo=int(ends[0]);hi=int(ends[-1])
            if len(ends)>2 or lo<0 or hi<lo or hi>1048575 or hi-lo>4096:return set()
            result.update(range(lo,hi+1))
    except ValueError:return set()
    return result

def cpu_topology(allowed,root=Path("/sys/devices/system/cpu"),cpuinfo=""):
    """Discover schedulable cores rather than guess from a processor name."""
    cpus=set(allowed)
    cores={};caches={};complete=True
    for cpu in sorted(cpus):
        base=root/f"cpu{cpu}";top=base/"topology"
        siblings=cpu_list(text(top/"thread_siblings_list")) & cpus
        if not siblings or cpu not in siblings:
            complete=False;siblings={cpu}
        key=tuple(sorted(siblings))
        kind=text(top/"core_type")
        capacity=text(base/"cpu_capacity")
        cores.setdefault(key,{"threads":list(key),"type":kind if kind.isdigit() else None,
                              "capacity":int(capacity) if capacity.isdigit() else None})
        for index in (base/"cache").glob("index*"):
            level=text(index/"level");ctype=text(index/"type")
            if level not in ("2","3") or ctype not in ("Unified","Data"):continue
            shared=cpu_list(text(index/"shared_cpu_list")) & cpus
            size=text(index/"size")
            if shared and size:caches[(level,ctype,tuple(sorted(shared)))]=size
    # Inconsistent topology must not pretend that SMT threads are independent cores.
    groups=list(cores.values())
    if sum(len(x["threads"]) for x in groups)!=len(cpus):complete=False
    def field(name):
        m=re.search(r"^"+name+r"\s*:\s*(.+)$",cpuinfo,re.M);return m.group(1).strip() if m else None
    types={g["type"] for g in groups if g["type"] is not None and g["type"]!="0"}
    capacities={g["capacity"] for g in groups if g["capacity"] is not None}
    vendor=field("vendor_id")
    # Only use kernel-reported asymmetry, never inference from arbitrary model strings.
    fast=None
    if complete and len(capacities)>1 and all(g["capacity"] is not None for g in groups):
        fast=sum(g["capacity"]==max(capacities) for g in groups)
    elif complete and vendor=="GenuineIntel" and types=={"1","2"} and all(g["type"] in types for g in groups):
        fast=sum(g["type"]=="2" for g in groups)
    return {"vendor":vendor,"family":field("cpu family"),"model":field("model"),
            "complete":complete,"physical_cores":len(groups) if complete else None,
            "fast_cores":fast,"groups":groups,
            "caches":[{"level":int(k[0]),"type":k[1],"shared_cpus":list(k[2]),"size":v} for k,v in sorted(caches.items())]}

def detect_hardware():
    cpuinfo = text(Path("/proc/cpuinfo"))
    cpu = re.search(r"^model name\s*:\s*(.+)$", cpuinfo, re.M)
    ram = re.search(r"^MemTotal:\s+(\d+)", text(Path("/proc/meminfo")), re.M)
    gpus = []
    for card in sorted(Path("/sys/class/drm").glob("card[0-9]*")):
        if not re.fullmatch(r"card\d+", card.name): continue
        dev = card/"device"
        if not dev.exists(): continue
        props = text(dev/"uevent")
        pci = re.search(r"^PCI_ID=(.+)$", props, re.M)
        driver = re.search(r"^DRIVER=(.+)$", props, re.M)
        if pci and driver:
            gpus.append({"pci":pci.group(1),"driver":driver.group(1)})
    icds=[]
    for p in sorted(Path("/usr/share/vulkan/icd.d").glob("*.json")):
        try:
            obj=json.loads(p.read_text())
            lib=Path(obj["ICD"]["library_path"])
            if not lib.is_absolute():
                lib=next((d/lib for d in (Path("/usr/lib64"),Path("/usr/lib"),Path("/usr/lib/x86_64-linux-gnu")) if (d/lib).exists()),lib)
            if not lib.exists(): continue
            s=lib.stat()
            item={"name":p.name,"json":file_hash(p),"driver_size":s.st_size,"driver_mtime_ns":s.st_mtime_ns}
            if p.name=="radeon_icd.x86_64.json":item["driver_sha256"]=file_hash(lib)
            icds.append(item)
        except (OSError,ValueError,KeyError,TypeError): continue
    hw={"cpu":cpu.group(1).strip() if cpu else "unknown","threads":len(os.sched_getaffinity(0)),
        "ram_mib":int(ram.group(1))//1024 if ram else 0,"gpu":gpus,
        "kernel":os.uname().release,"machine":os.uname().machine,"icds":icds,
        "topology":cpu_topology(os.sched_getaffinity(0),cpuinfo=cpuinfo)}
    hw["fingerprint"]=hashlib.sha256(json.dumps(hw,sort_keys=True).encode()).hexdigest()
    return hw

def candidate_settings(hw, stock_workers, stock_timeout):
    # Leave one logical CPU available unless a validated result proves otherwise.
    # Conservative memory budget: 512 MiB/worker plus 2 GiB reserved.
    cap=max(1,min(MAX_WORKERS,hw["threads"]-1,max(1,(hw["ram_mib"]-2048)//512)))
    workers=min(cap,stock_workers)
    top=hw.get("topology",{})
    if top.get("complete") and isinstance(top.get("physical_cores"),int):
        physical=top["physical_cores"]
        fast=top.get("fast_cores")
        # Compare core-first against available logical threads. Counts, not CPU pinning.
        if isinstance(fast,int) and 0<fast<physical:workers=min(cap,fast)
        elif 0<physical<hw["threads"]:workers=min(cap,physical)
    return list(dict.fromkeys([(workers,min(60,max(stock_timeout,30))),
                               (cap,min(60,max(stock_timeout,60)))]))

def cpu_temperature():
    readings=[]
    for h in Path("/sys/class/hwmon").glob("hwmon*"):
        if text(h/"name") in ("k10temp","coretemp"):
            for t in h.glob("temp*_input"):
                try:readings.append(int(text(t))/1000)
                except ValueError:pass
    return max(readings,default=None)

def safety(busy):
    if busy(): return "Steam/game/replay is active"
    if available_memory()<1536: return "low available RAM"
    if (temp:=cpu_temperature()) is not None and temp>=90:
        return "CPU temperature >=90 C"
    for b in Path("/sys/class/power_supply").glob("BAT*"):
        try:
            if text(b/"status")=="Discharging" and int(text(b/"capacity"))<=5:
                return "battery <=5%"
        except ValueError: pass
    return None

def wait_for_headroom(busy,limit=30,clock=time.monotonic,sleep=time.sleep):
    """Start each run at <=80 C where sensors exist, never wait through a live game."""
    deadline=clock()+limit
    while True:
        if (reason:=safety(busy)):raise TrainingDeferred(reason)
        temp=cpu_temperature()
        if temp is None or temp<=80:return
        if clock()>=deadline:raise TrainingDeferred("waiting for CPU cooldown")
        sleep(min(1,max(0,deadline-clock())))

def process_busy(comm,args,env,allow_idle_steam=False):
    """Classify only observed process evidence; not a universal game detector."""
    name=comm.lower()
    argv0=args[0].lower() if args else b""
    if name.startswith(("fossilize", "deadlock", "wine", "proton", "pressure-vessel", "pv-bwrap")):
        return True
    if b"fossilize_replay" in argv0 or any(arg.startswith(b"/") and b"/steamapps/common/" in arg.lower() for arg in args):
        return True
    for value in env:
        key,sep,val=value.partition(b"=")
        if sep and key in (b"SteamAppId",b"SteamGameId",b"SteamOverlayGameId",b"STEAM_COMPAT_APP_ID") and val.isdigit() and int(val)>0:
            return True
    if name in {"steam","steamwebhelper"}:
        return not allow_idle_steam or b"-applaunch" in args
    return False

def steam_busy(allow_idle_steam=False,proc_root=Path("/proc")):
    for p in proc_root.glob("[0-9]*"):
        try:
            if int(p.name)==os.getpid() or p.stat().st_uid!=os.getuid(): continue
            if OWN_BENCHMARK_GROUP is not None:
                fields=(p/"stat").read_text().rsplit(")",1)[1].split()
                if int(fields[2])==OWN_BENCHMARK_GROUP:continue
            comm=text(p/"comm")
            args=(p/"cmdline").read_bytes().split(b"\0")
            try:env=(p/"environ").read_bytes().split(b"\0")
            except PermissionError:env=[]
            if process_busy(comm,args,env,allow_idle_steam):return True
        except (OSError,ValueError,IndexError): continue
    return False

def training_busy():
    return steam_busy(allow_idle_steam=True)

class TrainingDeferred(RuntimeError):
    """A transient interruption; retain request, no partial profile."""
    pass

@dataclass(frozen=True)
class Request:
    appid: str
    paths: tuple
    workers: int
    timeout: int
    worker_index: int
    timeout_index: int

def parse_replay(args):
    # Only the exact native master protocol with unique existing separate flags.
    if args.count("--master-process")!=1: return None
    values={}
    for key in ("--num-threads","--timeout-seconds","--shmem-fd","--control-fd"):
        if args.count(key)!=1 or any(a.startswith(key+"=") for a in args):return None
        i=args.index(key)+1
        if i>=len(args) or not re.fullmatch(r"[0-9]{1,6}",args[i]):return None
        values[key]=(int(args[i]),i)
    # A production launch may express cache output paths as well; only .foz inputs count.
    sources=[]; ids=set()
    for a in args:
        if a.startswith("/") and (m:=CACHE_PATTERN.search(a)):
            ids.add(m.group(1))
            if a.endswith(".foz"): sources.append(a)
    if len(ids)!=1 or not sources or len(sources)>8:return None
    w,wi=values["--num-threads"]; t,ti=values["--timeout-seconds"]
    if not 1<=w<=128 or not 1<=t<=600:return None
    return Request(ids.pop(),tuple(dict.fromkeys(sources)),w,t,wi,ti)

def source_identity(req):
    items=[]
    for path in req.paths:
        p=Path(path)
        s=p.stat()
        items.append([str(p.resolve()),s.st_size,s.st_mtime_ns])
    return hashlib.sha256(json.dumps(items,sort_keys=True).encode()).hexdigest()

def profile_key(req, hw, compiler):
    return hashlib.sha256(json.dumps([VERSION,req.appid,hw["fingerprint"],compiler,req.workers,req.timeout,source_identity(req)],sort_keys=True).encode()).hexdigest()

def evidence_winner(results):
    """Strict comparable work, two repeat pairs, no crashed or incomplete candidate."""
    if not isinstance(results,list) or len(results)<4:return None
    by={}
    for r in results:
        try:
            k=(int(r["workers"]),int(r["timeout"]))
            if r["exit"]!=0 or r["stopped"] or r["total"]<=0 or not math.isfinite(r["seconds"]) or r["seconds"]<=0:return None
            if min(r["compiled"],r["skipped"],r["cached"],r["clean_crashes"],r["dirty_crashes"])<0:return None
            by.setdefault(k,[]).append(r)
        except (TypeError,KeyError,ValueError):return None
    stock=[k for k,rs in by.items() if all(r["baseline"] for r in rs)]
    if len(stock)!=1 or len(by[stock[0]])<2:return None
    baseline=by[stock[0]]
    # Strict equal denominators and complete coverage avoid the original benchmark's limitation.
    if any(r["dirty_crashes"] or r["cached"] or r["compiled"]<=0 or r["compiled"]+r["skipped"]>r["total"] for r in baseline):return None
    if len({r["total"] for r in baseline})!=1:return None
    baseline_complete=all(r["compiled"]+r["skipped"]>=r["total"] and not r["clean_crashes"] for r in baseline)
    base=sum(r["seconds"] for r in baseline)/len(baseline)
    winners=[]
    for k,rs in by.items():
        if k==stock[0] or len(rs)<2 or any(r["baseline"] for r in rs):continue
        if any(r["total"]!=baseline[0]["total"] or r["clean_crashes"] or r["dirty_crashes"] or r["cached"] or r["compiled"]<=0 or r["compiled"]+r["skipped"]!=r["total"] for r in rs):continue
        # Require every tuned run to beat the fastest baseline by at least 10%.
        if baseline_complete:
            accepted=(max(r["seconds"] for r in rs)<=min(r["seconds"] for r in baseline)*0.90
                      and min(r["compiled"] for r in rs)>=max(r["compiled"] for r in baseline))
        else:
            accepted=(max(r["seconds"] for r in rs)<=min(r["seconds"] for r in baseline)*1.25
                      and min(r["compiled"] for r in rs)>=1.10*max(r["compiled"] for r in baseline))
        if accepted:winners.append((sum(r["seconds"] for r in rs)/len(rs),k))
    if not winners:return None
    elapsed,(w,t)=min(winners)
    return {"workers":w,"timeout":t,"mean_seconds":elapsed,"baseline_mean_seconds":base,"repeats":len(by[(w,t)]),"criterion":"faster complete replay" if baseline_complete else "more completed work in comparable time"}

def queue_request(root, req, hw, compiler):
    key=profile_key(req,hw,compiler)
    q=root/("request-"+key+".json")
    if sum(1 for _ in root.glob("request-*.json"))>=128:return
    # Never overwrite an in-flight or previously evaluated request.
    if q.exists() or (root/("report-"+key+".json")).exists(): return
    save(q,{"request":asdict(req),"hardware":hw,"compiler":compiler,"queued":int(time.time())})

def select_args(args,root,hw,compiler,queue=True):
    req=parse_replay(args)
    if not req or compiler!=SUPPORTED or not (root/"enabled").is_file():return list(args)
    if len(hw.get("gpu",[]))!=1 or hw["gpu"][0].get("driver")!="amdgpu":return list(args)
    # Explicit device indices other than zero or ambiguous selection are not validated.
    if any(x.startswith("--device-index=") for x in args):return list(args)
    if "--device-index" in args:
        idx=args.index("--device-index")+1
        if args.count("--device-index")!=1 or idx>=len(args) or args[idx]!="0":return list(args)
    try:key=profile_key(req,hw,compiler)
    except OSError:return list(args)
    report=load(root/("report-"+key+".json"),{})
    if (isinstance(report,dict) and not report.get("error") and report.get("compiler")==compiler and
            report.get("fingerprint")==hw["fingerprint"] and report.get("appid")==req.appid and
            report.get("baseline")==[req.workers,req.timeout]):
        best=evidence_winner(report.get("results"))
        if best and (best["workers"],best["timeout"]) in candidate_settings(hw,req.workers,req.timeout):
            out=list(args);out[req.worker_index]=str(best["workers"]);out[req.timeout_index]=str(best["timeout"])
            return out
    if queue and (root/"auto-train").is_file():queue_request(root,req,hw,compiler)
    return list(args)

def replay():
    # Wrapper is the complete source file copied alongside the verified ELF.
    original=Path(sys.argv[0]).resolve().with_name(ORIGINAL_NAME)
    args=sys.argv[1:]
    try:
        root=Path.home()/ROOT_REL
        if root.is_dir() and not root.is_symlink() and root.stat().st_uid==os.getuid() and not root.stat().st_mode&0o077:
            args=select_args(args,root,detect_hardware(),file_hash(owned_file(original)))
    except Exception:
        # No optimization or queuing is worth blocking a valid Steam launch.
        pass
    os.execv(original,[str(original),*args])

def eligible_sources(req):
    paths=[]; size=0
    for value in req.paths:
        p=Path(value)
        if p.is_symlink() or not p.is_file() or p.stat().st_uid!=os.getuid():raise RuntimeError("Unsafe shader database")
        real=p.resolve()
        match=CACHE_PATTERN.search(str(real))
        if not match or match.group(1)!=req.appid or real.suffix!=".foz":raise RuntimeError("Shader database does not match the app")
        size+=real.stat().st_size
        if size>MAX_BYTES:raise RuntimeError("Database exceeds automatic benchmark size limit")
        paths.append(real)
    return paths,size

def snapshot_inputs(req,dest,guard=lambda:None):
    paths,size=eligible_sources(req)
    if shutil.disk_usage(dest).free<size+2*1024**3:raise RuntimeError("Insufficient scratch space")
    copies=[]
    for i,p in enumerate(paths):
        before=p.stat()
        target=dest/f"{i}.foz"
        with p.open("rb") as src,target.open("xb") as out:
            while chunk:=src.read(4*MIB):
                if (reason:=guard()):raise TrainingDeferred(reason)
                out.write(chunk)
        after=p.stat()
        if (before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_ino,after.st_size,after.st_mtime_ns):
            raise RuntimeError("Source changed during copy")
        target.chmod(0o400);copies.append(target)
    return copies

def parse_metrics(log):
    matches=PROGRESS.findall(log)
    if not matches:return {}
    out=dict(zip(("compiled","total","skipped","cached"),map(int,matches[-1])))
    for name,label in (("clean_crashes","Clean crashes"),("dirty_crashes","Dirty crashes")):
        m=re.findall(label+r" (\d+)",log)
        if not m:return {}
        out[name]=int(m[-1])
    return out

def stop_own_process(p):
    # Only this Popen's private session/process group is ever signalled.
    try:os.killpg(p.pid,signal.SIGTERM)
    except ProcessLookupError:
        p.wait();return
    try:p.wait(timeout=.5)
    except subprocess.TimeoutExpired:pass
    # The leader may exit while a replay worker still remains.
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    p.wait()

def benchmark_one(binary,inputs,work,w,t,baseline,icd,guard,limit=90):
    global OWN_BENCHMARK_GROUP
    work.mkdir()
    cache=work/"cache";cache.mkdir()
    env={k:v for k,v in os.environ.items() if not k.startswith(("MESA_","RADV_","VK_","FOSSILIZE_","STEAM_","LD_","XDG_"))}
    env.update(HOME=str(work),XDG_CACHE_HOME=str(cache),MESA_SHADER_CACHE_DIR=str(cache),
               MESA_GLSL_CACHE_DIR=str(cache),MESA_SHADER_CACHE_MAX_SIZE="512M",
               MESA_GLSL_CACHE_MAX_SIZE="512M",VK_DRIVER_FILES=str(icd))
    args=[str(binary),*map(str,inputs),"--progress","--spirv-val","--num-threads",str(w),
          "--on-disk-validation-whitelist",str(work/"white"),"--replayer-cache",str(work/"replay"),
          "--graphics-pipeline-range","0","1000","--compute-pipeline-range","0","0",
          "--raytracing-pipeline-range","0","0","--device-index","0","--timeout-seconds",str(t),"--implicit-whitelist","0"]
    reason=guard()
    if reason:return {"stopped":reason}
    start=time.monotonic()
    with (work/"replay.log").open("wb") as log:
        p=subprocess.Popen(args,env=env,cwd=work,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        OWN_BENCHMARK_GROUP=p.pid
        try:
            while p.poll() is None:
                reason=guard() or ("time limit" if time.monotonic()-start>limit else None)
                if reason:stop_own_process(p);break
                try:p.wait(timeout=.25)
                except subprocess.TimeoutExpired:pass
        finally:
            stop_own_process(p)
            OWN_BENCHMARK_GROUP=None
    reason=reason or guard()
    return {"workers":w,"timeout":t,"baseline":baseline,"seconds":round(time.monotonic()-start,3),"exit":p.returncode,
            "stopped":reason,**parse_metrics(text(work/"replay.log"))}

def train_one(root,binary,hw,busy=training_busy):
    if (reason:=safety(busy)):return {"deferred":reason}
    if (temp:=cpu_temperature()) is not None and temp>80:return {"deferred":"waiting for CPU cooldown"}
    if not (root/"enabled").is_file() or not (root/"auto-train").is_file():return {"deferred":"automatic training disabled"}
    if file_hash(owned_file(binary))!=SUPPORTED:return {"deferred":"unvalidated compiler"}
    # First preview: single AMD RADV GPU, known native ICD.
    icd=Path("/usr/share/vulkan/icd.d/radeon_icd.x86_64.json")
    if len(hw["gpu"])!=1 or hw["gpu"][0]["driver"]!="amdgpu" or not icd.is_file() or not any(i["name"]==icd.name for i in hw["icds"]):
        return {"deferred":"unvalidated GPU or ICD"}
    for q in sorted(root.glob("request-*.json")):
        obj=load(q,{})
        if not isinstance(obj,dict) or obj.get("compiler")!=SUPPORTED or obj.get("hardware",{}).get("fingerprint")!=hw["fingerprint"]:continue
        try:req=Request(**obj["request"])
        except (KeyError,TypeError):continue
        try:key=profile_key(req,hw,SUPPORTED)
        except OSError:continue
        if q.name!="request-"+key+".json" or (root/("report-"+key+".json")).exists():continue
        # Bound automatic CPU time and disk usage to one request per invocation.
        contenders=[x for x in candidate_settings(hw,req.workers,req.timeout) if x!=(req.workers,req.timeout)]
        if not contenders:return {"deferred":"no candidate settings"}
        results=[]
        try:
            with tempfile.TemporaryDirectory(prefix="isolated-",dir=root) as d:
                work=Path(d); inp=work/"inputs";inp.mkdir()
                copied=snapshot_inputs(req,inp,lambda:safety(busy))
                profiles=[(req.workers,req.timeout),*contenders]
                for repeat in range(2):
                    for w,t in (profiles if repeat==0 else list(reversed(profiles))):
                        wait_for_headroom(busy)
                        r=benchmark_one(binary,copied,work/f"run-{len(results)}",w,t,(w,t)==profiles[0],icd,lambda:safety(busy))
                        results.append(r)
                        if r.get("stopped") and r["stopped"]!="time limit":raise TrainingDeferred(r["stopped"])
                        if r.get("stopped") or r.get("exit")!=0 or "total" not in r:raise RuntimeError("benchmark incomplete")
        except TrainingDeferred as e:
            # A game or production replay took priority. No partial report; next timer may retry.
            return {"deferred":str(e),"appid":req.appid}
        except (RuntimeError,OSError) as e:
            # No automatic retry storm. A user may explicitly remove the failure report.
            report={"appid":req.appid,"compiler":SUPPORTED,"fingerprint":hw["fingerprint"],"baseline":[req.workers,req.timeout],"results":results,"error":str(e)}
        else:report={"appid":req.appid,"compiler":SUPPORTED,"fingerprint":hw["fingerprint"],"baseline":[req.workers,req.timeout],"results":results}
        try:source_unchanged=profile_key(req,hw,SUPPORTED)==key
        except OSError:source_unchanged=False
        if not source_unchanged:report["error"]="source database changed"
        report["winner"]=evidence_winner(results) if "error" not in report else None
        save(root/("report-"+key+".json"),report)
        q.unlink(missing_ok=True)
        return {"appid":req.appid,"validated":bool(report["winner"]),"report":str(root/("report-"+key+".json"))}
    return {"status":"no eligible queued request"}

def sample_workers(appid):
    out={}
    for p in Path("/proc").glob("[0-9]*"):
        try:
            if p.stat().st_uid!=os.getuid() or not text(p/"comm").startswith("fossilize_repla"):continue
            args=(p/"cmdline").read_bytes().decode(errors="replace")
            if f"/steamapps/shadercache/{appid}/" not in args:continue
            a=(p/"stat").read_text().rsplit(")",1)[1].split()
            out[p.name]={"parent":a[1],"state":a[0],"ticks":int(a[11])+int(a[12]),"start":a[19]}
        except (OSError,ValueError,IndexError):continue
    return out

def classify(old,new,seconds,hz):
    out=[]
    for pid,n in new.items():
        o=old.get(pid)
        if not o or o["start"]!=n["start"]:label="new worker"
        elif n["state"]=="Z":label="exited/zombie"
        elif n["state"] in ("T","t"):label="paused"
        elif n["ticks"]>o["ticks"]:label="CPU active — useful progress not proven"
        else:label="no CPU activity during sample — waiting or stalled"
        out.append({"pid":pid,"parent":n["parent"],"state":n["state"],"classification":label,
                    "cpu_pct":round((n["ticks"]-o["ticks"])*100/(hz*seconds),1) if o and o["start"]==n["start"] else None})
    return out

class Installer:
    def __init__(self,home,steam,busy=steam_busy,expected=SUPPORTED):
        self.root=private_root(home);self.binary=steam.resolve()/"ubuntu12_64/fossilize_replay"
        self.orig=self.binary.with_name(ORIGINAL_NAME);self.state=self.root/"install.json"
        self.busy=busy;self.expected=expected
        self.wrapper=Path(__file__).read_bytes()
    def quiet(self):
        if self.busy():raise RuntimeError("Exit Steam and games; no production changes attempted")
    def install(self,auto=False):
        self.quiet()
        if any(p.exists() or p.is_symlink() for p in (self.orig,self.state)):raise RuntimeError("Existing installation/recovery state")
        before=owned_file(self.binary).read_bytes()
        if not before.startswith(b"\x7fELF") or hashlib.sha256(before).hexdigest()!=self.expected:raise RuntimeError("Unknown or already wrapped Steam compiler")
        mode=stat.S_IMODE(self.binary.stat().st_mode)
        save(self.state,{"binary":str(self.binary),"original_sha":self.expected,"wrapper_sha":hashlib.sha256(self.wrapper).hexdigest(),"mode":mode})
        atomic(self.orig,before,mode)
        self.quiet()
        if file_hash(self.binary)!=self.expected:raise RuntimeError("Steam binary changed during preparation")
        atomic(self.root/"engine.py",self.wrapper,0o700)
        atomic(self.binary,self.wrapper,mode)
        if auto:atomic(self.root/"auto-train",b"1\n")
        atomic(self.root/"enabled",b"1\n")
    def restore(self):
        self.quiet()
        s=load(self.state,{})
        if s.get("binary")!=str(self.binary) or s.get("original_sha")!=self.expected:raise RuntimeError("Missing or mismatched recovery state")
        for flag in ("enabled","auto-train"):(self.root/flag).unlink(missing_ok=True)
        if file_hash(owned_file(self.orig))!=self.expected:raise RuntimeError("Original backup corrupt")
        current=file_hash(owned_file(self.binary))
        if current==s["wrapper_sha"]:atomic(self.binary,self.orig.read_bytes(),s["mode"])
        elif current!=self.expected:return "Steam binary changed independently; untouched, recovery backup retained"
        self.orig.unlink();self.state.unlink()
        (self.root/"engine.py").unlink(missing_ok=True)
        return "Verified original restored"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["status","monitor","install","disable","restore","train-queued"])
    p.add_argument("--require-steam-closed",action="store_true",help="Use the stricter training guard")
    p.add_argument("--appid");p.add_argument("--auto-train",action="store_true")
    p.add_argument("--confirm-preview",action="store_true",help="Explicit opt-in to unvalidated development installation")
    a=p.parse_args()
    if a.command=="monitor":
        if not a.appid or not a.appid.isdigit():p.error("--appid required")
        old=sample_workers(a.appid);start=time.monotonic();time.sleep(2)
        print(json.dumps(classify(old,sample_workers(a.appid),time.monotonic()-start,os.sysconf("SC_CLK_TCK")),indent=2));return
    home=Path.home();steam=home/".local/share/Steam"
    if a.command=="status":
        hw=detect_hardware()
        print(json.dumps({"version":VERSION,"hardware":hw,"proposed_settings_for_8_10":candidate_settings(hw,8,10),"steam_busy":steam_busy(),"training_busy":training_busy(),"mode":"development preview; no changes"},indent=2));return
    if os.geteuid()==0:raise RuntimeError("Never run as root")
    i=Installer(home,steam)
    with (i.root/"control.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if a.command=="install":
            if not a.confirm_preview:p.error("Development build requires --confirm-preview")
            i.install(a.auto_train);print("Preview installed; fully tested profiles only. Restart Steam manually.")
        elif a.command=="disable":
            i.quiet()
            for flag in ("enabled","auto-train"):(i.root/flag).unlink(missing_ok=True)
            print("Disabled; Steam must remain closed until configuration complete")
        elif a.command=="restore":print(i.restore())
        elif a.command=="train-queued":print(json.dumps(train_one(i.root,i.orig,detect_hardware(),busy=steam_busy if a.require_steam_closed else training_busy),indent=2))

if __name__=="__main__":
    if Path(sys.argv[0]).name=="fossilize_replay":replay()
    else:
        try:main()
        except (OSError,RuntimeError,ValueError) as e:
            print("Aurora:",e,file=sys.stderr);sys.exit(1)
