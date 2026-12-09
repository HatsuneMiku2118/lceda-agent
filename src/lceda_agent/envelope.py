import json


class BackendError(RuntimeError):
    def __init__(self, error, raw=None):
        self.error = error or {}
        self.raw = raw
        super().__init__(f"{self.error.get('code', 'ERROR')}: {self.error.get('message', '')}")


def parse_json(text):
    text = (text or "").strip()
    if not text:
        raise BackendError({"code": "EMPTY_OUTPUT", "message": "CLI 无输出"})
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start, end = text.find("{"), text.rfind("}")
    if 0 <= start < end:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass
    raise BackendError({"code": "BAD_JSON", "message": text[:400]})


def check(resp, strict_value=False):
    if not isinstance(resp, dict):
        raise BackendError({"code": "BAD_ENVELOPE", "message": str(resp)[:200]})
    if not resp.get("ok"):
        raise BackendError(resp.get("error") or {"code": "UNKNOWN"}, resp)
    if strict_value and "value" not in resp:
        raise BackendError({"code": "NO_VALUE", "message": "ok:true 但缺少 value"}, resp)
    return resp.get("value")
