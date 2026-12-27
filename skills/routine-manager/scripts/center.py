#!/usr/bin/env python3
"""Offline, scoped Operations Center. No network and no destructive commands."""
import argparse, copy, hashlib, html, json, os, re, sys, tempfile, uuid
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit, unquote
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parents[1]
CORE = ["projects", "tasks", "calendar", "someday", "governance"]
OPTIONAL = ["learning", "publications", "capabilities", "knowledge"]
KINDS = {"area","project","task","event","idea","capture","artifact","discipline","publication","capability","knowledge","monitoring"}
TASK_STATES = {"pending","active","waiting","blocked","review","done-reported","done-verified","cancelled"}
LOCALES = {"en","pt-BR","es"}
ID = re.compile(r"[a-z][a-z0-9-]{1,63}\Z")
SCHEMA = "center-data/1"
def require(ok, msg):
    if not ok: raise ValueError(msg)
def canonical(v): return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",",":"))
def digest(v): return hashlib.sha256(canonical(v).encode()).hexdigest()
def load(path): return json.loads(Path(path).read_text(encoding="utf-8"))
def atomic(path, text):
    path=Path(path); require(not path.is_symlink(),"Symlink refused")
    with tempfile.NamedTemporaryFile("w",encoding="utf-8",dir=path.parent,delete=False) as f:
        tmp=f.name; f.write(text); f.flush(); os.fsync(f.fileno())
    try: os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def root_path(path):
    raw=Path(path).expanduser()
    require(not raw.is_symlink(),"Symlink root refused")
    root=raw.resolve()
    require(root != Path(root.anchor) and root != Path.home().resolve(),"Choose a dedicated directory, not a home or disk root")
    return root
def safe_link(link):
    require(isinstance(link,str) and bool(link),"Invalid link")
    p=urlsplit(link)
    if p.scheme: return p.scheme=="https" and bool(p.netloc) and not p.username and not p.password
    decoded=unquote(p.path)
    return not p.netloc and not decoded.startswith(("/", chr(92))) and not any(i in {"..","."} for i in Path(decoded).parts) and not re.match(r"^[A-Za-z]:",decoded) and chr(92) not in decoded
def valid_date(d):
    return isinstance(d,str) and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}",d)) and date.fromisoformat(d).isoformat()==d
def settings(cfg):
    require(isinstance(cfg,dict),"Config must be an object")
    require(set(cfg)<= {"name","locale","timezone","areas","optional_modules"},"Unexpected config field")
    name=cfg.get("name","Operations Center"); locale=cfg.get("locale","en"); zone=cfg.get("timezone","UTC")
    require(isinstance(name,str) and 0<len(name.strip())<=100,"Invalid center name")
    require(locale in LOCALES,"Unsupported locale")
    ZoneInfo(zone)
    areas=cfg.get("areas",[]); optional=cfg.get("optional_modules",[])
    require(isinstance(areas,list) and len(areas)<=30 and all(isinstance(x,str) and 0<len(x.strip())<=80 for x in areas),"Invalid areas")
    require(len({x.strip().casefold() for x in areas})==len(areas),"Duplicate area")
    require(isinstance(optional,list) and len(set(optional))==len(optional) and all(x in OPTIONAL for x in optional),"Invalid optional modules")
    return {"name":name.strip(),"locale":locale,"timezone":zone,"areas":[x.strip() for x in areas],"optional_modules":optional}
def make_plan(root,cfg):
    root=root_path(root); cfg=settings(cfg)
    instance_id=str(uuid.uuid5(uuid.NAMESPACE_URL,"routine-manager:"+str(root)))
    core={"schema":"center-plan/1","root":str(root),"instance_id":instance_id,"config":cfg,"create":["center.json","index.html"],"automation":[]}
    return dict(core,approval_hash=digest(core))
def validate(data):
    require(isinstance(data,dict) and data.get("schema")==SCHEMA,"Invalid data schema")
    require(data.get("locale") in LOCALES,"Invalid locale")
    require(isinstance(data.get("revision"),int) and data["revision"]>=0,"Invalid revision")
    require(isinstance(data.get("instance_id"),str) and len(data["instance_id"])==36,"Invalid instance")
    require(isinstance(data.get("modules"),list) and set(CORE)<=set(data["modules"])<=set(CORE+OPTIONAL),"Invalid modules")
    records=data.get("records");require(isinstance(records,list),"records must be list")
    by={}
    for r in records:
        require(isinstance(r,dict),"Invalid record")
        i=r.get("id"); k=r.get("kind"); t=r.get("title")
        require(isinstance(i,str) and bool(ID.fullmatch(i)) and i not in by,"Missing/duplicate/invalid ID")
        require(k in KINDS and isinstance(t,str) and 0<len(t.strip())<=500,"Invalid kind or title")
        require(not any(key.lower() in {"password","secret","token","api_key","credential","credentials"} for key in r),"Sensitive fields forbidden")
        if "link" in r and r["link"] is not None: require(safe_link(r["link"]),"Unsafe link")
        for field in ("due","date","updated"):
            if r.get(field) is not None: require(valid_date(r[field]),"Invalid date")
        if k=="task":
            require(r.get("status") in TASK_STATES,"Invalid task status")
            if r["status"]=="done-verified": require(bool(r.get("evidence")),"Verified completion requires evidence")
        if k=="idea": require(r.get("due") is None and r.get("status") in (None,"uncommitted","archived"),"Ideas cannot have active commitments")
        if k=="project": require(bool(r.get("area_id")) and bool(r.get("outcome")),"Project needs area and outcome")
        if k=="event": require(r.get("date") and r.get("event_type") in {"commitment","achievement"} and bool(r.get("evidence")),"Event requires real date, type, evidence")
        if k=="artifact": require(r.get("link") and (r.get("project_id") or r.get("area_id")),"Artifact needs actual locator and parent")
        if k=="publication":
            require(r.get("status") in {"idea","drafting","review","ready","published","cancelled"},"Invalid publication stage")
            if r["status"]=="published":require(bool(r.get("date") and r.get("link") and r.get("evidence")),"Published requires evidence, date, link")
        if k=="knowledge" and r.get("status")=="transferred":require(bool(r.get("evidence")),"Transfer requires evidence")
        if k=="monitoring" and r.get("status")=="active":require(bool(r.get("evidence") and r.get("cadence") and r.get("stop_condition") and r.get("source")),"Active monitoring needs approved and verified schedule")
        if k=="discipline":
            u=r.get("units");require(isinstance(u,list),"Discipline requires units")
            seen=set()
            for unit in u:
                require(isinstance(unit,dict) and isinstance(unit.get("id"),str) and unit["id"] not in seen and bool(unit.get("title")) and isinstance(unit.get("studied"),bool),"Invalid or duplicate unit")
                seen.add(unit["id"])
                a=unit.get("autonomy")
                require(a in (None,0,20,40,60,80,100),"Invalid autonomy")
                if a is not None or unit["studied"]:require(bool(unit.get("evidence")),"Study/autonomy requires evidence")
        by[i]=r
    seen_titles=set()
    for i,r in by.items():
        for field,kind in (("area_id","area"),("project_id","project")):
            if r.get(field):require(r[field] in by and by[r[field]]["kind"]==kind,"Dangling parent")
        if r.get("area_id") and r.get("project_id"):require(by[r["project_id"]].get("area_id")==r["area_id"],"Parent area mismatch")
        for dep in r.get("dependencies",[]):
            require(dep!=i and dep in by and by[dep]["kind"]=="task","Invalid dependency")
        key=(r["kind"],r.get("project_id") or r.get("area_id"),r["title"].strip().casefold())
        require(key not in seen_titles,"Duplicate title in same scope; disambiguate explicitly")
        seen_titles.add(key)
    visiting=set(); visited=set()
    def visit(i):
        require(i not in visiting,"Dependency cycle")
        if i in visited:return
        visiting.add(i)
        for dep in by[i].get("dependencies",[]): visit(dep)
        visiting.remove(i);visited.add(i)
    for i in by:visit(i)
    return data
def render(data,mode="home"):
    validate(data)
    payload={"schema":"cop-data/1","mode":mode,"records":data["records"],"title":data["name"],"locale":data["locale"],"modules":data["modules"],"revision":data["revision"]}
    j=canonical(payload).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    template=(BASE/"assets/panel.html").read_text(encoding="utf-8")
    css=(BASE/"assets/visual.css").read_text(encoding="utf-8")
    return template.replace("/*__CENTER_CSS__*/",css,1).replace("__CENTER_DATA__",j,1)
def read(root):
    require((root/"center.json").is_file() and not (root/"center.json").is_symlink(),"No verified center in selected directory")
    return validate(load(root/"center.json"))
def write_view(root,data): atomic(root/"index.html",render(data))
def apply(root,plan,approval):
    root=root_path(root); require(plan.get("root")==str(root),"Plan targets a different directory")
    expected=make_plan(root,plan["config"])
    require(plan==expected and approval==expected["approval_hash"],"Plan changed or not approved")
    if root.exists():
        require(root.is_dir(),"Not a directory")
        if (root/"center.json").exists():
            data=read(root);require(data["instance_id"]==plan["instance_id"] and data.get("plan_hash")==approval,"Existing center differs; do not overwrite")
            write_view(root,data);return {"result":"reused","revision":data["revision"],"instance_id":data["instance_id"]}
        require(not any(root.iterdir()),"Directory is not empty; choose a new target")
    else:
        require(root.parent.is_dir(),"Choose a target with an existing parent")
        root.mkdir()
    c=plan["config"];data={"schema":SCHEMA,"instance_id":plan["instance_id"],"plan_hash":approval,"name":c["name"],"locale":c["locale"],"timezone":c["timezone"],"modules":CORE+c["optional_modules"],"revision":0,"records":[{"id":f"area-{i+1:02}","kind":"area","title":title} for i,title in enumerate(c["areas"])]}
    validate(data); atomic(root/"center.json",canonical(data)+"\n"); write_view(root,data)
    return {"result":"created","revision":0,"instance_id":data["instance_id"]}
def upsert(root,record,expected_revision):
    root=root_path(root); data=read(root); require(data["revision"]==expected_revision,"Stale revision; re-read before updating")
    new=copy.deepcopy(data); records=new["records"]; idx=next((i for i,r in enumerate(records) if r["id"]==record.get("id")),None)
    if idx is None:records.append(record)
    else:
        prior=records[idx]
        require(prior["kind"]==record.get("kind"),"Cannot change record kind; link a new record")
        require(not prior.get("evidence") or record.get("evidence")==prior["evidence"] or (isinstance(prior["evidence"],list) and isinstance(record.get("evidence"),list) and all(x in record["evidence"] for x in prior["evidence"])),"Preserve previous evidence")
        if prior["kind"]=="discipline":
            old_units={u["id"]:u for u in prior["units"]}
            for uid,old_unit in old_units.items():
                current=next((u for u in record.get("units",[]) if u["id"]==uid),None)
                require(current is not None,"Preserve mapped units; revise curriculum explicitly")
                if old_unit.get("evidence"):
                    require(all(x in current.get("evidence",[]) for x in old_unit["evidence"]),"Preserve unit evidence")
                if current.get("autonomy")!=old_unit.get("autonomy"):
                    require(current.get("evidence")!=old_unit.get("evidence"),"Autonomy change needs new evidence")
        records[idx]=record
    if records==data["records"]:return {"result":"unchanged","revision":data["revision"]}
    new["revision"]+=1;validate(new)
    # Atomic source write; rerender can be safely retried if interrupted.
    atomic(root/"center.json",canonical(new)+"\n");write_view(root,new)
    return {"result":"updated","revision":new["revision"]}
def audit(root):
    root=root_path(root); data=read(root); issues=[]
    for r in data["records"]:
        if r["kind"]=="task" and r["status"] in {"active","pending","blocked","waiting"} and not r.get("next"):issues.append({"id":r["id"],"issue":"next-action-missing"})
        if r["kind"]=="task" and r.get("due") and r["due"]<date.today().isoformat() and r["status"] not in {"done-reported","done-verified","cancelled"}:issues.append({"id":r["id"],"issue":"past-due"})
        if r["kind"]=="artifact" and r.get("link") and not urlsplit(r["link"]).scheme:
            dest=(root/r["link"]).resolve()
            if not dest.is_relative_to(root) or not dest.exists():issues.append({"id":r["id"],"issue":"local-artifact-unavailable"})
    current=root/"index.html"
    if not current.exists() or current.read_text(encoding="utf-8")!=render(data):issues.append({"issue":"view-out-of-sync"})
    return {"revision":data["revision"],"records":len(data["records"]),"issues":issues}
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    for command in ("plan","apply","upsert","render","audit"):
        a=sub.add_parser(command);a.add_argument("--root",required=True)
        if command=="plan":a.add_argument("--config",required=True);a.add_argument("--output")
        elif command=="apply":a.add_argument("--plan",required=True);a.add_argument("--approve",required=True)
        elif command=="upsert":a.add_argument("--record",required=True);a.add_argument("--expected-revision",required=True,type=int)
    args=p.parse_args();root=root_path(args.root)
    if args.cmd=="plan":
        result=make_plan(root,load(args.config))
        if args.output:
            output=Path(args.output); require(not output.exists() and output.parent.exists(),"Choose a new plan file")
            with output.open("x",encoding="utf-8") as f:f.write(canonical(result)+"\n")
    elif args.cmd=="apply":result=apply(root,load(args.plan),args.approve)
    elif args.cmd=="upsert":result=upsert(root,load(args.record),args.expected_revision)
    elif args.cmd=="render":data=read(root);write_view(root,data);result={"result":"rendered","revision":data["revision"]}
    else:result=audit(root)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":
    try: main()
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("Stopped:",exc,file=sys.stderr);sys.exit(2)
