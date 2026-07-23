import os
import re
import json
import time
import wave
import queue
import threading
import hashlib
import subprocess
from pathlib import Path

import numpy as np
import sounddevice as sd
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

from openai import OpenAI
from openai import OpenAIError, AuthenticationError, RateLimitError


# ---------- Arabic shaping for Tkinter on Linux ----------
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


# ---------- CONFIG ----------
MD_PATH = Path("moe_directory.md")
CACHE_PATH = Path("moe_directory.embeddings_cache.json")
API_KEY_TXT = Path("api_key.txt")

EMBED_MODEL = "text-embedding-3-small"
STT_MODEL = "gpt-4o-mini-transcribe"
CHAT_MODEL = "gpt-4o-mini"
TTS_MODEL = "gpt-4o-mini-tts"
VOICE = "marin"

SAMPLE_RATE = 16000
CHANNELS = 1
TOP_K = 4

TEMP_IN_WAV = "visitor.wav"
TEMP_OUT_WAV = "reply.wav"


# ---------- UI STRINGS (unicode-escaped Arabic) ----------
UI = {
    "title": "\u0645\u0648\u0638\u0641 \u0627\u0633\u062a\u0642\u0628\u0627\u0644 \u0635\u0648\u062a\u064a \u2014 \u0648\u0632\u0627\u0631\u0629 \u0627\u0644\u062a\u0631\u0628\u064a\u0629 \u0648\u0627\u0644\u062a\u0639\u0644\u064a\u0645",
    "header": "\u0645\u0648\u0638\u0641 \u0627\u0633\u062a\u0642\u0628\u0627\u0644 \u0635\u0648\u062a\u064a \u2014 \u0648\u0632\u0627\u0631\u0629 \u0627\u0644\u062a\u0631\u0628\u064a\u0629 \u0648\u0627\u0644\u062a\u0639\u0644\u064a\u0645",
    "notice": "\u062a\u0646\u0648\u064a\u0647: \u0627\u0644\u0631\u062f \u0627\u0644\u0635\u0648\u062a\u064a \u0645\u0648\u0644\u0651\u062f \u0628\u0627\u0644\u0630\u0643\u0627\u0621 \u0627\u0644\u0627\u0635\u0637\u0646\u0627\u0639\u064a.",
    "kb_not_loaded": "\u0642\u0627\u0639\u062f\u0629 \u0627\u0644\u0645\u0639\u0631\u0641\u0629: \u063a\u064a\u0631 \u0645\u062d\u0645\u0651\u0644\u0629 \u0628\u0639\u062f",
    "ready": "\u062c\u0627\u0647\u0632 \u2705",

    "start": "\U0001F3A4 \u0627\u0628\u062f\u0623 \u0627\u0644\u062a\u0633\u062c\u064a\u0644",
    "stop":  "\u23F9 \u0625\u064a\u0642\u0627\u0641 + \u0625\u062c\u0627\u0628\u0629",
    "clear": "\U0001F9F9 \u0645\u0633\u062d",


    "left_label": "\u062a\u0641\u0631\u064a\u063a \u0627\u0644\u0635\u0648\u062a (\u0645\u0627\u0630\u0627 \u0642\u0627\u0644 \u0627\u0644\u0632\u0627\u0626\u0631)",
    "right_label": "\u0625\u062c\u0627\u0628\u0629 \u0645\u0648\u0638\u0641 \u0627\u0644\u0627\u0633\u062a\u0642\u0628\u0627\u0644",

    "text_test": "\u0627\u062e\u062a\u0628\u0627\u0631 \u0646\u0635\u064a (\u0628\u062f\u0648\u0646 \u0635\u0648\u062a):",
    "answer_btn": "\u0625\u062c\u0627\u0628\u0629",

    "kb_loading": "\u0642\u0627\u0639\u062f\u0629 \u0627\u0644\u0645\u0639\u0631\u0641\u0629: \u062c\u0627\u0631\u064a \u0627\u0644\u062a\u062d\u0645\u064a\u0644...",
    "kb_ready": "\u0642\u0627\u0639\u062f\u0629 \u0627\u0644\u0645\u0639\u0631\u0641\u0629: \u062c\u0627\u0647\u0632\u0629 \u2705",
    "kb_failed": "\u0642\u0627\u0639\u062f\u0629 \u0627\u0644\u0645\u0639\u0631\u0641\u0629: \u0641\u0634\u0644 \u0627\u0644\u062a\u062d\u0645\u064a\u0644 \u274c",

    "warn_not_ready_title": "\u0627\u0644\u062f\u0644\u064a\u0644 \u063a\u064a\u0631 \u062c\u0627\u0647\u0632",
    "warn_not_ready_msg": "\u0642\u0627\u0639\u062f\u0629 \u0627\u0644\u0645\u0639\u0631\u0641\u0629 \u0644\u0645 \u062a\u062c\u0647\u0632 \u0628\u0639\u062f. \u0627\u0646\u062a\u0638\u0631 \u0642\u0644\u064a\u0644\u064b\u0627.",

    "rec_msg": "\u062c\u0627\u0631\u064a \u0627\u0644\u062a\u0633\u062c\u064a\u0644... \u0627\u062d\u0643\u064a \u062b\u0645 \u0627\u0636\u063a\u0637 (\u0625\u064a\u0642\u0627\u0641 + \u0625\u062c\u0627\u0628\u0629).",
    "processing": "\u0645\u0639\u0627\u0644\u062c\u0629 \u0627\u0644\u0635\u0648\u062a...",
    "transcribing": "\u062a\u0641\u0631\u064a\u063a \u0627\u0644\u0635\u0648\u062a...",
    "answering": "\u062c\u0627\u0631\u064a \u0627\u0644\u0628\u062d\u062b \u0641\u064a \u0627\u0644\u062f\u0644\u064a\u0644 \u0648\u0627\u0644\u0625\u062c\u0627\u0628\u0629...",
    "speaking": "\u062c\u0627\u0631\u064a \u0646\u0637\u0642 \u0627\u0644\u0625\u062c\u0627\u0628\u0629...",

    "no_audio": "\u0645\u0627 \u062a\u0645 \u0627\u0644\u062a\u0642\u0627\u0637 \u0635\u0648\u062a. \u062c\u0631\u0651\u0628 \u0645\u0631\u0629 \u062b\u0627\u0646\u064a\u0629.",
    "short_audio": "\u0627\u0644\u0635\u0648\u062a \u0642\u0635\u064a\u0631 \u062c\u062f\u064b\u0627. \u0627\u062d\u0643\u064a \u0623\u0648\u0636\u062d \u0648\u0623\u0637\u0648\u0644 \u0634\u0648\u064a.",
    "no_transcript": "\u0644\u0645 \u0623\u062a\u0645\u0643\u0646 \u0645\u0646 \u0641\u0647\u0645 \u0627\u0644\u0635\u0648\u062a.",
    "no_answer": "\u0644\u0627 \u062a\u0648\u062c\u062f \u0625\u062c\u0627\u0628\u0629.",

    "dir_missing_key": "\u0644\u0645 \u064a\u062a\u0645 \u0627\u0644\u0639\u062b\u0648\u0631 \u0639\u0644\u0649 API key. \u0636\u0639 api_key.txt \u0623\u0648 OPENAI_API_KEY.",
}


# ---------- AUDIO HELPERS ----------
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
    try:
        audio_out, sr = read_wav_to_float32(path)
        sd.play(audio_out, sr)
        sd.wait()
    except Exception:
        subprocess.run(["aplay", "-q", path], check=False)


# ---------- RAG HELPERS ----------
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


def get_embeddings(client: OpenAI, texts: list[str]) -> np.ndarray:
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    vecs = [np.array(item.embedding, dtype=np.float32) for item in resp.data]
    return np.vstack(vecs)


def load_or_build_index(client: OpenAI):
    if not MD_PATH.exists():
        raise FileNotFoundError(str(MD_PATH.resolve()))

    md_text = MD_PATH.read_text(encoding="utf-8")
    chunks = split_markdown_to_chunks(md_text)
    md_hash = file_sha256(MD_PATH)

    if CACHE_PATH.exists():
        try:
            raw = CACHE_PATH.read_text(encoding="utf-8").strip()
            if raw:
                cache = json.loads(raw)
                if cache.get("md_hash") == md_hash and cache.get("embed_model") == EMBED_MODEL:
                    embeddings = np.array(cache["embeddings"], dtype=np.float32)
                    cached_chunks = cache["chunks"]
                    return cached_chunks, embeddings
        except Exception:
            try:
                CACHE_PATH.unlink()
            except Exception:
                pass

    embeddings = get_embeddings(client, chunks)
    cache = {
        "md_hash": md_hash,
        "embed_model": EMBED_MODEL,
        "chunks": chunks,
        "embeddings": embeddings.tolist(),
    }
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    return chunks, embeddings


def retrieve_context(question: str, chunks: list[str], embeddings: np.ndarray, q_vec: np.ndarray, top_k: int = TOP_K):
    sims = [cosine_sim(q_vec, embeddings[i]) for i in range(len(chunks))]
    best_idx = np.argsort(sims)[::-1][:top_k]
    return [chunks[i] for i in best_idx]


def build_answer(client: OpenAI, question: str, chunks: list[str], embeddings: np.ndarray) -> str:
    q_vec = get_embeddings(client, [question])[0]
    top_chunks = retrieve_context(question, chunks, embeddings, q_vec, TOP_K)
    context_block = "\n\n---\n\n".join(top_chunks)

    system_rules = (
        "\u0623\u0646\u062a \u0645\u0648\u0638\u0641 \u0627\u0633\u062a\u0642\u0628\u0627\u0644 \u0631\u0633\u0645\u064a \u0644\u0645\u0628\u0646\u0649 \u0648\u0632\u0627\u0631\u0629 \u0627\u0644\u062a\u0631\u0628\u064a\u0629 \u0648\u0627\u0644\u062a\u0639\u0644\u064a\u0645.\n"
        "\u0645\u0647\u0645\u062a\u0643: \u0625\u0639\u0637\u0627\u0621 \u0625\u0631\u0634\u0627\u062f\u0627\u062a \u0639\u0646 \u0645\u0648\u0627\u0642\u0639 \u0627\u0644\u0645\u0643\u0627\u062a\u0628 \u0648\u0627\u0644\u062e\u062f\u0645\u0627\u062a \u0648\u0627\u0644\u0645\u062a\u0637\u0644\u0628\u0627\u062a \u0648\u0633\u0627\u0639\u0627\u062a \u0627\u0644\u062f\u0648\u0627\u0645.\n\n"
        "\u0642\u0648\u0627\u0639\u062f:\n"
        "- \u0627\u0633\u062a\u062e\u062f\u0645 \u0641\u0642\u0637 \u0627\u0644\u0645\u0639\u0644\u0648\u0645\u0627\u062a \u062f\u0627\u062e\u0644 (\u0627\u0644\u0633\u064a\u0627\u0642).\n"
        "- \u0645\u0645\u0646\u0648\u0639 \u0627\u062e\u062a\u0631\u0627\u0639 \u0645\u0639\u0644\u0648\u0645\u0627\u062a.\n"
        "- \u0625\u0630\u0627 \u0627\u0644\u0645\u0639\u0644\u0648\u0645\u0629 \u063a\u064a\u0631 \u0645\u0648\u062c\u0648\u062f\u0629: \u0642\u0644 (\u0627\u0644\u0645\u0639\u0644\u0648\u0645\u0629 \u063a\u064a\u0631 \u0645\u062a\u0648\u0641\u0631\u0629 \u0644\u062f\u064a \u0641\u064a \u0627\u0644\u062f\u0644\u064a\u0644).\n"
        "- \u0625\u0630\u0627 \u0627\u0644\u0633\u0624\u0627\u0644 \u063a\u064a\u0631 \u0648\u0627\u0636\u062d: \u0627\u0633\u0623\u0644 \u0633\u0624\u0627\u0644 \u0645\u062a\u0627\u0628\u0639\u0629 \u0648\u0627\u062d\u062f.\n"
        "- \u0627\u062c\u0639\u0644 \u0627\u0644\u0631\u062f \u0645\u062e\u062a\u0635\u0631 \u0648\u0648\u0627\u0636\u062d.\n"
    )

    prompt = (
        f"{system_rules}\n"
        f"\u0627\u0644\u0633\u064a\u0627\u0642:\n{context_block}\n\n"
        f"\u0633\u0624\u0627\u0644 \u0627\u0644\u0632\u0627\u0626\u0631: {question}\n"
        f"\u0627\u0644\u0631\u062f:"
    )

    resp = client.responses.create(model=CHAT_MODEL, input=prompt)
    return (resp.output_text or "").strip()


# ---------- APP ----------
class MoEVoiceReceptionistApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(show_text_for_tk(UI["title"]))

        try:
            style = ttk.Style(self.root)
            style.configure(".", font=("Amiri", 13))
            self.root.option_add("*Font", ("Amiri", 13))
        except Exception:
            pass

        self.uiq = queue.Queue()
        self._poll_ui_queue()

        api_key = self._load_api_key()
        self.client = OpenAI(api_key=api_key)

        self.chunks = None
        self.embeddings = None

        self.recording = False
        self.frames = []
        self.stream = None
        self.stream_lock = threading.Lock()

        self.status = tk.StringVar(value=show_text_for_tk(UI["ready"]))
        self.kb_status = tk.StringVar(value=show_text_for_tk(UI["kb_not_loaded"]))

        self._build_ui()
        threading.Thread(target=self._load_kb_worker, daemon=True).start()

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

    def set_status(self, msg: str):
        self.ui(self.status.set, show_text_for_tk(msg))

    def set_kb_status(self, msg: str):
        self.ui(self.kb_status.set, show_text_for_tk(msg))

    def show_error(self, title: str, msg: str):
        self.ui(messagebox.showerror, show_text_for_tk(title), show_text_for_tk(msg))

    def show_warning(self, title: str, msg: str):
        self.ui(messagebox.showwarning, show_text_for_tk(title), show_text_for_tk(msg))

    def _build_ui(self):
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="both", expand=True)

        ttk.Label(top, text=show_text_for_tk(UI["header"]), font=("Amiri", 16, "bold")).pack(anchor="w")
        ttk.Label(top, text=show_text_for_tk(UI["notice"]), foreground="#444").pack(anchor="w")

        ttk.Label(top, textvariable=self.kb_status, foreground="#225").pack(anchor="w", pady=(6, 0))
        ttk.Label(top, textvariable=self.status).pack(anchor="w", pady=(6, 6))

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

        try:
            self.txt_transcript.tag_configure("rtl", justify="right")
            self.txt_answer.tag_configure("rtl", justify="right")
        except Exception:
            pass

        test_frame = ttk.Frame(top)
        test_frame.pack(fill="x", pady=(8, 0))

        ttk.Label(test_frame, text=show_text_for_tk(UI["text_test"])).pack(side="left")

        self.entry_q = ttk.Entry(test_frame, justify="right")
        self.entry_q.pack(side="left", fill="x", expand=True, padx=(8, 8))

        ttk.Button(test_frame, text=show_text_for_tk(UI["answer_btn"]), command=self.answer_text_question).pack(side="left")

    def clear_text(self):
        self.txt_transcript.delete("1.0", "end")
        self.txt_answer.delete("1.0", "end")
        self.entry_q.delete(0, "end")

    def _load_api_key(self) -> str:
        if API_KEY_TXT.exists():
            key = API_KEY_TXT.read_text(encoding="utf-8").strip()
            if key:
                return key
        key = os.getenv("OPENAI_API_KEY", "").strip()
        if key:
            return key
        raise RuntimeError(UI["dir_missing_key"])

    def _load_kb_worker(self):
        try:
            self.set_kb_status(UI["kb_loading"])
            chunks, embeddings = load_or_build_index(self.client)
            self.chunks = chunks
            self.embeddings = embeddings
            self.set_kb_status(f"{UI['kb_ready']} ({len(chunks)})")
        except Exception as e:
            self.set_kb_status(UI["kb_failed"])
            self.show_error("\u062e\u0637\u0623", str(e))

    def _audio_callback(self, indata, frames, time_info, status):
        if self.recording:
            self.frames.append(indata.copy())

    def _insert_rtl(self, widget, text: str):
        widget.delete("1.0", "end")
        widget.insert("end", show_text_for_tk(text))
        try:
            widget.tag_add("rtl", "1.0", "end")
        except Exception:
            pass

    def start_recording(self):
        if self.chunks is None or self.embeddings is None:
            self.show_warning(UI["warn_not_ready_title"], UI["warn_not_ready_msg"])
            return

        try:
            _ = sd.query_devices(sd.default.device, "input")

            with self.stream_lock:
                self.frames = []
                self.recording = True
                self.stream = sd.InputStream(
                    samplerate=SAMPLE_RATE,
                    channels=CHANNELS,
                    dtype="float32",
                    callback=self._audio_callback,
                )
                self.stream.start()

            self.btn_start.config(state="disabled")
            self.btn_stop.config(state="normal")
            self.set_status(UI["rec_msg"])

        except Exception as e:
            self.recording = False
            self.set_status("\u062e\u0637\u0623 \u0641\u064a \u0627\u0644\u0645\u0627\u064a\u0643.")
            self.show_error("Microphone error", str(e))

    def stop_and_answer(self):
        threading.Thread(target=self._stop_and_answer_worker, daemon=True).start()

    def _stop_and_answer_worker(self):
        try:
            with self.stream_lock:
                self.recording = False
                if self.stream:
                    self.stream.stop()
                    self.stream.close()
                    self.stream = None

            self.ui(self.btn_start.config, {"state": "normal"})
            self.ui(self.btn_stop.config, {"state": "disabled"})

            if not self.frames:
                self.set_status(UI["no_audio"])
                return

            self.set_status(UI["processing"])
            audio = np.concatenate(self.frames, axis=0).reshape(-1)

            thresh = 0.01
            idx = np.where(np.abs(audio) > thresh)[0]
            if idx.size > 0:
                audio = audio[idx[0]: idx[-1] + 1]

            if audio.size < int(0.2 * SAMPLE_RATE):
                self.set_status(UI["short_audio"])
                return

            write_wav_int16(TEMP_IN_WAV, audio, SAMPLE_RATE)

            self.set_status(UI["transcribing"])
            with open(TEMP_IN_WAV, "rb") as f:
                tr = self.client.audio.transcriptions.create(
                    model=STT_MODEL,
                    file=f,
                    response_format="text",
                )

            transcript = tr if isinstance(tr, str) else getattr(tr, "text", "")
            transcript = (transcript or "").strip()

            self.ui(self._insert_rtl, self.txt_transcript, transcript if transcript else "[Speech not recognized]")

            if not transcript:
                self.set_status(UI["no_transcript"])
                return

            self.set_status(UI["answering"])
            answer = build_answer(self.client, transcript, self.chunks, self.embeddings)

            self.ui(self._insert_rtl, self.txt_answer, answer if answer else UI["no_answer"])

            if not answer:
                self.set_status(UI["no_answer"])
                return

            self.set_status(UI["speaking"])
            tts_resp = self.client.audio.speech.create(
                model=TTS_MODEL,
                voice=VOICE,
                input=answer,
                response_format="wav",
                instructions="Speak clearly in a professional government receptionist style."
            )
            save_binary_response(tts_resp, TEMP_OUT_WAV)

            play_wav(TEMP_OUT_WAV)
            self.set_status(UI["ready"])

        except AuthenticationError:
            self.set_status("\u062e\u0637\u0623 \u0645\u0635\u0627\u062f\u0642\u0629: API Key \u063a\u064a\u0631 \u0635\u062d\u064a\u062d.")
            self.show_error("Authentication Error", "Invalid or revoked API key.")
        except RateLimitError:
            self.set_status("\u062a\u062c\u0627\u0648\u0632 \u0627\u0644\u062d\u062f / \u0644\u0627 \u064a\u0648\u062c\u062f \u0631\u0635\u064a\u062f (429).")
            self.show_error("Quota Error (429)", "Quota exceeded or no credit.")
        except OpenAIError as e:
            self.set_status("\u062e\u0637\u0623 \u0645\u0646 OpenAI API.")
            self.show_error("OpenAI Error", str(e))
        except Exception as e:
            self.set_status("\u062e\u0637\u0623 \u063a\u064a\u0631 \u0645\u062a\u0648\u0642\u0639.")
            self.show_error("Error", str(e))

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
                ans = build_answer(self.client, q, self.chunks, self.embeddings)
                self.ui(self._insert_rtl, self.txt_transcript, q)
                self.ui(self._insert_rtl, self.txt_answer, ans if ans else UI["no_answer"])
                self.set_status(UI["ready"])
            except Exception as e:
                self.set_status("\u062e\u0637\u0623.")
                self.show_error("Error", str(e))

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = MoEVoiceReceptionistApp(root)
    root.mainloop()
