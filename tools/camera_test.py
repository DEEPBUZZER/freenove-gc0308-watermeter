"""Check a Freenove GC0308 on the user's LAN without saving any pictures."""
import argparse
import ipaddress
import json
import sys
import time
from io import BytesIO
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener

from PIL import Image, ImageStat

BOARD = "Freenove-ESP32S3-N8R8"
LIMIT = 300_000
LAN = tuple(map(ipaddress.IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def lan_address(value):
    ip = ipaddress.IPv4Address(value)
    if not any(ip in block for block in LAN):
        raise argparse.ArgumentTypeError("Use the private IPv4 address of your own meter.")
    return ip


def check(blob, label):
    if len(blob) > LIMIT or not blob.startswith(b"\xff\xd8") or not blob.endswith(b"\xff\xd9"):
        raise ValueError(f"{label} lacks a complete JPEG within the size limit")
    with Image.open(BytesIO(blob)) as img:
        if img.size != (640, 480) or img.format != "JPEG":
            raise ValueError(f"{label} has an unexpected format or size")
        stats = ImageStat.Stat(img.convert("L"))
    spread = stats.stddev[0]
    print(f"{label}  640x480  {len(blob)} bytes  mean {stats.mean[0]:.1f}  SD {spread:.1f}", flush=True)
    return spread > 2


def next_frame(stream):
    length = None
    for _ in range(12):
        line = stream.readline(512)
        if not line:
            break
        if line.lower().startswith(b"content-length:"):
            length = int(line.split(b":", 1)[1])
        if length is not None and not line.strip():
            if not 0 < length <= LIMIT:
                raise ValueError("Invalid stream frame size")
            data = stream.read(length)
            if len(data) != length:
                raise ValueError("Incomplete stream frame")
            return data
    raise ValueError("Missing stream frame header")


def run(host):
    client = build_opener(ProxyHandler({}), NoRedirect())

    def get(path):
        return client.open(f"http://{host}{path}", timeout=20)

    with get("/info") as response:
        info = json.load(response)
    if not isinstance(info, dict) or info.get("board_type") != BOARD or info.get("camera_type") != "GC0308":
        raise ValueError("Expected Freenove N8R8 and a detected GC0308. Check /info first.")
    print("Freenove N8R8 / GC0308 detected")
    results = []
    for n in range(3):
        with get("/camera?task=capture&flashtime=0&flashintensity=0") as response:
            results.append(check(response.read(LIMIT+1), f"Still  {n+1}"))
        time.sleep(0.6)
    with get("/camera?task=stream") as stream:
        for n in range(3):
            results.append(check(next_frame(stream), f"Stream {n+1}"))
    if not all(results):
        raise ValueError("Nearly uniform frame. Check lighting, lens and target.")
    print("Camera check passed. OCR accuracy requires a separate meter test.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("address", type=lan_address, help="Local IPv4 address of your meter")
    try:
        run(cli.parse_args().address)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        sys.exit(f"Camera check failed. {exc}")
