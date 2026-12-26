#!/usr/bin/env python3
"""Local video generation service with a Seedance-style API.

Wraps a local ComfyUI (Wan 2.2 I2V / MiniMax H3) behind endpoints shaped
like Volcano Ark Seedance:

  POST /api/v3/contents/generations/tasks        create task
  GET  /api/v3/contents/generations/tasks/{id}   poll task
  GET  /files/{task_id}.mp4                      download result
  GET  /healthz                                  liveness (no auth)

Auth: Authorization: Bearer <api_key> from config.json.
Stdlib only. Run: python server.py [config.json]
"""
import base64
import copy
import json
import os
import queue
import re
import secrets
import stat
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "config.json"
CFG = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
FILES_DIR = HERE / "files"
FILES_DIR.mkdir(exist_ok=True)
TASKS_PATH = HERE / "tasks.json"
VIDEO_TASKS = "/api/v3/contents/generations/tasks"
TTS_TASKS = "/api/v1/tts/tasks"
TTS_AUDIO = re.compile(r"/files/(tts-[0-9a-f]{16})/([0-9]{2})\.wav")
TTS_MAX_SEGMENTS = 12
TTS_MAX_CHARS = 250

WAN_TEMPLATE = json.loads((HERE / "workflow-wan.json").read_text(encoding="utf-8"))
H3_TEMPLATE = json.loads((HERE / "workflow-h3.json").read_text(encoding="utf-8"))

RESOLUTIONS = {
    "wan2.2-i2v": {"480p": {"9:16": (480, 832), "16:9": (832, 480), "1:1": (640, 640)},
                   "720p": {"9:16": (720, 1280), "16:9": (1280, 720), "1:1": (960, 960)}},
    "minimax-h3": {"480p": {"9:16": (352, 608), "16:9": (608, 352), "1:1": (480, 480)},
                   "720p": {"9:16": (480, 832), "16:9": (832, 480), "1:1": (640, 640)}},
}

tasks = {}
tasks_lock = threading.Lock()
work_queue = queue.Queue()


def discard_frame_data(task):
    # Completed tasks need only the result URLs and metadata, not base64 input images.
    for role in ("first_frame", "last_frame"):
        if str(task.get(role, "")).startswith("data:"):
            task.pop(role)


def save_tasks():
    with tasks_lock:
        tmp = tempfile.NamedTemporaryFile(mode="w", dir=TASKS_PATH.parent,
                                          encoding="utf-8", delete=False)
        try:
            with tmp:
                json.dump(tasks, tmp, ensure_ascii=False, indent=1)
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(tmp.name, TASKS_PATH)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


def load_tasks():
    if TASKS_PATH.exists():
        # Fail closed on corrupt data instead of overwriting the only record.
        with TASKS_PATH.open(encoding="utf-8") as src:
            tasks.update(json.load(src))
        for t in tasks.values():
            if t["status"] in ("queued", "running"):
                t["status"] = "failed"
                t["error"] = "service restarted while task was pending"
            if t["status"] in ("succeeded", "failed"):
                discard_frame_data(t)


def comfy(path, data=None, timeout=30):
    req = urllib.request.Request(
        CFG["comfy_url"].rstrip("/") + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def ensure_comfy():
    try:
        comfy("/system_stats", timeout=5)
        return
    except Exception:
        pass
    log = open(HERE / "comfyui.log", "ab")
    # Embedded Python ignores PYTHONPATH (._pth isolation), so launch via a
    # bootstrap that inserts the compat overlay into sys.path first.
    subprocess.Popen(
        [CFG["comfy_python"], "-s", str(HERE / "comfy_bootstrap.py"),
         CFG["comfy_main"], CFG.get("compat_pythonpath", "")],
        cwd=str(Path(CFG["comfy_main"]).parent.parent),
        stdout=log, stderr=log,
    )
    for _ in range(120):
        time.sleep(2)
        try:
            comfy("/system_stats", timeout=5)
            return
        except Exception:
            continue
    raise RuntimeError("ComfyUI did not come up within 240s")


def upload_image(name, raw):
    boundary = "----svc" + secrets.token_hex(8)
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\n"
        "Content-Type: image/png\r\n\r\n"
    ).encode() + raw + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        CFG["comfy_url"].rstrip("/") + "/upload/image", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())["name"]


def fetch_image(url):
    if url.startswith("data:"):
        return base64.b64decode(url.split(",", 1)[1])
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def build_workflow(task):
    model = task["model"]
    ratio = task.get("ratio", "9:16")
    resolution = task.get("resolution", "480p")
    w, h = RESOLUTIONS[model][resolution][ratio]
    w = task.get("width") or w
    h = task.get("height") or h
    duration = float(task.get("duration", 5))
    seed = int(task["seed"]) if task.get("seed") is not None else secrets.randbelow(2**31)
    if model == "wan2.2-i2v":
        wf = copy.deepcopy(WAN_TEMPLATE)
        wf["6"]["inputs"]["text"] = task["prompt"]
        wf["9"]["inputs"]["image"] = task["_first_frame_name"]
        wf["10"]["inputs"].update(width=w, height=h,
                                  length=int(round(duration * 16 / 4)) * 4 + 1)
        if task.get("_last_frame_name"):
            wf["16"] = {"class_type": "LoadImage",
                        "inputs": {"image": task["_last_frame_name"]}}
            wf["10"]["inputs"]["end_image"] = ["16", 0]
        wf["11"]["inputs"]["noise_seed"] = seed
        wf["12"]["inputs"]["noise_seed"] = seed
        use_lora = task.get("lora", True)
        steps = int(task.get("steps") or (4 if use_lora else 20))
        cfg = float(task.get("cfg") or (1.0 if use_lora else 3.5))
        if not use_lora:
            wf["11"]["inputs"]["model"] = ["1", 0]
            wf["12"]["inputs"]["model"] = ["2", 0]
        wf["11"]["inputs"].update(steps=steps, cfg=cfg, end_at_step=steps // 2)
        wf["12"]["inputs"].update(steps=steps, cfg=cfg,
                                  start_at_step=steps // 2, end_at_step=steps)
        wf["15"]["inputs"]["filename_prefix"] = f"svc/{task['id']}"
    else:
        wf = copy.deepcopy(H3_TEMPLATE)
        wf["6"]["inputs"].update(prompt=task["prompt"], width=w, height=h,
                                 length=int(duration * 24))
        wf["20"]["inputs"]["image"] = task["_first_frame_name"]
        if task.get("_last_frame_name"):
            wf["24"] = {"class_type": "LoadImage",
                        "inputs": {"image": task["_last_frame_name"]}}
            wf["6"]["inputs"]["last_frame"] = ["24", 0]
        if task.get("audio") is False:
            for nid in ("21", "22", "23"):
                wf.pop(nid, None)
            wf["12"]["inputs"]["samples"] = ["16", 0]
            wf["14"]["inputs"].pop("audio", None)
        wf["10"]["inputs"]["noise_seed"] = seed
        if task.get("steps"):
            wf["8"]["inputs"]["steps"] = int(task["steps"])
        wf["15"]["inputs"]["filename_prefix"] = f"svc/{task['id']}"
    return wf


def run_task(task):
    ensure_comfy()
    for role in ("first_frame", "last_frame"):
        if task.get(role):
            raw = fetch_image(task[role])
            task[f"_{role}_name"] = upload_image(f"{task['id']}-{role}.png", raw)
    wf = build_workflow(task)
    resp = comfy("/prompt", {"prompt": wf, "client_id": "svc"}, timeout=60)
    prompt_id = resp["prompt_id"]
    deadline = time.time() + int(CFG.get("task_timeout_secs", 3600))
    while time.time() < deadline:
        time.sleep(5)
        hist = comfy(f"/history/{prompt_id}", timeout=30)
        entry = hist.get(prompt_id)
        if not entry:
            continue
        status = entry.get("status", {})
        if status.get("status_str") == "error":
            msgs = [m for m in status.get("messages", []) if m[0] == "execution_error"]
            raise RuntimeError(json.dumps(msgs)[:2000] or "comfy execution error")
        outputs = entry.get("outputs", {})
        for node_out in outputs.values():
            for key in ("videos", "gifs", "images"):
                for item in node_out.get(key, []):
                    if item["filename"].endswith(".mp4"):
                        src = (Path(CFG["comfy_output_dir"]) / item.get("subfolder", "")
                               / item["filename"])
                        dst = FILES_DIR / f"{task['id']}.mp4"
                        dst.write_bytes(src.read_bytes())
                        return
        if status.get("completed"):
            raise RuntimeError("comfy completed but no mp4 in outputs")
    raise RuntimeError("task timed out")


def release_comfy_for_tts():
    try:
        state = comfy("/queue", timeout=5)
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, ConnectionRefusedError):
            return
        raise
    if state["queue_running"] or state["queue_pending"]:
        raise RuntimeError("ComfyUI has active tasks outside the service queue")
    request = urllib.request.Request(
        CFG["comfy_url"].rstrip("/") + "/free",
        data=b'{"unload_models":true,"free_memory":true}',
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=5):
        pass
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        devices = comfy("/system_stats", timeout=5)["devices"]
        if devices and devices[0]["type"] == "cuda" and devices[0]["vram_free"] >= 10 * 1024**3:
            return
        time.sleep(1)
    raise RuntimeError("ComfyUI did not release enough GPU memory for narration")


def run_narration(task):
    config = CFG["tts"]
    release_comfy_for_tts()
    with tempfile.TemporaryDirectory(prefix=".tts-", dir=FILES_DIR) as temporary:
        output = Path(temporary) / "audio"
        output.mkdir()
        job = {"config": config, "segments": task["segments"], "output": str(output)}
        with (HERE / "narration.log").open("ab") as log:
            result = subprocess.run(
                [config["python"], "-u", str(HERE / "narration.py")],
                input=json.dumps(job).encode(), stdout=log, stderr=log, timeout=1200,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        if result.returncode:
            raise RuntimeError(f"Narration subprocess exited with code {result.returncode}")
        for index in range(1, len(task["segments"]) + 1):
            if (output / f"{index:02d}.wav").stat().st_size <= 44:
                raise RuntimeError(f"Empty narration audio for segment {index}")
        output.rename(FILES_DIR / task["id"])


def worker():
    while True:
        task_id = work_queue.get()
        with tasks_lock:
            task = tasks[task_id]
            task["status"] = "running"
            task["started_at"] = int(time.time())
        save_tasks()
        try:
            if task["model"] == "qwen3-tts":
                run_narration(task)
            else:
                run_task(task)
            task["status"] = "succeeded"
        except Exception as e:  # noqa: BLE001 - report to caller via task record
            task["status"] = "failed"
            task["error"] = str(e)[:2000]
        with tasks_lock:
            discard_frame_data(task)
            task["finished_at"] = int(time.time())
        save_tasks()
        work_queue.task_done()


FILE_ROOTS = {
    "repo": HERE.parent,
    "videoedit": Path("E:/aiWork/微信公众号/视频编辑"),
    "theater": Path("E:/aiWork/火柴人视频制作/火柴人剧场"),
}
FILE_LIMIT = 500 * 1024 * 1024
FILE_API = "/api/v1/files/"
PRIVATE_CONFIG = CONFIG_PATH.resolve()
FILE_MUTATIONS = ("mkdir", "move", "delete")
file_write_lock = threading.Lock()


def file_path(root, raw):
    # Check Windows syntax before touching the filesystem (including UNC paths).
    raw = raw.replace("\\", "/")
    if raw.startswith("/") or ":" in raw or "\x00" in raw:
        raise PermissionError
    path = root
    for part in raw.split("/"):
        if part in ("", "."):
            continue
        if part.endswith((" ", ".")) or part.lower() == ".git" or Path(part).is_reserved():
            raise PermissionError
        path /= part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if (stat.S_ISLNK(info.st_mode)
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise PermissionError
    # Resolve existing short-name aliases too, including those of private files.
    path = path.resolve()
    if (not path.is_relative_to(root) or path == PRIVATE_CONFIG
            or any(part.lower() == ".git" for part in path.relative_to(root).parts)):
        raise PermissionError
    return path


def mutation_path(root, raw):
    path = file_path(root, raw)
    if (path == root or PRIVATE_CONFIG.is_relative_to(path)
            or path.relative_to(root).parts[0].casefold() == ".trash"):
        raise PermissionError
    return path


def move_without_overwrite(source, target):
    if target.exists() or target.is_symlink():
        raise FileExistsError
    # On Windows rename also rejects an existing destination atomically.
    source.rename(target)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def authed(self):
        # Tailnet source-IP allowlist (e.g. Orion's muse device) or Bearer key.
        if self.client_address[0] in CFG.get("trusted_ips", []):
            return True
        return self.headers.get("Authorization") == f"Bearer {CFG['api_key']}"

    def mutate_file(self, action, root_name, root, params):
        fields = ("from", "to") if action == "move" else ("path",)
        if any(len(params.get(field, [])) != 1 or not params[field][0] for field in fields):
            raise ValueError
        raw = {field: params[field][0] for field in fields}
        now = datetime.now().astimezone()
        self.log_message("file_write %s", json.dumps(
            dict(time=now.isoformat(), action=action, root=root_name, **raw),
            ensure_ascii=False))
        with file_write_lock:
            paths = [mutation_path(root, raw[field]) for field in fields]
            source = paths[0]
            if action == "mkdir":
                source.mkdir(parents=True, exist_ok=True)
            else:
                if not source.exists():
                    raise FileNotFoundError
                if action == "move":
                    target = paths[1]
                    if target.exists():
                        raise FileExistsError
                    if source.is_dir() and target.is_relative_to(source):
                        return self.send_json(409, {"error": "cannot move a directory into itself"})
                    target.parent.mkdir(parents=True, exist_ok=True)
                    move_without_overwrite(source, target)
                else:
                    if source.is_dir() and any(source.iterdir()):
                        return self.send_json(409, {"error": "directory is not empty"})
                    relative = source.relative_to(root)
                    trash = Path(".trash") / now.date().isoformat() / relative
                    target = file_path(root, trash.as_posix())
                    target.parent.mkdir(parents=True, exist_ok=True)
                    counter = 0
                    while True:
                        try:
                            move_without_overwrite(source, target)
                            break
                        except FileExistsError:
                            counter += 1
                            stamp = now.strftime("%H%M%S%f")
                            dest = trash.with_name(f"{trash.stem}-{stamp}-{counter}{trash.suffix}")
                            target = file_path(root, dest.as_posix())
                    raw["trash_path"] = target.relative_to(root).as_posix()
        return self.send_json(200, {"ok": True, "root": root_name, **raw})

    def file_request(self, action):
        if not self.authed():
            return self.send_json(401, {"error": "unauthorized"})
        try:
            params = urllib.parse.parse_qs(self.path.partition("?")[2], keep_blank_values=True,
                                           errors="strict", max_num_fields=8)
            roots = params.get("root", ["repo"])
            if len(roots) != 1 or roots[0] not in FILE_ROOTS:
                return self.send_json(400, {"error": "expected one root: " + ", ".join(FILE_ROOTS)})
            root = FILE_ROOTS[roots[0]]
            if action in FILE_MUTATIONS:
                return self.mutate_file(action, roots[0], root, params)
            paths = params.get("path", [])
            if len(paths) != 1 or (not paths[0] and action != "list"):
                raise ValueError
            path = file_path(root, paths[0])
            if action == "list":
                rows = []
                for item in path.iterdir():
                    try:
                        info = file_path(root, item.relative_to(root).as_posix()).stat()
                    except (PermissionError, FileNotFoundError):
                        continue
                    rows.append({"name": item.name, "size": info.st_size, "mtime": info.st_mtime,
                                 "is_dir": stat.S_ISDIR(info.st_mode)})
                return self.send_json(200, sorted(rows, key=lambda row: row["name"].casefold()))
            if action == "upload":
                return self.upload_file(path)
            if not path.is_file():
                raise FileNotFoundError
            src = path.open("rb")
        except PermissionError:
            return self.send_json(403, {"error": "path denied"})
        except (FileExistsError, NotADirectoryError):
            if action in FILE_MUTATIONS:
                return self.send_json(409, {"error": "destination or parent path conflicts"})
            return self.send_json(404, {"error": "not found"})
        except FileNotFoundError:
            return self.send_json(404, {"error": "not found"})
        except (ValueError, IsADirectoryError):
            return self.send_json(400, {"error": "invalid path or request"})
        except OSError:
            return self.send_json(500, {"error": "file operation failed"})

        with src:
            size = os.fstat(src.fileno()).st_size
            if size > FILE_LIMIT:
                return self.send_json(413, {"error": "file too large"})
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(size))
            self.end_headers()
            while size:
                chunk = src.read(min(size, 1024 * 1024))
                if not chunk:
                    break
                self.wfile.write(chunk)
                size -= len(chunk)

    def upload_file(self, path):
        lengths = self.headers.get_all("Content-Length", [])
        if (self.headers.get("Transfer-Encoding") or len(lengths) != 1
                or not re.fullmatch(r"[0-9]{1,19}", lengths[0]) or path.is_dir()):
            raise ValueError
        size = int(lengths[0])
        if size > FILE_LIMIT:
            return self.send_json(413, {"error": "file too large"})
        path.parent.mkdir(parents=True, exist_ok=True)
        # Publish only complete uploads. Close before replacing on Windows.
        tmp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
        try:
            with tmp:
                remaining = size
                while remaining:
                    chunk = self.rfile.read(min(remaining, 1024 * 1024))
                    if not chunk:
                        raise ValueError
                    tmp.write(chunk)
                    remaining -= len(chunk)
            with file_write_lock:
                os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
        return self.send_json(200, {"ok": True, "size": size})

    def do_GET(self):
        route = self.path.partition("?")[0]
        if route in (FILE_API + "list", FILE_API + "download"):
            return self.file_request(route.rsplit("/", 1)[1])
        if self.path == "/healthz":
            return self.send_json(200, {"ok": True})
        if not self.authed():
            return self.send_json(401, {"error": "unauthorized"})
        routes = self.path.rstrip("/").rsplit("/", 1)
        if routes[0] in (VIDEO_TASKS, TTS_TASKS):
            route, task_id = routes
            with tasks_lock:
                task = tasks.get(task_id)
            if not task or (task["model"] == "qwen3-tts") != (route == TTS_TASKS):
                return self.send_json(404, {"error": "task not found"})
            out = {"id": task_id, "status": task["status"], "model": task["model"]}
            if out["status"] == "succeeded" and route == TTS_TASKS:
                out["content"] = {"audio_urls": [
                    f"/files/{task_id}/{index:02d}.wav" for index in range(1, len(task["segments"]) + 1)
                ]}
            elif out["status"] == "succeeded":
                out["content"] = {"video_url": f"/files/{task_id}.mp4"}
            if task.get("error"):
                out["error"] = task["error"]
            return self.send_json(200, out)
        audio_match = TTS_AUDIO.fullmatch(self.path)
        if audio_match:
            task_id, index = audio_match.groups()
            with tasks_lock:
                task = tasks.get(task_id)
                succeeded = task and task["status"] == "succeeded"
            audio = FILES_DIR / task_id / f"{index}.wav"
            if not succeeded or not audio.is_file():
                return self.send_json(404, {"error": "file not found"})
            data = audio.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.startswith("/files/") and self.path.endswith(".mp4"):
            f = FILES_DIR / Path(self.path).name
            if not f.exists():
                return self.send_json(404, {"error": "file not found"})
            data = f.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        return self.send_json(404, {"error": "not found"})

    def do_POST(self):
        route = self.path.partition("?")[0]
        if route in tuple(FILE_API + action for action in ("upload", *FILE_MUTATIONS)):
            return self.file_request(route.rsplit("/", 1)[1])
        if self.path not in (VIDEO_TASKS, TTS_TASKS):
            return self.send_json(404, {"error": "not found"})
        if not self.authed():
            return self.send_json(401, {"error": "unauthorized"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if self.path == TTS_TASKS and not 0 < length <= 32768:
                return self.send_json(400, {"error": "expected a JSON body of at most 32768 bytes"})
            req = json.loads(self.rfile.read(length).decode())
        except Exception:
            return self.send_json(400, {"error": "invalid json"})
        if self.path == TTS_TASKS:
            return self.submit_narration(req)
        model = req.get("model", "wan2.2-i2v")
        if model not in RESOLUTIONS:
            return self.send_json(400, {"error": f"unknown model {model}"})
        prompt, first, last = "", None, None
        for item in req.get("content", []):
            if item.get("type") == "text":
                prompt = item.get("text", "")
            elif item.get("type") == "image_url":
                url = item.get("image_url", {}).get("url", "")
                if item.get("role") == "last_frame":
                    last = url
                else:
                    first = url
        if not first:
            return self.send_json(400, {"error": "first_frame image required"})
        task_id = "task-" + uuid.uuid4().hex[:16]
        task = {
            "id": task_id, "model": model, "prompt": prompt,
            "first_frame": first, "last_frame": last,
            "duration": req.get("duration", 5), "ratio": req.get("ratio", "9:16"),
            "resolution": req.get("resolution", "480p"),
            "seed": req.get("seed"), "width": req.get("width"),
            "height": req.get("height"), "steps": req.get("steps"),
            "cfg": req.get("cfg"), "lora": req.get("lora", True), "audio": req.get("audio"),
            "status": "queued", "created_at": int(time.time()),
        }
        with tasks_lock:
            tasks[task_id] = task
        save_tasks()
        work_queue.put(task_id)
        return self.send_json(200, {"id": task_id, "status": "queued"})

    def submit_narration(self, req):
        if not CFG.get("tts"):
            return self.send_json(503, {"error": "narration is not configured"})
        segments = req.get("segments") if isinstance(req, dict) else None
        if (not isinstance(segments, list) or not 1 <= len(segments) <= TTS_MAX_SEGMENTS
                or any(not isinstance(text, str) or not 1 <= len(text.strip()) <= TTS_MAX_CHARS
                       for text in segments)):
            return self.send_json(400, {"error": "segments must contain 1–12 nonempty strings of at most 250 characters each"})
        task_id = "tts-" + uuid.uuid4().hex[:16]
        with tasks_lock:
            tasks[task_id] = {"id": task_id, "model": "qwen3-tts", "status": "queued",
                              "segments": [text.strip() for text in segments], "created_at": int(time.time())}
        save_tasks()
        work_queue.put(task_id)
        return self.send_json(200, {"id": task_id, "status": "queued"})


def main():
    load_tasks()
    save_tasks()
    threading.Thread(target=worker, daemon=True).start()
    server = ThreadingHTTPServer((CFG["bind_host"], int(CFG["port"])), Handler)
    print(f"listening on {CFG['bind_host']}:{CFG['port']}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
