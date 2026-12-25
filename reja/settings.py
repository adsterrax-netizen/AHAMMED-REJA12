"""Local preferences and Windows Credential Manager; no raw credentials in SQLite."""
import ctypes, os, sqlite3, re, time
from pathlib import Path
from contextlib import contextmanager
from ctypes import wintypes

def default_dir():return Path(os.environ.get("LOCALAPPDATA",str(Path.home())))/"REJA_AI"
class Memory:
    def __init__(self,root=None):
        self.path=Path(root or default_dir())/"memory.sqlite3";self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as c:
            c.execute("CREATE TABLE IF NOT EXISTS preferences (name TEXT PRIMARY KEY, value TEXT NOT NULL)")
            c.execute("CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, status TEXT NOT NULL, duration REAL NOT NULL, created REAL NOT NULL)")
    @contextmanager
    def connect(self):
        connection=sqlite3.connect(self.path)
        try:
            with connection:yield connection
        finally:connection.close()
    def set(self,name,value):
        if not re.fullmatch(r"[a-zA-Z0-9 _-]{1,40}",name) or any(x in name.lower() for x in ("password","token","key","secret","otp","bank")):raise ValueError("Credential-like preference names are not supported.")
        if not isinstance(value,str) or len(value)>500 or re.search(r"(?:sk-[a-zA-Z0-9_-]{15,}|AIza[\w-]{20,})",value):raise ValueError("Do not save credentials in preferences.")
        with self.connect() as c:c.execute("INSERT OR REPLACE INTO preferences VALUES (?,?)",(name,value))
    def preferences(self):
        with self.connect() as c:return dict(c.execute("SELECT name,value FROM preferences ORDER BY name"))
    def delete(self,name):
        with self.connect() as c:c.execute("DELETE FROM preferences WHERE name=?",(name,))
    def clear(self):
        with self.connect() as c:c.execute("DELETE FROM preferences");c.execute("DELETE FROM tasks")
    def task(self,id,status,duration):
        with self.connect() as c:c.execute("INSERT OR REPLACE INTO tasks VALUES (?,?,?,?)",(id,status,max(0,duration),time.time()))
    def history(self):
        with self.connect() as c:return c.execute("SELECT id,status,duration,created FROM tasks ORDER BY created DESC LIMIT 50").fetchall()

class Credential(ctypes.Structure):
    _fields_=[("Flags",wintypes.DWORD),("Type",wintypes.DWORD),("TargetName",wintypes.LPWSTR),("Comment",wintypes.LPWSTR),("LastWritten",wintypes.FILETIME),("CredentialBlobSize",wintypes.DWORD),("CredentialBlob",ctypes.POINTER(ctypes.c_ubyte)),("Persist",wintypes.DWORD),("AttributeCount",wintypes.DWORD),("Attributes",ctypes.c_void_p),("TargetAlias",wintypes.LPWSTR),("UserName",wintypes.LPWSTR)]
def _cred_api():
    if os.name!="nt":raise RuntimeError("Windows Credential Manager unavailable on this OS.")
    a=ctypes.WinDLL("advapi32",use_last_error=True);P=ctypes.POINTER(Credential)
    a.CredWriteW.argtypes=[P,wintypes.DWORD];a.CredWriteW.restype=wintypes.BOOL
    a.CredReadW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.POINTER(P)];a.CredReadW.restype=wintypes.BOOL
    a.CredFree.argtypes=[ctypes.c_void_p]
    a.CredDeleteW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD];a.CredDeleteW.restype=wintypes.BOOL
    return a
def credential_name(provider):
    if provider not in {"Gemini","OpenAI","OpenRouter","Ollama","Compatible"}:raise ValueError("Unknown provider.")
    return "REJA_AI/"+provider
def save_credential(provider,key):
    if not key or len(key)>1000:raise ValueError("Invalid credential.")
    a=_cred_api();raw=key.encode("utf-8");buf=(ctypes.c_ubyte*len(raw)).from_buffer_copy(raw)
    c=Credential();c.Type=1;c.TargetName=credential_name(provider);c.CredentialBlobSize=len(raw);c.CredentialBlob=ctypes.cast(buf,ctypes.POINTER(ctypes.c_ubyte));c.Persist=2;c.UserName="REJA_AI"
    if not a.CredWriteW(ctypes.byref(c),0):raise RuntimeError("Windows Credential Manager could not save the key.")
def read_credential(provider):
    a=_cred_api();ptr=ctypes.POINTER(Credential)()
    if not a.CredReadW(credential_name(provider),1,0,ctypes.byref(ptr)):return ""
    try:return ctypes.string_at(ptr.contents.CredentialBlob,ptr.contents.CredentialBlobSize).decode("utf-8")
    finally:a.CredFree(ptr)
def clear_credential(provider):
    a=_cred_api()
    if not a.CredDeleteW(credential_name(provider),1,0) and ctypes.get_last_error()!=1168:raise RuntimeError("Windows Credential Manager could not remove the key.")
