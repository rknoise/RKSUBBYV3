import hashlib
import http.server
import os
import sys
import tempfile
import threading
import unittest
import importlib.util

spec = importlib.util.spec_from_file_location("updater", os.path.join(os.path.dirname(__file__), "..", "rkv3", "updater.py"))
up = importlib.util.module_from_spec(spec)
spec.loader.exec_module(up)

FILES = {"rksubby_V3_Setup.exe": os.urandom(300_000), "rksubby_V3_Setup-1.bin": os.urandom(2_500_000),
         "rksubby_V3_Setup-2.bin": os.urandom(700_000)}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        name = self.path.rsplit("/", 1)[-1]
        data = FILES.get(name)
        if data is None:
            self.send_error(404)
            return
        start = 0
        rng = self.headers.get("Range")
        if rng:
            start = int(rng.split("=")[1].split("-")[0])
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{len(data) - 1}/{len(data)}")
        else:
            self.send_response(200)
        self.send_header("Content-Length", str(len(data) - start))
        self.end_headers()
        self.wfile.write(data[start:])


class UpdaterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.prefix = f"http://127.0.0.1:{cls.port}/dl/"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def release(self, bad_digest=False, extra=None):
        assets = []
        for n, d in FILES.items():
            dg = "sha256:" + hashlib.sha256(d).hexdigest()
            if bad_digest and n.endswith("-1.bin"):
                dg = "sha256:" + "0" * 64
            assets.append({"name": n, "size": len(d), "browser_download_url": self.prefix + n, "digest": dg})
        assets.append({"name": "OLVASS_EL.txt", "size": 5, "browser_download_url": self.prefix + "OLVASS_EL.txt"})
        assets += extra or []
        return {"tag_name": "v3.2.2", "assets": assets}

    def test_parse_version(self):
        self.assertGreater(up.parse_version("v3.2.2"), up.parse_version("3.2.1"))
        self.assertEqual(up.parse_version("3.10"), (3, 10, 0))

    def test_pick_assets_only_installer_files_exe_first(self):
        a = up.pick_assets(self.release(), self.prefix)
        self.assertEqual([x["name"] for x in a], ["rksubby_V3_Setup.exe", "rksubby_V3_Setup-1.bin", "rksubby_V3_Setup-2.bin"])

    def test_rejects_foreign_url(self):
        rel = self.release()
        rel["assets"][0]["browser_download_url"] = "https://evil.example/rksubby_V3_Setup.exe"
        with self.assertRaises(up.UpdateError):
            up.pick_assets(rel, self.prefix)

    def test_missing_exe(self):
        with self.assertRaises(up.UpdateError):
            up.pick_assets({"assets": []}, self.prefix)

    def test_full_download_and_verify(self):
        with tempfile.TemporaryDirectory() as root:
            last = []
            exe = up.run_all(self.release(), lambda d, t, n: last.append((d, t)), lambda: False, root, self.prefix)
            self.assertTrue(exe.endswith("rksubby_V3_Setup.exe"))
            self.assertEqual(open(exe, "rb").read(), FILES["rksubby_V3_Setup.exe"])
            self.assertEqual(last[-1][0], last[-1][1])
            self.assertEqual(os.path.getsize(os.path.join(os.path.dirname(exe), "rksubby_V3_Setup-1.bin")), 2_500_000)

    def test_resume_partial_file(self):
        with tempfile.TemporaryDirectory() as root:
            dest = os.path.join(root, "v3.2.2")
            os.makedirs(dest)
            with open(os.path.join(dest, "rksubby_V3_Setup-1.bin.part"), "wb") as f:
                f.write(FILES["rksubby_V3_Setup-1.bin"][:1_000_000])
            exe = up.run_all(self.release(), lambda *a: None, lambda: False, root, self.prefix)
            self.assertEqual(open(os.path.join(dest, "rksubby_V3_Setup-1.bin"), "rb").read(), FILES["rksubby_V3_Setup-1.bin"])

    def test_bad_digest_is_rejected_and_file_removed(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(up.UpdateError):
                up.run_all(self.release(bad_digest=True), lambda *a: None, lambda: False, root, self.prefix)
            self.assertFalse(os.path.exists(os.path.join(root, "v3.2.2", "rksubby_V3_Setup-1.bin")))

    def test_cancel(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(up.UpdateError):
                up.run_all(self.release(), lambda *a: None, lambda: True, root, self.prefix)

    def test_old_update_dirs_removed(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "v3.2.1"))
            up.run_all(self.release(), lambda *a: None, lambda: False, root, self.prefix)
            self.assertFalse(os.path.exists(os.path.join(root, "v3.2.1")))

    def test_launcher_script(self):
        with tempfile.TemporaryDirectory() as root:
            exe = os.path.join(root, "rksubby_V3_Setup.exe")
            p = up.launcher_script(exe)
            t = open(p, encoding="utf-8").read()
            self.assertIn('start "" "' + exe + '"', t)


if __name__ == "__main__":
    unittest.main()
