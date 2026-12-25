"""PortAudio microphone input with visible levels and finite, cancellable recordings."""
import array,io,queue,time,wave,math
class VoiceCancelled(Exception):pass

def level(pcm):
    samples=array.array("h")
    samples.frombytes(pcm[:len(pcm)//2*2])
    if not samples:return 0,0
    return int(math.sqrt(sum(n*n for n in samples)/len(samples))),max(abs(n) for n in samples)

def devices():
    import sounddevice as sd
    host=sd.query_hostapis()
    return [(i,f"{d['name']} ({host[d['hostapi']]['name']})") for i,d in enumerate(sd.query_devices()) if d['max_input_channels']>0]

def capture(stop,notify,device=None,test_only=False,max_seconds=10):
    import sounddevice as sd
    try:d=sd.query_devices(device,kind="input")
    except Exception:raise RuntimeError("No usable microphone selected. Open Windows Sound > Input, then choose a microphone here.")
    rate=int(d["default_samplerate"]);rate=rate if 8000<=rate<=192000 else 44100
    chunks=queue.Queue(maxsize=80)
    def callback(data,frames,time_info,status):
        try:chunks.put_nowait(bytes(data))
        except queue.Full:pass
    try:stream=sd.RawInputStream(device=device,samplerate=rate,channels=1,dtype="int16",blocksize=max(1,rate//10),callback=callback)
    except Exception as e:raise RuntimeError("Cannot open selected microphone: "+str(e)[:220]) from None
    data=[];peak=0;voiced=0;quiet=0;start=time.monotonic();last_notify=0
    with stream:
        notify(f"MIC OPEN: {d['name'][:45]} · speak now",0)
        while time.monotonic()-start<(4 if test_only else max_seconds):
            if stop.is_set():raise VoiceCancelled()
            try:part=chunks.get(timeout=.15)
            except queue.Empty:continue
            rms,p=level(part);peak=max(peak,p);data.append(part)
            if rms>=120 or p>=650:voiced+=1;quiet=0
            else:quiet+=1
            now=time.monotonic()
            if now-last_notify>.15:notify(f"LISTENING · signal {min(100,round(p/327.67))}% · {now-start:.1f}s",min(100,round(p/327.67)));last_notify=now
            if not test_only and voiced>=3 and quiet>=10:break
    if stop.is_set():raise VoiceCancelled()
    if not data:raise RuntimeError("Microphone opened, but no audio frames arrived. Check input device and microphone privacy permissions.")
    if test_only:
        return f"Microphone test: received {len(data)} audio blocks; peak {peak}/32768. "+("Voice signal detected." if peak>100 else "Very low or silent input. Choose another microphone or increase input volume.")
    if peak<25:raise RuntimeError("Microphone input is silent. Choose the correct input device and run MIC TEST first.")
    raw=b"".join(data);raw=raw[:len(raw)//2*2]
    out=io.BytesIO()
    with wave.open(out,"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(raw)
    notify(f"TRANSCRIBING · captured {len(raw)/(rate*2):.1f}s of audio; waiting for Gemini",min(100,round(peak/327.67)))
    return out.getvalue()
