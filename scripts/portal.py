#!/usr/bin/env python3
"""Local course review. No student data or per-course code is bundled."""
import argparse
import csv
import hashlib
import html
import json
import math
import os
import secrets
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from urllib.request import build_opener, ProxyHandler

PLUGIN = Path(__file__).resolve().parents[1]
APP = Path.home() / ("Library/Application Support" if sys.platform=="darwin" else ".local/share") / "asistente-docente"
MARK = "<!-- asistente-docente:portal-v1 -->"
SCRIPT = "portal_adaptador.py"


def dump(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, data, generated=False):
    if path.is_symlink():
        raise ValueError(path.name)
    if path.exists():
        if generated and MARK not in path.read_text("utf-8")[:180]:
            raise FileExistsError(path)
        if path.read_bytes()==data.encode():
            return
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(data.encode())
        tmp.flush()
        os.fsync(tmp.fileno())
    Path(tmp.name).replace(path)


def safe(root,path):
    path.relative_to(root)
    if path.resolve()!=path or '..' in path.parts:
        raise ValueError("Ruta no admitida / Unsupported path")
    return path


def rel(start,end):
    return quote(os.path.relpath(end,start).replace(os.sep,"/"),safe="/.-_")


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def render(data):
    template=(PLUGIN/"assets/portal.html").read_text("utf-8")
    if template.count("__PORTAL_DATA__")!=1:
        raise ValueError("portal.html")
    return MARK+"\n"+template.replace("__PORTAL_DATA__",dump(data).replace("<",r"\u003c"))


def shortcut(path,target,lang):
    url=html.escape(rel(path.parent,target),quote=True)
    label="Open" if lang=="en" else "Abrir"
    write(path,MARK+f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><title>{label}</title>'
          f'<meta http-equiv="refresh" content="0;url={url}"><a href="{url}">{label}</a></html>',True)


def number(n):
    return type(n) in (int,float) and math.isfinite(n)


def validate(rows):
    if not isinstance(rows,list) or len({r["code"] for r in rows})!=len(rows):
        raise ValueError("Códigos / Codes")
    for row in rows:
        point,limit=row["score"],row["max"]
        if not number(limit) or limit<=0 or (point is not None and
            (not number(point) or not 0<=point<=limit)):
            raise ValueError("Puntuación / Score")
        if not isinstance(row["code"],str) or not row["code"].strip() or not isinstance(row["feedback"],str):
            raise ValueError("Datos / Data")
        criteria=row.get("criteria",[])
        if criteria:
            if len({c["id"] for c in criteria})!=len(criteria):
                raise ValueError("Indicadores / Criteria")
            for c in criteria:
                if not number(c["max"]) or c["max"]<=0 or not number(c["score"]) or not 0<=c["score"]<=c["max"]:
                    raise ValueError("Escala / Scale")
            total=sum(c["score"] for c in criteria)*limit/sum(c["max"] for c in criteria)
            if point is None or abs(point-total)>.005001:
                raise ValueError("Total")
    return rows


def legacy_csv(folder,limit):
    """Only import an unambiguous single grade/feedback pair with explicit scale."""
    files=list(folder.glob('*.csv'))
    if len(files)!=1 or not limit or files[0].is_symlink():
        return []
    with files[0].open(encoding="utf-8-sig",newline="") as src:
        head,*rows=csv.reader(src)
    if len(head)<2 or not (head[-2].endswith("(Real)") and
                             head[-1].endswith(("(Retroalimentación)","(Feedback)"))):
        return []
    return validate([dict(code=f"{i:02}",max=limit,score=None if line[-2] in ("","-")
                          else float(line[-2].replace(",",".")),feedback=line[-1])
                     for i,line in enumerate(rows,1) if len(line)==len(head)]) if all(len(l)==len(head) for l in rows) else []


class Course:
    def __init__(self,root,lang=None):
        self.root=Path(root).resolve(strict=True)
        en=(self.root/"04-assessments").is_dir()
        self.area=safe(self.root,self.root/("04-assessments" if en else "04-evaluaciones"))
        if not self.area.is_dir() or en and (self.root/"04-evaluaciones").exists():
            raise ValueError("04-evaluaciones / 04-assessments")
        self.base=safe(self.root,self.root/("project-management" if en else "gestion-del-proyecto")/"evaluaciones")
        self.home=self.area/("review-grades.html" if en else "consultar-correcciones.html")
        self.link="review-activity.html" if en else "consultar-correccion.html"
        self.launch="Edit grades" if en else "Editar correcciones"
        self.directory="grading" if en else "correcciones"
        self.index=safe(self.root,self.base/"registro-portal.json")
        self.old=json.loads(self.index.read_bytes()) if self.index.is_file() else {}
        self.lang=lang or self.old.get("lang","en" if en else "es")
        self.session=APP/"sessions"/sha(os.fsencode(self.root))
        self.folders={}
        for folder in sorted(self.area.glob("*/"+self.directory+"/*")):
            if folder.name.startswith(".") or not folder.is_dir():
                continue
            key=folder.parent.parent.name+"/"+folder.name
            self.folders[key]=(safe(self.root,folder),safe(self.root,self.base/"actividades"/key))

    def jsonpath(self,key):
        return safe(self.root,self.folders[key][1]/"revision-portal.json")

    def get(self,key):
        path=self.jsonpath(key)
        if path.is_file():
            raw=path.read_bytes()
            data=json.loads(raw)
            validate(data["rows"])
            return data,sha(raw)
        return {},''

    def resource(self,key,file,edit):
        base=self.folders[key][1]
        return ("file/"+quote(key,safe="")+"/"+quote(file.name,safe="")) if edit else rel(base,file)

    def card(self,key,edit=False,detail=False):
        folder,base=self.folders[key]
        kind,slug=key.split("/")
        data,revision=self.get(key)
        ext=safe(self.root,base/SCRIPT).is_file()
        dest=base/"consulta.html"
        href=("adapter/" if ext else "review/")+quote(key,safe="") if edit else rel(self.base,dest)
        title=data.get("title",slug.replace("-"," ").capitalize())
        if self.lang=="es":
            title=title.replace("Practica ","Práctica ").replace("wifi","WiFi")
        rows=data.get("rows",[])
        if not rows and not ext:
            scale=safe(self.root,base/"escala.json")
            if scale.is_file() and not revision:
                rows=legacy_csv(folder,json.loads(scale.read_bytes())["max"])
        files=sorted(f for f in folder.iterdir() if f.is_file() and not f.is_symlink() and
                     f.suffix.lower() in (".pdf",".md",".csv",".xlsx",".docx") and not f.name.startswith('.'))
        card=dict(id=key,kind={"labs":"practicas","assignments":"trabajos","exams":"examenes"}.get(kind,kind),
                  title=title,updated=data.get("updated",self.updated),
                  count=len(rows),resources=[dict(label=f.name,href=self.resource(key,f,edit)) for f in files])
        if ext:
            if not safe(self.root,dest).is_file():
                raise ValueError("Falta consulta / Missing view: "+key)
            config=safe(self.root,base/"actividad.json")
            if config.is_file():
                cfg=json.loads(config.read_bytes())
                card.update(title=cfg["title"],count=cfg["count"])
        if detail and not ext:
            card.update(rows=rows,revision=revision)
        else:
            card["href"]=href
        return card

    def page(self,edit=False,key=None,token=""):
        self.updated=self.old.get("updated",stamp()) if edit else self.updated
        data=dict(lang=self.lang,edit=edit,token=token,course=self.root.name,updated=self.updated,
                  activities=[self.card(key,edit,True)] if key else [self.card(k,edit) for k in self.folders])
        if key:
            data["home"]="../" if edit else rel(self.folders[key][1],self.home)
        if edit and key:
            for r in data["activities"][0]["resources"]:
                r["href"]="../"+r["href"]
        return render(data)

    def build(self):
        self.updated=stamp()
        # Detect collisions before replacing any of the generated views.
        outputs=[self.home,self.base/"consulta.html"]
        for folder,base in self.folders.values():
            outputs.append(folder/self.link)
            if not (base/SCRIPT).is_file():
                outputs.append(base/"consulta.html")
        for path in outputs:
            safe(self.root,path)
            if path.exists() and MARK not in path.read_text("utf-8")[:180]:
                raise FileExistsError(path)
        for key,(folder,base) in self.folders.items():
            dest=base/"consulta.html"
            if not (base/SCRIPT).is_file():
                data=self.card(key,False,True)
                if data["rows"] and not data["revision"]:
                    write(self.jsonpath(key),dump(dict(title=data["title"],rows=data["rows"])))
                write(dest,self.page(False,key),True)
            shortcut(folder/self.link,dest,self.lang)
        write(self.base/"consulta.html",self.page(),True)
        shortcut(self.home,self.base/"consulta.html",self.lang)
        write(self.index,dump(dict(lang=self.lang,updated=self.updated,activities=list(self.folders))))
        self.old=json.loads(self.index.read_bytes())

    def save(self,body):
        key=body["id"]
        data,version=self.get(key)
        if not version or version!=body["revision"]:
            raise ValueError("La revisión ha cambiado / Review changed")
        row,=[r for r in data["rows"] if r["code"]==body["code"]]
        before=row.get("criteria",[])
        after=body.get("criteria") or []
        if [c["id"] for c in before]!=[c["id"] for c in after]:
            raise ValueError("Criterios / Criteria")
        for a,b in zip(before,after):
            a["score"]=b["score"]
            a["reason"]=b.get("reason",a.get("reason",""))
        row.update(score=body["score"],feedback=body["feedback"])
        validate(data["rows"])
        data["updated"]=stamp()
        raw=dump(data)
        write(self.jsonpath(key),raw)
        result=dict(revision=sha(raw.encode()))
        try:
            self.build()
        except (OSError,ValueError,TypeError,KeyError):
            result["warning"]="Saved. Refresh the offline view." if self.lang=="en" else "Guardado. Regenera la consulta sin conexión."
        return result


    def adapter(self,key,mode="editar",stop=False):
        folder=self.folders[key][1]
        script=safe(self.root,folder/SCRIPT)
        approvals=self.session/"trusted.json"
        if not approvals.exists() or json.loads(approvals.read_bytes()).get(key)!=fingerprint(folder):
            raise ValueError("Revisar el adaptador local / Check local adapter")
        command=[sys.executable,"-E","-s","-B",str(script),mode,"--detener" if stop else "--url"]
        result=subprocess.run(command,cwd=folder,env={**os.environ,"ASISTENTE_DOCENTE_PLUGIN":str(PLUGIN)},
                              check=True,capture_output=True,text=True,timeout=32)
        if not stop:
            url=result.stdout.strip().splitlines()[-1]
            if urlsplit(url).hostname!="127.0.0.1" or not url.startswith("http://127.0.0.1:"):
                raise ValueError("URL")
            return url


def fingerprint(folder):
    scripts=sorted(folder.glob("*.py"))
    if not scripts or any(f.is_symlink() for f in scripts):
        raise ValueError("Scripts")
    return sha(dump({f.name:sha(f.read_bytes()) for f in scripts}).encode())


def launcher(course):
    if sys.platform!="darwin":
        return
    import plistlib
    app=safe(course.root,course.area/(course.launch+".app"))
    if app.exists():
        if not safe(course.root,app/"Contents/Resources/portal-v1").is_file():
            raise FileExistsError(app)
        return
    cfg=dict(CFBundleExecutable="review",CFBundleIdentifier="org.asistente-docente.review",
             CFBundlePackageType="APPL",CFBundleName=course.launch,CFBundleVersion="1",LSUIElement=True)
    with tempfile.TemporaryDirectory(dir=course.area) as tmp:
        bundle=Path(tmp)/"launcher.app"
        write(bundle/"Contents/Info.plist",plistlib.dumps(cfg).decode())
        write(bundle/"Contents/Resources/portal-v1","1")
        binary=bundle/"Contents/MacOS/review"
        write(binary,'''#!/bin/sh
set -u
base="$HOME/Library/Application Support/asistente-docente"
root=$(cd -P "$(dirname "$0")/../../../.." && pwd) || exit 1
if [ -x "$base/open" ] && "$base/open" editar "$root"; then exit 0; fi
/usr/bin/osascript -e 'display alert "Asistente docente" message "Abre el curso desde Codex y comprueba la instalación del plugin. / Open the course in Codex and check the plugin installation."'
''')
        binary.chmod(0o700)
        bundle.rename(app)


def preparar(root,lang="es"):
    c=Course(root,lang)
    c.build()
    launcher(c)
    return c.home


def handler(course,token,origin):
    lock=threading.RLock()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def send(self,value,status=200,mime="application/json",target=None):
            raw=value if isinstance(value,bytes) else dump(value).encode()
            self.send_response(status)
            if target:
                self.send_header("Location",target)
            self.send_header("Content-Type",mime)
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("Content-Length",str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def allowed(self):
            return self.headers.get("Host")==origin[7:] and self.path.startswith("/"+token+"/")

        def do_GET(self):
            if not self.allowed():return self.send({},403)
            route=self.path[len(token)+2:]
            try:
                if route=="ping":return self.send({"ok":True})
                if route=="stop":
                    if self.headers.get("X-Session")!=token:return self.send({},403)
                    self.send({})
                    threading.Thread(target=self.server.shutdown,daemon=True).start()
                    return
                with lock:
                    if not route or route.startswith("review/"):
                        key=unquote(route[7:]) if route else None
                        return self.send(Course(course.root).page(True,key,token).encode(),mime="text/html; charset=utf-8")
                    if route.startswith("adapter/"):
                        url=course.adapter(unquote(route[8:]))
                        return self.send({},303,target=url)
                    if route.startswith("file/"):
                        _,key,name=route.split("/")
                        folder=course.folders[unquote(key)][0]
                        f=safe(course.root,folder/unquote(name))
                        if f.parent!=folder or f.name.startswith("."):raise ValueError()
                        mime={".md":"text/plain; charset=utf-8",".pdf":"application/pdf",".csv":"text/csv; charset=utf-8",
                              ".docx":"application/octet-stream",".xlsx":"application/octet-stream"}[f.suffix.lower()]
                        return self.send(f.read_bytes(),mime=mime)
            except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError,IndexError):
                return self.send("Revisa la actividad desde Codex. / Check this activity in Codex.",409,"text/plain; charset=utf-8")
            self.send({},404)

        def do_POST(self):
            if (self.path!="/guardar" or self.headers.get("Host")!=origin[7:] or
                self.headers.get("Origin")!=origin or self.headers.get("X-Session")!=token):
                return self.send({},403)
            try:
                size=int(self.headers.get("Content-Length",0))
                if not 0<size<=2_000_000:raise ValueError()
                body=json.loads(self.rfile.read(size))
                with lock:
                    result=Course(course.root).save(body)
                self.send(result)
            except (ValueError,KeyError,TypeError,AttributeError,OSError,OverflowError):
                self.send({"message":"Review changed or invalid data. Keep your draft." if course.lang=="en"
                           else "Revisión modificada o datos no válidos. Conserva el borrador y vuelve a abrir la actividad."},409)
    return Handler


def acquire(handle):
    if os.name=="nt":
        import msvcrt
        msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
    else:
        import fcntl
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)


def serve(c,nonce):
    with (c.session/"lock").open("a+b") as lock:
        acquire(lock)
        with ThreadingHTTPServer(("127.0.0.1",0),BaseHTTPRequestHandler) as server:
            origin="http://127.0.0.1:"+str(server.server_port)
            token=secrets.token_urlsafe(28)
            server.RequestHandlerClass=handler(c,token,origin)
            write(c.session/"active.json",dump(dict(url=origin+"/"+token+"/",nonce=nonce)))
            try:
                server.serve_forever(poll_interval=.15)
            finally:
                (c.session/"active.json").unlink(missing_ok=True)


def active(c,stop=False):
    from urllib.request import Request
    try:
        url=json.loads((c.session/"active.json").read_bytes())["url"]
        if not url.startswith("http://127.0.0.1:") or urlsplit(url).hostname!="127.0.0.1":return
        req=Request(url+("stop" if stop else "ping"),headers={"X-Session":url.split("/")[-2]})
        with build_opener(ProxyHandler({})).open(req,timeout=1) as r:
            if stop or json.loads(r.read())=={"ok":True}:return url
    except (ValueError,OSError,KeyError):
        return None


def start(c):
    url=active(c)
    if url:return url
    kw={"creationflags":subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.DETACHED_PROCESS} if os.name=="nt" else {"start_new_session":True}
    subprocess.Popen([sys.executable,"-B",str(Path(__file__).resolve()),"serve",str(c.root)],
                     cwd=PLUGIN,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**kw)
    for _ in range(100):
        time.sleep(.075)
        url=active(c)
        if url:return url
    raise RuntimeError("Servidor no disponible / Server unavailable")


def main():
    import shlex
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["preparar","editar","instalar","serve","autorizar-adaptador","escaneos"])
    parser.add_argument("root",nargs="?")
    parser.add_argument("--lang",choices=("en","es"))
    parser.add_argument("--actividad")
    parser.add_argument("--url",action="store_true")
    parser.add_argument("--detener",action="store_true")
    args=parser.parse_args()
    os.umask(0o077)
    if args.command=="instalar":
        script=APP/"open"
        write(script,'#!/bin/sh\nexec '+shlex.quote(sys.executable)+' -B '+shlex.quote(str(Path(__file__).resolve()))+' "$@"\n')
        script.chmod(0o700)
        return
    if not args.root:parser.error("CURSO / COURSE")
    c=Course(args.root,args.lang)
    if args.command=="preparar":
        print(preparar(c.root,c.lang))
        return
    c.session.mkdir(mode=0o700,parents=True,exist_ok=True)
    key=args.actividad
    if key and key not in c.folders:parser.error("Actividad / Activity")
    if args.command=="autorizar-adaptador":
        if not key:parser.error("--actividad")
        cfg=c.session/"trusted.json"
        d=json.loads(cfg.read_bytes()) if cfg.exists() else {}
        d[key]=fingerprint(c.folders[key][1])
        write(cfg,dump(d))
        return
    if args.command=="serve":
        serve(c,secrets.token_hex())
        return
    if args.detener:
        if not key:
            for k,(_,base) in c.folders.items():
                if (base/SCRIPT).is_file() and (c.session/"trusted.json").exists():
                    for mode in ("editar","escaneos"):
                        if (base/(".sesion-"+mode+".json")).is_file():c.adapter(k,mode,True)
        if key and (c.folders[key][1]/SCRIPT).is_file():
            c.adapter(key,args.command,True)
        else:
            active(c,True)
        return
    if key and (c.folders[key][1]/SCRIPT).is_file():
        url=c.adapter(key,args.command)
    else:
        if args.command=="escaneos":parser.error("--actividad")
        url=start(c)+("review/"+quote(key,safe="") if key else "")
    if args.url:
        print(url)
    elif not webbrowser.open(url):
        raise RuntimeError("Navegador / Browser")


if __name__=="__main__":
    main()
