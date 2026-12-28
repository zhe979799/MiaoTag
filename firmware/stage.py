"""为一台 A8 整理 LuaTools 脚本目录。安全配置由随包网页生成，本工具不执行 Lua 或连接网络。"""
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import hmac
import json
import os
import re
import shutil
import ssl

APP = Path(__file__).resolve().parent
MODULES = ('board.lua', 'main.lua', 'policy.lua', 'wire.lua', 'peripheral.lua',
           'radio.lua', 'sht40.lua', 'activity.lua', 'pins_Air8000.json')
SCHEMA = re.compile(
    r'(?:-- PRIVATE\. Keep this file outside public directories\.\s*)?'
    r'return\s*\{\s*key="([0-9a-fA-F]{32})",\s*endpoint="([^"\s]*)",\s*'
    r'usbOff=(true|false),\s*benchBeep=(true|false),\s*sht40=(true|false),\s*'
    r'radioOff=(true|false)\s*\}\s*'
)


def configuration(dev):
    if dev.stat().st_size > 2048:
        raise ValueError('配置过大。请从配套网页重新导出。')
    src = dev.read_text(encoding='utf-8-sig')
    match = SCHEMA.fullmatch(src)
    if not match:
        raise ValueError('需要 A8 页面生成的 device.lua 文件。没有执行传入脚本。')
    key, endpoint, usb, beep, probe, radio = match.groups()
    if endpoint:
        if len(endpoint) > 250 or not re.fullmatch(
                r'https://[a-z0-9.-]+(?::[0-9]{1,5})?/[a-zA-Z0-9._~/-]+', endpoint):
            raise ValueError('远程模式需要 HTTPS 网址，不含查询参数或登录信息。')
        u = urlsplit(endpoint)
        if not u.hostname or u.port == 0 or radio == 'true':
            raise ValueError('请检查服务器地址、端口和蜂窝选项。')
    return src, key, endpoint, usb, beep, probe, radio


def stage(dev, dest, ca=None, allow_beep=False):
    src, key, endpoint, usb, beep, probe, radio = configuration(dev)
    if beep == 'true' and not allow_beep:
        raise ValueError('检测到台架发声配置。日常版请保留 benchBeep=false。')
    if bool(endpoint) != bool(ca):
        raise ValueError('远程模式必须且仅远程模式才需 --ca 指定服务器签发 CA。')
    if ca:
        if ca.stat().st_size > 65536:
            raise ValueError('请选择单个小型 PEM 证书或适配固件的证书链。')
        pem = ca.read_text(encoding='ascii').strip()
        if 'PRIVATE KEY' in pem or not re.fullmatch(
                r'(?:-----BEGIN CERTIFICATE-----[a-zA-Z0-9+/=\s]+-----END CERTIFICATE-----\s*)+', pem):
            raise ValueError('仅接收 PEM 格式 CA 公钥证书，不要提供私钥。')
        ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT).load_verify_locations(cadata=pem)
    dest = dest.expanduser().resolve()
    if dest.is_relative_to(APP.parent):
        raise ValueError('请选择工程外的私有目录，避免密钥随公开文件一起复制。')
    # mkdir with exist_ok=False never reuses a directory with another owner's files.
    dest.mkdir(mode=0o700)
    try:
        scripts = dest/'LuaTools'
        scripts.mkdir(mode=0o700)
        for name in MODULES:
            (scripts/name).write_bytes((APP/name).read_bytes())
        if ca:
            (scripts/'server_ca.crt').write_text(pem+'\n', encoding='ascii')
            secret = bytes.fromhex(key)
            tokens = {k:hmac.digest(secret, ('MT1/'+k).encode(), 'sha256').hex()
                      for k in ('upload', 'read')}
            (dest/'access.json').write_text(json.dumps(tokens, indent=2)+'\n', encoding='ascii')
        (scripts/'device.lua').write_text(src, encoding='ascii')
        if os.name == 'posix':
            for item in dest.rglob('*'):
                if item.is_file():
                    item.chmod(0o600)
        return '远程定位' if endpoint else '仅附近' if radio == 'true' else '4G 信号测试'
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('device', type=Path, help='网页导出的 device.lua')
    ap.add_argument('dest', type=Path, help='父目录已存在的新私有目录')
    ap.add_argument('--ca', type=Path, help='仅远程版本用。服务器信任链对应的 CA 证书')
    ap.add_argument('--bench-beep', action='store_true', help='仅允许在远离动物的台架上打包手工启用的鸣叫配置')
    args = ap.parse_args()
    try:
        mode = stage(args.device, args.dest, args.ca, args.bench_beep)
    except FileExistsError:
        ap.error('目录已存在。不会覆盖，请为本台设备另选新目录。')
    except (ValueError, OSError, ssl.SSLError) as exc:
        ap.error(str(exc))
    print(f'已生成 A8 {mode}脚本目录。仅将 LuaTools 子目录内所有文件加入工程。')
    print('请严格保密。还需在 LuaTools 选择对应原厂底层。未执行烧录、联网或远程部署。')


if __name__ == '__main__':
    main()
