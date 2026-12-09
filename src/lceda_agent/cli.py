import argparse
import json

from . import spec as spec_mod
from .backend import MIN_CLI_VERSION, Backend
from .envelope import BackendError, check
from .session import session

PROBE_JS = """
const env = eda.sys_Environment;
return {
  isClient: env.isClient(),
  isHalfOffline: env.isHalfOfflineMode(),
  version: env.getEditorCurrentVersion(),
  compiled: env.getEditorCompliedDate()
};
"""


def cmd_doctor(args):
    backend = Backend(exe=args.exe)
    info = {
        "exe": str(backend.exe) if backend.exe else None,
        "app_version": backend.app_version(),
        "min_cli_version": MIN_CLI_VERSION,
        "cli_available": backend.cli_available(),
    }
    if not info["exe"]:
        info["hint"] = "未找到 lceda-pro/easyeda-pro，请安装嘉立创EDA专业版 4.1.70+ 或用 --exe 指定"
    elif not info["cli_available"]:
        info["hint"] = f"客户端版本 {info['app_version']} 低于 CLI 要求的 {MIN_CLI_VERSION}，请升级后再运行"
    else:
        try:
            resp = backend.doctor()
            info["doctor"] = {"ok": resp.get("ok"), "value": resp.get("value"), "error": resp.get("error")}
        except Exception as exc:
            info["doctor"] = {"ok": False, "error": str(exc)}
        info["run_log"] = str(backend.run_dir)
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0 if info["cli_available"] else 2


def cmd_probe(args):
    backend = Backend(exe=args.exe)
    try:
        with session(backend, headless=not args.visible) as session_id:
            value = check(backend.invoke(session_id, PROBE_JS), strict_value=True)
    except BackendError as exc:
        print(json.dumps({"ok": False, "error": exc.error}, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps({"ok": True, "value": value, "run_log": str(backend.run_dir)}, ensure_ascii=False, indent=2))
    return 0


def cmd_spec_validate(args):
    try:
        loaded = spec_mod.load(args.path)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1
    problems = spec_mod.validate(loaded)
    print(json.dumps(
        {"ok": not problems, "project_name": loaded.project_name, "problems": problems},
        ensure_ascii=False,
        indent=2,
    ))
    return 0 if not problems else 1


def build_parser():
    parser = argparse.ArgumentParser(prog="lceda-agent")
    sub = parser.add_subparsers(dest="cmd", required=True)

    doctor = sub.add_parser("doctor", help="探测客户端与 CLI 可用性")
    doctor.add_argument("--exe", help="客户端可执行文件路径")
    doctor.set_defaults(func=cmd_doctor)

    probe = sub.add_parser("probe", help="开会话并读取编辑器运行环境")
    probe.add_argument("--exe", help="客户端可执行文件路径")
    probe.add_argument("--visible", action="store_true", help="显示编辑器窗口")
    probe.set_defaults(func=cmd_probe)

    spec = sub.add_parser("spec", help="spec 操作")
    spec_sub = spec.add_subparsers(dest="spec_cmd", required=True)
    validate = spec_sub.add_parser("validate", help="校验 spec 文件")
    validate.add_argument("--path", required=True)
    validate.set_defaults(func=cmd_spec_validate)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)
