import unittest,tempfile,threading
from pathlib import Path
from reja.local import confined_path,clean_name,match_app,validate_tool,LocalTools,safe_url
from reja.settings import Memory,credential_name
from reja.providers import compatible_base
from glidepilot import validate_action,local_intent

class LocalTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name).resolve();self.t=LocalTools({"downloads":self.root})
        self.stop=threading.Event()
    def tearDown(self):self.tmp.cleanup()
    def test_path(self):
        self.assertEqual(confined_path("downloads/a.txt",self.t.roots),self.root/"a.txt")
        with self.assertRaises(ValueError):confined_path("downloads/../secret.txt",self.t.roots)
    def test_names(self):
        for name in ("../bad","CON.txt","a:b","bad."):
            with self.assertRaises(ValueError):clean_name(name)
    def test_file_ops(self):
        a=self.t.run("create_text",{"folder":"downloads","name":"a.txt","text":"hello"},self.stop)
        self.assertTrue(a["exists"])
        with self.assertRaises(FileExistsError):self.t.run("create_text",{"folder":"downloads","name":"a.txt","text":"overwrite"},self.stop)
        self.assertEqual(self.t.run("read_text",{"path":"downloads/a.txt"},self.stop),"hello")
        self.assertEqual(self.t.run("latest_file",{"folder":"downloads","extension":"txt"},self.stop)[0]["name"],"a.txt")
        self.assertTrue(self.t.run("create_folder",{"folder":"downloads","name":"copy"},self.stop)["exists"])
        self.assertTrue(self.t.run("copy_file",{"path":"downloads/a.txt","folder":"downloads/copy"},self.stop)["size_matches"])
    def test_tool_validation(self):
        self.assertEqual(validate_tool("recycle_file",{"path":"downloads/a.txt"})["risk"],"consequential")
        with self.assertRaises(ValueError):validate_tool("shell",{"command":"whoami"})
        with self.assertRaises(ValueError):validate_action({"action":"tool","name":"open_website","params":{"url":"file:///secret"}},100,100)
    def test_app(self):self.assertEqual(match_app("chrome",{"Google Chrome":Path("x")}),"Google Chrome")
    def test_context(self):self.assertEqual(local_intent("Chrome kholo"),("open_application",{"name":"chrome"}));self.assertIsNone(local_intent("open cmd"))
    def test_url(self):
        for url in ("file:///home","https://user:pass@example.com","javascript:alert(1)"):
            with self.assertRaises(ValueError):safe_url(url)
    def test_memory(self):
        m=Memory(self.root/"m");m.set("preferred browser","Chrome");self.assertEqual(m.preferences()["preferred browser"],"Chrome")
        with self.assertRaises(ValueError):m.set("api key","abc")
        m.task("abc","completed",1.2);self.assertEqual(m.history()[0][0],"abc");m.clear();self.assertFalse(m.preferences())
    def test_credential_names(self):self.assertEqual(credential_name("Gemini"),"REJA_AI/Gemini")
    def test_endpoint(self):
        self.assertEqual(compatible_base("Ollama",""),"http://127.0.0.1:11434/v1")
        with self.assertRaises(ValueError):compatible_base("Compatible","http://example.org/v1")
    def test_cancel(self):
        self.stop.set()
        with self.assertRaises(RuntimeError):self.t.run("create_folder",{"folder":"downloads","name":"x"},self.stop)

if __name__=="__main__":unittest.main()
