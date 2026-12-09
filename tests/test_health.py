import unittest
import sys, types, logging
for m in ("av", "av.logging"):
    sys.modules.setdefault(m, types.ModuleType(m))


def load():
    import importlib.util, os
    src = open(os.path.join(os.path.dirname(__file__), "..", "rkv3", "capture.py"), encoding="utf-8").read()
    a = src.index("class StreamHealth")
    b = src.index("class Capture:")
    ns = {"threading": __import__("threading"), "time": __import__("time")}
    exec(src[a:b], ns)
    return ns["StreamHealth"]


class HealthTests(unittest.TestCase):
    def setUp(self):
        self.H = load()

    def run_stream(self, h, n=300, skip=(), stall=(), fps=60):
        iv = 1 / fps
        wall = 100.0
        pts = 0.0
        for i in range(n):
            pts += iv * (2 if i in skip else 1)
            wall += iv + (0.12 if i in stall else 0.0)
            h.feed(pts, wall)
            h.present(wall)

    def test_clean_stream(self):
        h = self.H(60)
        self.run_stream(h)
        self.assertEqual(h.total["src_missing"], 0)
        self.assertEqual(h.total["arr_stalls"], 0)
        self.assertIn("rendben", h.verdict())

    def test_source_drop_is_blamed_on_signal(self):
        h = self.H(60)
        self.run_stream(h, skip=(100, 200))
        self.assertEqual(h.total["src_missing"], 2)
        self.assertIn("jelből", h.verdict())

    def test_pc_stall_is_blamed_on_pc(self):
        h = self.H(60)
        self.run_stream(h, stall=(150,))
        self.assertEqual(h.total["src_missing"], 0)
        self.assertGreaterEqual(h.total["arr_stalls"], 1)
        self.assertIn("gépen", h.verdict())

    def test_ui_stall_counted(self):
        h = self.H(60)
        self.run_stream(h)
        h.ui_stall(0.2)
        h.ui_stall(0.01)
        self.assertEqual(h.total["ui_stalls"], 1)

    def test_log_only_on_anomaly(self):
        h = self.H(60)
        self.run_stream(h)
        msgs = []
        class L:
            def info(self, *a): msgs.append(a)
        h.t_report -= 60
        h.maybe_log(L())
        self.assertEqual(msgs, [])
        self.run_stream(h, skip=(10,))
        h.t_report -= 60
        h.maybe_log(L())
        self.assertEqual(len(msgs), 1)


if __name__ == "__main__":
    unittest.main()


class WatchdogTests(unittest.TestCase):
    def test_logs_stack_of_blocked_main_thread(self):
        import importlib.util, os, threading, time
        spec = importlib.util.spec_from_file_location("diag", os.path.join(os.path.dirname(__file__), "..", "rkv3", "diag.py"))
        diag = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(diag)
        msgs = []

        class L:
            def warning(self, fmt, *a):
                msgs.append(fmt % a)

        wd = diag.UiWatchdog(threading.main_thread().ident, L())

        def slow_render():
            time.sleep(0.25)

        slow_render()
        wd.beat()
        wd.stop()
        self.assertEqual(len(msgs), 1)
        self.assertIn("slow_render", msgs[0])
        self.assertIn("blokkolt", msgs[0])
