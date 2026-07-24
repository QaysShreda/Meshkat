

import os
import re
import json
import time
import wave
import queue
import threading
import hashlib
import subprocess
import importlib
import ctypes
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    from seraj_dialogue import BusyState, Intent, SerajDialogueOrchestrator
    from seraj_dialogue.debug import (
        debug_print_dialogue_decision,
        debug_print_rag_source,
        debug_print_rag_routing,
        debug_print_retrieved_context,
        debug_print_runtime_sources,
    )
    DIALOGUE_OK = True
    DIALOGUE_IMPORT_ERROR = None
except Exception as exc:
    BusyState = None
    Intent = None
    SerajDialogueOrchestrator = None
    debug_print_dialogue_decision = None
    debug_print_rag_source = None
    debug_print_rag_routing = None
    debug_print_retrieved_context = None
    debug_print_runtime_sources = None
    DIALOGUE_OK = False
    DIALOGUE_IMPORT_ERROR = exc

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
VENDORED_PORTAUDIO_DIR = SCRIPT_DIR / "vendor" / "portaudio" / "usr" / "lib" / "aarch64-linux-gnu"
VENDORED_PORTAUDIO_LIB = VENDORED_PORTAUDIO_DIR / "libportaudio.so.2"
if VENDORED_PORTAUDIO_DIR.exists():
    existing_ld_path = os.environ.get("LD_LIBRARY_PATH", "")
    os.environ["LD_LIBRARY_PATH"] = (
        f"{VENDORED_PORTAUDIO_DIR}{':' + existing_ld_path if existing_ld_path else ''}"
    )
if VENDORED_PORTAUDIO_LIB.exists():
    try:
        ctypes.CDLL(str(VENDORED_PORTAUDIO_LIB), mode=ctypes.RTLD_GLOBAL)
    except Exception:
        pass

import numpy as np
try:
    import sounddevice as sd
    SD_OK = True
except Exception:
    sd = None
    SD_OK = False
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

# --- PIL / ImageTk safe import ---
try:
    from PIL import Image, ImageTk
    PIL_TK_OK = True
except Exception:
    from PIL import Image
    ImageTk = None
    PIL_TK_OK = False

# --- Face tracking ---
try:
    import cv2
    CV2_OK = True
except Exception:
    cv2 = None
    CV2_OK = False

try:
    from picamera2 import Picamera2
    PICAM_OK = True
except Exception:
    Picamera2 = None
    PICAM_OK = False

try:
    from adafruit_servokit import ServoKit
    SERVO_KIT_OK = True
except Exception:
    ServoKit = None
    SERVO_KIT_OK = False

# --- OpenAI ---
try:
    from openai import OpenAI
    from openai import OpenAIError, AuthenticationError, RateLimitError
    OPENAI_OK = True
except Exception:
    OpenAI = None
    OpenAIError = Exception
    AuthenticationError = Exception
    RateLimitError = Exception
    OPENAI_OK = False

# --- LED (gpiozero) ---
try:
    from gpiozero import LED
    LED_OK = True
except Exception:
    LED = None
    LED_OK = False

# --- Distance sensor (optional) ---
DISTANCE_OK = False
try:
    import board
    import busio
    import adafruit_vl53l1x
    DISTANCE_OK = True
except Exception:
    DISTANCE_OK = False


# =========================
# Arabic shaping for Tkinter on Linux (optional)
# =========================
try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def shape_ar(text: str) -> str:
        if not text:
            return text
        return get_display(arabic_reshaper.reshape(text))
except Exception:
    def shape_ar(text: str) -> str:
        return text

def show_text_for_tk(s: str) -> str:
    return shape_ar(s or "")


def first_existing_path(*paths: Path) -> Path:
    for path in paths:
        if path.exists():
            return path
    return paths[0]


# =========================
# CONFIG: Voice/RAG
# =========================
KNOWLEDGE_DIR = SCRIPT_DIR / "knowledge_base"
ARTIFACTS_MD_PATH = KNOWLEDGE_DIR / "artifacts.md"
MUSEUM_MD_PATH = KNOWLEDGE_DIR / "museum.md"
API_KEY_TXT = BASE_DIR / "api_key.txt"
API_KEY_FALLBACK_TXT = SCRIPT_DIR / "api_key.txt"

EMBED_MODEL = "text-embedding-3-small"
STT_MODEL = "gpt-4o-mini-transcribe"
CHAT_MODEL = "gpt-4o-mini"
TTS_MODEL = "gpt-4o-mini-tts"
VOICE = "marin"

SAMPLE_RATE = 16000
CHANNELS = 1
TOP_K = 4

TEMP_IN_WAV = str(SCRIPT_DIR / "visitor.wav")
TEMP_OUT_WAV = str(SCRIPT_DIR / "reply.wav")

UI = {
    "title": "Seraj Museum Guide",
    "header": "سِراج | Seraj Museum Guide",
    "notice": "Notice: Voice output is AI-generated.",
    "kb_not_loaded": "Knowledge base: not loaded yet",
    "ready": "Ready ✅",

    "start": "🎤 Start Recording",
    "stop":  "⏹ Stop + Answer",
    "clear": "🧹 Clear",

    "left_label": "Transcript (Visitor)",
    "right_label": "Answer (Receptionist)",

    "text_test": "Text test (no audio):",
    "answer_btn": "Answer",

    "kb_loading": "Knowledge base: loading...",
    "kb_ready": "Knowledge base: ready ✅",
    "kb_failed": "Knowledge base: failed ❌",

    "warn_not_ready_title": "Not ready",
    "warn_not_ready_msg": "Knowledge base is not ready yet. Please wait.",

    "rec_msg": "Recording... speak then press (Stop + Answer).",
    "processing": "Processing audio...",
    "transcribing": "Transcribing...",
    "answering": "Searching KB + answering...",
    "speaking": "Speaking...",

    "no_audio": "No audio captured. Try again.",
    "short_audio": "Audio too short. Speak longer.",
    "no_transcript": "Could not understand speech.",
    "no_answer": "No answer.",

    "dir_missing_key": "API key not found. Put api_key.txt or set OPENAI_API_KEY.",
}


# =========================
# CONFIG: Vision
# =========================
FRAME_W, FRAME_H = 640, 480
SCALE_FACTOR = 1.2
MIN_NEIGHBORS = 5
MIN_SIZE = (60, 60)
PAD_RATIO = 0.10

# "Eye center" approximation inside face box
EYE_Y_RATIO = 0.38

# Vertical target (NOT image middle). Higher = smaller ratio.
VERT_TARGET_Y_RATIO = 0.25


# =========================
# CONFIG: PCA9685 / Servos
# =========================
PULSE_MIN = 500
PULSE_MAX = 2500

# HEAD pan (secondary)
HEAD_SERVO_CH = 0
HEAD_CENTER = 90
HEAD_MIN = 20
HEAD_MAX = 160

# EYES pan (primary)
EYES_SERVO_CH = 2
EYES_CENTER = 90
EYES_MIN = 70
EYES_MAX = 110

# EYES tilt (up/down)
EYES_TILT_SERVO_CH = 3
EYES_TILT_CENTER = 90
EYES_TILT_MIN = 70
EYES_TILT_MAX = 110

# MOUTH
MOUTH_SERVO_CH = 1
MOUTH_MIN_ANGLE = 30
MOUTH_MAX_ANGLE = 70
MOUTH_NEUTRAL = int((MOUTH_MIN_ANGLE + MOUTH_MAX_ANGLE) / 2)

MOUTH_STEP = 3
MOUTH_MOVE_DELAY = 0.006
MOUTH_PAUSE_MIN = 0.03
MOUTH_PAUSE_MAX = 0.12
MOUTH_EXTRA_TICK_PROB = 0.35


# =========================
# SMART CONTROL: Eyes-first then Head
# =========================
DEADZONE_PX = 16
SERVO_UPDATE_HZ = 30

# Eyes PAN control
EYES_GAIN = 0.05
EYES_MAX_STEP_DEG = 4.0

# Eyes TILT control
EYES_TILT_GAIN = 0.045
EYES_TILT_MAX_STEP_DEG = 3.0

# Head control (smoother)
HEAD_GAIN = 0.020
HEAD_MAX_STEP_DEG = 1.2
HEAD_DX_EMA_ALPHA = 0.18

# When eyes are near edge and face still off center -> allow head shift
EYES_EDGE_MARGIN_DEG = 10.0
HEAD_SHIFT_PX = 15
EYES_RECENTER_RATE_DEG = 3

# No face: return all to center
CENTER_RETURN_HZ = 18
CENTER_HEAD_MAX_STEP_DEG = 1.2
CENTER_EYES_MAX_STEP_DEG = 2.0
CENTER_EYES_TILT_MAX_STEP_DEG = 2.0

# Age/Gender throttle
AGE_GENDER_EVERY = 0.8


# =========================
# DISTANCE SENSOR CONFIG
# =========================
DISTANCE_SENSOR_ENABLED = True
DISTANCE_ADDR = 0x29
DISTANCE_POLL_HZ = 12

# Auto record by distance (hysteresis)
AUTO_DISTANCE_RECORD = True
AUTO_START_CM = 20.0
AUTO_STOP_CM = 25.0
AUTO_COOLDOWN_SEC = 1.0

# If distance becomes invalid while recording -> force stop after timeout
NA_STOP_TIMEOUT_S = 0.7

# =========================
# LED CONFIG
# =========================
LED_PIN = 16  # GPIO16 (Pin 36)  <-- change if you want


# =========================
# Paths (models folder)
# =========================
MODELS_DIR = BASE_DIR / "models"
SCRIPT_MODELS_DIR = SCRIPT_DIR / "models"

AGE_PROTO = str(first_existing_path(MODELS_DIR / "deploy_age.prototxt", SCRIPT_MODELS_DIR / "deploy_age.prototxt"))
AGE_MODEL = str(first_existing_path(MODELS_DIR / "age_net.caffemodel", SCRIPT_MODELS_DIR / "age_net.caffemodel"))
GENDER_PROTO = str(first_existing_path(MODELS_DIR / "deploy_gender.prototxt", SCRIPT_MODELS_DIR / "deploy_gender.prototxt"))
GENDER_MODEL = str(first_existing_path(MODELS_DIR / "gender_net.caffemodel", SCRIPT_MODELS_DIR / "gender_net.caffemodel"))
FACE_CASCADE_PATH = str(first_existing_path(
    MODELS_DIR / "haarcascade_frontalface_alt.xml",
    SCRIPT_MODELS_DIR / "haarcascade_frontalface_alt.xml",
    SCRIPT_DIR / "haarcascade_frontalface_alt.xml",
    SCRIPT_DIR / "haarcascade_frontalface_default.xml",
))


# =========================
# Shared state between UI and head thread
# =========================
@dataclass
class HeadState:
    running: bool = True
    tracking_enabled: bool = True
    force_center: bool = False

    last_label: str = "..."
    last_dx: int = 0
    last_dy: int = 0
    face_seen: bool = False

    head_angle: float = float(HEAD_CENTER)
    eyes_angle: float = float(EYES_CENTER)
    eyes_tilt_angle: float = float(EYES_TILT_CENTER)

    # Distance
    distance_cm: float | None = None
    distance_raw: float | None = None
    distance_valid: bool = False

    last_frame_bgr: np.ndarray | None = None


# =========================
# AUDIO HELPERS
# =========================
def write_wav_int16(path: str, audio_float32: np.ndarray, sample_rate: int):
    audio_clipped = np.clip(audio_float32, -1.0, 1.0)
    audio_int16 = (audio_clipped * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_int16.tobytes())

def read_wav_to_float32(path: str):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        frames = wf.readframes(wf.getnframes())
        audio_int16 = np.frombuffer(frames, dtype=np.int16)
        audio_f32 = audio_int16.astype(np.float32) / 32767.0
        return audio_f32, sr

def save_binary_response(resp, out_path: str):
    if hasattr(resp, "write_to_file"):
        resp.write_to_file(out_path)
        return
    data = None
    for attr in ("content", "data", "bytes"):
        if hasattr(resp, attr):
            data = getattr(resp, attr)
            break
    if data is None and hasattr(resp, "read"):
        data = resp.read()
    if data is None:
        raise RuntimeError("TTS response has no writable content.")
    if isinstance(data, str):
        data = data.encode("utf-8")
    with open(out_path, "wb") as f:
        f.write(data)

def play_wav(path: str):
    if SD_OK and sd is not None:
        try:
            audio_out, sr = read_wav_to_float32(path)
            sd.play(audio_out, sr)
            sd.wait()
            return
        except Exception:
            pass
    subprocess.run(["aplay", "-q", path], check=False)


# =========================
# RAG HELPERS
# =========================
def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def split_markdown_to_chunks(md_text: str) -> list[str]:
    parts = re.split(r"\n(?=(?:#{1,3})\s)", md_text)
    chunks = []
    for p in parts:
        p = p.strip()
        if len(p) >= 80:
            chunks.append(p)
    return chunks

def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    denom = (np.linalg.norm(a) * np.linalg.norm(b)) + 1e-12
    return float(np.dot(a, b) / denom)

def get_embeddings(client: Any, texts: list[str]) -> np.ndarray:
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    vecs = [np.array(item.embedding, dtype=np.float32) for item in resp.data]
    return np.vstack(vecs)

def cache_path_for(md_path: Path) -> Path:
    return md_path.with_suffix(".embeddings_cache.json")


def load_or_build_index(client: Any, md_path: Path):
    md_path = Path(md_path).resolve()
    cache_path = cache_path_for(md_path)
    if not md_path.exists():
        raise FileNotFoundError(str(md_path))

    md_text = md_path.read_text(encoding="utf-8")
    chunks = split_markdown_to_chunks(md_text)
    md_hash = file_sha256(md_path)

    if cache_path.exists():
        try:
            raw = cache_path.read_text(encoding="utf-8").strip()
            if raw:
                cache = json.loads(raw)
                if (
                    cache.get("md_hash") == md_hash
                    and cache.get("embed_model") == EMBED_MODEL
                    and cache.get("source_path") == str(md_path)
                ):
                    embeddings = np.array(cache["embeddings"], dtype=np.float32)
                    cached_chunks = cache["chunks"]
                    return cached_chunks, embeddings
        except Exception:
            pass

    embeddings = get_embeddings(client, chunks)
    cache = {
        "source_path": str(md_path),
        "md_hash": md_hash,
        "embed_model": EMBED_MODEL,
        "chunks": chunks,
        "embeddings": embeddings.tolist(),
    }
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    return chunks, embeddings

def retrieve_context(question: str, chunks: list[str], embeddings: np.ndarray, q_vec: np.ndarray, top_k: int = TOP_K):
    return [
        item["text"]
        for item in retrieve_context_with_metadata(
            question, chunks, embeddings, q_vec, source_path=None, top_k=top_k
        )
    ]


def retrieve_context_with_metadata(
    question: str,
    chunks: list[str],
    embeddings: np.ndarray,
    q_vec: np.ndarray,
    source_path: Path | None,
    top_k: int = TOP_K,
):
    sims = [cosine_sim(q_vec, embeddings[i]) for i in range(len(chunks))]
    best_idx = np.argsort(sims)[::-1][:top_k]
    source_name = Path(source_path).name if source_path else "unknown"
    results = []
    for index in best_idx:
        chunk = chunks[int(index)]
        heading_match = re.search(r"(?m)^#{1,3}\s+(.+?)\s*$", chunk)
        results.append({
            "text": chunk,
            "score": sims[int(index)],
            "source": source_name,
            "heading": heading_match.group(1) if heading_match else "(no heading)",
        })
    return results


def cache_matches_source(source_path: Path) -> tuple[Path, bool]:
    source = Path(source_path).resolve()
    cache_path = cache_path_for(source)
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
        matches = (
            cache.get("source_path") == str(source)
            and cache.get("md_hash") == file_sha256(source)
            and cache.get("embed_model") == EMBED_MODEL
        )
        return cache_path, bool(matches)
    except Exception:
        return cache_path, False

def build_answer(
    client: Any,
    question: str,
    chunks: list[str],
    embeddings: np.ndarray,
    profile_summary: dict[str, Any] | None = None,
    source_path: Path | None = None,
    dialogue_result=None,
) -> str:
    q_vec = get_embeddings(client, [question])[0]
    retrieved = retrieve_context_with_metadata(
        question, chunks, embeddings, q_vec, source_path, TOP_K
    )
    top_chunks = [item["text"] for item in retrieved]
    if source_path is not None and dialogue_result is not None:
        actual_source = Path(source_path).resolve()
        cache_path, cache_hash_matches = cache_matches_source(actual_source)
        debug_print_rag_source(
            requested_source=Path(dialogue_result.target_file),
            actual_source=actual_source,
            cache_source=str(cache_path),
            cache_hash_matches_source=cache_hash_matches,
            retrieved_chunks=retrieved,
        )
        debug_print_retrieved_context(retrieved)
        expected_name = (
            "museum.md"
            if dialogue_result.intent in (Intent.SERAJ_IDENTITY, Intent.MUSEUM_GENERAL)
            else "artifacts.md"
            if dialogue_result.intent == Intent.ARTIFACT
            else None
        )
        if expected_name and actual_source.name != expected_name:
            return f"RAG SOURCE MISMATCH: expected {expected_name}, loaded {actual_source.name}"
        if (
            dialogue_result.intent == Intent.MUSEUM_GENERAL
            and dialogue_result.resolved_detail == "museum_sections"
            and not any(
                any(term in item["text"] for term in ("أقسام", "اقسام", "المجموعات", "collection.", "museum.sections"))
                for item in retrieved
            )
        ):
            return "MUSEUM SECTIONS RETRIEVAL FAILED"
    context_block = "\n\n---\n\n".join(top_chunks)

    system_rules = (
        "You are Seraj, the intelligent guide for Birzeit University Museum.\n"
        "Task: answer the visitor based ONLY on the provided context.\n"
        "Rules:\n"
        "- Use only the context.\n"
        "- Do not invent.\n"
        "- If missing, say: (المعلومات غير موجودة في الدليل).\n"
        "- If unclear, ask one follow-up question.\n"
        "- Keep answers short and clear.\n"
    )

    prompt = (
        f"{system_rules}\n"
        f"CONTEXT:\n{context_block}\n\n"
        f"VISITOR PREFERENCES: {json.dumps(profile_summary or {}, ensure_ascii=False)}\n"
        f"VISITOR QUESTION: {question}\n"
        f"ANSWER:"
    )

    resp = client.responses.create(model=CHAT_MODEL, input=prompt)
    return (resp.output_text or "").strip()


# =========================
# Robot Head Tracker Thread (Eyes First + Distance)
# =========================
class RobotHeadTracker:
    def __init__(self, state: HeadState, state_lock: threading.Lock):
        self.state = state
        self.lock = state_lock

        if not CV2_OK or not hasattr(cv2, "CascadeClassifier"):
            cv2_version = getattr(cv2, "__version__", "unknown") if cv2 is not None else "not installed"
            raise RuntimeError(
                "OpenCV face detection is unavailable. "
                f"Installed cv2 version: {cv2_version}. "
                "Install a stable OpenCV 4.x package, for example: "
                "/usr/bin/python -m pip install --user 'opencv-python<5'"
            )
        self.face_cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)
        if self.face_cascade.empty():
            raise RuntimeError(f"Failed to load cascade: {FACE_CASCADE_PATH}")

        self.age_gender_enabled = all(Path(path).exists() for path in (AGE_PROTO, AGE_MODEL, GENDER_PROTO, GENDER_MODEL))
        if self.age_gender_enabled:
            self.age_net = cv2.dnn.readNetFromCaffe(AGE_PROTO, AGE_MODEL)
            self.gender_net = cv2.dnn.readNetFromCaffe(GENDER_PROTO, GENDER_MODEL)
        else:
            self.age_net = None
            self.gender_net = None
        self.AGE_BUCKETS = ['(0-2)','(4-6)','(8-12)','(15-20)','(25-32)','(38-43)','(48-53)','(60-100)']
        self.GENDER_LIST = ['Male','Female']
        self.MEAN = (78.4263377603, 87.7689143744, 114.895847746)

        self.kit = ServoKit(channels=16)

        # Head
        self.kit.servo[HEAD_SERVO_CH].set_pulse_width_range(PULSE_MIN, PULSE_MAX)
        self.head_angle = float(HEAD_CENTER)
        self.kit.servo[HEAD_SERVO_CH].angle = self.head_angle

        # Eyes PAN
        self.kit.servo[EYES_SERVO_CH].set_pulse_width_range(PULSE_MIN, PULSE_MAX)
        self.eyes_angle = float(EYES_CENTER)
        self.kit.servo[EYES_SERVO_CH].angle = self.eyes_angle

        # Eyes TILT
        self.kit.servo[EYES_TILT_SERVO_CH].set_pulse_width_range(PULSE_MIN, PULSE_MAX)
        self.eyes_tilt_angle = float(EYES_TILT_CENTER)
        self.kit.servo[EYES_TILT_SERVO_CH].angle = self.eyes_tilt_angle

        # Mouth neutral
        self.kit.servo[MOUTH_SERVO_CH].set_pulse_width_range(PULSE_MIN, PULSE_MAX)
        self.kit.servo[MOUTH_SERVO_CH].angle = float(MOUTH_NEUTRAL)

        # Camera
        self.picam2 = Picamera2()
        self.picam2.configure(self.picam2.create_preview_configuration(
            main={"size": (FRAME_W, FRAME_H), "format": "RGB888"}
        ))
        self.picam2.start()
        time.sleep(0.4)

        self.img_cx = FRAME_W // 2
        self.img_cy = FRAME_H // 2

        # Fixed vertical target line
        self.vert_target_y = int(FRAME_H * VERT_TARGET_Y_RATIO)

        self.last_servo_update = 0.0
        self.servo_period = 1.0 / SERVO_UPDATE_HZ

        self.last_center_update = 0.0
        self.center_period = 1.0 / CENTER_RETURN_HZ

        self.last_age_gender_time = 0.0
        self.last_label = "..."

        # Head smoothing state
        self.head_dx_ema = 0.0

        # Distance sensor init
        self.distance_enabled = bool(DISTANCE_SENSOR_ENABLED and DISTANCE_OK)
        self._dist_last_poll = 0.0
        self._dist_period = 1.0 / max(1, int(DISTANCE_POLL_HZ))
        self._i2c = None
        self._vl = None
        if self.distance_enabled:
            try:
                self._i2c = busio.I2C(board.SCL, board.SDA)
                self._vl = adafruit_vl53l1x.VL53L1X(self._i2c, address=DISTANCE_ADDR)
                self._vl.start_ranging()
                time.sleep(0.05)
            except Exception:
                self.distance_enabled = False
                self._vl = None

    def stop(self):
        try:
            if self._vl is not None:
                try:
                    self._vl.stop_ranging()
                except Exception:
                    pass
        except Exception:
            pass
        try:
            self.picam2.stop()
        except Exception:
            pass

    @staticmethod
    def clamp(v, lo, hi):
        return lo if v < lo else hi if v > hi else v

    @staticmethod
    def biggest_face(faces):
        if len(faces) == 0:
            return None
        return max(faces, key=lambda f: f[2] * f[3])

    @staticmethod
    def expand_box(x, y, w, h, img_w, img_h, pad_ratio=0.10):
        pad = int(pad_ratio * w)
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(img_w, x + w + pad)
        y2 = min(img_h, y + h + pad)
        return x1, y1, x2, y2

    def predict_age_gender(self, face_bgr: np.ndarray):
        if not self.age_gender_enabled:
            return "Face", ""
        blob = cv2.dnn.blobFromImage(face_bgr, 1.0, (227, 227), self.MEAN, swapRB=False)
        self.gender_net.setInput(blob)
        gender = self.GENDER_LIST[int(self.gender_net.forward()[0].argmax())]
        self.age_net.setInput(blob)
        age = self.AGE_BUCKETS[int(self.age_net.forward()[0].argmax())]
        return gender, age

    def _move_angle_towards(self, current: float, target: float, lo: float, hi: float, max_step: float) -> float:
        target = self.clamp(target, lo, hi)
        diff = target - current
        if abs(diff) < 0.01:
            return current
        step = self.clamp(diff, -max_step, max_step)
        return self.clamp(current + step, lo, hi)

    def _eyes_pan_at_edge(self) -> bool:
        return (self.eyes_angle <= (EYES_MIN + EYES_EDGE_MARGIN_DEG)) or (self.eyes_angle >= (EYES_MAX - EYES_EDGE_MARGIN_DEG))

    def _read_distance_cm(self):
        """Read raw distance from sensor and convert to cm ONCE."""
        if not self.distance_enabled or self._vl is None:
            return None, None, False
        try:
            raw = self._vl.distance  # mm (often) or None
            if raw is None:
                return None, None, False
            d_cm = float(raw) / 10.0  # mm -> cm
            if d_cm <= 0.0:
                return float(raw), None, False
            return float(raw), float(d_cm), True
        except Exception:
            return None, None, False

    def run(self):
        try:
            while True:
                with self.lock:
                    if not self.state.running:
                        break
                    tracking_enabled = self.state.tracking_enabled
                    force_center = self.state.force_center
                    self.state.force_center = False

                now = time.time()

                # ---- Distance poll ----
                if (now - self._dist_last_poll) >= self._dist_period:
                    self._dist_last_poll = now
                    raw, d_cm, ok = self._read_distance_cm()
                    with self.lock:
                        self.state.distance_raw = raw
                        self.state.distance_cm = d_cm
                        self.state.distance_valid = bool(ok)

                frame_rgb = self.picam2.capture_array()
                frame_bgr = frame_rgb

                gray = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2GRAY)
                faces = self.face_cascade.detectMultiScale(
                    gray, scaleFactor=SCALE_FACTOR, minNeighbors=MIN_NEIGHBORS, minSize=MIN_SIZE
                )
                bf = self.biggest_face(faces)
                face_seen = bf is not None

                dx = 0
                dy = 0
                label = self.last_label
                did_head_shift = False

                if force_center:
                    if (now - self.last_center_update) >= self.center_period:
                        self.last_center_update = now
                        self.head_angle = self._move_angle_towards(self.head_angle, HEAD_CENTER, HEAD_MIN, HEAD_MAX, CENTER_HEAD_MAX_STEP_DEG)
                        self.eyes_angle = self._move_angle_towards(self.eyes_angle, EYES_CENTER, EYES_MIN, EYES_MAX, CENTER_EYES_MAX_STEP_DEG)
                        self.eyes_tilt_angle = self._move_angle_towards(self.eyes_tilt_angle, EYES_TILT_CENTER, EYES_TILT_MIN, EYES_TILT_MAX, CENTER_EYES_TILT_MAX_STEP_DEG)
                        self.kit.servo[HEAD_SERVO_CH].angle = self.head_angle
                        self.kit.servo[EYES_SERVO_CH].angle = self.eyes_angle
                        self.kit.servo[EYES_TILT_SERVO_CH].angle = self.eyes_tilt_angle

                elif face_seen and tracking_enabled:
                    x, y, w, h = bf
                    x1, y1, x2, y2 = self.expand_box(x, y, w, h, FRAME_W, FRAME_H, PAD_RATIO)

                    eye_cx = int(x + w * 0.50)
                    eye_cy = int(y + h * EYE_Y_RATIO)

                    dx = int(eye_cx - self.img_cx)
                    dy = int(eye_cy - self.vert_target_y)

                    # Smooth dx for head
                    self.head_dx_ema = (1.0 - HEAD_DX_EMA_ALPHA) * self.head_dx_ema + HEAD_DX_EMA_ALPHA * float(dx)
                    head_dx = int(self.head_dx_ema)

                    if (now - self.last_servo_update) >= self.servo_period:
                        self.last_servo_update = now

                        # EYES PAN
                        if abs(dx) > DEADZONE_PX:
                            eyes_target = self.eyes_angle + (dx * EYES_GAIN)
                            self.eyes_angle = self._move_angle_towards(self.eyes_angle, eyes_target, EYES_MIN, EYES_MAX, EYES_MAX_STEP_DEG)
                            self.kit.servo[EYES_SERVO_CH].angle = self.eyes_angle

                            if self._eyes_pan_at_edge() and abs(head_dx) >= HEAD_SHIFT_PX:
                                head_target = self.head_angle + (head_dx * HEAD_GAIN)
                                self.head_angle = self._move_angle_towards(self.head_angle, head_target, HEAD_MIN, HEAD_MAX, HEAD_MAX_STEP_DEG)
                                self.kit.servo[HEAD_SERVO_CH].angle = self.head_angle
                                did_head_shift = True

                            if did_head_shift:
                                self.eyes_angle = self._move_angle_towards(self.eyes_angle, EYES_CENTER, EYES_MIN, EYES_MAX, EYES_RECENTER_RATE_DEG)
                                self.kit.servo[EYES_SERVO_CH].angle = self.eyes_angle

                        # EYES TILT
                        if abs(dy) > DEADZONE_PX:
                            tilt_target = self.eyes_tilt_angle + (dy * EYES_TILT_GAIN)
                            self.eyes_tilt_angle = self._move_angle_towards(self.eyes_tilt_angle, tilt_target, EYES_TILT_MIN, EYES_TILT_MAX, EYES_TILT_MAX_STEP_DEG)
                            self.kit.servo[EYES_TILT_SERVO_CH].angle = self.eyes_tilt_angle

                    # Age/Gender throttle
                    if (now - self.last_age_gender_time) >= AGE_GENDER_EVERY:
                        self.last_age_gender_time = now
                        face_crop_rgb = frame_rgb[y1:y2, x1:x2]
                        if face_crop_rgb.size != 0:
                            face_crop_bgr = cv2.cvtColor(face_crop_rgb, cv2.COLOR_RGB2BGR)
                            g, a = self.predict_age_gender(face_crop_bgr)
                            label = f"{g}, {a}" if a else g
                            self.last_label = label

                    # Draw overlays
                    cv2.rectangle(frame_bgr, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.circle(frame_bgr, (self.img_cx, self.img_cy), 5, (255, 0, 0), -1)
                    cv2.circle(frame_bgr, (eye_cx, eye_cy), 5, (0, 255, 0), -1)
                    cv2.line(frame_bgr, (0, self.vert_target_y), (FRAME_W, self.vert_target_y), (255, 255, 0), 2)
                    cv2.putText(frame_bgr, label, (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                else:
                    if (now - self.last_center_update) >= self.center_period:
                        self.last_center_update = now
                        self.head_angle = self._move_angle_towards(self.head_angle, HEAD_CENTER, HEAD_MIN, HEAD_MAX, CENTER_HEAD_MAX_STEP_DEG)
                        self.eyes_angle = self._move_angle_towards(self.eyes_angle, EYES_CENTER, EYES_MIN, EYES_MAX, CENTER_EYES_MAX_STEP_DEG)
                        self.eyes_tilt_angle = self._move_angle_towards(self.eyes_tilt_angle, EYES_TILT_CENTER, EYES_TILT_MIN, EYES_TILT_MAX, CENTER_EYES_TILT_MAX_STEP_DEG)
                        self.kit.servo[HEAD_SERVO_CH].angle = self.head_angle
                        self.kit.servo[EYES_SERVO_CH].angle = self.eyes_angle
                        self.kit.servo[EYES_TILT_SERVO_CH].angle = self.eyes_tilt_angle

                # Debug overlay (includes distance)
                with self.lock:
                    dcm = self.state.distance_cm
                    dok = self.state.distance_valid
                dtxt = f"{dcm:.1f}cm" if (dok and dcm is not None) else "N/A"

                cv2.putText(
                    frame_bgr,
                    f"dx={dx} dy={dy}  EYES={self.eyes_angle:.1f}  TILT={self.eyes_tilt_angle:.1f}  HEAD={self.head_angle:.1f}  DIST={dtxt}",
                    (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    2
                )

                with self.lock:
                    self.state.face_seen = face_seen
                    self.state.last_dx = dx
                    self.state.last_dy = dy
                    self.state.last_label = label
                    self.state.head_angle = float(self.head_angle)
                    self.state.eyes_angle = float(self.eyes_angle)
                    self.state.eyes_tilt_angle = float(self.eyes_tilt_angle)
                    self.state.last_frame_bgr = frame_bgr

        finally:
            self.stop()


# =========================
# Tkinter App
# =========================
class SerajMuseumGuideApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(show_text_for_tk(UI["title"]))

        self.uiq = queue.Queue()
        self._poll_ui_queue()

        api_key = self._load_api_key()
        self.client = OpenAI(api_key=api_key)

        self.chunks = None
        self.embeddings = None
        self._kb_indexes = {}
        self._kb_index_lock = threading.Lock()

        self.dialogue = None
        self.active_session_id = None
        if DIALOGUE_OK:
            try:
                self.dialogue = SerajDialogueOrchestrator(SCRIPT_DIR)
                debug_print_runtime_sources(self.dialogue)
            except Exception as exc:
                print(f"Seraj dialogue initialization failed: {exc}")
        elif DIALOGUE_IMPORT_ERROR is not None:
            print(f"Seraj dialogue import failed: {DIALOGUE_IMPORT_ERROR}")

        self.recording = False
        self.frames = []
        self.stream = None
        self.record_sample_rate = SAMPLE_RATE
        self.stream_lock = threading.Lock()

        self.status = tk.StringVar(value=show_text_for_tk(UI["ready"]))
        self.kb_status = tk.StringVar(value=show_text_for_tk(UI["kb_not_loaded"]))

        # LED init (no flag)
        self.led = None
        if LED_OK:
            try:
                self.led = LED(LED_PIN)
                self.led.off()
            except Exception:
                self.led = None

        # Auto distance record state
        self.auto_enabled = bool(AUTO_DISTANCE_RECORD)
        self._auto_last_action_ts = 0.0
        self._auto_busy = False  # prevents double stop calls while worker runs

        # Fix stuck when N/A
        self._last_valid_dist_ts = 0.0
        self._na_stop_timeout_s = float(NA_STOP_TIMEOUT_S)

        # Head shared state + thread
        self.head_state = HeadState()
        self.head_lock = threading.Lock()

        self.head = RobotHeadTracker(self.head_state, self.head_lock)
        self.head_thread = threading.Thread(target=self.head.run, daemon=True)
        self.head_thread.start()

        # Mouth thread controls
        self._mouth_running = False
        self._mouth_thread = None

        self._build_ui()
        threading.Thread(target=self._load_kb_worker, daemon=True).start()

        self._tk_image = None
        self._update_video_panel()
        self._poll_dialogue_inactivity()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- LED helper ----------
    def _set_led(self, on: bool):
        if self.led is None:
            return
        try:
            if on:
                self.led.on()
            else:
                self.led.off()
        except Exception:
            pass

    # ---------- UI queue helpers ----------
    def ui(self, fn, *args, **kwargs):
        self.uiq.put((fn, args, kwargs))

    def _poll_ui_queue(self):
        try:
            while True:
                fn, args, kwargs = self.uiq.get_nowait()
                fn(*args, **kwargs)
        except queue.Empty:
            pass
        self.root.after(40, self._poll_ui_queue)

    def _poll_dialogue_inactivity(self):
        if self.dialogue is not None and self.active_session_id:
            try:
                action = self.dialogue.check_inactivity(self.active_session_id)
                if action and action.action == "WARN_INACTIVITY":
                    self._insert_text(self.txt_answer, action.message or "")
                elif action and action.action == "END_SESSION":
                    self.active_session_id = None
                    self.set_status(UI["ready"])
            except KeyError:
                self.active_session_id = None
            except Exception as exc:
                print(f"Seraj dialogue inactivity check failed: {exc}")
        self.root.after(1000, self._poll_dialogue_inactivity)

    def set_status(self, msg: str):
        self.ui(self.status.set, show_text_for_tk(msg))

    def set_kb_status(self, msg: str):
        self.ui(self.kb_status.set, show_text_for_tk(msg))

    def show_error(self, title: str, msg: str):
        self.ui(messagebox.showerror, show_text_for_tk(title), show_text_for_tk(msg))

    def show_warning(self, title: str, msg: str):
        self.ui(messagebox.showwarning, show_text_for_tk(title), show_text_for_tk(msg))

    # ---------- Distance auto logic ----------
    def _distance_auto_record_logic(self, d_cm: float | None, valid: bool):
        """
        Auto start/stop recording based on distance with hysteresis:
          - Start when < AUTO_START_CM
          - Stop when > AUTO_STOP_CM
        """
        if not self.auto_enabled:
            return
        if not valid or d_cm is None:
            return

        now = time.time()
        if (now - self._auto_last_action_ts) < AUTO_COOLDOWN_SEC:
            return

        kb_ready = (self.chunks is not None and self.embeddings is not None)

        # START when close
        if (not self.recording) and kb_ready and (d_cm < AUTO_START_CM):
            self._auto_last_action_ts = now
            try:
                self.start_recording()
            except Exception:
                pass
            return

        # STOP when far
        if self.recording and (d_cm > AUTO_STOP_CM) and (not self._auto_busy):
            self._auto_last_action_ts = now
            self._auto_busy = True
            try:
                self.stop_and_answer()
            except Exception:
                self._auto_busy = False
            return

    # ---------- Close ----------
    def on_close(self):
        if self.dialogue is not None and self.active_session_id:
            try:
                self.dialogue.end_session(self.active_session_id, "application_shutdown")
            except Exception as exc:
                print(f"Seraj dialogue shutdown warning: {exc}")
            self.active_session_id = None
        self.stop_mouth()
        self._set_led(False)
        try:
            if self.led:
                self.led.close()
        except Exception:
            pass

        with self.head_lock:
            self.head_state.running = False
        self.root.after(200, self.root.destroy)

    # ---------- UI build ----------
    def _build_ui(self):
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="both", expand=True)

        ttk.Label(top, text=show_text_for_tk(UI["header"]), font=("Arial", 16, "bold")).pack(anchor="w")
        ttk.Label(top, text=show_text_for_tk(UI["notice"]), foreground="#444").pack(anchor="w")

        ttk.Label(top, textvariable=self.kb_status, foreground="#225").pack(anchor="w", pady=(6, 0))
        ttk.Label(top, textvariable=self.status).pack(anchor="w", pady=(6, 6))

        head_row = ttk.Frame(top)
        head_row.pack(fill="x", pady=(6, 6))

        self.var_track = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            head_row,
            text="Enable Tracking (Eyes→Head) + Eyes Tilt",
            variable=self.var_track,
            command=self._toggle_tracking
        ).pack(side="left")

        ttk.Button(head_row, text="Center (Eyes+Head)", command=self._center_all).pack(side="left", padx=8)

        self.lbl_head = ttk.Label(head_row, text="Status: ...")
        self.lbl_head.pack(side="left", padx=8)

        # Distance label
        self.lbl_dist = ttk.Label(head_row, text="Distance: N/A", foreground="#225")
        self.lbl_dist.pack(side="left", padx=10)

        video_frame = ttk.Frame(top)
        video_frame.pack(fill="x", pady=(0, 10))
        self.video_label = ttk.Label(video_frame, text="" if PIL_TK_OK else "(Video preview disabled: PIL.ImageTk missing)")
        self.video_label.pack(anchor="w")

        btns = ttk.Frame(top)
        btns.pack(fill="x", pady=(6, 8))

        self.btn_start = ttk.Button(btns, text=show_text_for_tk(UI["start"]), command=self.start_recording)
        self.btn_start.pack(side="left", padx=(0, 8))

        self.btn_stop = ttk.Button(btns, text=show_text_for_tk(UI["stop"]), command=self.stop_and_answer, state="disabled")
        self.btn_stop.pack(side="left", padx=(0, 8))

        self.btn_clear = ttk.Button(btns, text=show_text_for_tk(UI["clear"]), command=self.clear_text)
        self.btn_clear.pack(side="left")

        panes = ttk.Frame(top)
        panes.pack(fill="both", expand=True)

        left = ttk.Frame(panes)
        left.pack(side="left", fill="both", expand=True, padx=(0, 5))

        right = ttk.Frame(panes)
        right.pack(side="left", fill="both", expand=True, padx=(5, 0))

        ttk.Label(left, text=show_text_for_tk(UI["left_label"])).pack(anchor="w")
        self.txt_transcript = scrolledtext.ScrolledText(left, height=14, wrap="word")
        self.txt_transcript.pack(fill="both", expand=True)

        ttk.Label(right, text=show_text_for_tk(UI["right_label"])).pack(anchor="w")
        self.txt_answer = scrolledtext.ScrolledText(right, height=14, wrap="word")
        self.txt_answer.pack(fill="both", expand=True)

        test_frame = ttk.Frame(top)
        test_frame.pack(fill="x", pady=(8, 0))

        ttk.Label(test_frame, text=show_text_for_tk(UI["text_test"])).pack(side="left")

        self.entry_q = ttk.Entry(test_frame)
        self.entry_q.pack(side="left", fill="x", expand=True, padx=(8, 8))

        ttk.Button(test_frame, text=show_text_for_tk(UI["answer_btn"]), command=self.answer_text_question).pack(side="left")

    def clear_text(self):
        self.txt_transcript.delete("1.0", "end")
        self.txt_answer.delete("1.0", "end")
        self.entry_q.delete(0, "end")

    def _toggle_tracking(self):
        with self.head_lock:
            self.head_state.tracking_enabled = bool(self.var_track.get())

    def _center_all(self):
        with self.head_lock:
            self.head_state.force_center = True

    def _update_video_panel(self):
        with self.head_lock:
            frame = self.head_state.last_frame_bgr.copy() if self.head_state.last_frame_bgr is not None else None
            face_seen = self.head_state.face_seen
            dx = self.head_state.last_dx
            dy = self.head_state.last_dy
            head_angle = self.head_state.head_angle
            eyes_angle = self.head_state.eyes_angle
            eyes_tilt = self.head_state.eyes_tilt_angle
            label = self.head_state.last_label

            d_cm = self.head_state.distance_cm 
           
            d_ok = self.head_state.distance_valid

        now = time.time()

        # Distance label + remember last valid distance timestamp
        if d_ok and d_cm is not None:
            self.lbl_dist.configure(text=f"Distance: {d_cm:.1f} cm")
            d_cm *=10
            self._last_valid_dist_ts = now
        else:
            if DISTANCE_SENSOR_ENABLED and not DISTANCE_OK:
                self.lbl_dist.configure(text="Distance: (VL53L1X lib missing)")
            else:
                self.lbl_dist.configure(text="Distance: N/A")

        # ✅ LED ON when distance is CLOSE (< AUTO_START_CM) to tell user "start talking"
        led_on = (d_ok and d_cm is not None and (d_cm < AUTO_START_CM))
        self._set_led(led_on)

        # ✅ Safety: if recording and distance becomes invalid for too long -> force stop
        if self.recording and (not (d_ok and d_cm is not None)) and (not self._auto_busy):
            if (now - self._last_valid_dist_ts) > self._na_stop_timeout_s:
                self._auto_busy = True
                try:
                    self.stop_and_answer()
                except Exception:
                    self._auto_busy = False

        # Normal auto start/stop logic (only when valid distance)
        self._distance_auto_record_logic(d_cm, d_ok)

        if frame is not None:
            self.lbl_head.configure(
                text=f"face={face_seen}  dx={dx} dy={dy}  EYES={eyes_angle:.1f}  TILT={eyes_tilt:.1f}  HEAD={head_angle:.1f}  {label}"
            )

            if PIL_TK_OK:
                preview_w = 520
                scale = preview_w / frame.shape[1]
                preview_h = int(frame.shape[0] * scale)
                frame_resized = cv2.resize(frame, (preview_w, preview_h))
                rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                im = Image.fromarray(rgb)
                self._tk_image = ImageTk.PhotoImage(im)
                self.video_label.configure(image=self._tk_image, text="")
            else:
                self.video_label.configure(text="(Video preview disabled: install python3-pil.imagetk)", image="")

        self.root.after(40, self._update_video_panel)

    # ---------- Mouth animation ----------
    @staticmethod
    def _clamp(x, lo, hi):
        return lo if x < lo else hi if x > hi else x

    def _mouth_move_smooth(self, current, target, step=MOUTH_STEP, delay=MOUTH_MOVE_DELAY):
        target = self._clamp(target, MOUTH_MIN_ANGLE, MOUTH_MAX_ANGLE)
        if current < target:
            rng = range(int(current), int(target) + 1, step)
        else:
            rng = range(int(current), int(target) - 1, -step)

        last = int(current)
        for a in rng:
            if not self._mouth_running:
                break
            try:
                self.head.kit.servo[MOUTH_SERVO_CH].angle = a
            except Exception:
                pass
            time.sleep(delay)
            last = a
        return last

    def _mouth_worker(self):
        import random
        current = int(MOUTH_NEUTRAL)
        try:
            try:
                self.head.kit.servo[MOUTH_SERVO_CH].angle = current
            except Exception:
                pass
            time.sleep(0.05)

            while self._mouth_running:
                target = int(random.triangular(MOUTH_MIN_ANGLE, MOUTH_MAX_ANGLE, MOUTH_NEUTRAL))
                current = self._mouth_move_smooth(current, target)
                time.sleep(random.uniform(MOUTH_PAUSE_MIN, MOUTH_PAUSE_MAX))

                if not self._mouth_running:
                    break

                if random.random() < MOUTH_EXTRA_TICK_PROB:
                    target2 = int(random.triangular(MOUTH_MIN_ANGLE, MOUTH_MAX_ANGLE, current))
                    current = self._mouth_move_smooth(current, target2)
                    time.sleep(random.uniform(0.02, 0.08))
        finally:
            try:
                self.head.kit.servo[MOUTH_SERVO_CH].angle = MOUTH_NEUTRAL
            except Exception:
                pass

    def start_mouth(self):
        if self._mouth_running:
            return
        self._mouth_running = True
        self._mouth_thread = threading.Thread(target=self._mouth_worker, daemon=True)
        self._mouth_thread.start()

    def stop_mouth(self):
        self._mouth_running = False
        t = self._mouth_thread
        if t:
            t.join(timeout=0.6)
        self._mouth_thread = None
        try:
            self.head.kit.servo[MOUTH_SERVO_CH].angle = MOUTH_NEUTRAL
        except Exception:
            pass

    # ---------- API key / KB ----------
    def _load_api_key(self) -> str:
        for key_path in (API_KEY_TXT, API_KEY_FALLBACK_TXT):
            if key_path.exists():
                key = key_path.read_text(encoding="utf-8").strip()
                if key:
                    return key
        key = os.getenv("OPENAI_API_KEY", "").strip()
        if key:
            return key
        raise RuntimeError(UI["dir_missing_key"])

    def _load_kb_worker(self):
        try:
            self.set_kb_status(UI["kb_loading"])
            chunks, embeddings = load_or_build_index(self.client, ARTIFACTS_MD_PATH)
            self.chunks = chunks
            self.embeddings = embeddings
            with self._kb_index_lock:
                self._kb_indexes[str(ARTIFACTS_MD_PATH.resolve())] = (chunks, embeddings)
            self.set_kb_status(f"{UI['kb_ready']} ({len(chunks)})")
        except Exception as e:
            self.set_kb_status(UI["kb_failed"])
            self.show_error("Error", str(e))

    def _get_kb_index(self, target_file: Path | None, intent):
        if target_file is None:
            raise ValueError("RAG routing requires an explicitly classified knowledge source")
        target = Path(target_file).resolve()
        allowed = {ARTIFACTS_MD_PATH.resolve(), MUSEUM_MD_PATH.resolve()}
        if target not in allowed:
            raise ValueError(f"Dialogue selected an unsupported knowledge source: {target}")
        debug_print_rag_routing(
            intent=intent,
            requested_source=Path(target_file),
            actual_source=target,
            cache_file=cache_path_for(target),
        )
        key = str(target)
        with self._kb_index_lock:
            cached = self._kb_indexes.get(key)
        if cached is not None:
            return cached
        loaded = load_or_build_index(self.client, target)
        with self._kb_index_lock:
            self._kb_indexes[key] = loaded
        return loaded

    def _process_dialogue_turn(self, transcript: str):
        if self.dialogue is None:
            return None
        if not self.active_session_id:
            self.active_session_id = self.dialogue.start_session().session_id
        return self.dialogue.process_turn(self.active_session_id, transcript)

    def _speak_response(self, text: str):
        if self.dialogue is not None and self.active_session_id:
            self.dialogue.set_busy_state(self.active_session_id, BusyState.SPEAKING)
        self.set_status(UI["speaking"])
        tts_resp = self.client.audio.speech.create(
            model=TTS_MODEL,
            voice=VOICE,
            input=text,
            response_format="wav",
            instructions="Speak clearly as Seraj, a professional museum guide."
        )
        save_binary_response(tts_resp, TEMP_OUT_WAV)
        if self.dialogue is not None and self.active_session_id:
            self.dialogue.set_busy_state(self.active_session_id, BusyState.PLAYBACK)
        self.start_mouth()
        try:
            play_wav(TEMP_OUT_WAV)
        finally:
            self.stop_mouth()
            if self.dialogue is not None and self.active_session_id:
                self.dialogue.mark_system_response_complete(self.active_session_id)

    # ---------- Recording ----------
    def _audio_callback(self, indata, frames, time_info, status):
        if self.recording:
            self.frames.append(indata.copy())

    def _insert_text(self, widget, text: str):
        widget.delete("1.0", "end")
        widget.insert("end", show_text_for_tk(text))

    def start_recording(self):
        if self.chunks is None or self.embeddings is None:
            self.show_warning(UI["warn_not_ready_title"], UI["warn_not_ready_msg"])
            return
        if self.recording:
            return
        if not SD_OK or sd is None:
            self.set_status("Microphone error.")
            self.show_error(
                "Microphone error",
                "Sounddevice could not load PortAudio. Start the app with robot_head/run_last3.sh "
                "or install libportaudio2.",
            )
            return

        try:
            input_device = sd.query_devices(kind="input")
            device_sample_rate = int(round(float(input_device["default_samplerate"])))
            if device_sample_rate <= 0:
                device_sample_rate = SAMPLE_RATE

            sd.check_input_settings(
                device=input_device["index"],
                channels=CHANNELS,
                dtype="float32",
                samplerate=device_sample_rate,
            )

            with self.stream_lock:
                self.frames = []
                self.record_sample_rate = device_sample_rate
                self.recording = True
                self.stream = sd.InputStream(
                    device=input_device["index"],
                    samplerate=self.record_sample_rate,
                    channels=CHANNELS,
                    dtype="float32",
                    callback=self._audio_callback,
                )
                self.stream.start()
            if self.dialogue is not None and self.active_session_id:
                self.dialogue.set_busy_state(self.active_session_id, BusyState.LISTENING)

            self.btn_start.config(state="disabled")
            self.btn_stop.config(state="normal")
            self.set_status(UI["rec_msg"])
        except Exception as e:
            self.recording = False
            self.set_status("Microphone error.")
            self.show_error("Microphone error", str(e))

    def stop_and_answer(self):
        threading.Thread(target=self._stop_and_answer_worker, daemon=True).start()

    def _stop_and_answer_worker(self):
        try:
            with self.stream_lock:
                was_recording = self.recording
                self.recording = False
                if self.stream:
                    self.stream.stop()
                    self.stream.close()
                    self.stream = None

            self.ui(self.btn_start.config, {"state": "normal"})
            self.ui(self.btn_stop.config, {"state": "disabled"})

            if not was_recording:
                return

            if not self.frames:
                self.set_status(UI["no_audio"])
                return

            self.set_status(UI["processing"])
            audio = np.concatenate(self.frames, axis=0).reshape(-1)

            thresh = 0.01
            idx = np.where(np.abs(audio) > thresh)[0]
            if idx.size > 0:
                audio = audio[idx[0]: idx[-1] + 1]

            sample_rate = self.record_sample_rate
            if audio.size < int(0.2 * sample_rate):
                self.set_status(UI["short_audio"])
                return

            write_wav_int16(TEMP_IN_WAV, audio, sample_rate)

            self.set_status(UI["transcribing"])
            with open(TEMP_IN_WAV, "rb") as f:
                tr = self.client.audio.transcriptions.create(
                    model=STT_MODEL,
                    file=f,
                    response_format="text",
                )

            transcript = tr if isinstance(tr, str) else getattr(tr, "text", "")
            transcript = (transcript or "").strip()

            self.ui(self._insert_text, self.txt_transcript, transcript if transcript else "[Speech not recognized]")
            if not transcript:
                self.set_status(UI["no_transcript"])
                return

            dialogue_result = self._process_dialogue_turn(transcript)
            if dialogue_result is None:
                diagnostic = "تعذر تشغيل نظام الحوار. يرجى توضيح طلبك."
                self.ui(self._insert_text, self.txt_answer, diagnostic)
                self.set_status("Dialogue routing unavailable.")
                return
            debug_print_dialogue_decision(dialogue_result)
            if dialogue_result is not None and dialogue_result.session_should_end:
                farewell = dialogue_result.farewell_message or "شكرا لزيارتك. إلى اللقاء!"
                self.ui(self._insert_text, self.txt_answer, farewell)
                self.active_session_id = None
                self._speak_response(farewell)
                self.set_status(UI["ready"])
                return
            if dialogue_result is not None and dialogue_result.clarification_needed:
                clarification = dialogue_result.clarification_question or "هل يمكنك توضيح سؤالك؟"
                self.ui(self._insert_text, self.txt_answer, clarification)
                self._speak_response(clarification)
                self.set_status(UI["ready"])
                return

            self.set_status(UI["answering"])
            target_file = dialogue_result.target_file
            profile_summary = dialogue_result.profile_summary
            chunks, embeddings = self._get_kb_index(target_file, dialogue_result.intent)
            answer = build_answer(
                self.client, transcript, chunks, embeddings,
                profile_summary=profile_summary,
                source_path=target_file,
                dialogue_result=dialogue_result,
            )
            self.ui(self._insert_text, self.txt_answer, answer if answer else UI["no_answer"])
            if not answer:
                self.set_status(UI["no_answer"])
                return

            with self.head_lock:
                self.head_state.force_center = True

            self._speak_response(answer)

            self.set_status(UI["ready"])

        except AuthenticationError:
            self.set_status("Auth error: invalid API key.")
            self.show_error("Authentication Error", "Invalid or revoked API key.")
        except RateLimitError:
            self.set_status("Quota exceeded (429).")
            self.show_error("Quota Error (429)", "Quota exceeded or no credit.")
        except OpenAIError as e:
            self.set_status("OpenAI API error.")
            self.show_error("OpenAI Error", str(e))
        except Exception as e:
            self.set_status("Unexpected error.")
            self.show_error("Error", str(e))
        finally:
            if self.dialogue is not None and self.active_session_id:
                try:
                    self.dialogue.mark_system_response_complete(self.active_session_id)
                except KeyError:
                    self.active_session_id = None
                except Exception as exc:
                    print(f"Seraj dialogue completion warning: {exc}")
            # allow auto distance stop to trigger again
            self._auto_busy = False

    def answer_text_question(self):
        if self.chunks is None or self.embeddings is None:
            self.show_warning(UI["warn_not_ready_title"], UI["warn_not_ready_msg"])
            return

        q = self.entry_q.get().strip()
        if not q:
            return

        def worker():
            try:
                self.set_status(UI["answering"])
                self.ui(self._insert_text, self.txt_transcript, q)
                dialogue_result = self._process_dialogue_turn(q)
                if dialogue_result is None:
                    self.ui(
                        self._insert_text,
                        self.txt_answer,
                        "تعذر تشغيل نظام الحوار. يرجى توضيح طلبك.",
                    )
                    return
                debug_print_dialogue_decision(dialogue_result)
                if dialogue_result.session_should_end:
                    self.active_session_id = None
                    self.ui(
                        self._insert_text,
                        self.txt_answer,
                        dialogue_result.farewell_message or "شكرا لزيارتك. إلى اللقاء!",
                    )
                    return
                if dialogue_result.clarification_needed:
                    self.ui(
                        self._insert_text,
                        self.txt_answer,
                        dialogue_result.clarification_question or "هل يمكنك توضيح سؤالك؟",
                    )
                    return
                chunks, embeddings = self._get_kb_index(
                    dialogue_result.target_file, dialogue_result.intent
                )
                ans = build_answer(
                    self.client,
                    q,
                    chunks,
                    embeddings,
                    profile_summary=dialogue_result.profile_summary,
                    source_path=dialogue_result.target_file,
                    dialogue_result=dialogue_result,
                )
                self.ui(self._insert_text, self.txt_answer, ans if ans else UI["no_answer"])
                self.set_status(UI["ready"])
            except Exception as e:
                self.set_status("Error.")
                self.show_error("Error", str(e))
            finally:
                if self.dialogue is not None and self.active_session_id:
                    try:
                        self.dialogue.mark_system_response_complete(self.active_session_id)
                    except KeyError:
                        self.active_session_id = None
                    except Exception as exc:
                        print(f"Seraj text dialogue completion warning: {exc}")

        threading.Thread(target=worker, daemon=True).start()

    
if __name__ == "__main__":
    root = tk.Tk()
    app = SerajMuseumGuideApp(root)
    root.mainloop()
