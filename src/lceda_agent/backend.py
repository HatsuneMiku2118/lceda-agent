from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path

from .envelope import BackendError, check, parse_json

MIN_CLI_VERSION = "4.1.70"
EXE_NAMES = ("lceda-pro", "easyeda-pro")


def version_tuple(value):
    if not value:
        return ()
    return tuple(int(x) for x in re.findall(r"\d+", str(value))[:3])


class Backend:
    def __init__(self, exe=None, runs_dir="runs", timeout=60):
        self.exe = Path(exe).resolve() if exe else self.detect_exe()
        self.runs_root = Path(runs_dir)
        self.timeout = timeout
        self.run_id = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]
        self.run_dir = self.runs_root / self.run_id
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self._step = 0

    @staticmethod
    def detect_exe():
        candidates = []
        env = os.environ.get("LCEDA_EXE")
        if env:
            candidates.append(Path(env))
        for name in EXE_NAMES:
            found = shutil.which(name)
            if found:
                candidates.append(Path(found))
        local = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs"
        candidates += [
            Path(r"C:\Program Files\lceda-pro\lceda-pro.exe"),
            Path(r"C:\Program Files\easyeda-pro\easyeda-pro.exe"),
            local / "lceda-pro" / "lceda-pro.exe",
            local / "easyeda-pro" / "easyeda-pro.exe",
        ]
        for item in candidates:
            if item.exists():
                return item
        return None

    @staticmethod
    def posix(path):
        return str(path).replace("\\", "/")

    def app_version(self):
        if not self.exe:
            return None
        for pkg in (self.exe.parent / "resources" / "app" / "package.json", self.exe.parent / "version"):
            try:
                text = pkg.read_text(encoding="utf-8", errors="replace").strip()
                if pkg.suffix == ".json":
                    return json.loads(text).get("version")
                return text
            except OSError:
                continue
        return None

    def cli_available(self):
        return version_tuple(self.app_version()) >= version_tuple(MIN_CLI_VERSION)

    def run(self, args, timeout=None):
        if not self.exe:
            raise BackendError({"code": "NO_CLIENT", "message": "未找到嘉立创EDA专业版客户端"})
        cmd = [str(self.exe)] + [str(a) for a in args]
        started = time.time()
        timed_out = False
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout or self.timeout,
            )
            code, out, err = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            code = -1
            out = exc.stdout if isinstance(exc.stdout, str) else ""
            err = exc.stderr if isinstance(exc.stderr, str) else ""
        duration = int((time.time() - started) * 1000)
        self._log(cmd, code, out, err, duration, timed_out)
        return {"exit": code, "stdout": out, "stderr": err, "durationMs": duration, "timedOut": timed_out}

    def call(self, args, timeout=None):
        return parse_json(self.run(args, timeout=timeout)["stdout"])

    def _log(self, cmd, code, out, err, duration, timed_out):
        self._step += 1
        record = {
            "cmd": cmd,
            "exit": code,
            "durationMs": duration,
            "timedOut": timed_out,
            "stdout": out,
            "stderr": err,
        }
        path = self.run_dir / f"step_{self._step:03d}.json"
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    def doctor(self):
        return self.call(["doctor"])

    def open_project(self, path=None, headless=False):
        args = ["open"]
        if path:
            args += ["--path", self.posix(path)]
        if headless:
            args += ["--headless", "true"]
        value = check(self.call(args), strict_value=True)
        return value.get("sessionId")

    def session_close(self, session_id, destroy=True):
        args = ["session", "close", "--session", str(session_id)]
        if destroy:
            args.append("--destroy")
        return self.call(args)

    def invoke(self, session_id, code, args=None, timeout_ms=60000):
        js_dir = self.run_dir / "js"
        js_dir.mkdir(parents=True, exist_ok=True)
        js_path = js_dir / f"invoke_{time.time_ns()}.js"
        js_path.write_text(code, encoding="utf-8")
        cli = [
            "invoke",
            "--session",
            str(session_id),
            "--code-file",
            self.posix(js_path),
            "--timeout",
            str(timeout_ms),
        ]
        if args:
            cli += ["--args", json.dumps(args, ensure_ascii=False)]
        return self.call(cli, timeout=timeout_ms / 1000 + 30)
