import unittest,struct,types,sys,threading,io,wave
from unittest.mock import patch
from reja.microphone import level,capture,VoiceCancelled
class MicrophoneTest(unittest.TestCase):
    def test_level_empty(self):self.assertEqual(level(b""),(0,0))
    def test_level_samples(self):self.assertEqual(level(struct.pack("<hhhh",1000,-1000,1000,-1000)),(1000,1000))
    def test_odd_byte(self):self.assertEqual(level(b"\x01"),(0,0))

    def test_capture_pipeline(self):
        class Fake:
            def __init__(self,callback,**kwargs):self.callback=callback
            def __enter__(self):
                self.callback(struct.pack("<h",1000)*800,800,None,None);return self
            def __exit__(self,*args):pass
        module=types.SimpleNamespace(query_devices=lambda *a,**k:{"name":"test input","default_samplerate":8000},RawInputStream=Fake)
        with patch.dict(sys.modules,{"sounddevice":module}):
            result=capture(threading.Event(),lambda *a:None,max_seconds=.18)
        with wave.open(io.BytesIO(result),"rb") as w:self.assertEqual(w.getframerate(),8000);self.assertGreater(w.getnframes(),0)
    def test_cancel_capture(self):
        class Fake:
            def __init__(self,**kwargs):pass
            def __enter__(self):return self
            def __exit__(self,*args):pass
        module=types.SimpleNamespace(query_devices=lambda *a,**k:{"name":"test input","default_samplerate":8000},RawInputStream=Fake)
        stop=threading.Event();stop.set()
        with patch.dict(sys.modules,{"sounddevice":module}),self.assertRaises(VoiceCancelled):capture(stop,lambda *a:None,max_seconds=.2)
