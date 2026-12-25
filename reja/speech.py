"""Optional offline SAPI response. Static PowerShell code receives text only via stdin."""
import base64,os,subprocess,time
from pathlib import Path
def speak(text,stop):
    if os.name!="nt" or not text:return
    script=r'''
$ErrorActionPreference='Stop'
[Console]::InputEncoding=[System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Speech
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
try {$s.Rate=0;$s.Volume=90;$s.Speak([Console]::In.ReadToEnd())} finally {$s.Dispose()}
'''
    exe=str(Path(os.environ.get("SystemRoot",r"C:\Windows"))/"System32"/"WindowsPowerShell"/"v1.0"/"powershell.exe")
    code=base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    p=subprocess.Popen([exe,"-NoProfile","-NonInteractive","-EncodedCommand",code],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x08000000)
    data=text[:500].encode("utf-8")
    started=time.monotonic()
    try:
        while True:
            if stop.is_set() or time.monotonic()-started>35:return
            try:p.communicate(input=data,timeout=.15);return
            except subprocess.TimeoutExpired:data=None
    finally:
        if p.poll() is None:p.kill();p.communicate()
