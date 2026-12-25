"""Bounded local Windows tools. Model inputs never become executable shell commands."""
import ctypes, os, re, time, shutil, subprocess, webbrowser, urllib.parse, json, difflib, uuid
from pathlib import Path
from ctypes import wintypes
from dataclasses import dataclass
from datetime import datetime

FOLDER_IDS={
    "desktop":"B4BFCC3A-DB2C-424C-B029-7FE99A87C641",
    "downloads":"374DE290-123F-4565-9164-39C4925E467B",
    "documents":"FDD39AD0-238F-46AF-ADB4-6C85480369C7",
    "pictures":"33E28130-4E1E-4676-835A-98395C3BC3BB",
    "videos":"18989B1D-99B5-455B-841C-AB7C74E4DDFC",
    "music":"4BD8D571-6D19-48D3-BE97-422220080E43"}
SAFE_FILE_EXTENSIONS={".txt",".md",".pdf",".png",".jpeg",".jpg",".webp",".gif",".mp4",".mov",".mkv",".webm",".mp3",".wav",".csv",".docx",".xlsx",".pptx"}
SAFE_URL_SCHEMES={"http","https"}
def folders():
    if os.name!="nt": return {}
    shell=ctypes.windll.shell32; ole=ctypes.windll.ole32
    result={}
    get=shell.SHGetKnownFolderPath
    get.argtypes=[ctypes.c_void_p,wintypes.DWORD,wintypes.HANDLE,ctypes.POINTER(ctypes.c_void_p)];get.restype=ctypes.c_long
    ole.CoTaskMemFree.argtypes=[ctypes.c_void_p]
    for name,guid in FOLDER_IDS.items():
        ptr=ctypes.c_void_p()
        raw=ctypes.create_string_buffer(uuid.UUID(guid).bytes_le)
        if get(raw,0,None,ctypes.byref(ptr))==0 and ptr:
            try: result[name]=Path(ctypes.wstring_at(ptr)).resolve()
            finally: ole.CoTaskMemFree(ptr)
    return result

def confined_path(value, roots, allow_root=False):
    if not isinstance(value,str) or not value.strip() or len(value)>800: raise ValueError("Invalid path.")
    for alias,root in roots.items():
        if value.casefold()==alias: value=str(root);break
        if value.casefold().startswith(alias+"/") or value.casefold().startswith(alias+"\\"):
            value=str(root / value[len(alias)+1:]);break
    p=Path(os.path.expanduser(value)).resolve()
    matching=[r for r in roots.values() if (allow_root and p==r) or r in p.parents]
    if not matching:raise ValueError("File path is outside approved personal folders.")
    root=max(matching,key=lambda r:len(r.parts))
    relative=p.relative_to(root)
    if any(x.startswith(".") for x in relative.parts) or any(x.lower() in {"appdata","system volume information","windows","program files","program files (x86)"} for x in relative.parts):
        raise ValueError("Hidden or protected paths are not accessible.")
    return p

def clean_name(value):
    if not isinstance(value,str) or not 1<=len(value)<=150 or value in {".",".."} or re.search(r'[<>:"/\\|?*\x00-\x1f]',value) or value.endswith((" ",".")) or value.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*[f"COM{i}" for i in range(1,10)],*[f"LPT{i}" for i in range(1,10)]}:raise ValueError("Invalid Windows file or folder name.")
    return value

def safe_url(value):
    p=urllib.parse.urlsplit(value)
    if p.scheme not in SAFE_URL_SCHEMES or not p.hostname or p.username or p.password or len(value)>2000:raise ValueError("Only ordinary HTTP(S) web addresses are supported.")
    return value

def index_apps():
    """Read Start Menu and Desktop shortcuts; no registry writes or arbitrary path execution."""
    if os.name!="nt":return {}
    sr=Path(os.environ.get("SystemRoot",r"C:\Windows"))
    apps={}
    for title,exe in {"Notepad":"notepad.exe","Calculator":"calc.exe","Paint":"mspaint.exe","File Explorer":"explorer.exe","Task Manager":"Taskmgr.exe"}.items():
        p=sr/"System32"/exe
        if p.exists():apps[title]=p
    roots=[Path(os.environ.get("APPDATA",""))/"Microsoft"/"Windows"/"Start Menu"/"Programs",Path(os.environ.get("ProgramData",""))/"Microsoft"/"Windows"/"Start Menu"/"Programs"]
    desk=folders().get("desktop")
    if desk:roots.append(desk)
    for root in roots:
        try:
            for count,p in enumerate(root.rglob("*.lnk")):
                if count>=1500:break
                if p.is_file() and p.resolve().is_relative_to(root.resolve()):apps.setdefault(p.stem,p)
        except OSError:continue
    try:
        import winreg
        for hive in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(hive,r"Software\Microsoft\Windows\CurrentVersion\App Paths") as key:
                    for i in range(min(winreg.QueryInfoKey(key)[0],500)):
                        name=winreg.EnumKey(key,i)
                        if not name.casefold().endswith(".exe"):continue
                        try:
                            with winreg.OpenKey(key,name) as sub:
                                val,_=winreg.QueryValueEx(sub,"");p=Path(os.path.expandvars(val.strip('"')))
                                if p.is_file() and p.suffix.lower()==".exe": apps.setdefault(p.stem,p)
                        except OSError:continue
            except OSError:continue
    except ImportError:pass
    return apps

def match_app(query, applications):
    aliases={"chrome":"google chrome","browser":"google chrome","edge":"microsoft edge","file manager":"file explorer","explorer":"file explorer","calc":"calculator","notepad":"notepad","paint":"paint"}
    q=query.casefold().strip();q=aliases.get(q,q)
    names=list(applications)
    exact=[n for n in names if n.casefold()==q]
    if len(exact)==1:return exact[0]
    contained=[n for n in names if q in n.casefold() or n.casefold()==q.replace("google ","").replace("microsoft ","")]
    if len(contained)==1:return contained[0]
    if contained:raise ValueError("Multiple app matches: "+", ".join(contained[:8]))
    score=sorted(((difflib.SequenceMatcher(None,q,n.casefold()).ratio(),n) for n in names),reverse=True)
    if score and score[0][0]>=.85 and (len(score)==1 or score[0][0]-score[1][0]>=.10):return score[0][1]
    raise ValueError("No unambiguous installed application found.")

def visible_windows():
    if os.name!="nt":return []
    u=ctypes.windll.user32; out=[]
    u.GetWindowTextW.argtypes=[wintypes.HWND,wintypes.LPWSTR,ctypes.c_int];u.GetWindowTextW.restype=ctypes.c_int
    u.IsWindowVisible.argtypes=[wintypes.HWND];u.IsWindowVisible.restype=wintypes.BOOL
    callback=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
    @callback
    def visit(hwnd,_):
        if u.IsWindowVisible(hwnd):
            b=ctypes.create_unicode_buffer(512);u.GetWindowTextW(hwnd,b,len(b))
            if b.value and "REJA AI" not in b.value:out.append({"id":int(hwnd),"title":b.value})
        return True
    u.EnumWindows.argtypes=[callback,wintypes.LPARAM];u.EnumWindows(visit,0)
    return out[:80]

@dataclass(frozen=True)
class Tool:
    description:str
    fields:dict
    risk:str
    handler:str

TOOLS={
    "list_applications":Tool("Find installed applications",{"query":"str"},"read","list_applications"),
    "open_application":Tool("Launch one unambiguous installed app",{"name":"str"},"routine","open_application"),
    "list_windows":Tool("List visible windows and IDs",{},"read","list_windows"),
    "window_action":Tool("Focus, minimize, maximize or restore a visible window",{"id":"int","operation":"str"},"routine","window_action"),
    "system_info":Tool("Read battery, system RAM and available storage",{},"read","system_info"),
    "list_files":Tool("List up to 60 files or folders in an authorized personal folder",{"folder":"str","extension":"str"},"read","list_files"),
    "latest_file":Tool("Find the newest file of a given extension in an authorized folder",{"folder":"str","extension":"str"},"read","latest_file"),
    "search_files":Tool("Search personal folders by filename, up to 60 matches",{"folder":"str","query":"str"},"read","search_files"),
    "open_file":Tool("Open a permitted document, image, video or audio file using Windows association",{"path":"str"},"routine","open_file"),
    "open_folder":Tool("Open an authorized personal folder",{"folder":"str"},"routine","open_folder"),
    "create_folder":Tool("Create a new folder; refuse overwrite",{"folder":"str","name":"str"},"write","create_folder"),
    "create_text":Tool("Create a new .txt or .md file; refuse overwrite",{"folder":"str","name":"str","text":"str"},"write","create_text"),
    "copy_file":Tool("Copy a permitted file; refuse overwrite",{"path":"str","folder":"str"},"write","copy_file"),
    "rename_file":Tool("Rename a permitted file; refuse overwrite",{"path":"str","name":"str"},"write","rename_file"),
    "open_website":Tool("Open an HTTP(S) URL in default browser",{"url":"str"},"routine","open_website"),
    "search_web":Tool("Search Google or YouTube in default browser",{"engine":"str","query":"str"},"routine","search_web"),
    "read_text":Tool("Read a specifically authorized small text document",{"path":"str"},"private","read_text"),
    "recycle_file":Tool("Move one permitted file to Recycle Bin; requires approval",{"path":"str"},"consequential","recycle_file")
}
def tool_description():
    return "; ".join(f"{name}({', '.join(k+':'+v for k,v in spec.fields.items())}): {spec.description}" for name,spec in TOOLS.items())
def validate_tool(name,params):
    if name not in TOOLS or not isinstance(params,dict) or set(params)!=set(TOOLS[name].fields):raise ValueError("Invalid tool or parameter fields.")
    for k,t in TOOLS[name].fields.items():
        v=params[k]
        if t=="int" and (type(v) is not int or v<=0):raise ValueError("Invalid integer parameter.")
        if t=="str" and (not isinstance(v,str) or len(v)>(16000 if k=="text" else 2000) or "\x00" in v):raise ValueError("Invalid text parameter.")
    if name=="window_action" and params["operation"] not in {"focus","minimize","maximize","restore"}:raise ValueError("Unsupported window operation.")
    if name=="search_web" and params["engine"].lower() not in {"google","youtube"}:raise ValueError("Unsupported search engine.")
    if name=="open_website":safe_url(params["url"])
    return {"name":name,"params":params,"risk":TOOLS[name].risk}

class LocalTools:
    def __init__(self,roots=None):
        self.roots=folders() if roots is None else {k:Path(v).resolve() for k,v in roots.items()}
        self.apps=None;self.indexed_at=0
    def path(self,p,root=False):return confined_path(p,self.roots,root)
    def _app_index(self):
        if self.apps is None or time.monotonic()-self.indexed_at>120:
            self.apps=index_apps();self.indexed_at=time.monotonic()
        return self.apps
    def run(self,name,params,stop):
        validate_tool(name,params)
        if stop.is_set():raise RuntimeError("Task cancelled.")
        if name=="list_applications":
            query=params["query"].casefold();return [n for n in sorted(self._app_index()) if query in n.casefold()][:70]
        if name=="open_application":
            apps=self._app_index();title=match_app(params["name"],apps);os.startfile(str(apps[title]));return f"Launch requested for {title}; observe the window to verify."
        if name=="list_windows":return visible_windows()
        if name=="window_action":
            hwnd=params["id"]
            if not any(v["id"]==hwnd for v in visible_windows()):raise ValueError("Window no longer visible.")
            u=ctypes.windll.user32;u.ShowWindow.argtypes=[wintypes.HWND,ctypes.c_int];u.SetForegroundWindow.argtypes=[wintypes.HWND]
            if params["operation"]=="focus":
                if not u.SetForegroundWindow(hwnd):raise RuntimeError("Windows did not grant focus.")
            else:u.ShowWindow(hwnd,{"minimize":6,"maximize":3,"restore":9}[params["operation"]])
            return "Window command requested; observe state to verify."
        if name=="system_info":
            info={"os":os.name,"storage":{}}
            for k,p in self.roots.items():
                if p.exists():info["storage"][k]=round(shutil.disk_usage(p).free/(1024**3),2)
            if os.name=="nt":
                class Power(ctypes.Structure):_fields_=[("ACLineStatus",ctypes.c_ubyte),("BatteryFlag",ctypes.c_ubyte),("BatteryLifePercent",ctypes.c_ubyte),("SystemStatusFlag",ctypes.c_ubyte),("BatteryLifeTime",wintypes.DWORD),("BatteryFullLifeTime",wintypes.DWORD)]
                p=Power()
                if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(p)):info["battery_percent"]=None if p.BatteryLifePercent==255 else p.BatteryLifePercent
                class Mem(ctypes.Structure):_fields_=[("length",wintypes.DWORD),("load",wintypes.DWORD)]+[(n,ctypes.c_ulonglong) for n in ("total","available","page","page_free","virtual","virtual_free","extended")]
                m=Mem();m.length=ctypes.sizeof(m)
                if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):info["ram_available_gb"]=round(m.available/1024**3,2);info["ram_total_gb"]=round(m.total/1024**3,2)
            return info
        if name in {"list_files","latest_file","search_files"}:
            folder=self.path(params["folder"],True);ext=params.get("extension","").lower().lstrip(".");q=params.get("query","").casefold()
            if not folder.is_dir():raise ValueError("Folder does not exist.")
            rows=[]
            it=folder.rglob("*") if name=="search_files" else folder.iterdir()
            deadline=time.monotonic()+5
            for i,p in enumerate(it):
                if stop.is_set() or i>=5000 or time.monotonic()>deadline:break
                if q and q not in p.name.casefold():continue
                if ext and p.suffix.lower()!="."+ext:continue
                if name=="latest_file" and not p.is_file():continue
                try:self.path(str(p));st=p.stat()
                except (ValueError,OSError):continue
                rows.append({"name":p.name,"path":str(p),"directory":p.is_dir(),"modified":st.st_mtime,"size":st.st_size})
            rows.sort(key=lambda d:d["modified"],reverse=True)
            return rows[:1 if name=="latest_file" else 60]
        if name in {"open_website","search_web"}:
            url=safe_url(params["url"]) if name=="open_website" else ("https://www.youtube.com/results?search_query=" if params["engine"].lower()=="youtube" else "https://www.google.com/search?q=")+urllib.parse.quote_plus(params["query"])
            if not webbrowser.open(url):raise RuntimeError("Browser launch failed.")
            return "Browser navigation requested; observe to verify."
        if name=="open_folder":
            p=self.path(params["folder"],True)
            if not p.is_dir():raise ValueError("Folder not found.")
            os.startfile(str(p));return "Folder launch requested."
        if name in {"create_folder","create_text"}:
            folder=self.path(params["folder"],True);p=self.path(str(folder/clean_name(params["name"])))
            if not folder.is_dir():raise ValueError("Folder not found.")
            if name=="create_folder":p.mkdir(exist_ok=False)
            else:
                if p.suffix.lower() not in {".txt",".md"}:raise ValueError("Only .txt/.md creation supported.")
                with p.open("x",encoding="utf-8") as f:f.write(params["text"])
            return {"created":str(p),"exists":p.exists()}
        p=self.path(params["path"])
        if not p.is_file() or p.suffix.lower() not in SAFE_FILE_EXTENSIONS:raise ValueError("File missing or unsupported type.")
        if name=="open_file":
            os.startfile(str(p));return "File launch requested."
        if name=="read_text":
            if p.suffix.lower() not in {".txt",".md",".csv"} or p.stat().st_size>20000:raise ValueError("Only small plain-text files are supported.")
            return p.read_text(encoding="utf-8",errors="replace")
        if name=="copy_file":
            target=self.path(str(self.path(params["folder"],True)/p.name))
            if target.exists():raise FileExistsError("Destination already exists.")
            with p.open("rb") as src,target.open("xb") as dst:
                while True:
                    if stop.is_set():raise RuntimeError("Cancelled; partial copy may remain.")
                    chunk=src.read(1024*1024)
                    if not chunk:break
                    dst.write(chunk)
            return {"copied":str(target),"size_matches":p.stat().st_size==target.stat().st_size}
        if name=="rename_file":
            target=self.path(str(p.parent/clean_name(params["name"])))
            if target.suffix.lower()!=p.suffix.lower():raise ValueError("Do not change extension.")
            if target.exists():raise FileExistsError("Destination already exists.")
            # Windows rename does not overwrite; this tool is used only on Windows.
            if os.name!="nt":raise RuntimeError("Renaming requires Windows.")
            p.rename(target);return {"renamed":str(target),"exists":target.exists()}
        if name=="recycle_file":
            if os.name!="nt":raise RuntimeError("Recycle Bin requires Windows.")
            class OP(ctypes.Structure):_fields_=[("hwnd",wintypes.HWND),("wFunc",wintypes.UINT),("pFrom",wintypes.LPCWSTR),("pTo",wintypes.LPCWSTR),("fFlags",wintypes.WORD),("aborted",wintypes.BOOL),("mappings",ctypes.c_void_p),("title",wintypes.LPCWSTR)]
            source=ctypes.create_unicode_buffer(str(p)+"\0\0")
            op=OP(None,3,ctypes.cast(source,wintypes.LPCWSTR),None,0x0040,False,None,None)
            fn=ctypes.windll.shell32.SHFileOperationW;fn.argtypes=[ctypes.POINTER(OP)];fn.restype=ctypes.c_int
            ret=fn(ctypes.byref(op))
            if ret or op.aborted or p.exists():raise RuntimeError("Recycle Bin operation did not complete.")
            return "File moved using Windows Recycle Bin operation."
        raise ValueError("Tool not implemented.")
