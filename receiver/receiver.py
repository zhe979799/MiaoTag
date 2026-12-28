"""单台喵迹 A8 的最小密文收件箱。仅显式启动时监听 127.0.0.1。
使用 python3 receiver.py /私有目录/access.json。生产环境需另设受信任的 HTTPS 反向代理。
"""
import argparse
import hmac
import json
import os
from pathlib import Path
import re
import tempfile
import time
from urllib.parse import urlsplit
from wsgiref.simple_server import make_server

ROUTE = "/v1/latest"
FRAME = re.compile(r"R[a-f0-9]{128,2048}\Z")


def valid_frame(frame):
    return isinstance(frame, str) and FRAME.fullmatch(frame) and (len(frame) - 97) % 32 == 0


def create_app(config, origin=""):
    config = Path(config).resolve(strict=True)
    creds = json.loads(config.read_text(encoding="utf-8"))
    up, read = (creds.get(k, "") for k in ("upload", "read"))
    if up == read or not all(re.fullmatch(r"[0-9a-f]{64}", t) for t in (up, read)):
        raise ValueError("access.json 无效，请重新导出两枚独立凭据")
    if origin:
        u = urlsplit(origin)
        if not (u.scheme == "https" and u.hostname and u.username is None
                and origin == "https://" + u.netloc
                and re.fullmatch(r"[a-zA-Z0-9.:-]+", u.netloc)):
            raise ValueError("跨域来源必须是单一 HTTPS 来源，不能带路径")
    dest = config.with_name("latest.json")
    queue = config.with_name("pending.json")
    if config in (dest, queue):
        raise ValueError("请使用 access.json 作为凭据文件名")

    def handle(env, start_response):
        extra = [("Content-Type", "application/json"), ("Cache-Control", "no-store"),
                 ("X-Content-Type-Options", "nosniff"), ("Vary", "Origin")]

        def reply(status, obj=None):
            buf = b"" if obj is None else json.dumps(obj, separators=(",", ":")).encode()
            start_response(status, extra + [("Content-Length", str(len(buf)))])
            return [buf]

        if env.get("PATH_INFO") != ROUTE or env.get("QUERY_STRING"):
            return reply("404 Not Found")
        if origin and env.get("HTTP_ORIGIN") == origin:
            extra.extend([("Access-Control-Allow-Origin", origin),
                          ("Access-Control-Allow-Headers", "Authorization"),
                          ("Access-Control-Allow-Methods", "GET, PUT, OPTIONS")])
        method = env.get("REQUEST_METHOD")
        if method == "OPTIONS":
            return reply("204 No Content")
        if method not in ("POST", "GET", "PUT"):
            extra.append(("Allow", "GET, POST, PUT, OPTIONS"))
            return reply("405 Method Not Allowed")
        auth = env.get("HTTP_AUTHORIZATION", "")
        token = up if method != "GET" else read
        if not auth.isascii() or not hmac.compare_digest(auth, "Bearer " + token):
            extra.append(("WWW-Authenticate", 'Bearer realm="MiaoTag"'))
            return reply("401 Unauthorized")
        if method == "GET":
            try:
                data = json.loads(dest.read_text(encoding="utf-8"))
                if not valid_frame(data["frame"]) or type(data["received"]) is not int:
                    raise ValueError
                return reply("200 OK", {"frame": data["frame"], "received": data["received"]})
            except FileNotFoundError:
                return reply("404 Not Found")
            except (KeyError, TypeError, ValueError, OSError):
                return reply("500 Internal Server Error")
        size = env.get("CONTENT_LENGTH", "")
        if not size or not re.fullmatch("[0-9]{1,5}", size):
            return reply("411 Length Required")
        if int(size) > 2049:
            return reply("413 Payload Too Large")
        if env.get("CONTENT_TYPE", "").split(";")[0].strip().lower() != "text/plain":
            return reply("415 Unsupported Media Type")
        try:
            frame = env["wsgi.input"].read(int(size)).decode("ascii")
        except UnicodeError:
            return reply("400 Bad Request")
        control = method == "PUT"
        if len(frame) != int(size) or not valid_frame(("R"+frame[1:] if frame.startswith("C") else "") if control else frame):
            return reply("400 Bad Request")
        tmp = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", dir=dest.parent, delete=False) as fd:
                tmp = Path(fd.name)
                json.dump({"frame": frame, "received": int(time.time())}, fd)
                fd.flush()
                os.fsync(fd.fileno())
            os.replace(tmp, queue if control else dest)
        except OSError:
            return reply("500 Internal Server Error")
        finally:
            if tmp:
                tmp.unlink(missing_ok=True)
        if control:
            return reply("202 Accepted", {"queued": True})
        # 重试不删除指令。设备用持久化的签发时间去重，过期后停止下发。
        try:
            q = json.loads(queue.read_text(encoding="utf-8"))
            if (0 <= time.time()-q["received"] < 7200 and q["frame"].startswith("C")
                    and valid_frame("R"+q["frame"][1:])):
                return reply("200 OK", {"command": q["frame"]})
        except (KeyError, TypeError, ValueError, OSError):
            pass
        return reply("204 No Content")

    return handle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("access", type=Path)
    parser.add_argument("--origin", default="", help="可选，网页来源，例如 https://pet.example.org")
    parser.add_argument("--port", type=int, default=8071)
    args = parser.parse_args()
    with make_server("127.0.0.1", args.port, create_app(args.access, args.origin)) as server:
        print(f"Local only: http://127.0.0.1:{args.port}{ROUTE}")
        server.serve_forever()
