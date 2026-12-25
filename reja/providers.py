"""HTTP provider adapters; no credential logging or automatic cross-provider fallback."""
import base64,json,re,urllib.request,urllib.error,urllib.parse
DEFAULTS={"Gemini":"gemini-3.8-flash","OpenAI":"gpt-6.1-terra","OpenRouter":"google/gemini-3.8-flash","Ollama":"","Compatible":""}
BASE={"OpenAI":"https://api.openai.com/v1","OpenRouter":"https://openrouter.ai/api/v1","Ollama":"http://127.0.0.1:11434/v1"}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def compatible_base(provider,custom):
    base=BASE.get(provider,custom.strip()).rstrip("/")
    p=urllib.parse.urlsplit(base)
    if p.username or p.password or p.query or p.fragment or not p.hostname or p.scheme not in {"https","http"} or (p.scheme=="http" and p.hostname not in {"127.0.0.1","localhost","::1"}):
        raise ValueError("Use an HTTPS compatible endpoint or local loopback HTTP endpoint.")
    return base
def _request(url,key,data=None,gemini=False,timeout=45):
    headers={"Content-Type":"application/json"}
    if key:headers["x-goog-api-key" if gemini else "Authorization"]=key if gemini else "Bearer "+key
    req=urllib.request.Request(url,json.dumps(data).encode() if data is not None else None,headers,method="POST" if data is not None else "GET")
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=timeout) as response:return json.loads(response.read())
    except urllib.error.HTTPError as e:raise RuntimeError(f"Provider HTTP {e.code}. Check credentials, model, quota and endpoint.") from None
    except urllib.error.URLError:raise RuntimeError("Could not reach configured provider.") from None
def list_models(provider,key,base=""):
    if provider=="Gemini":
        r=_request("https://generativelanguage.googleapis.com/v1beta/models",key,gemini=True)
        return [m["name"].removeprefix("models/") for m in r.get("models",[]) if "generateContent" in m.get("supportedGenerationMethods",[])][:200]
    r=_request(compatible_base(provider,base)+"/models",key)
    return [m["id"] for m in r.get("data",[]) if isinstance(m.get("id"),str)][:200]
def chat_action(provider,key,model,base,prompt,png):
    url=compatible_base(provider,base)+"/chat/completions"
    payload={"model":model,"messages":[{"role":"user","content":[{"type":"text","text":prompt},{"type":"image_url","image_url":{"url":"data:image/png;base64,"+base64.b64encode(png).decode("ascii")}}]}],"max_tokens":1200,"response_format":{"type":"json_object"}}
    r=_request(url,key,payload)
    cs=r.get("choices") or []
    if len(cs)!=1 or cs[0].get("finish_reason")!="stop":raise ValueError("Provider response incomplete or blocked.")
    return json.loads(cs[0]["message"]["content"])
