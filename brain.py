import json
import os
import re
import requests
import time
from PyQt5.QtCore import QSettings

prefs = QSettings("Darvik", "Assistant")
preferred = prefs.value("provider", "AUTO")
usage = {}
language = prefs.value("language", "en-IN")
google_first = prefs.value("google_first", True, type=bool)
if prefs.contains("whisper_snapshot"):
    usage["Whisper"] = json.loads(prefs.value("whisper_snapshot"))
    usage["Whisper"]["count"] = 0


def record(name, response, model):
    headers = response.headers
    previous = usage.get(name, {})
    info = dict(count=previous.get("count", 0) + int(response.ok),
                model=model, stamp=time.strftime("%H:%M:%S"), status=response.status_code)
    for unit in ("requests", "tokens"):
        limit = headers.get("x-ratelimit-limit-" + unit, "")
        left = headers.get("x-ratelimit-remaining-" + unit, "")
        if limit.isdigit() and left.isdigit() and 0 <= int(left) <= int(limit) > 0:
            info[unit] = (int(limit), int(left))
    usage[name] = info
    if name == "Whisper":
        prefs.setValue("whisper_snapshot", json.dumps(info))

GROQ = "https://api.groq.com/openai/v1"
ERRORS = (requests.RequestException, ValueError, KeyError, TypeError, IndexError, AttributeError)
retry_after = {}

MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
BACKUP = "nvidia/nemotron-3.5-super-vl-120b-a12b"
URL = "https://integrate.api.nvidia.com/v1/chat/completions"
COMMANDS = (
    "open this pc", "list drives", "list folders", "list files",
    "open desktop folder", "open downloads", "open documents", "open pictures",
    "open settings", "open sound settings", "open display settings",
    "open bluetooth settings", "open wi fi settings", "minimize window",
    "maximize window", "restore window", "show desktop", "switch window",
    "scroll up", "scroll down", "zoom in", "zoom out", "go back",
    "go forward", "next tab", "previous tab", "pause video", "resume video",
    "volume up", "volume down", "what is the time",
)
APPS = ("notepad", "calculator", "paint", "chrome", "youtube", "whatsapp",
        "teams", "word", "excel", "vs code", "android studio", "visual studio")
PROMPT = """You are Darvik, a Windows voice assistant. Return exactly one JSON object.
For conversation or questions use {"action":"answer","value":"short spoken answer"}.
If speech is fragmented, unclear or just a topic without a request, ask a short
clarifying question. Never invent an unrelated topic. Use volume up for louder
and volume down for quieter. Never say you completed an action.
For an explicit request to perform one supported action use action and value as follows:
command: exactly one of %s
app: exactly one of %s
drive: single letter
youtube or google: search terms
folder: direct child folder name
select: partial file name in the current folder
Never claim to have acted or seen the screen. Explain unsupported requests briefly.
Do not act on hypothetical questions, quoted instructions or negated requests.""" % (
    ", ".join(COMMANDS), ", ".join(APPS))


def setting(name):
    key = os.getenv(name, "").strip()
    if key or os.name != "nt":
        return key
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as env:
            return winreg.QueryValueEx(env, name)[0].strip()
    except OSError:
        return ""


def transcribe(audio):
    if setting("DARVIK_WHISPER") != "1" or time.monotonic() < retry_after.get("audio", 0):
        return None
    key = setting("GROQ_API_KEY")
    if not key:
        return None
    try:
        response = requests.post(GROQ + "/audio/transcriptions",
            headers={"Authorization": "Bearer " + key},
            files={"file": ("command.wav", audio.get_wav_data(convert_rate=16000, convert_width=2), "audio/wav")},
            data={"model": "whisper-large-v3-turbo", "language": language[:2],
                  "temperature": "0", "response_format": "verbose_json",
                  "prompt": "Darvik, Windows, File Explorer, Photoshop, Illustrator."},
            timeout=(3, 6), allow_redirects=False)
        record("Whisper", response, "Whisper Turbo")
        if response.status_code == 429:
            delay = response.headers.get("retry-after", "300")
            retry_after["audio"] = time.monotonic() + max(60, int(delay) if delay.isdigit() else 300)
            return None
        response.raise_for_status()
        result = response.json()
        segments = result.get("segments") or []
        if segments and all(s.get("no_speech_prob", 0) > .8 for s in segments):
            return "None"
        if segments and all(s.get("avg_logprob", 0) < -1 for s in segments):
            return None
        text = result["text"].strip()
        if text.startswith("Darvik, Windows, File Explorer"):
            return "None"
        return text or None
    except ERRORS:
        retry_after["audio"] = time.monotonic() + 60
        print("Whisper unavailable. Using Google speech recognition.")
        return None


def plan(query, provider=None, design=False):
    if not provider and preferred in ("GROQ", "NVIDIA"):
        provider = preferred
    configured = False
    for name in ([provider] if provider else ["GROQ", "NVIDIA"]):
        key = setting(name + "_API_KEY")
        if not key:
            continue
        configured = True
        if not provider and time.monotonic() < retry_after.get(name, 0):
            continue
        try:
            return request_plan(query, key, name, design=design)
        except requests.RequestException as exc:
            status = getattr(exc.response, "status_code", None)
            if status != 429 and (status is not None and status < 500):
                raise
            retry_after[name] = time.monotonic() + 60
            print(name, "unavailable", status)
    if configured:
        raise ValueError("No available provider")
    return None


def request_plan(query, key, provider, model=MODEL, design=False):
    groq = provider == "GROQ"
    options = ({"model": "openai/gpt-oss-120b", "reasoning_effort": "low",
                "response_format": {"type": "json_object"}} if groq else
               {"model": model, "chat_template_kwargs": {"enable_thinking": False}})
    prompt = PROMPT + (" Answer in Hindi. Keep action identifiers in English." if language=="hi-IN" else "")
    if design:
        from adobe import DESIGN_PROMPT
        prompt = DESIGN_PROMPT
    response = requests.post(GROQ + "/chat/completions" if groq else URL,
        headers={"Authorization": "Bearer " + key},
        json={**options, "messages": [{"role": "system", "content": prompt},
              {"role": "user", "content": query}], "temperature": 0.1,
              "max_tokens": 1800 if design else 512},
        timeout=(4, 40 if design else 15), allow_redirects=False)
    record(provider, response, options["model"].split("/")[-1])
    if not groq and model == MODEL and response.status_code in (404, 410):
        return request_plan(query, key, provider, BACKUP, design)
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"].strip()
    content = re.sub(r"^<think>.*?</think>", "", content, flags=re.S).strip()
    data = json.loads(content.removeprefix("```json").removesuffix("```").strip())
    if not isinstance(data, dict):
        raise ValueError()
    if design:
        return data
    action, value = data["action"], data["value"]
    if not isinstance(value, str) or not value.strip() or len(value) > 800:
        raise ValueError()
    if action == "answer":
        return action, value.strip()
    value = value.lower().strip()
    if ((action == "command" and value in COMMANDS)
            or (action == "app" and value in APPS)
            or (action == "drive" and re.fullmatch("[a-z]", value))
            or (action in ("youtube", "google", "folder", "select") and len(value) <= 160)):
        return action, value
    raise ValueError()


if __name__ == "__main__":
    import getpass
    import winreg
    import webbrowser
    import sys
    provider = "GROQ" if "--groq" in sys.argv else "NVIDIA"
    webbrowser.open("https://console.groq.com/keys" if provider == "GROQ" else "https://build.nvidia.com/" + MODEL)
    token = getpass.getpass(f"Paste your {provider} API key here (hidden), then press Enter: ").strip()
    if token:
        try:
            request_plan("Say hello", token, provider)
        except ERRORS as exc:
            print(provider, "test failed.", getattr(getattr(exc, "response", None), "status_code", ""),
                  "Check the key, connection and quota. Nothing saved.")
        else:
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, "Environment") as env:
                if provider == "GROQ":
                    choice = input("Send awake microphone clips to Groq Whisper with Google fallback? [y/N] ")
                    winreg.SetValueEx(env, "DARVIK_WHISPER", 0, winreg.REG_SZ,
                                      "1" if choice.lower().strip() in ("y", "yes") else "0")
                winreg.SetValueEx(env, provider + "_API_KEY", 0, winreg.REG_SZ, token)
            print("Connected. Restart Darvik and say Ask AI followed by your request.")
    input("Press Enter to close.")
