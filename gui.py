import datetime
import threading
from pathlib import Path
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import uuid
import webbrowser
from urllib.parse import quote_plus

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_PYTHON = os.path.join(PROJECT_DIR, ".venv", "Scripts", "python.exe")
MEMORY_FILE = os.path.join(PROJECT_DIR, "darvik_memory.json")

if (
    __name__ == "__main__"
    and os.path.exists(VENV_PYTHON)
    and os.path.abspath(sys.executable).lower() != os.path.abspath(VENV_PYTHON).lower()
):
    os.chdir(PROJECT_DIR)
    subprocess.Popen([VENV_PYTHON, os.path.abspath(__file__), *sys.argv[1:]], cwd=PROJECT_DIR)
    sys.exit(0)

os.chdir(PROJECT_DIR)

import cv2
import brain
import adobe
import screen_assist
import explorer_control
import pyautogui
import pyjokes
import pyperclip
import requests
import speech_recognition as sr
import wikipedia
from bs4 import BeautifulSoup
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtCore import QThread
from pywikihow import search_wikihow

from voice_widget import VoiceWidget
from array import array


pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.04

engine = None
DEFAULT_CHROME_PROFILE_QUERY = "rutvik work1411"
DEFAULT_CHROME_PROFILE_DIRECTORY = "Profile 17"
USE_DESKTOP_MEDIA_PLAYER_FOR_SPEECH = False
USE_DIRECT_WINDOWS_SPEECH = True
SPEECH_VOICE_NAMES = ["Microsoft Zira Desktop", "Microsoft Hazel Desktop"]
SPEECH_RATE = 2

APP_ALIASES = {
    "youtube": {"type": "url", "target": "https://youtube.com", "process": "msedge.exe"},
    "google": {"type": "url", "target": "https://google.com", "process": "msedge.exe"},
    "stackoverflow": {"type": "url", "target": "https://stackoverflow.com", "process": "msedge.exe"},
    "stack overflow": {"type": "url", "target": "https://stackoverflow.com", "process": "msedge.exe"},
    "instagram": {"type": "url", "target": "https://instagram.com", "process": "msedge.exe"},
    "whatsapp": {"type": "shortcut_or_url", "target": "WhatsApp Web", "process": "chrome_proxy.exe"},
    "whatsapp web": {"type": "shortcut_or_url", "target": "WhatsApp Web", "process": "chrome_proxy.exe"},
    "teams": {"type": "url", "target": "https://teams.microsoft.com/v2/", "process": "msedge.exe"},
    "microsoft teams": {"type": "url", "target": "https://teams.microsoft.com/v2/", "process": "msedge.exe"},
    "meet": {"type": "url", "target": "https://meet.google.com", "process": "msedge.exe"},
    "google meet": {"type": "url", "target": "https://meet.google.com", "process": "msedge.exe"},
    "blender": {"type": "app", "target": r"C:\Program Files\Blender Foundation\Blender 2.93\blender.exe", "process": "blender.exe"},
    "notepad": {"type": "app", "target": "notepad.exe", "process": "notepad.exe"},
    "calculator": {"type": "app", "target": "calc.exe", "process": "CalculatorApp.exe"},
    "paint": {"type": "app", "target": "mspaint.exe", "process": "mspaint.exe"},
    "camera": {"type": "protocol", "target": "microsoft.windows.camera:", "process": "WindowsCamera.exe"},
    "settings": {"type": "protocol", "target": "ms-settings:", "process": "SystemSettings.exe"},
    "file explorer": {"type": "app", "target": "explorer.exe", "process": "explorer.exe"},
    "explorer": {"type": "app", "target": "explorer.exe", "process": "explorer.exe"},
    "command prompt": {"type": "app", "target": "cmd.exe", "process": "cmd.exe"},
    "cmd": {"type": "app", "target": "cmd.exe", "process": "cmd.exe"},
    "powershell": {"type": "app", "target": "powershell.exe", "process": "powershell.exe"},
    "visual studio": {"type": "app", "target": "devenv.exe", "process": "devenv.exe"},
    "android studio": {"type": "app", "target": r"C:\Program Files\Android\Android Studio\bin\studio64.exe", "process": "studio64.exe"},
    "vs code": {"type": "app", "target": "Code.exe", "process": "Code.exe"},
    "visual studio code": {"type": "app", "target": "Code.exe", "process": "Code.exe"},
    "word": {"type": "app", "target": "winword.exe", "process": "winword.exe"},
    "excel": {"type": "app", "target": "excel.exe", "process": "excel.exe"},
    "powerpoint": {"type": "app", "target": "powerpnt.exe", "process": "powerpnt.exe"},
    "chrome": {"type": "app", "target": "chrome.exe", "process": "chrome.exe"},
    "edge": {"type": "app", "target": "msedge.exe", "process": "msedge.exe"},
}

SETTING_ALIASES = {
    "settings": "ms-settings:",
    "wifi": "ms-settings:network-wifi",
    "wi fi": "ms-settings:network-wifi",
    "internet": "ms-settings:network",
    "bluetooth": "ms-settings:bluetooth",
    "sound": "ms-settings:sound",
    "speaker": "ms-settings:sound",
    "display": "ms-settings:display",
    "brightness": "ms-settings:display",
    "battery": "ms-settings:batterysaver",
    "power": "ms-settings:powersleep",
    "apps": "ms-settings:appsfeatures",
    "default apps": "ms-settings:defaultapps",
    "privacy": "ms-settings:privacy",
    "camera privacy": "ms-settings:privacy-webcam",
    "microphone privacy": "ms-settings:privacy-microphone",
    "password": "ms-settings:signinoptions",
    "sign in": "ms-settings:signinoptions",
    "accounts": "ms-settings:emailandaccounts",
    "windows update": "ms-settings:windowsupdate",
}

KNOWN_FOLDERS = {
    "desktop": os.path.join(os.path.expanduser("~"), "Desktop"),
    "downloads": os.path.join(os.path.expanduser("~"), "Downloads"),
    "download": os.path.join(os.path.expanduser("~"), "Downloads"),
    "documents": os.path.join(os.path.expanduser("~"), "Documents"),
    "document": os.path.join(os.path.expanduser("~"), "Documents"),
    "pictures": os.path.join(os.path.expanduser("~"), "Pictures"),
    "picture": os.path.join(os.path.expanduser("~"), "Pictures"),
    "videos": os.path.join(os.path.expanduser("~"), "Videos"),
    "video": os.path.join(os.path.expanduser("~"), "Videos"),
    "music": os.path.join(os.path.expanduser("~"), "Music"),
    "project": PROJECT_DIR,
    "darvik folder": PROJECT_DIR,
}

HELP_TEXT = (
    "I can open websites and apps, search Google or YouTube, play songs, answer simple questions, "
    "search the internet, learn topics into local memory, tell time and weather, take screenshots, "
    "open files and folders, open Windows settings, type text, press keyboard shortcuts, control volume, "
    "show desktop, minimize or maximize windows, close tabs, write and send WhatsApp or Teams messages, "
    "attach files or photos, lock, sleep, restart, or shutdown the computer."
)

CHAT_APP_URLS = {
    "whatsapp": "https://web.whatsapp.com",
    "teams": "https://teams.microsoft.com/v2/",
}

PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".heic"}

START_MENU_ROOTS = [
    os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs"),
    os.path.join(os.environ.get("PROGRAMDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs"),
    os.path.join(os.path.expanduser("~"), "Desktop"),
]


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as exc:
        print(f"could not load memory: {exc}")
        return {}


def save_memory(memory):
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as file:
            json.dump(memory, file, indent=2)
    except Exception as exc:
        print(f"could not save memory: {exc}")


def remember_topic(topic, answer):
    memory = load_memory()
    memory[normalize_query(topic)] = {
        "topic": topic,
        "answer": answer,
        "learned_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    save_memory(memory)


def find_memory_answer(query):
    query = normalize_query(clean_question(query))
    if not query:
        return None
    memory = load_memory()
    if query in memory:
        return memory[query]["answer"]
    for key, item in memory.items():
        if query in key or key in query or sounds_like(query, key, 0.75):
            return item["answer"]
    return None


def get_chrome_path():
    candidates = [
        os.path.join(os.environ.get("PROGRAMFILES", ""), "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(os.environ.get("PROGRAMFILES(X86)", ""), "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
    ]
    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return candidate
    return "chrome.exe"


def get_chrome_profiles():
    local_state = os.path.join(
        os.environ.get("LOCALAPPDATA", ""),
        "Google",
        "Chrome",
        "User Data",
        "Local State",
    )
    profiles = []
    try:
        with open(local_state, "r", encoding="utf-8") as file:
            data = json.load(file)
    except Exception as exc:
        print(f"could not read chrome profiles: {exc}")
        return profiles

    profile_info = data.get("profile", {}).get("info_cache", {})
    for profile_dir, info in profile_info.items():
        name = info.get("name", "")
        email = info.get("user_name", "")
        label = " ".join(part for part in [name, email] if part).strip()
        profiles.append(
            {
                "directory": profile_dir,
                "name": name,
                "email": email,
                "label": label or profile_dir,
                "match_text": normalize_query(f"{profile_dir} {name} {email}"),
            }
        )
    return profiles


def open_chrome_profile(profile):
    chrome_path = get_chrome_path()
    subprocess.Popen(
        [chrome_path, f"--profile-directory={profile['directory']}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    speak(f"opening chrome profile {profile['label']}")


def get_default_chrome_profile_directory():
    profiles = get_chrome_profiles()
    profile = match_chrome_profile(DEFAULT_CHROME_PROFILE_QUERY, profiles)
    if profile:
        return profile["directory"]
    return DEFAULT_CHROME_PROFILE_DIRECTORY


def open_web_url(url):
    if not re.match(r"^https?://", url):
        url = f"https://{url}"
    chrome_path = get_chrome_path()
    profile_directory = get_default_chrome_profile_directory()
    try:
        subprocess.Popen(
            [chrome_path, f"--profile-directory={profile_directory}", url],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"opened web url in chrome profile {profile_directory}: {url}")
        return True
    except Exception as exc:
        print(f"chrome open failed: {exc}")
        webbrowser.open(url)
        return False


def open_windows_setting(setting_name):
    setting_name = normalize_query(setting_name)
    uri = SETTING_ALIASES.get(setting_name)
    if not uri:
        for key, value in SETTING_ALIASES.items():
            if key in setting_name or sounds_like(setting_name, key, 0.74):
                uri = value
                break
    if not uri:
        return False
    try:
        os.startfile(uri)
        return True
    except Exception as exc:
        print(f"could not open settings {setting_name}: {exc}")
        try:
            subprocess.Popen(["explorer.exe", uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception as fallback_exc:
            print(f"settings fallback failed: {fallback_exc}")
            return False


def open_known_folder(folder_name):
    folder_name = normalize_query(folder_name)
    if has_any(folder_name, ["this pc", "my computer", "computer", "drives", "available drives"]):
        return open_this_pc()
    path = KNOWN_FOLDERS.get(folder_name)
    if not path:
        for key, value in KNOWN_FOLDERS.items():
            if key in folder_name or sounds_like(folder_name, key, 0.74):
                path = value
                break
    if path and os.path.exists(path):
        return open_path_in_explorer(path)
    return False


def navigate_existing_explorer(target):
    return explorer_control.navigate(target)


def open_this_pc():
    return navigate_existing_explorer(explorer_control.PC)


def get_available_drives():
    drives = []
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        path = f"{letter}:\\"
        if os.path.exists(path):
            drives.append(path)
    return drives


def open_drive(letter):
    letter = normalize_query(letter).replace("drive", "").replace("local disk", "").strip()
    if len(letter) > 1:
        match = re.search(r"\b([a-z])\b", letter)
        letter = match.group(1) if match else letter[:1]
    if not letter:
        return False
    path = f"{letter.upper()}:\\"
    if not os.path.exists(path):
        return False
    return open_path_in_explorer(path)


def drive_path_from_query(query):
    normalized = normalize_query(query)
    match = re.search(r"\b(?:drive|local disk|new volume)\s*([a-z])\b", normalized)
    if not match:
        match = re.search(r"\b([a-z])\s*(?:drive|local disk|new volume)\b", normalized)
    if not match:
        match = re.search(r"\b([cdf])\b", normalized)
    if not match:
        return None
    path = f"{match.group(1).upper()}:\\"
    return path if os.path.exists(path) else None


def open_path_in_explorer(path):
    if not path or not os.path.exists(path):
        return False
    if navigate_existing_explorer(os.path.abspath(path)):
        return True
    try:
        subprocess.Popen(["explorer.exe", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception as exc:
        print(f"could not open path {path}: {exc}")
        return False


def clean_navigation_target(text):
    target = normalize_query(text)
    target = remove_words(
        target,
        [
            "please",
            "the",
            "my",
            "folder",
            "folders",
            "directory",
            "location",
            "screen",
            "page",
        ],
    )
    return target.strip()


def list_child_items(path, folders_only=False, max_items=25):
    if not path or not os.path.isdir(path):
        return []
    try:
        names = os.listdir(path)
    except Exception as exc:
        print(f"could not list folder {path}: {exc}")
        return []
    items = []
    for name in names:
        full_path = os.path.join(path, name)
        if folders_only and not os.path.isdir(full_path):
            continue
        items.append((name, full_path, os.path.isdir(full_path)))
    items.sort(key=lambda item: (not item[2], normalize_query(item[0])))
    return items[:max_items]


def match_child_item(base_path, item_name, folders_only=False):
    query = normalize_query(item_name)
    if not query or not base_path or not os.path.isdir(base_path):
        return None
    items = list_child_items(base_path, folders_only=folders_only, max_items=500)
    best_path = None
    best_score = 0
    for name, path, _ in items:
        normalized = normalize_query(os.path.splitext(name)[0])
        if query == normalized or query in normalized:
            return path
        score = difflib.SequenceMatcher(None, query, normalized).ratio()
        if score > best_score:
            best_score = score
            best_path = path
    return best_path if best_score >= 0.72 else None


def item_match_score(query, name):
    query = normalize_query(query)
    normalized = normalize_query(os.path.splitext(name)[0])
    if not query or not normalized:
        return 0
    if query == normalized:
        return 1
    if len(query) >= 3 and normalized.endswith(query):
        return 0.98
    if len(query) >= 3 and query in normalized:
        return 0.94
    query_parts = [part for part in query.split() if len(part) >= 2]
    if query_parts and all(part in normalized for part in query_parts):
        return 0.9
    return difflib.SequenceMatcher(None, query, normalized).ratio()


def collect_child_matches(base_path, item_name, folders_only=False, max_matches=8):
    if not base_path or not os.path.isdir(base_path):
        return []
    scored = []
    for name, path, is_folder in list_child_items(base_path, folders_only=folders_only, max_items=1000):
        if folders_only and not is_folder:
            continue
        score = item_match_score(item_name, name)
        if score >= 0.72:
            scored.append((score, name, path, is_folder))
    scored.sort(key=lambda item: (-item[0], not item[3], normalize_query(item[1])))
    return [(name, path, is_folder) for _, name, path, is_folder in scored[:max_matches]]


def find_start_menu_shortcut(app_name):
    query = normalize_query(app_name)
    if not query:
        return None
    best_path = None
    best_score = 0
    for root in START_MENU_ROOTS:
        if not root or not os.path.exists(root):
            continue
        for current_root, _, files in os.walk(root):
            for filename in files:
                if not filename.lower().endswith(".lnk"):
                    continue
                shortcut_name = normalize_query(os.path.splitext(filename)[0])
                path = os.path.join(current_root, filename)
                if query == shortcut_name or query in shortcut_name:
                    return path
                score = difflib.SequenceMatcher(None, query, shortcut_name).ratio()
                if score > best_score:
                    best_score = score
                    best_path = path
    return best_path if best_score >= 0.62 else None


def open_shortcut_app(app_name):
    shortcut = find_start_menu_shortcut(app_name)
    if not shortcut:
        return False
    try:
        os.startfile(shortcut)
        speak(f"opening {os.path.splitext(os.path.basename(shortcut))[0]}")
        return True
    except Exception as exc:
        print(f"could not open shortcut {shortcut}: {exc}")
        return False


def open_whatsapp_app_or_web():
    if open_start_app("whatsapp") or open_shortcut_app("WhatsApp Web") or open_shortcut_app("WhatsApp"):
        return True
    return open_web_url("https://web.whatsapp.com")


def find_file_or_folder(name, max_matches=1):
    query = normalize_query(name)
    if not query:
        return []
    roots = [
        os.path.join(os.path.expanduser("~"), "Desktop"),
        os.path.join(os.path.expanduser("~"), "Downloads"),
        os.path.join(os.path.expanduser("~"), "Documents"),
        os.path.join(os.path.expanduser("~"), "Pictures"),
        PROJECT_DIR,
    ]
    for drive in get_available_drives():
        if drive not in roots:
            roots.append(drive)
    matches = []
    scanned = 0
    for root in roots:
        if not os.path.exists(root):
            continue
        for current_root, dirs, files in os.walk(root):
            scanned += 1
            if scanned > 9000:
                break
            entries = [(dirname, os.path.join(current_root, dirname)) for dirname in dirs]
            entries += [(filename, os.path.join(current_root, filename)) for filename in files]
            for entry_name, path in entries:
                normalized = normalize_query(os.path.splitext(entry_name)[0])
                if query in normalized or sounds_like(query, normalized, 0.76):
                    matches.append(path)
                    if len(matches) >= max_matches:
                        return matches
    return matches


def find_recent_file(extensions=None, max_matches=1):
    roots = [
        os.path.join(os.path.expanduser("~"), "Pictures"),
        os.path.join(os.path.expanduser("~"), "Downloads"),
        os.path.join(os.path.expanduser("~"), "Desktop"),
        os.path.join(os.path.expanduser("~"), "Documents"),
    ]
    candidates = []
    scanned = 0
    for root in roots:
        if not os.path.exists(root):
            continue
        for current_root, _, files in os.walk(root):
            scanned += 1
            if scanned > 2500:
                break
            for filename in files:
                path = os.path.join(current_root, filename)
                if extensions and os.path.splitext(filename)[1].lower() not in extensions:
                    continue
                try:
                    candidates.append((os.path.getmtime(path), path))
                except OSError:
                    continue
    candidates.sort(reverse=True)
    return [path for _, path in candidates[:max_matches]]


def copy_files_to_clipboard(paths):
    existing_paths = [os.path.abspath(path) for path in paths if path and os.path.exists(path)]
    if not existing_paths:
        return False
    add_lines = []
    for path in existing_paths:
        escaped_path = path.replace("'", "''")
        add_lines.append(f"$files.Add('{escaped_path}') | Out-Null")
    command = (
        "Add-Type -AssemblyName System.Windows.Forms; "
        "$files = New-Object System.Collections.Specialized.StringCollection; "
        + "; ".join(add_lines)
        + "; [System.Windows.Forms.Clipboard]::SetFileDropList($files)"
    )
    result = subprocess.run(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-Sta", "-ExecutionPolicy", "Bypass", "-Command", command],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"could not copy files to clipboard: {result.stderr.strip()}")
        return False
    return True


def get_clipboard_file_paths():
    command = (
        "Add-Type -AssemblyName System.Windows.Forms; "
        "$files = [System.Windows.Forms.Clipboard]::GetFileDropList(); "
        "$items = @(); foreach ($file in $files) { $items += [string]$file }; "
        "$items | ConvertTo-Json -Compress"
    )
    result = subprocess.run(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-Sta", "-ExecutionPolicy", "Bypass", "-Command", command],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return []
    try:
        paths = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []
    if isinstance(paths, str):
        paths = [paths]
    return [path for path in paths if os.path.exists(path)]


def get_start_apps():
    command = (
        "Get-StartApps | "
        "Select-Object Name,AppID | "
        "ConvertTo-Json -Compress"
    )
    result = subprocess.run(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return []
    try:
        apps = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        print(f"could not parse start apps: {exc}")
        return []
    if isinstance(apps, dict):
        apps = [apps]
    return apps


def find_android_studio_path():
    candidates = [
        r"C:\Program Files\Android\Android Studio\bin\studio64.exe",
        r"C:\Program Files\Android\Android Studio\bin\studio.exe",
        r"C:\Program Files\JetBrains\Android Studio\bin\studio64.exe",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def find_visual_studio_path():
    candidates = [
        r"C:\Program Files\Microsoft Visual Studio\2022\Community\Common7\IDE\devenv.exe",
        r"C:\Program Files\Microsoft Visual Studio\2022\Professional\Common7\IDE\devenv.exe",
        r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\Common7\IDE\devenv.exe",
        r"C:\Program Files\Microsoft Visual Studio\2019\Community\Common7\IDE\devenv.exe",
        r"C:\Program Files\Microsoft Visual Studio\2019\Professional\Common7\IDE\devenv.exe",
        r"C:\Program Files\Microsoft Visual Studio\2019\Enterprise\Common7\IDE\devenv.exe",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def open_project_in_android_studio(project_path):
    studio_path = find_android_studio_path()
    if studio_path:
        subprocess.Popen([studio_path, project_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    return open_start_app("android studio")


def open_project_in_visual_studio(project_path):
    visual_studio_path = find_visual_studio_path()
    solution = None
    if os.path.isdir(project_path):
        for root, _, files in os.walk(project_path):
            for file in files:
                if file.endswith(".sln"):
                    solution = os.path.join(root, file)
                    break
            if solution:
                break
    target = solution or project_path
    if visual_studio_path:
        subprocess.Popen([visual_studio_path, target], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    return open_start_app("visual studio")


def open_project_in_vscode(project_path):
    try:
        subprocess.Popen(["Code.exe", project_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception:
        return open_start_app("visual studio code")


def run_project_command(project_path, command, log_name):
    os.makedirs(os.path.join(DEVELOPER_WORKSPACE, "logs"), exist_ok=True)
    log_path = os.path.join(DEVELOPER_WORKSPACE, "logs", log_name)
    with open(log_path, "w", encoding="utf-8") as log_file:
        process = subprocess.Popen(
            command,
            cwd=project_path,
            shell=True,
            stdout=log_file,
            stderr=subprocess.STDOUT,
        )
    return process.pid, log_path


def open_start_app(app_name):
    spoken = normalize_query(app_name)
    if not spoken:
        return False

    best_app = None
    best_score = 0
    for app in get_start_apps():
        name = app.get("Name", "")
        app_id = app.get("AppID", "")
        normalized_name = normalize_query(name)
        if spoken == normalized_name or spoken in normalized_name:
            best_app = app
            best_score = 1
            break
        score = difflib.SequenceMatcher(None, spoken, normalized_name).ratio()
        if score > best_score:
            best_score = score
            best_app = app

    if not best_app or best_score < 0.55:
        return False

    app_id = best_app.get("AppID", "")
    try:
        subprocess.Popen(
            ["explorer.exe", f"shell:AppsFolder\\{app_id}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        speak(f"opening {best_app.get('Name', app_name)}")
        return True
    except Exception as exc:
        print(f"could not open start app {app_name}: {exc}")
        return False


def get_youtube_video_url(search_text):
    try:
        response = requests.get(
            "https://www.youtube.com/results",
            params={"search_query": search_text},
            timeout=8,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        match = re.search(r"watch\?v=([a-zA-Z0-9_-]{11})", response.text)
        if match:
            return f"https://www.youtube.com/watch?v={match.group(1)}"
    except Exception as exc:
        print(f"youtube video lookup failed: {exc}")
    return f"https://www.youtube.com/results?search_query={quote_plus(search_text)}"


def execute_browser_script(script):
    # Chrome blocks pasted javascript: URLs unless the prefix is typed manually.
    try:
        pyautogui.hotkey("ctrl", "l")
        time.sleep(0.1)
        pyautogui.write("javascript:", interval=0)
        pyperclip.copy(script)
        pyautogui.hotkey("ctrl", "v")
        pyautogui.press("enter")
        time.sleep(0.5)
        return True
    except Exception as exc:
        print(f"browser script failed: {exc}")
        return False


def js_string(text):
    return json.dumps(text)


def copy_page_options_to_clipboard():
    script = (
        "(()=>{"
        "let els=[...document.querySelectorAll('a,button,[role=button],input,textarea,select,summary,video,[contenteditable=true]')];"
        "let lines=[];"
        "for(let e of els){let r=e.getBoundingClientRect();"
        "if(r.width<5||r.height<5||r.bottom<0||r.top>innerHeight)continue;"
        "let t=(e.innerText||e.value||e.placeholder||e.getAttribute('aria-label')||e.title||e.href||e.name||e.id||'').trim().replace(/\\s+/g,' ');"
        "if(!t&&e.tagName==='VIDEO')t='video player';"
        "let type=(e.tagName||'item').toLowerCase();"
        "if(e.getAttribute('role'))type=e.getAttribute('role');"
        "if(t&&!lines.some(x=>x.toLowerCase().includes(t.toLowerCase())))lines.push((lines.length+1)+'. '+type+': '+t.slice(0,90));"
        "if(lines.length>=30)break;"
        "}"
        "let ta=document.createElement('textarea');ta.value=lines.join('\\n');document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove();"
        "})()"
    )
    if execute_browser_script(script):
        time.sleep(0.6)
        return pyperclip.paste()
    return ""


def click_page_text(text):
    script = (
        "(()=>{"
        f"let q={js_string(text.lower())};"
        "let els=[...document.querySelectorAll('a,button,[role=button],input,textarea,select,summary,video,[contenteditable=true],div,span,ytd-video-renderer a')];"
        "function visible(e){const r=e.getBoundingClientRect();return r.width>8&&r.height>8&&r.bottom>0&&r.top<innerHeight&&getComputedStyle(e).visibility!=='hidden'&&getComputedStyle(e).display!=='none'}"
        "function label(e){return (e.innerText||e.value||e.placeholder||e.getAttribute('aria-label')||e.title||e.href||e.name||e.id||'').trim().toLowerCase().replace(/\\s+/g,' ')}"
        "let best=els.filter(visible).find(e=>label(e).includes(q));"
        "if(best){best.scrollIntoView({block:'center'});setTimeout(()=>best.click(),150);}"
        "})()"
    )
    return execute_browser_script(script)


def click_page_item_by_number(number):
    index = max(0, number - 1)
    script = (
        "(()=>{"
        "let els=[...document.querySelectorAll('a,button,[role=button],input,textarea,select,summary,video,[contenteditable=true]')];"
        "function visible(e){const r=e.getBoundingClientRect();return r.width>8&&r.height>8&&r.bottom>0&&r.top<innerHeight&&getComputedStyle(e).visibility!=='hidden'&&getComputedStyle(e).display!=='none'}"
        "function label(e){let t=(e.innerText||e.value||e.placeholder||e.getAttribute('aria-label')||e.title||e.href||e.name||e.id||'').trim().replace(/\\s+/g,' ');if(!t&&e.tagName==='VIDEO')t='video player';return t}"
        "let items=[];for(let e of els){let t=label(e);if(t&&!items.some(x=>label(x).toLowerCase()===t.toLowerCase()))items.push(e);}"
        "items=items.filter(visible);"
        f"let el=items[{index}];"
        "if(el){el.scrollIntoView({block:'center'});setTimeout(()=>{el.focus&&el.focus();el.click();},150);}"
        "})()"
    )
    return execute_browser_script(script)


def type_into_website_field(field_name, text):
    script = (
        "(()=>{"
        f"const field={js_string(field_name.lower())};const value={js_string(text)};"
        "function visible(e){const r=e.getBoundingClientRect();return r.width>8&&r.height>8&&r.bottom>0&&r.top<innerHeight&&getComputedStyle(e).visibility!=='hidden'&&getComputedStyle(e).display!=='none'}"
        "function label(e){return ((e.getAttribute('aria-label')||'')+' '+(e.placeholder||'')+' '+(e.name||'')+' '+(e.id||'')+' '+(e.title||'')+' '+(e.innerText||'')).toLowerCase().replace(/\\s+/g,' ')}"
        "let inputs=[...document.querySelectorAll('input,textarea,[contenteditable=true]')].filter(visible);"
        "let el=field?inputs.find(e=>label(e).includes(field)):null;"
        "if(!el){let active=document.activeElement;if(active&&(active.matches('input,textarea,[contenteditable=true]')))el=active;}"
        "if(!el)el=inputs.find(e=>/search|find/.test(label(e))||e.type==='search')||inputs[0];"
        "if(el){el.focus();el.click();if(el.isContentEditable){el.innerText=value;}else{el.value=value;}el.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:'insertText',data:value}));el.dispatchEvent(new Event('change',{bubbles:true}));}"
        "})()"
    )
    return execute_browser_script(script)


def control_page_video(action):
    script = (
        "(()=>{"
        f"const action={js_string(action)};"
        "let v=[...document.querySelectorAll('video')].find(x=>x.offsetWidth>0&&x.offsetHeight>0)||document.querySelector('video');"
        "if(v){if(action==='play')v.play();else if(action==='pause')v.pause();else if(action==='mute')v.muted=!v.muted;else if(action==='fullscreen'){(v.requestFullscreen||v.webkitRequestFullscreen||v.msRequestFullscreen).call(v);}else if(action==='forward')v.currentTime+=10;else if(action==='back')v.currentTime-=10;return;}"
        "})()"
    )
    return execute_browser_script(script)


def open_youtube_result(number=None, text=""):
    if number is not None:
        index = max(0, number - 1)
        script = (
            "(()=>{"
            "let links=[...document.querySelectorAll('a#video-title,a.yt-simple-endpoint[href*=\"watch\"]')];"
            "links=[...new Map(links.filter(a=>a.href&&a.href.includes('watch')).map(a=>[a.href,a])).values()];"
            f"let a=links[{index}];"
            "if(a){a.scrollIntoView({block:'center'});setTimeout(()=>a.click(),150);}"
            "})()"
        )
        return execute_browser_script(script)
    if text:
        return click_page_text(text)
    return False


def search_current_website(search_text):
    script = (
        "(()=>{"
        f"const q={js_string(search_text)};"
        "function visible(e){const r=e.getBoundingClientRect();return r.width>8&&r.height>8&&r.bottom>0&&r.top<innerHeight&&getComputedStyle(e).visibility!=='hidden'&&getComputedStyle(e).display!=='none'}"
        "function label(e){return ((e.getAttribute('aria-label')||'')+' '+(e.placeholder||'')+' '+(e.title||'')+' '+(e.innerText||'')).toLowerCase()}"
        "function fill(input){input.focus();input.click();input.value=q;input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',which:13,keyCode:13,bubbles:true}));input.dispatchEvent(new KeyboardEvent('keyup',{key:'Enter',code:'Enter',which:13,keyCode:13,bubbles:true}));}"
        "let inputs=[...document.querySelectorAll('input,textarea,[contenteditable=true]')].filter(visible);"
        "let searchInput=inputs.find(e=>/search|find/.test(label(e))||e.type==='search')||inputs.find(e=>e.tagName==='INPUT'||e.tagName==='TEXTAREA'||e.isContentEditable);"
        "if(searchInput){fill(searchInput);return;}"
        "let buttons=[...document.querySelectorAll('button,a,[role=button],div,span')].filter(visible);"
        "let searchButton=buttons.find(e=>/search|find/.test(label(e)));"
        "if(searchButton){searchButton.click();setTimeout(()=>{let again=[...document.querySelectorAll('input,textarea,[contenteditable=true]')].filter(visible);let i=again.find(e=>/search|find/.test(label(e))||e.type==='search')||again[0];if(i)fill(i);},700);}"
        "})()"
    )
    return execute_browser_script(script)


def focus_website_search():
    script = (
        "(()=>{"
        "function visible(e){const r=e.getBoundingClientRect();return r.width>8&&r.height>8&&r.bottom>0&&r.top<innerHeight&&getComputedStyle(e).visibility!=='hidden'&&getComputedStyle(e).display!=='none'}"
        "function label(e){return ((e.getAttribute('aria-label')||'')+' '+(e.placeholder||'')+' '+(e.title||'')+' '+(e.innerText||'')).toLowerCase()}"
        "let inputs=[...document.querySelectorAll('input,textarea,[contenteditable=true]')].filter(visible);"
        "let searchInput=inputs.find(e=>/search|find/.test(label(e))||e.type==='search');"
        "if(searchInput){searchInput.focus();searchInput.click();return;}"
        "let buttons=[...document.querySelectorAll('button,a,[role=button],div,span')].filter(visible);"
        "let searchButton=buttons.find(e=>/search|find/.test(label(e)));"
        "if(searchButton){searchButton.click();}"
        "})()"
    )
    return execute_browser_script(script)


def play_current_website_result(target=""):
    if not target:
        return click_page_text("play")
    return click_page_text(target)


def set_page_zoom(percent):
    script = f"(()=>{{document.body.style.zoom='{percent}%';}})()"
    return execute_browser_script(script)


def improve_message_text(text):
    cleaned = text.strip()
    if not cleaned:
        return ""
    cleaned = cleaned[0].upper() + cleaned[1:]
    if not cleaned.endswith((".", "!", "?")):
        cleaned += "."
    replacements = {
        "plz": "please",
        "pls": "please",
        "u": "you",
        "ur": "your",
        "msg": "message",
    }
    words = [replacements.get(word.lower(), word) for word in cleaned.split()]
    return " ".join(words)


def match_chrome_profile(spoken_profile, profiles):
    spoken_profile = normalize_query(spoken_profile)
    if not spoken_profile:
        return None

    for profile in profiles:
        if spoken_profile in profile["match_text"]:
            return profile

    spoken_words = [word for word in spoken_profile.split() if len(word) > 1]
    best_profile = None
    best_score = 0
    for profile in profiles:
        score = sum(1 for word in spoken_words if word in profile["match_text"])
        if score > best_score:
            best_score = score
            best_profile = profile
    return best_profile if best_score else None


def init_speech_engine():
    return None


def windows_speak(audio):
    escaped_audio = str(audio).replace("'", "''")
    voice_list = "@(" + ",".join(f"'{voice}'" for voice in SPEECH_VOICE_NAMES) + ")"
    if USE_DIRECT_WINDOWS_SPEECH:
        direct_command = (
            "Add-Type -AssemblyName System.Speech; "
            "$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "$speaker.SetOutputToDefaultAudioDevice(); "
            "$speaker.Volume = 100; "
            f"$speaker.Rate = {SPEECH_RATE}; "
            f"$voices = {voice_list}; "
            "foreach ($voice in $voices) { try { $speaker.SelectVoice($voice); break } catch {} }; "
            f"$speaker.Speak('{escaped_audio}'); "
            "$speaker.Dispose()"
        )
        direct_result = subprocess.Popen(
            ["powershell.exe", "-NoLogo", "-NoProfile", "-Sta", "-ExecutionPolicy", "Bypass", "-Command", direct_command],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        worker = QThread.currentThread()
        if isinstance(worker, MainThread):
            worker.speaker = direct_result
            if worker.cancelled():
                direct_result.terminate()
        try:
            direct_result.wait(timeout=max(15, len(str(audio)) // 8 + 10))
        finally:
            if direct_result.poll() is None:
                direct_result.kill()
                direct_result.wait()
            if isinstance(worker, MainThread):
                worker.speaker = None
                worker.check_cancelled()
        if direct_result.returncode == 0:
            print("direct windows speech: success")
            return True
        print("Direct speech failed", direct_result.returncode)

    wav_path = os.path.join(tempfile.gettempdir(), f"darvik_speech_{uuid.uuid4().hex}.wav")
    escaped_path = wav_path.replace("'", "''")
    command = (
        "Add-Type -AssemblyName System.Speech; "
        "$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$speaker.Volume = 100; "
        f"$speaker.Rate = {SPEECH_RATE}; "
        f"$voices = {voice_list}; "
        "foreach ($voice in $voices) { try { $speaker.SelectVoice($voice); break } catch {} }; "
        f"$speaker.SetOutputToWaveFile('{escaped_path}'); "
        f"$speaker.Speak('{escaped_audio}'); "
        "$speaker.Dispose()"
    )
    result = subprocess.run(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-Sta", "-ExecutionPolicy", "Bypass", "-Command", command],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"windows speech failed: {result.stderr.strip()}")
        return False

    if not os.path.exists(wav_path) or os.path.getsize(wav_path) == 0:
        print(f"speech wav was not created correctly: {wav_path}")
        return False
    print(f"speech wav ready: {wav_path} ({os.path.getsize(wav_path)} bytes)")

    if USE_DESKTOP_MEDIA_PLAYER_FOR_SPEECH:
        return play_wav_with_desktop_player(wav_path)

    play_command = (
        f"$player = New-Object System.Media.SoundPlayer '{escaped_path}'; "
        "$player.Load(); "
        "$player.PlaySync(); "
        "$player.Dispose()"
    )
    play_result = subprocess.run(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-Sta", "-ExecutionPolicy", "Bypass", "-Command", play_command],
        check=False,
        capture_output=True,
        text=True,
    )
    if play_result.returncode != 0:
        print(f"audio playback failed: {play_result.stderr.strip()}")
        return False
    return True


def get_windows_media_player_path():
    candidates = [
        os.path.join(os.environ.get("PROGRAMFILES", ""), "Windows Media Player", "wmplayer.exe"),
        os.path.join(os.environ.get("PROGRAMFILES(X86)", ""), "Windows Media Player", "wmplayer.exe"),
    ]
    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return candidate
    return None


def get_wav_duration_seconds(wav_path):
    try:
        import wave

        with wave.open(wav_path, "rb") as wav_file:
            frames = wav_file.getnframes()
            rate = wav_file.getframerate()
            return frames / float(rate)
    except Exception as exc:
        print(f"could not read wav duration: {exc}")
        return 3


def play_wav_with_desktop_player(wav_path):
    player_path = get_windows_media_player_path()
    if player_path:
        try:
            process = subprocess.Popen(
                [player_path, "/play", "/close", wav_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            duration = min(get_wav_duration_seconds(wav_path) + 1.0, 15)
            try:
                process.wait(timeout=duration)
            except subprocess.TimeoutExpired:
                print("speech player still running after expected duration")
            return True
        except Exception as exc:
            print(f"windows media player playback failed: {exc}")

    try:
        os.startfile(wav_path)
        time.sleep(min(get_wav_duration_seconds(wav_path) + 0.8, 12))
        return True
    except Exception as exc:
        print(f"default wav playback failed: {exc}")
        return False


def speaker_test_beep():
    subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-Sta",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            "[console]::beep(900,300); Start-Sleep -Milliseconds 100; [console]::beep(1200,300)",
        ],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


class InterruptedCommand(Exception):
    pass


def speak(audio):
    print(f"Darvik: {audio}")
    worker = QThread.currentThread()
    if isinstance(worker, MainThread):
        worker.check_cancelled()
        worker.status.emit("Speaking", str(audio))
    try:
        spoke = windows_speak(audio)
    except (OSError, subprocess.SubprocessError):
        spoke = False
    if isinstance(worker, MainThread):
        worker.status.emit("Working", "" if spoke else "Speech failed. Check Windows audio.")
    print(f"speech output result: {spoke}")


def talk(text):
    speak(text)


def spoken_command(text):
    text = normalize_query(text).replace("।", "").strip()
    for word, english in {
        "धार्मिक":"darvik","दार्विक":"darvik","डार्विक":"darvik","दारविक":"darvik",
        "फाइल एक्सप्लोरर":"file explorer","फ़ाइल एक्सप्लोरर":"file explorer",
        "होम पेज":"home page","होम":"home","दिस पीसी":"this pc",
        "डाउनलोड्स":"downloads","डॉक्यूमेंट्स":"documents","डेस्कटॉप":"desktop",
        "फोल्डर्स":"folders","फोल्डर":"folder","फ़ोल्डर":"folder","फाइल":"file",
        "फ़ाइल":"file","पहला":"first","पहले":"first","दूसरा":"second","दूसरे":"second",
        "तीसरा":"third","तीसरे":"third","pehla":"first","dusra":"second","teesra":"third",
        "ओपन करो":"open","ओपन":"open","खोल दो":"open","खोलो":"open","खोलना":"open",
        "सेलेक्ट करो":"select","सिलेक्ट करो":"select","चुनो":"select","चुन लो":"select",
        "select karo":"select","open karo":"open","khol do":"open","kholo":"open",
        "में जाओ":"","के अंदर जाओ":"","जाग जाओ":"wake up","सुनना बंद करो":"stop listening",
        "रुको":"stop","आवाज बढ़ाओ":"volume up","आवाज कम करो":"volume down",
        "समय बताओ":"what is the time","फोल्डर दिखाओ":"list folders"
    }.items():
        text = re.sub(r"(?<!\S)"+word+r"(?!\S)", english, text)
    text = " ".join(text.split())
    text = re.sub(r"^(darvik )?(?:ये|यह|इस|ye|yeh|this) (folder|file) (?:को |ko )?(select|open)$",r"\1\3 focused \2",text)
    text = re.sub(r"^(darvik )?(select|open) this (folder|file)$",r"\1\2 focused \3",text)
    text = re.sub(r"^(darvik )?(?:home|home page) (?:में|के अंदर|mein|me) ", r"\1", text)
    text = re.sub(r"^(darvik )?(.+?) (?:को |ko )?(open|select)$",r"\1\3 \2",text)
    return text


def normalize_query(query):
    query = query.lower().strip()
    query = query.replace("wake-up", "wake up")
    query = re.sub(r"[^a-z0-9\u0900-\u097f\s]", " ", query)
    query = re.sub(r"\s+", " ", query).strip()
    return query


def has_any(query, phrases):
    return any(phrase in query for phrase in phrases)


def sounds_like(query, phrase, limit=0.72):
    return difflib.SequenceMatcher(None, query, phrase).ratio() >= limit


def phrase_in_query(query, phrase):
    if len(phrase.split()) == 1 and len(phrase) <= 3:
        return re.search(rf"\b{re.escape(phrase)}\b", query) is not None
    return phrase in query


def sounds_like_any(query, phrases, limit=0.72):
    return any(sounds_like(query, phrase, limit) or phrase_in_query(query, phrase) for phrase in phrases)


def remove_words(query, words):
    for word in words:
        query = query.replace(word, " ")
    return re.sub(r"\s+", " ", query).strip()


def strip_polite_command_prefix(query):
    query = normalize_query(query)
    prefixes = [
        "can you please ",
        "could you please ",
        "would you please ",
        "will you please ",
        "please can you ",
        "please could you ",
        "can you ",
        "could you ",
        "would you ",
        "will you ",
        "please ",
        "i want you to ",
        "i need you to ",
        "i want to ",
        "i need to ",
    ]
    changed = True
    while changed:
        changed = False
        for prefix in prefixes:
            if query.startswith(prefix):
                query = query.replace(prefix, "", 1).strip()
                changed = True
                break
    query = re.sub(r"\b(for me|please)$", "", query).strip()
    return query


def get_app_name(query, action):
    app_name = query
    action_words = [
        f"{action} ",
        "please ",
        "darvik ",
        "application",
        "app",
        "software",
        "program",
        "the ",
    ]
    app_name = remove_words(app_name, action_words)
    return app_name.strip()


def get_text_after(query, starters):
    for starter in starters:
        if query.startswith(starter):
            return query.replace(starter, "", 1).strip()
    return ""


def spoken_number(query, default=1):
    numbers = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
    }
    digit_match = re.search(r"\b(\d+)\b", query)
    if digit_match:
        return max(1, min(10, int(digit_match.group(1))))
    for word, value in numbers.items():
        if word in query:
            return value
    return default


def ordinal_number(query, default=1):
    ordinals = {
        "first": 1,
        "second": 2,
        "third": 3,
        "fourth": 4,
        "fifth": 5,
        "sixth": 6,
        "seventh": 7,
        "eighth": 8,
        "ninth": 9,
        "tenth": 10,
    }
    for word, value in ordinals.items():
        if word in query:
            return value
    return spoken_number(query, default=default)


def extract_percent(query):
    match = re.search(r"\b(\d{1,3})\s*(percent|percentage|%)?\b", query)
    if not match:
        return None
    return max(0, min(100, int(match.group(1))))


def save_screenshot():
    folder = os.path.join(PROJECT_DIR, "screenshots")
    os.makedirs(folder, exist_ok=True)
    filename = datetime.datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png")
    path = os.path.join(folder, filename)
    image = pyautogui.screenshot()
    image.save(path)
    return path


def safe_filename(text):
    text = normalize_query(text) or "android_request"
    text = re.sub(r"[^a-z0-9_-]+", "_", text)
    return text[:60].strip("_") or "android_request"


def create_android_starter(project_name, command_text, figma_link, attachments):
    project_slug = safe_filename(project_name).replace("_", "")
    if not project_slug:
        project_slug = "DarvikAndroidApp"
    package_name = f"com.darvik.{safe_filename(project_name).replace('_', '').lower() or 'androidapp'}"
    project_dir = os.path.join(DEVELOPER_WORKSPACE, "android_projects", project_slug)
    app_dir = os.path.join(project_dir, "app")
    source_dir = os.path.join(app_dir, "src", "main", "java", *package_name.split("."))
    os.makedirs(source_dir, exist_ok=True)

    files = {
        os.path.join(project_dir, "settings.gradle"): f"pluginManagement {{ repositories {{ google(); mavenCentral(); gradlePluginPortal() }} }}\ndependencyResolutionManagement {{ repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories {{ google(); mavenCentral() }} }}\nrootProject.name='{project_slug}'\ninclude ':app'\n",
        os.path.join(project_dir, "build.gradle"): "plugins {\n    id 'com.android.application' version '8.7.3' apply false\n    id 'org.jetbrains.kotlin.android' version '2.0.21' apply false\n}\n",
        os.path.join(app_dir, "build.gradle"): f"plugins {{\n    id 'com.android.application'\n    id 'org.jetbrains.kotlin.android'\n}}\n\nandroid {{\n    namespace '{package_name}'\n    compileSdk 35\n\n    defaultConfig {{\n        applicationId '{package_name}'\n        minSdk 24\n        targetSdk 35\n        versionCode 1\n        versionName '1.0'\n    }}\n}}\n",
        os.path.join(app_dir, "src", "main", "AndroidManifest.xml"): f"<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\">\n    <application android:theme=\"@style/AppTheme\" android:label=\"{project_name}\">\n        <activity android:name=\".{project_slug}Activity\" android:exported=\"true\">\n            <intent-filter>\n                <action android:name=\"android.intent.action.MAIN\" />\n                <category android:name=\"android.intent.category.LAUNCHER\" />\n            </intent-filter>\n        </activity>\n    </application>\n</manifest>\n",
        os.path.join(app_dir, "src", "main", "res", "values", "styles.xml"): "<resources>\n    <style name=\"AppTheme\" parent=\"android:style/Theme.Material.Light.NoActionBar\" />\n</resources>\n",
        os.path.join(source_dir, f"{project_slug}Activity.kt"): f"package {package_name}\n\nimport android.app.Activity\nimport android.os.Bundle\nimport android.widget.LinearLayout\nimport android.widget.TextView\n\nclass {project_slug}Activity : Activity() {{\n    override fun onCreate(savedInstanceState: Bundle?) {{\n        super.onCreate(savedInstanceState)\n        val root = LinearLayout(this).apply {{\n            orientation = LinearLayout.VERTICAL\n            setPadding(32, 32, 32, 32)\n        }}\n        root.addView(TextView(this).apply {{\n            text = \"{project_name}\"\n            textSize = 24f\n        }})\n        root.addView(TextView(this).apply {{\n            text = \"Darvik generated starter. Replace this screen using the attached UI reference and Figma notes.\"\n            textSize = 16f\n        }})\n        setContentView(root)\n    }}\n}}\n",
        os.path.join(project_dir, "DARVIK_ANDROID_BRIEF.md"): f"# {project_name}\n\n## Command\n{command_text or 'No command provided.'}\n\n## Figma Link\n{figma_link or 'No Figma link provided.'}\n\n## Attached Files\n" + "\n".join(f"- {path}" for path in attachments) + "\n\n## Next Steps\n- Inspect screenshots and Figma link.\n- Convert UI into Android screens.\n- Add backend/API requirements.\n- Build, run, and iterate.\n",
    }

    for path, content in files.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(content)
    return project_dir


def save_developer_request(command_text, figma_link, attachment_paths):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    title = safe_filename(command_text[:50] if command_text else "android_development")
    request_dir = os.path.join(DEVELOPER_WORKSPACE, "requests", f"{timestamp}_{title}")
    files_dir = os.path.join(request_dir, "attachments")
    os.makedirs(files_dir, exist_ok=True)

    copied_files = []
    for path in attachment_paths:
        if os.path.exists(path):
            destination = os.path.join(files_dir, os.path.basename(path))
            try:
                shutil.copy2(path, destination)
                copied_files.append(destination)
            except Exception as exc:
                print(f"could not copy attachment {path}: {exc}")

    request = {
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "type": "android_development",
        "command": command_text,
        "figma_link": figma_link,
        "attachments": copied_files,
    }
    with open(os.path.join(request_dir, "request.json"), "w", encoding="utf-8") as file:
        json.dump(request, file, indent=2)
    with open(os.path.join(request_dir, "README.md"), "w", encoding="utf-8") as file:
        file.write(
            f"# Android Development Request\n\n"
            f"## Command\n{command_text or 'No command provided.'}\n\n"
            f"## Figma Link\n{figma_link or 'No Figma link provided.'}\n\n"
            f"## Attachments\n" + "\n".join(f"- {path}" for path in copied_files) + "\n"
        )
    return request_dir, copied_files


def acknowledge():
    speak("okay sir, i will do")


def clean_question(query):
    starters = [
        "tell me about",
        "what is",
        "what are",
        "who is",
        "who are",
        "where is",
        "give me information about",
        "search about",
        "search",
    ]
    for starter in starters:
        if query.startswith(starter):
            return query.replace(starter, "", 1).strip()
    return query.strip()


def extract_weather_city(query):
    query = re.sub(r"\b(weather|temperature|what is|current|today|outside|the)\b", " ", query)
    query = re.sub(r"\bin my city\b", " ", query)
    query = re.sub(r"\bin\b", " ", query)
    city = re.sub(r"\s+", " ", query).strip()
    return city or "vadodara"


def get_weather_report(city):
    try:
        response = requests.get(f"https://wttr.in/{city}?format=3", timeout=8)
        if response.ok and response.text.strip():
            return response.text.strip()
    except Exception as exc:
        print(f"weather lookup failed: {exc}")
    return None


def lookup_title(topic):
    headers = {"User-Agent": "DarvikAssistant/1.0 (personal desktop voice assistant)"}
    try:
        result = requests.get("https://en.wikipedia.org/w/rest.php/v1/search/page",
                              params={"q": topic, "limit": 3}, headers=headers, timeout=5)
        result.raise_for_status()
        for page in result.json()["pages"]:
            title = normalize_query(page["title"]).replace(" ", "")
            if title != normalize_query(topic).replace(" ", ""):
                continue
            response = requests.get("https://en.wikipedia.org/w/api.php", headers=headers,
                params={"action":"query", "format":"json", "prop":"extracts", "exintro":1,
                        "explaintext":1, "exsentences":2, "pageids":page["id"]}, timeout=6)
            response.raise_for_status()
            return response.json()["query"]["pages"][str(page["id"])]["extract"][:600]
    except brain.ERRORS as exc:
        print("Title lookup failed:", type(exc).__name__)
    return None


def get_web_answer(topic):
    topic = topic.strip()
    if not topic:
        return None

    try:
        answer = wikipedia.summary(topic, sentences=2, auto_suggest=True)
        if answer:
            return answer
    except Exception as exc:
        print(f"wikipedia lookup failed: {exc}")

    try:
        response = requests.get(
            "https://api.duckduckgo.com/",
            params={
                "q": topic,
                "format": "json",
                "no_html": 1,
                "skip_disambig": 1,
            },
            timeout=10,
            headers={"User-Agent": "DarvikAssistant/1.0"},
        )
        if response.ok:
            data = response.json()
            for field in ["AbstractText", "Answer", "Definition"]:
                value = data.get(field)
                if value:
                    return value
            related = data.get("RelatedTopics", [])
            for item in related:
                if isinstance(item, dict) and item.get("Text"):
                    return item["Text"]
    except Exception as exc:
        print(f"web answer lookup failed: {exc}")

    return None


def ask_coding_model(prompt, context=""):
    full_prompt = (
        "You are Darvik's local senior coding assistant. "
        "Help with Android Studio, Visual Studio, backend, UI implementation, debugging, and build errors. "
        "Give practical steps and code when useful.\n\n"
        f"Context:\n{context or 'No extra context provided.'}\n\n"
        f"User request:\n{prompt}"
    )
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": CODING_MODEL,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "num_ctx": 16384,
                },
            },
            timeout=180,
        )
        if response.ok:
            data = response.json()
            return data.get("response", "").strip()
        return f"Ollama returned error {response.status_code}: {response.text[:500]}"
    except Exception as exc:
        return (
            "Ollama coding model is not ready. Install Ollama, then run "
            f"`ollama pull {CODING_MODEL}`. "
            f"Details: {exc}"
        )


def save_coding_ai_response(prompt, response):
    folder = os.path.join(DEVELOPER_WORKSPACE, "ai_responses")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, datetime.datetime.now().strftime("coding_ai_%Y%m%d_%H%M%S.md"))
    with open(path, "w", encoding="utf-8") as file:
        file.write(f"# Darvik Coding AI Response\n\n## Prompt\n{prompt}\n\n## Response\n{response}\n")
    return path


def get_time_answer():
    now = datetime.datetime.now()
    return now.strftime("sir, the time is %I:%M %p")


def is_pause_command(query):
    pause_phrases = [
        "stop",
        "stop working",
        "go to sleep",
        "sleep mode",
        "please sleep",
        "sleep now",
        "stop listening",
        "go silent",
        "be quiet",
        "pause listening",
        "take rest",
    ]
    return query in pause_phrases or strip_polite_command_prefix(query) in pause_phrases


def volume_direction(query):
    text = strip_polite_command_prefix(query)
    text = re.sub(r"^(?:hey |okay |ok )?(?:darvik |dravik )?", "", text)
    text = strip_polite_command_prefix(text)
    text = re.sub(r"\b(?:the|my|system|computer|speaker|pc|a little|a bit|some more)\b", " ", text)
    text = " ".join(text.split())
    noun = r"(?:volume|sound|audio|volum|volumes)(?: level)?"
    for direction, verb, adjective in [("up", "increase|raise|boost", "louder"),
                                       ("down", "decrease|reduce|lower", "quieter|softer")]:
        if re.fullmatch(rf"(?:(?:{verb}) {noun}|(?:turn )?{noun} {direction}|"
                        rf"(?:turn )?{direction} {noun}|make (?:it|{noun}) (?:{adjective})|"
                        rf"{adjective})", text):
            return direction
    return None


def is_exit_command(query):
    exit_phrases = [
        "exit",
        "quit",
        "close darvik",
        "exit darvik",
        "quit darvik",
        "shutdown darvik",
    ]
    return query in exit_phrases or any(phrase in query for phrase in exit_phrases[2:])


def open_application(app_name):
    app_name = app_name.strip()
    if not app_name:
        speak("which application should i open")
        return

    app_info = APP_ALIASES.get(app_name)
    if app_info:
        target = app_info["target"]
        try:
            acknowledge()
            if app_info["type"] == "shortcut_or_url":
                if not open_shortcut_app(target):
                    open_web_url("https://web.whatsapp.com")
            elif app_info["type"] == "url":
                open_web_url(target)
            else:
                os.startfile(target)
            speak(f"opening {app_name}")
        except Exception as exc:
            print(f"could not open {app_name}: {exc}")
            speak(f"i could not open {app_name}")
        return

    if open_start_app(app_name) or open_shortcut_app(app_name):
        return

    try:
        acknowledge()
        subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", f"Start-Process '{app_name}'"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        speak(f"opening {app_name}")
    except Exception as exc:
        print(f"could not open {app_name}: {exc}")
        if not open_start_app(app_name) and not open_shortcut_app(app_name):
            speak(f"i could not open {app_name}")


def close_application(app_name):
    app_name = app_name.strip()
    if not app_name:
        speak("which application should i close")
        return

    app_info = APP_ALIASES.get(app_name)
    process_name = app_info["process"] if app_info else app_name
    if not process_name.endswith(".exe"):
        process_name = f"{process_name}.exe"

    result = subprocess.run(
        ["taskkill", "/f", "/im", process_name],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if result.returncode == 0:
        acknowledge()
        speak(f"closed {app_name}")
    else:
        speak(f"i could not find {app_name} running")


def get_pywhatkit():
    try:
        import pywhatkit

        return pywhatkit
    except Exception as exc:
        print(f"pywhatkit unavailable: {exc}")
        speak("internet feature is not available right now")
        return None


def wishMe():
    hour = int(datetime.datetime.now().hour)
    if 0 <= hour < 12:
        greeting = "good morning sir"
    elif 12 <= hour < 18:
        greeting = "good afternoon sir"
    else:
        greeting = "good evening sir"

    speak(f"{greeting}. Darvik ready")


class MainThread(QThread):
    status = QtCore.pyqtSignal(str, str)
    level = QtCore.pyqtSignal(float)

    def __init__(self):
        super().__init__()
        self.muted = False
        self.vision = False
        self.speaker = self.listener = None
        self.interrupted = False
        self.busy = False
        self.running = True
        self.awake = True
        self.recognizer = sr.Recognizer()
        self.recognizer.operation_timeout = 8
        self.microphone = None
        self.is_calibrated = False
        self.missed_count = 0
        self.has_announced_ready = False
        self.active_chat_app = None
        self.current_folder = None
        self.selected_paths = []
        self.last_listed_items = []
        self.pending_item_matches = []
        self.pending_item_action = "open"

    def choose_microphone_index(self):
        try:
            names = sr.Microphone.list_microphone_names()
        except Exception as exc:
            print(f"could not list microphones: {exc}")
            return None

        print("available microphones:")
        for index, name in enumerate(names):
            print(f"{index}: {name}")

        bad_words = ["output", "speaker", "stereo mix", "mapper"]
        good_words = ["microphone", "mic", "array", "headset", "realtek"]
        for index, name in enumerate(names):
            lower_name = name.lower()
            if any(word in lower_name for word in bad_words):
                continue
            if any(word in lower_name for word in good_words):
                print(f"selected microphone: {index}: {name}")
                return index
        return None

    def run(self):
        try:
            self.start_stop_listener()
            self.TaskExecution()
        except Exception as exc:
            print("Assistant stopped:", exc)
            self.status.emit("Offline", "Check microphone access and retry.")
        finally:
            self.close_listener()

    def cancelled(self):
        return self.interrupted or self.muted or not self.running

    def check_cancelled(self):
        if self.cancelled():
            raise InterruptedCommand()

    def interrupt(self, sleep=True):
        self.interrupted = True
        if sleep:
            self.awake = False
        process = self.speaker
        if process and process.poll() is None:
            process.terminate()
        self.status.emit("Sleeping" if sleep else "Listening", "")

    def close_listener(self):
        process, self.listener = self.listener, None
        if process and process.poll() is None:
            process.terminate()
            process.wait(timeout=3)

    def start_stop_listener(self):
        try:
            process = subprocess.Popen(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                 Path(PROJECT_DIR, "stop_listener.ps1").read_text(encoding="ascii")],
                env=dict(os.environ, DARVIK_PARENT=str(os.getpid())),
                stdout=subprocess.PIPE, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
        except OSError:
            print("Offline stop listener unavailable")
            return
        self.listener = process

        def monitor():
            for line in process.stdout:
                if (line.strip() == "stop" and process is self.listener and self.busy
                        and self.awake and not self.muted):
                    self.interrupt(sleep=False)
        threading.Thread(target=monitor, daemon=True).start()

    def stop(self):
        self.running = False
        self.interrupt()

    def setup_microphone(self):
        if self.microphone is None:
            self.status.emit("Starting", "Checking Windows microphone")
            self.microphone = sr.Microphone()

        if self.is_calibrated:
            return True

        try:
            with self.microphone as source:
                print("adjusting microphone for background noise...")
                self.recognizer.dynamic_energy_threshold = True
                self.recognizer.pause_threshold = .95
                self.recognizer.phrase_threshold = .18
                self.recognizer.non_speaking_duration = 0.55
                self.recognizer.adjust_for_ambient_noise(source, duration=0.9)
                self.recognizer.energy_threshold = max(65, int(self.recognizer.energy_threshold * .85))
            self.is_calibrated = True
            print(f"microphone ready, energy threshold: {self.recognizer.energy_threshold}")
            return True
        except OSError as exc:
            print(f"microphone unavailable: {exc}")
            speak("microphone is not available. please check your input device")
            return False

    def takeCommand(self):
        heard = self.listen_once()
        if self.busy and self.awake and is_pause_command(normalize_query(heard)):
            self.interrupt()
        self.check_cancelled()
        return heard

    def listen_once(self):
        if not self.setup_microphone():
            time.sleep(2)
            return "None"

        try:
            with self.microphone as source:
                self.status.emit("Listening" if self.awake else "Sleeping", "")
                read = source.stream.read

                def metered_read(size):
                    if self.cancelled():
                        raise sr.WaitTimeoutError()
                    data = read(size)
                    samples = array("h", data)
                    peak = max(map(abs, samples), default=0)
                    self.level.emit(min(1.0, peak / max(1200, self.recognizer.energy_threshold * 10)))
                    return data

                source.stream.read = metered_read
                print("listening...")
                audio = self.recognizer.listen(
                    source,
                    timeout=8,
                    phrase_time_limit=18,
                )
        except sr.WaitTimeoutError:
            print("no voice detected")
            return "None"
        except OSError as exc:
            print(f"microphone error: {exc}")
            speak("microphone problem. please check input device")
            time.sleep(2)
            return "None"

        try:
            if self.muted or not self.running:
                return "None"
            self.status.emit("Recognizing", "")
            self.busy = True
            print("recognizing...")
            query = self.recognize_command(audio)
            if not query:
                raise sr.UnknownValueError()
            print(f"user said: {query}\n")
        except sr.UnknownValueError:
            print("could not understand audio")
            self.missed_count += 1
            return "None"
        except sr.RequestError as exc:
            print(f"speech recognition service error: {exc}")
            speak("speech recognition service is not responding")
            time.sleep(2)
            return "None"
        except Exception as exc:
            print(exc)
            print("say that again please...")
            return "None"
        self.missed_count = 0
        return query

    def recognize_command(self, audio):
        google_first = brain.google_first or not self.awake
        if not google_first:
            transcript = brain.transcribe(audio)
            if transcript:
                return transcript
        try:
            result = self.recognizer.recognize_google(audio, language=brain.language, show_all=True)
            options = result.get("alternative", []) if isinstance(result, dict) else []
            if options:
                return max(options, key=lambda item: item.get("confidence", 0)).get("transcript")
        except (sr.UnknownValueError, sr.RequestError, OSError):
            if not google_first or not self.awake:
                raise
        if google_first and self.awake:
            return brain.transcribe(audio)

    def is_wake_command(self, query):
        return bool(re.match(r"^(?:darvik|wake up darvik)(?: |$)", query))

    def handle_conversation(self, query):
        if not query:
            return True
        if sounds_like_any(query, ["good morning", "morning"], 0.70):
            speak("good morning sir. i am good. how are you")
            return True
        if sounds_like_any(query, ["good afternoon"], 0.70):
            speak("good afternoon. tell me what to do")
            return True
        if sounds_like_any(query, ["good evening"], 0.70):
            speak("good evening sir. tell me what to do")
            return True
        if query == "hi" or sounds_like_any(query, ["hello", "hi", "hey"], 0.70):
            speak("hello. how can i help you")
            return True
        if sounds_like_any(query, ["how are you", "how r you", "how are u"], 0.66):
            speak("i am good sir. how are you")
            return True
        if sounds_like_any(query, ["i am good", "i am fine", "i am okay", "i am great"], 0.70):
            speak("that is nice to hear sir. tell me what should i do")
            return True
        if sounds_like_any(query, ["i am sad", "i feel sad", "i am upset", "i am not good"], 0.70):
            speak("i am sorry sir. take a deep breath. i am here with you. tell me what happened")
            return True
        if sounds_like_any(query, ["i am happy", "i feel happy", "i am excited"], 0.70):
            speak("that is great sir. i am happy for you")
            return True
        if sounds_like_any(query, ["i am tired", "i feel tired", "i am stressed"], 0.70):
            speak("you should take a short break sir. drink water, relax for a minute, then we continue")
            return True
        if sounds_like_any(query, ["who are you", "what is your name"], 0.70):
            speak("i am darvik, your desktop assistant")
            return True
        if query in ("thank you", "thanks"):
            speak("you are welcome")
            return True
        if sounds_like_any(query, ["what are you doing"], 0.70):
            speak("i am ready for your commands")
            return True
        if sounds_like_any(query, ["can you hear me", "are you listening"], 0.70):
            speak("yes, i can hear you. tell me what to do")
            return True
        if sounds_like_any(query, ["talk to me", "reply me", "answer me"], 0.70):
            speak("yes, i am here. say a command or ask me something simple")
            return True
        if sounds_like_any(query, ["give me suggestion", "give me advice", "suggest me", "what should i do"], 0.68):
            speak("my suggestion is, choose one small task, finish it first, then move to the next. small progress becomes big progress")
            return True
        return False

    def handle_weather_command(self, query):
        if "weather" not in query and "temperature" not in query:
            return False

        city = extract_weather_city(query)
        speak(f"checking weather for {city}")
        report = get_weather_report(city)
        if report:
            speak(report)
        else:
            speak("sorry sir, i could not get the weather right now")
        return True

    def handle_time_command(self, query):
        if sounds_like_any(query, ["what is the time", "what time is it", "current time", "timing", "what is the timing"], 0.68):
            speak(get_time_answer())
            return True
        return False

    def handle_learning_command(self, query):
        starters = ["learn about ", "learn this ", "remember about ", "study about ", "save knowledge about "]
        topic = get_text_after(query, starters)
        if not topic:
            return False

        speak(f"okay sir, i am learning about {topic}")
        answer = get_web_answer(topic)
        if answer:
            remember_topic(topic, answer)
            speak(f"i learned about {topic}. {answer}")
        else:
            speak("sorry sir, i could not find enough information to learn that")
        return True

    def handle_memory_command(self, query):
        starters = ["what did you learn about ", "what you learned about ", "tell learned about "]
        topic = get_text_after(query, starters)
        if not topic:
            return False

        answer = find_memory_answer(topic)
        if answer:
            speak(answer)
        else:
            speak(f"i have not learned about {topic} yet")
        return True

    def handle_music_command(self, query):
        if not query.startswith("play ") and "play music" not in query and "play song" not in query:
            return False

        song = query
        for phrase in ["play music", "play song", "play the music", "play the song", "play"]:
            song = song.replace(phrase, " ", 1)
        song = song.strip()

        if song:
            speak(f"okay sir, playing {song}")
            open_web_url(get_youtube_video_url(song))
        else:
            speak("which song should i play")
            song = normalize_query(self.takeCommand())
            if song and song != "none":
                speak(f"okay sir, playing {song}")
                open_web_url(get_youtube_video_url(song))
            else:
                speak("i did not hear the song name")
        return True

    def handle_question_command(self, query):
        if not query.startswith("search about "):
            return False
        question_starters = ["what is", "what are", "who is", "who are", "where is", "tell me about", "search about"]
        if not any(query.startswith(starter) for starter in question_starters):
            return False

        topic = clean_question(query)
        if not topic:
            speak("what should i search sir")
            return True

        memory_answer = find_memory_answer(topic)
        if memory_answer:
            speak(memory_answer)
            return True

        speak(f"let me check {topic}")
        answer = get_web_answer(topic)
        if answer:
            speak(answer)
        else:
            speak("sorry sir, i could not find a clear answer for that")
        return True

    def handle_unknown_command(self, query):
        if len(query.split()) < 3 and not re.match(r"^(why|how|what|who|when|where|explain|define|tell|help|describe)\b", query):
            speak("Could you repeat the command?")
            return
        self.ask_brain(query)

    def handle_power_command(self, query):
        if has_any(query, ["shutdown the system", "shutdown my computer", "turn off my computer"]):
            acknowledge()
            speak("shutting down the system")
            os.system("shutdown /s /t 5")
            return True
        if has_any(query, ["restart the system", "restart my computer", "reboot my computer"]):
            acknowledge()
            speak("restarting the system")
            os.system("shutdown /r /t 5")
            return True
        if has_any(query, ["hibernate my computer", "hibernate the system"]):
            acknowledge()
            speak("hibernating the system")
            os.system("shutdown /h")
            return True
        if has_any(query, ["sleep my computer", "sleep the system", "put computer to sleep"]):
            acknowledge()
            speak("putting the system to sleep")
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            return True
        return False

    def handle_chrome_command(self, query):
        wants_chrome = "chrome" in query and has_any(query, ["open", "start", "launch"])
        if not wants_chrome:
            return False

        if "which" not in query and "profile" not in query:
            acknowledge()
            profile_directory = get_default_chrome_profile_directory()
            subprocess.Popen(
                [get_chrome_path(), f"--profile-directory={profile_directory}"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            speak(f"opening chrome profile {DEFAULT_CHROME_PROFILE_QUERY}")
            return True

        profiles = get_chrome_profiles()
        if not profiles:
            speak("which chrome profile should i open")
            profile_name = self.takeCommand()
            if profile_name and profile_name.lower() != "none":
                subprocess.Popen(
                    [get_chrome_path(), f"--profile-directory={profile_name}"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                speak(f"opening chrome {profile_name}")
            else:
                open_application("chrome")
            return True

        if len(profiles) == 1:
            open_chrome_profile(profiles[0])
            return True

        speak("which chrome profile should i open")
        profile_name = self.takeCommand()
        if not profile_name or profile_name.lower() == "none":
            speak("i did not hear the chrome profile")
            return True

        profile = match_chrome_profile(profile_name, profiles)
        if profile:
            open_chrome_profile(profile)
        else:
            speak("i could not match that chrome profile")
        return True

    def chat_app_from_query(self, query):
        if "team" in query:
            return "teams"
        if "whatsapp" in query or "whats app" in query:
            return "whatsapp"
        return self.active_chat_app or "whatsapp"

    def open_chat_app(self, app_name):
        app_name = "teams" if "team" in app_name else "whatsapp"
        self.active_chat_app = app_name
        acknowledge()
        speak(f"opening {app_name}")
        if app_name == "whatsapp":
            open_whatsapp_app_or_web()
        else:
            open_web_url(CHAT_APP_URLS[app_name])
        time.sleep(4 if app_name == "whatsapp" else 5)
        return True

    def open_chat_contact(self, contact, app_name=None):
        contact = normalize_query(contact)
        contact = remove_words(
            contact,
            [
                "with",
                "contact",
                "chat",
                "message",
                "whatsapp",
                "whats app",
                "teams",
                "microsoft teams",
                "to",
                "my",
                "in",
                "on",
            ],
        )
        if not contact:
            speak("which contact should i open")
            return False

        app_name = app_name or self.active_chat_app or "whatsapp"
        self.active_chat_app = app_name
        if app_name not in CHAT_APP_URLS:
            app_name = "whatsapp"

        if app_name == "whatsapp":
            open_whatsapp_app_or_web()
        else:
            open_web_url(CHAT_APP_URLS[app_name])
        time.sleep(3.5 if app_name == "whatsapp" else 4.5)
        if app_name == "whatsapp":
            pyautogui.hotkey("ctrl", "alt", "/")
        else:
            pyautogui.hotkey("ctrl", "e")
        time.sleep(0.4)
        pyperclip.copy(contact)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.6)
        pyautogui.press("enter")
        time.sleep(1.0)
        speak(f"opened chat with {contact}")
        return True

    def paste_chat_message(self, text, auto_send=False):
        final_text = improve_message_text(text)
        if not final_text:
            speak("what message should i write")
            return True
        acknowledge()
        pyperclip.copy(final_text)
        pyautogui.hotkey("ctrl", "v")
        if auto_send:
            time.sleep(0.3)
            pyautogui.press("enter")
            speak("sent")
        else:
            speak("i wrote the message. say send if it is okay")
        return True

    def attach_chat_file(self, file_query, kind="file", auto_send=False):
        file_query = normalize_query(file_query)
        use_recent_photo = kind == "photo" and has_any(file_query, ["latest", "last", "recent", "new photo", "screenshot"])
        if use_recent_photo:
            matches = find_recent_file(PHOTO_EXTENSIONS, max_matches=1)
        else:
            matches = find_file_or_folder(file_query, max_matches=1)
            if kind == "photo":
                matches = [path for path in matches if os.path.splitext(path)[1].lower() in PHOTO_EXTENSIONS] or matches

        if not matches:
            speak(f"i could not find that {kind}")
            return True

        if copy_files_to_clipboard([matches[0]]):
            acknowledge()
            pyautogui.hotkey("ctrl", "v")
            time.sleep(1.0)
            if auto_send:
                pyautogui.press("enter")
                speak(f"sent {kind}")
            else:
                speak(f"attached {kind}. say send when ready")
        else:
            speak(f"i could not attach the {kind}")
        return True

    def attach_selected_chat_file(self, contact="", kind="file", auto_send=False):
        selected_paths = [path for path in self.selected_paths if os.path.exists(path)]
        if not selected_paths:
            pyautogui.hotkey("ctrl", "c")
            time.sleep(0.6)
            selected_paths = get_clipboard_file_paths()
        if not selected_paths:
            speak("i could not read the selected file. please select the file in the folder first")
            return True

        if contact:
            app_name = self.chat_app_from_query(contact)
            if not self.open_chat_contact(contact, app_name=app_name):
                return True

        if not copy_files_to_clipboard(selected_paths):
            speak("i could not copy the selected file for attachment")
            return True

        acknowledge()
        pyautogui.hotkey("ctrl", "v")
        time.sleep(1.0)
        if auto_send:
            pyautogui.press("enter")
            speak(f"sent selected {kind}")
        else:
            speak(f"attached selected {kind}. say send when ready")
        return True

    def handle_chat_command(self, query):
        if query in [
            "open whatsapp",
            "open whatsapp web",
            "open whatsapp application",
            "open whatsapp app",
            "start whatsapp",
            "launch whatsapp",
            "setup whatsapp",
            "setup whatsapp web",
        ]:
            return self.open_chat_app("whatsapp")
        if query in ["open teams", "open microsoft teams", "start teams", "launch teams"]:
            return self.open_chat_app("teams")

        selected_send_match = re.match(
            r"send selected (photo|picture|image|file|document) to (.+)",
            query,
        )
        if selected_send_match:
            kind_word, contact = selected_send_match.groups()
            kind = "photo" if kind_word in ["photo", "picture", "image"] else "file"
            return self.attach_selected_chat_file(contact=contact, kind=kind, auto_send=True)

        selected_attach_match = re.match(
            r"(?:attach|add|upload) selected (photo|picture|image|file|document)(?: to (.+))?",
            query,
        )
        if selected_attach_match:
            kind_word, contact = selected_attach_match.groups()
            kind = "photo" if kind_word in ["photo", "picture", "image"] else "file"
            return self.attach_selected_chat_file(contact=contact or "", kind=kind, auto_send=False)

        send_match = re.match(
            r"send (?:a )?(?:(whatsapp|teams) )?(?:message )?to (.+?) (?:saying|that|message) (.+)",
            query,
        )
        if not send_match:
            send_match = re.match(
                r"send (whatsapp|teams) (?:message )?to (.+?) (?:saying|that|message) (.+)",
                query,
            )
        if send_match:
            app_word, contact, message = send_match.groups()
            app_name = "teams" if app_word and "team" in app_word else "whatsapp" if app_word else self.chat_app_from_query(query)
            if self.open_chat_contact(contact, app_name=app_name):
                return self.paste_chat_message(message, auto_send=True)
            return True

        draft_match = re.match(
            r"(?:message|write message to|compose message to|whatsapp message to|teams message to) (.+?) (?:saying|that|message) (.+)",
            query,
        )
        if draft_match:
            contact, message = draft_match.groups()
            app_name = self.chat_app_from_query(query)
            if self.open_chat_contact(contact, app_name=app_name):
                return self.paste_chat_message(message, auto_send=False)
            return True

        recent_photo_send_match = re.match(r"send (?:latest|last|recent) (photo|picture|image) to (.+)", query)
        if recent_photo_send_match:
            _, contact = recent_photo_send_match.groups()
            app_name = self.chat_app_from_query(query)
            if self.open_chat_contact(contact, app_name=app_name):
                return self.attach_chat_file("latest photo", kind="photo", auto_send=True)
            return True

        file_send_match = re.match(r"send (photo|picture|image|file|document) (.+?) to (.+)", query)
        if file_send_match:
            kind_word, file_query, contact = file_send_match.groups()
            kind = "photo" if kind_word in ["photo", "picture", "image"] else "file"
            app_name = self.chat_app_from_query(query)
            if self.open_chat_contact(contact, app_name=app_name):
                return self.attach_chat_file(file_query, kind=kind, auto_send=True)
            return True

        if re.match(r"(?:attach|add|upload) (?:latest|last|recent) (photo|picture|image)", query):
            return self.attach_chat_file("latest photo", kind="photo", auto_send=False)

        file_attach_match = re.match(r"(?:attach|add|upload) (photo|picture|image|file|document) (.+)", query)
        if file_attach_match:
            kind_word, file_query = file_attach_match.groups()
            kind = "photo" if kind_word in ["photo", "picture", "image"] else "file"
            return self.attach_chat_file(file_query, kind=kind, auto_send=False)

        open_chat_match = re.match(
            r"(?:open chat with|open whatsapp chat with|open teams chat with|search contact|find contact|chat with) (.+)",
            query,
        )
        if open_chat_match:
            app_name = self.chat_app_from_query(query)
            return self.open_chat_contact(open_chat_match.group(1), app_name=app_name)

        if query.startswith("open whatsapp chat "):
            return self.open_chat_contact(get_text_after(query, ["open whatsapp chat "]), app_name="whatsapp")
        if query.startswith("open teams chat "):
            return self.open_chat_contact(get_text_after(query, ["open teams chat "]), app_name="teams")

        return False

    def handle_web_command(self, query):
        if has_any(
            query,
            [
                "what can i open",
                "read page options",
                "show page options",
                "available buttons",
                "available links",
                "show site functions",
                "read site functions",
                "what is available on this site",
                "show website functions",
                "read website functions",
            ],
        ):
            options = copy_page_options_to_clipboard()
            if options:
                short_options = ". ".join(options.splitlines()[:8])
                speak(f"you can open: {short_options}")
                print(f"page options:\n{options}")
            else:
                speak("i could not read page options")
            return True

        if re.search(r"\b(click|open|choose|select|play) number \d+\b", query):
            number = ordinal_number(query)
            acknowledge()
            click_page_item_by_number(number)
            speak(f"opening number {number}")
            return True

        if re.search(r"\b(click|open|choose|select|play) (first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\d+) (result|link|button|option|item|video)\b", query):
            number = ordinal_number(query)
            acknowledge()
            click_page_item_by_number(number)
            speak(f"opening number {number}")
            return True

        if query.startswith("open link ") or query.startswith("open button ") or query.startswith("click ") or query.startswith("choose ") or query.startswith("select option "):
            target = get_text_after(query, ["open link ", "open button ", "click ", "choose ", "select option "])
            if target:
                acknowledge()
                click_page_text(target)
                speak(f"opening {target}")
            else:
                speak("which link should i open")
            return True

        if query.startswith("type ") and " in " in query:
            match = re.match(r"type (.+?) in (.+)", query)
            if match:
                text, field = match.groups()
                acknowledge()
                type_into_website_field(field, text)
                speak(f"typed in {field}")
                return True

        if query.startswith("write ") and " in " in query:
            match = re.match(r"write (.+?) in (.+)", query)
            if match:
                text, field = match.groups()
                acknowledge()
                type_into_website_field(field, text)
                speak(f"typed in {field}")
                return True

        if query.startswith("fill ") and " with " in query:
            match = re.match(r"fill (.+?) with (.+)", query)
            if match:
                field, text = match.groups()
                acknowledge()
                type_into_website_field(field, text)
                speak(f"filled {field}")
                return True

        if query in ["focus search", "open search box", "click search box"]:
            acknowledge()
            focus_website_search()
            speak("search box ready")
            return True

        browser_navigation = {
            "go back": ("alt", "left"),
            "back page": ("alt", "left"),
            "go forward": ("alt", "right"),
            "forward page": ("alt", "right"),
            "refresh page": ("ctrl", "r"),
            "reload page": ("ctrl", "r"),
            "stop loading": ("esc",),
            "full screen": ("f11",),
            "fullscreen": ("f11",),
            "exit full screen": ("f11",),
        }
        for phrase, keys in browser_navigation.items():
            if query == phrase:
                acknowledge()
                pyautogui.hotkey(*keys) if len(keys) > 1 else pyautogui.press(keys[0])
                speak("done")
                return True

        video_actions = {
            "play video": "play",
            "start video": "play",
            "pause video": "pause",
            "stop video": "pause",
            "mute video": "mute",
            "unmute video": "mute",
            "video fullscreen": "fullscreen",
            "make video fullscreen": "fullscreen",
            "skip forward": "forward",
            "forward ten seconds": "forward",
            "skip back": "back",
            "back ten seconds": "back",
        }
        for phrase, action in video_actions.items():
            if query == phrase:
                acknowledge()
                control_page_video(action)
                speak("done")
                return True

        if re.search(r"\bopen (first|second|third|fourth|fifth|\d+) video\b", query):
            words = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}
            match = re.search(r"\bopen (first|second|third|fourth|fifth|\d+) video\b", query)
            token = match.group(1)
            number = int(token) if token.isdigit() else words[token]
            acknowledge()
            open_youtube_result(number=number)
            speak(f"opening video {number}")
            return True

        if query.startswith("open video ") or query.startswith("open channel ") or query.startswith("open by title ") or query.startswith("open by author "):
            target = get_text_after(query, ["open video ", "open channel ", "open by title ", "open by author "])
            if target:
                acknowledge()
                open_youtube_result(text=target)
                speak(f"opening {target}")
            else:
                speak("which video should i open")
            return True

        if query.startswith("search website for ") or query.startswith("search this website for ") or query.startswith("search current website for ") or query.startswith("search in website "):
            search_text = get_text_after(
                query,
                ["search website for ", "search this website for ", "search current website for ", "search in website "],
            )
            if search_text:
                acknowledge()
                search_current_website(search_text)
                speak(f"searching this website for {search_text}")
            else:
                speak("what should i search on this website")
            return True

        if query.startswith("search hotstar for ") or query.startswith("search jio hotstar for ") or query.startswith("jio hotstar search "):
            search_text = get_text_after(query, ["search hotstar for ", "search jio hotstar for ", "jio hotstar search "])
            if search_text:
                acknowledge()
                open_web_url("https://www.hotstar.com/in/search")
                time.sleep(3)
                search_current_website(search_text)
                speak(f"searching JioHotstar for {search_text}")
            else:
                speak("what should i search on JioHotstar")
            return True

        if query.startswith("play result ") or query.startswith("play this ") or query.startswith("open result "):
            target = get_text_after(query, ["play result ", "play this ", "open result "])
            acknowledge()
            play_current_website_result(target)
            speak(f"playing {target}" if target else "playing")
            return True

        if query in ["play selected", "play this", "play video", "start video"]:
            acknowledge()
            pyautogui.press("enter")
            time.sleep(0.5)
            pyautogui.press("space")
            speak("playing")
            return True

        web_app_aliases = {
            "whatsapp": "https://web.whatsapp.com",
            "whatsapp web": "https://web.whatsapp.com",
            "teams": "https://teams.microsoft.com/v2/",
            "microsoft teams": "https://teams.microsoft.com/v2/",
            "gmail": "https://mail.google.com",
            "google mail": "https://mail.google.com",
            "youtube": "https://youtube.com",
            "instagram": "https://instagram.com",
            "facebook": "https://facebook.com",
            "jio hotstar": "https://www.hotstar.com/in",
            "hotstar": "https://www.hotstar.com/in",
            "telegram": "https://web.telegram.org",
            "chat gpt": "https://chatgpt.com",
            "chatgpt": "https://chatgpt.com",
            "github": "https://github.com",
            "google drive": "https://drive.google.com",
            "drive": "https://drive.google.com",
            "google docs": "https://docs.google.com",
            "google calendar": "https://calendar.google.com",
        }

        for app_name, url in web_app_aliases.items():
            if query in [f"open {app_name}", f"start {app_name}", f"launch {app_name}"]:
                acknowledge()
                speak(f"opening {app_name}")
                open_web_url(url)
                return True

        if (
            query.startswith("search youtube for ")
            or query.startswith("search on youtube for ")
            or query.startswith("search in youtube for ")
            or query.startswith("youtube search ")
            or query.startswith("youtube search for ")
            or query.startswith("search youtube ")
            or query.startswith("search on youtube ")
        ):
            search_text = get_text_after(
                query,
                [
                    "search youtube for ",
                    "search on youtube for ",
                    "search in youtube for ",
                    "youtube search for ",
                    "youtube search ",
                    "search youtube ",
                    "search on youtube ",
                ],
            )
            if search_text:
                acknowledge()
                speak(f"searching youtube for {search_text}")
                open_web_url(f"https://www.youtube.com/results?search_query={quote_plus(search_text)}")
            else:
                speak("what should i search on youtube")
            return True

        if query.startswith("search google for ") or query.startswith("google search "):
            search_text = get_text_after(query, ["search google for ", "google search "])
            if search_text:
                acknowledge()
                speak(f"searching google for {search_text}")
                open_web_url(f"https://www.google.com/search?q={quote_plus(search_text)}")
            else:
                speak("what should i search on google")
            return True

        if query.startswith("search for "):
            search_text = get_text_after(query, ["search for "])
            acknowledge()
            speak(f"searching google for {search_text}")
            open_web_url(f"https://www.google.com/search?q={quote_plus(search_text)}")
            return True

        if query.startswith("open website "):
            website = get_text_after(query, ["open website "])
            if website:
                acknowledge()
                speak(f"opening {website}")
                open_web_url(website.replace(" ", ""))
            else:
                speak("which website should i open")
            return True

        if query.startswith("open "):
            site = get_app_name(query, "open")
            app_info = APP_ALIASES.get(site)
            if app_info and app_info["type"] == "url":
                acknowledge()
                speak(f"opening {site}")
                open_web_url(app_info["target"])
                return True
            if "." in site and " " not in site:
                acknowledge()
                speak(f"opening {site}")
                open_web_url(site)
                return True

        return False

    def handle_desktop_command(self, query):
        direction = volume_direction(query)
        if direction:
            pyautogui.press("volume" + direction, presses=3, interval=.04)
            speak("Volume " + direction)
            return True
        if sounds_like_any(query, ["what can you do", "help", "show commands", "list commands"], 0.70):
            speak(HELP_TEXT)
            return True

        if self.handle_pending_item_choice(query):
            return True

        if has_any(query, ["take screenshot", "take a screenshot", "capture screen", "screen shot"]):
            acknowledge()
            path = save_screenshot()
            speak(f"screenshot saved")
            print(f"screenshot saved: {path}")
            return True

        if has_any(query, ["lock computer", "lock my computer", "lock screen"]):
            acknowledge()
            speak("locking computer")
            os.system("rundll32.exe user32.dll,LockWorkStation")
            return True

        if (self.last_listed_items or self.current_folder) and len(query) >= 3 and not any(
            query.startswith(prefix)
            for prefix in [
                "open ",
                "go ",
                "access ",
                "show ",
                "list ",
                "read ",
                "select ",
                "send ",
                "attach ",
                "close ",
                "search ",
                "play ",
                "what ",
                "who ",
                "where ",
                "how ",
                "why ",
            ]
        ):
            if self.open_or_select_context_item(query):
                return True

        named_setting_match = re.match(r"open (.+?) settings$", query)
        if named_setting_match and named_setting_match.group(1) not in ["my", "windows"]:
            setting = named_setting_match.group(1).strip()
            acknowledge()
            if open_windows_setting(setting):
                speak(f"opening {setting} settings")
            else:
                speak("i could not find that settings page")
            return True

        if (
            query in ["settings", "setting", "open settings", "open setting", "open my settings", "open windows settings", "system settings"]
            or query.startswith("open settings")
            or query.startswith("open setting")
            or query.startswith("open my settings")
            or query.startswith("open windows settings")
        ):
            setting = get_text_after(
                query,
                ["open windows settings", "open my settings", "open settings", "open setting", "system settings"],
            ).strip()
            if not setting:
                setting = "settings"
            acknowledge()
            if open_windows_setting(setting):
                speak("opening settings" if setting == "settings" else f"opening {setting} settings")
            else:
                speak("i could not find that settings page")
            return True

        if query.startswith("change ") and any(word in query for word in ["setting", "password", "wifi", "bluetooth", "sound", "display"]):
            setting = query.replace("change", "").replace("setting", "").strip()
            acknowledge()
            if open_windows_setting(setting):
                speak(f"opening {setting} settings")
            else:
                speak("i can open the settings page, but i will not change sensitive settings without you")
            return True

        navigation_match = re.match(
            r"(?:open|go to|go on|go in|access|show|bring me to|take me to) (.+)",
            query,
        )
        if navigation_match:
            raw_target = navigation_match.group(1)
            target = clean_navigation_target(raw_target)
            if target in ["desktop", "home desktop", "main desktop"]:
                acknowledge()
                if "folder" in raw_target:
                    path = KNOWN_FOLDERS["desktop"]
                    if open_path_in_explorer(path):
                        self.current_folder = path
                        speak("opening desktop folder")
                    else:
                        speak("i could not open desktop folder")
                else:
                    pyautogui.hotkey("win", "d")
                    speak("desktop")
                return True
            if target in ["desktop folder"]:
                target = "desktop"
            if has_any(target, ["this pc", "this p c", "pc", "p c", "my computer", "computer", "drives", "available drives"]):
                acknowledge()
                if open_this_pc():
                    drives = ", ".join(get_available_drives())
                    speak(f"opening this pc. available drives are {drives}" if drives else "opening this pc")
                else:
                    speak("i could not open this pc")
                return True
            drive_path = drive_path_from_query(target)
            if drive_path:
                acknowledge()
                if open_path_in_explorer(drive_path):
                    self.current_folder = drive_path
                    speak(f"opening {drive_path[0]} drive")
                else:
                    speak(f"i could not open {drive_path[0]} drive")
                return True
            if target in KNOWN_FOLDERS:
                acknowledge()
                path = KNOWN_FOLDERS[target]
                if open_path_in_explorer(path):
                    self.current_folder = path
                    speak(f"opening {target}")
                else:
                    speak(f"i could not open {target}")
                return True
            context_path = self.resolve_listed_or_current_item(target)
            if context_path:
                return self.open_or_select_context_item(target)

        if has_any(
            query,
            [
                "open this pc",
                "open this computer",
                "open my computer",
                "show this pc",
                "show my computer",
                "open computer",
                "go to this pc",
                "go on this pc",
                "go in this pc",
                "go to my computer",
                "go on my computer",
                "access pc",
                "this pc",
                "this p c",
                "my computer",
                "show drives",
                "open drives",
                "show available drives",
                "access this pc",
                "access my computer",
            ],
        ):
            acknowledge()
            if open_this_pc():
                drives = ", ".join(get_available_drives())
                speak(f"opening this pc. available drives are {drives}" if drives else "opening this pc")
            else:
                speak("i could not open this pc")
            return True

        if has_any(query, ["list drives", "read drives", "what drives", "which drives", "available drives"]):
            drives = ", ".join(get_available_drives())
            speak(f"available drives are {drives}" if drives else "i could not read available drives")
            return True

        if (
            has_any(query, ["list folders", "read folders", "show folders", "available folders", "folder names", "what folders"])
            or query.startswith("folders in ")
        ):
            base_path = drive_path_from_query(query) or self.current_folder
            if not base_path:
                drives = ", ".join(get_available_drives())
                speak(f"available drives are {drives}. say open C drive, open D drive, or open F drive")
                return True
            folders = list_child_items(base_path, folders_only=True, max_items=20)
            if folders:
                self.current_folder = base_path
                self.last_listed_items = folders
                folder_names = ", ".join(name for name, _, _ in folders[:12])
                speak(f"folders are {folder_names}")
                print(f"folders in {base_path}: " + ", ".join(name for name, _, _ in folders))
            else:
                speak("i could not find folders here")
            return True

        if (
            has_any(query, ["list files", "read files", "show files", "available files", "list items", "read items", "show items"])
            or query.startswith("files in ")
            or query.startswith("items in ")
        ):
            base_path = drive_path_from_query(query) or self.current_folder
            if not base_path:
                speak("open a drive or folder first")
                return True
            items = list_child_items(base_path, folders_only=False, max_items=25)
            if items:
                self.current_folder = base_path
                self.last_listed_items = items
                item_names = ", ".join(name for name, _, _ in items[:12])
                speak(f"items are {item_names}")
                print(f"items in {base_path}: " + ", ".join(name for name, _, _ in items))
            else:
                speak("i could not find items here")
            return True

        drive_match = re.search(
            r"\b(?:open|access|show|go to) (?:drive |local disk |new volume )?([a-z])(?: drive| local disk| new volume)?\b",
            query,
        )
        if not drive_match:
            drive_match = re.search(r"\b(?:open|access|show|go to) ([a-z]) (?:drive|new volume)\b", query)
        if drive_match:
            drive_letter = drive_match.group(1)
            acknowledge()
            if open_drive(drive_letter):
                self.current_folder = f"{drive_letter.upper()}:\\"
                speak(f"opening {drive_letter.upper()} drive")
            else:
                speak(f"i could not find {drive_letter.upper()} drive")
            return True

        folder_in_drive_match = re.match(r"(?:open|go to|access|show) (?:the |my )?folder (.+?) in (.+)", query)
        if folder_in_drive_match:
            folder_name, drive_text = folder_in_drive_match.groups()
            base_path = drive_path_from_query(drive_text)
            acknowledge()
            target_path = match_child_item(base_path, folder_name, folders_only=True) if base_path else None
            if target_path and open_path_in_explorer(target_path):
                self.current_folder = target_path if os.path.isdir(target_path) else os.path.dirname(target_path)
                speak(f"opening {folder_name}")
            else:
                speak(f"i could not find {folder_name} in that drive")
            return True

        if (
            query.startswith("open folder ")
            or query.startswith("open the folder ")
            or query.startswith("go to folder ")
            or query.startswith("go to the folder ")
            or query.startswith("access folder ")
            or query.startswith("access the folder ")
            or query.startswith("show folder ")
            or query.startswith("open my ")
        ):
            folder = get_text_after(
                query,
                [
                    "open the folder ",
                    "open folder ",
                    "go to the folder ",
                    "go to folder ",
                    "access the folder ",
                    "access folder ",
                    "show folder ",
                    "open my ",
                ],
            )
            acknowledge()
            current_match = match_child_item(self.current_folder, folder, folders_only=True) if self.current_folder else None
            if current_match and open_path_in_explorer(current_match):
                self.current_folder = current_match if os.path.isdir(current_match) else os.path.dirname(current_match)
                speak(f"opening {folder}")
            elif open_known_folder(folder):
                known_path = KNOWN_FOLDERS.get(normalize_query(folder))
                if known_path:
                    self.current_folder = known_path
                speak(f"opening {folder}")
            else:
                matches = find_file_or_folder(folder)
                folder_matches = [path for path in matches if os.path.isdir(path)]
                if folder_matches:
                    if open_path_in_explorer(folder_matches[0]):
                        self.current_folder = folder_matches[0]
                        speak(f"opening {folder}")
                    else:
                        speak(f"i could not open {folder}")
                else:
                    speak(f"i could not find {folder}")
            return True

        if query.startswith("open file ") or query.startswith("open the file "):
            file_name = get_text_after(query, ["open the file ", "open file "])
            if not self.handle_item_name_action(file_name, action="open", allow_global=True):
                speak(f"i could not find {file_name}")
            return True

        if (
            query.startswith("select file ")
            or query.startswith("select the file ")
            or query.startswith("select photo ")
            or query.startswith("select the photo ")
            or query.startswith("select folder ")
            or query.startswith("select the folder ")
            or query.startswith("select ")
        ):
            item_name = get_text_after(
                query,
                [
                    "select the file ",
                    "select file ",
                    "select the photo ",
                    "select photo ",
                    "select the folder ",
                    "select folder ",
                    "select ",
                ],
            )
            acknowledge()
            base_path = drive_path_from_query(item_name)
            if base_path and " in " in item_name:
                item_name = item_name.split(" in ", 1)[0].strip()
            previous_folder = self.current_folder
            if base_path:
                self.current_folder = base_path
            handled = self.handle_item_name_action(item_name, action="select", allow_global=not bool(base_path or previous_folder or self.last_listed_items))
            if base_path:
                self.current_folder = previous_folder
            if not handled:
                speak(f"i could not select {item_name}")
            return True

        if has_any(query, ["show desktop", "minimize all", "hide all windows"]):
            acknowledge()
            pyautogui.hotkey("win", "d")
            speak("showing desktop")
            return True

        if has_any(query, ["minimize window", "minimize this", "minimise window", "minimize", "minimise"]):
            acknowledge()
            pyautogui.hotkey("win", "down")
            speak("window minimized")
            return True

        if has_any(query, ["maximize window", "maximize this", "maximise window", "maximize", "maximise"]):
            acknowledge()
            pyautogui.hotkey("win", "up")
            speak("window maximized")
            return True

        if has_any(query, ["restore window", "restore this window", "restore"]):
            acknowledge()
            pyautogui.hotkey("win", "down")
            speak("window restored")
            return True

        if has_any(query, ["close window", "close current window", "close this window"]):
            acknowledge()
            pyautogui.hotkey("alt", "f4")
            speak("window closed")
            return True

        if has_any(query, ["switch window", "next window", "switch app", "switch application"]):
            acknowledge()
            pyautogui.hotkey("alt", "tab")
            speak("switched window")
            return True

        if has_any(query, ["open task manager", "task manager"]):
            acknowledge()
            os.startfile("taskmgr.exe")
            speak("opening task manager")
            return True

        if query.startswith("type "):
            text = get_text_after(query, ["type "])
            if text:
                acknowledge()
                pyautogui.write(text, interval=0.02)
                speak("typed")
            else:
                speak("what should i type")
            return True

        if query.startswith("write message ") or query.startswith("write email ") or query.startswith("compose message ") or query.startswith("compose email "):
            text = get_text_after(query, ["write message ", "write email ", "compose message ", "compose email "])
            final_text = improve_message_text(text)
            if final_text:
                acknowledge()
                pyperclip.copy(final_text)
                pyautogui.hotkey("ctrl", "v")
                speak("i wrote the message. say send if it is okay")
            else:
                speak("what should i write")
            return True

        if query in ["send email", "send mail"]:
            acknowledge()
            pyautogui.hotkey("ctrl", "enter")
            speak("sent")
            return True
        if query in ["send", "send message", "send whatsapp", "send it"]:
            acknowledge()
            pyautogui.press("enter")
            speak("sent")
            return True

        if has_any(query, ["close tabs", "close tab", "close current tabs"]):
            count = spoken_number(query)
            acknowledge()
            for _ in range(count):
                pyautogui.hotkey("ctrl", "w")
                time.sleep(0.1)
            speak(f"closed {count} tab")
            return True

        hotkeys = {
            "copy": ("ctrl", "c"),
            "paste": ("ctrl", "v"),
            "cut": ("ctrl", "x"),
            "select all": ("ctrl", "a"),
            "save": ("ctrl", "s"),
            "undo": ("ctrl", "z"),
            "redo": ("ctrl", "y"),
            "new tab": ("ctrl", "t"),
            "close tab": ("ctrl", "w"),
            "close tabs": ("ctrl", "w"),
            "close this tab": ("ctrl", "w"),
            "close current tab": ("ctrl", "w"),
            "reopen tab": ("ctrl", "shift", "t"),
            "next tab": ("ctrl", "tab"),
            "previous tab": ("ctrl", "shift", "tab"),
            "prev tab": ("ctrl", "shift", "tab"),
        }
        for phrase, keys in hotkeys.items():
            if query == phrase or f"press {phrase}" in query:
                acknowledge()
                pyautogui.hotkey(*keys)
                speak(f"done {phrase}")
                return True

        key_presses = {
            "press enter": "enter",
            "press escape": "esc",
            "press backspace": "backspace",
            "press delete": "delete",
            "press tab": "tab",
            "press space": "space",
        }
        for phrase, key in key_presses.items():
            if phrase in query:
                acknowledge()
                pyautogui.press(key)
                speak("done")
                return True

        if has_any(query, ["scroll down"]):
            amount = -10 if "more" in query else -4 if "little" in query else -6
            pyautogui.scroll(amount)
            return True
        if has_any(query, ["scroll up"]):
            amount = 10 if "more" in query else 4 if "little" in query else 6
            pyautogui.scroll(amount)
            return True

        if has_any(query, ["zoom in", "more zoom", "do more zoom"]):
            count = 2 if "more" in query else 1
            for _ in range(count):
                pyautogui.hotkey("ctrl", "+")
            speak("zoomed in")
            return True
        if has_any(query, ["zoom out", "less zoom"]):
            count = 2 if "more" in query else 1
            for _ in range(count):
                pyautogui.hotkey("ctrl", "-")
            speak("zoomed out")
            return True
        if "zoom" in query:
            percent = extract_percent(query)
            if percent:
                acknowledge()
                set_page_zoom(percent)
                speak(f"zoom set to {percent} percent")
                return True

        if "volume" in query:
            percent = extract_percent(query)
            if percent is not None:
                acknowledge()
                pyautogui.press("volumemute")
                pyautogui.press("volumemute")
                for _ in range(50):
                    pyautogui.press("volumedown")
                steps = max(0, min(50, round(percent / 2)))
                for _ in range(steps):
                    pyautogui.press("volumeup")
                speak(f"volume set near {percent} percent")
                return True

        if has_any(query, ["media play", "play pause", "pause video", "resume video"]):
            pyautogui.press("playpause")
            speak("done")
            return True
        if has_any(query, ["next video", "next song", "next media"]):
            pyautogui.press("nexttrack")
            speak("next")
            return True
        if has_any(query, ["previous video", "previous song", "previous media"]):
            pyautogui.press("prevtrack")
            speak("previous")
            return True

        if has_any(query, ["mute", "unmute"]):
            pyautogui.press("volumemute")
            speak("done")
            return True

        return False

    def handle_developer_command(self, query):
        if sounds_like_any(
            query,
            [
                "need to develop",
                "open developer mode",
                "open development chat",
                "open chat box",
                "android development",
                "developer options",
                "ask coder",
                "ask coding ai",
            ],
            0.68,
        ):
            speak("developer chat has been removed. system control mode is active")
            return True
        return False

    def handle_app_command(self, query):
        if query.startswith("open "):
            open_application(get_app_name(query, "open"))
            return True
        if query.startswith("start "):
            open_application(get_app_name(query, "start"))
            return True
        if query.startswith("launch "):
            open_application(get_app_name(query, "launch"))
            return True
        if query.startswith("go to "):
            open_application(get_app_name(query, "go to"))
            return True
        if query.startswith("access "):
            open_application(get_app_name(query, "access"))
            return True
        if query.startswith("open application "):
            open_application(get_app_name(query, "open application"))
            return True
        if query.startswith("open app "):
            open_application(get_app_name(query, "open app"))
            return True
        if query.startswith("close "):
            close_application(get_app_name(query, "close"))
            return True
        if query.startswith("exit "):
            close_application(get_app_name(query, "exit"))
            return True
        return False

    def resolve_listed_or_current_item(self, item_name, folders_only=False):
        item_name = clean_navigation_target(item_name)
        if not item_name:
            return None

        best_path = None
        best_score = 0
        for name, path, is_folder in self.last_listed_items:
            if folders_only and not is_folder:
                continue
            normalized_name = normalize_query(os.path.splitext(name)[0])
            if item_name == normalized_name or item_name in normalized_name:
                return path
            score = difflib.SequenceMatcher(None, item_name, normalized_name).ratio()
            if score > best_score:
                best_score = score
                best_path = path

        if best_path and best_score >= 0.72:
            return best_path

        if self.current_folder:
            return match_child_item(self.current_folder, item_name, folders_only=folders_only)
        return None

    def collect_context_matches(self, item_name, folders_only=False):
        item_name = clean_navigation_target(item_name)
        if not item_name:
            return []

        matches = []
        seen_paths = set()
        for name, path, is_folder in self.last_listed_items:
            if folders_only and not is_folder:
                continue
            if item_match_score(item_name, name) >= 0.72 and path not in seen_paths:
                matches.append((name, path, is_folder))
                seen_paths.add(path)

        if self.current_folder:
            for name, path, is_folder in collect_child_matches(self.current_folder, item_name, folders_only=folders_only):
                if path not in seen_paths:
                    matches.append((name, path, is_folder))
                    seen_paths.add(path)
        return matches[:8]

    def speak_match_choices(self, matches, action):
        labels = ["first", "second", "third", "fourth", "fifth"]
        self.pending_item_matches = matches[:5]
        self.pending_item_action = action
        pieces = []
        for index, (name, _, _) in enumerate(self.pending_item_matches):
            label = labels[index] if index < len(labels) else str(index + 1)
            pieces.append(f"{label}: {name}")
        speak(f"i found {len(matches)} matches. " + ". ".join(pieces) + ". say first, second, or third")
        return True

    def run_file_action(self, path, action="open"):
        if not path or not os.path.exists(path):
            speak("i could not find that item")
            return True

        if action == "select":
            self.selected_paths = []
            selected = explorer_control.active_items(path)
            if selected or (selected is None and copy_files_to_clipboard([path])):
                self.selected_paths = [path]
                speak(("Selected " if selected else "Copied to clipboard ") + os.path.basename(path))
            else:
                speak(f"i could not select {os.path.basename(path)}")
            return True

        acknowledge()
        if os.path.isdir(path):
            if open_path_in_explorer(path):
                self.current_folder = path
                self.last_listed_items = []
                speak(f"opening {os.path.basename(path)}")
            else:
                speak(f"i could not open {os.path.basename(path)}")
            return True

        try:
            os.startfile(path)
            self.current_folder = os.path.dirname(path)
            speak(f"opening {os.path.basename(path)}")
        except Exception as exc:
            print(f"could not open file {path}: {exc}")
            speak(f"i could not open {os.path.basename(path)}")
        return True

    def handle_pending_item_choice(self, query):
        if not self.pending_item_matches:
            return False
        choice_words = {
            "first": 1,
            "one": 1,
            "second": 2,
            "two": 2,
            "third": 3,
            "three": 3,
            "fourth": 4,
            "four": 4,
            "fifth": 5,
            "five": 5,
        }
        number = None
        if query in choice_words:
            number = choice_words[query]
        else:
            digit_match = re.search(r"\b([1-5])\b", query)
            if digit_match:
                number = int(digit_match.group(1))
        if not number or number > len(self.pending_item_matches):
            return False
        _, path, _ = self.pending_item_matches[number - 1]
        action = self.pending_item_action
        self.pending_item_matches = []
        return self.run_file_action(path, action=action)

    def handle_item_name_action(self, item_name, action="open", folders_only=False, allow_global=False):
        matches = self.collect_context_matches(item_name, folders_only=folders_only)
        if not matches and allow_global:
            matches = [(os.path.basename(path), path, os.path.isdir(path)) for path in find_file_or_folder(item_name, max_matches=8)]
        if not matches:
            return False
        if len(matches) == 1:
            return self.run_file_action(matches[0][1], action=action)
        return self.speak_match_choices(matches, action)

    def open_or_select_context_item(self, item_name, prefer_select=False):
        action = "select" if prefer_select else "open"
        return self.handle_item_name_action(item_name, action=action, allow_global=False)

    def handle_action_command(self, query):
        if self.handle_chat_command(query):
            return True

        if self.handle_desktop_command(query):
            return True

        if self.handle_developer_command(query):
            return True

        if self.handle_time_command(query):
            return True

        if self.handle_learning_command(query):
            return True

        if self.handle_memory_command(query):
            return True

        if self.handle_weather_command(query):
            return True

        if self.handle_music_command(query):
            return True

        if self.handle_web_command(query):
            return True

        if self.handle_question_command(query):
            return True

        if self.handle_power_command(query):
            return True

        if self.handle_chrome_command(query):
            return True

        if self.handle_app_command(query):
            return True

        return False

    def ask_brain(self, query, provider=None):
        self.status.emit("Thinking", "You: " + query)
        try:
            result = brain.plan(query, provider)
            self.check_cancelled()
            if result is None:
                speak(f"Run Setup {provider or 'Groq'} in the Darvik folder first.")
                return
            action, value = result
        except brain.ERRORS:
            speak("I couldn't get a valid AI response. Check your connection, key or quota.")
            return
        if action == "answer":
            speak(value)
        elif action in ("youtube", "google"):
            prefix = "https://www.youtube.com/results?search_query=" if action == "youtube" else "https://www.google.com/search?q="
            open_web_url(prefix + quote_plus(value))
            speak(f"Searching {action}")
        elif action in ("folder", "select"):
            if not self.handle_item_name_action(value, action="open" if action == "folder" else "select",
                                                folders_only=action == "folder"):
                speak("I couldn't match that here. Open the containing folder first.")
        elif action == "drive":
            self.handle_desktop_command(f"open {value} drive")
        elif action == "app":
            command = "open " + value
            if not (self.handle_chat_command(command) or self.handle_chrome_command(command)
                    or self.handle_web_command(command)):
                open_application(value)
        elif action == "command":
            if not (self.handle_web_command(value) or self.handle_time_command(value)
                    or self.handle_desktop_command(value)):
                speak("That control is unavailable.")

    def TaskExecution(self):
        self.busy = True
        try:
            wishMe()
        except InterruptedCommand:
            pass
        self.busy = False
        if not self.setup_microphone():
            self.status.emit("Offline", "Check microphone access and retry.")
            return
        while self.running:
            if self.muted:
                self.close_listener()
                self.msleep(100)
                continue
            if self.listener is None:
                self.start_stop_listener()
            try:
                self.command_cycle()
            except InterruptedCommand:
                pass
            except Exception as exc:
                print("Command failed:", exc)
                self.status.emit("Error", "Command failed. Try again.")
                self.msleep(1200)
            finally:
                self.busy = False

    def handle_design(self, query):
        query = strip_polite_command_prefix(query)
        prefix = re.match(r"ask (ai|a i|groq|grok|nvidia) ", query)
        provider = None
        if prefix:
            provider = {"groq":"GROQ","grok":"GROQ","nvidia":"NVIDIA"}.get(prefix[1])
            query = query[prefix.end():].removeprefix("to ")
        editor = re.search(r"\b(photoshop|photo shop|illustrator|adobe illustration)\b", query)
        poster = re.search(r"\bposter\b", query)
        if not editor and not poster:
            return False
        app = "Photoshop" if not editor or "photo" in editor[1] else "Illustrator"
        try:
            if editor and re.fullmatch(r"(open|launch|start) (adobe )?" + editor[1], query):
                adobe.launch(app)
                speak("Opened " + app)
                return True
            if not re.match(r"(make|create|design|draw|build|generate|poster for) ", query):
                return False
            if poster and not editor:
                query += " in Photoshop"
            self.status.emit("Designing", "Preparing artwork for " + app)
            data = brain.plan(query, provider, design=True)
            self.check_cancelled()
            if data is None:
                speak("Set up your selected AI provider first.")
                return True
            self.status.emit("Working", "Creating layers in " + app)
            adobe.launch(app, data)
            speak("Your new design is ready in " + app)
        except (OSError, subprocess.SubprocessError) as exc:
            print("Adobe connection:", type(exc).__name__)
            speak("I couldn't confirm the design. Check " + app + " for a dialog.")
        except brain.ERRORS:
            speak("I couldn't get a usable design. Check your model or try a simpler brief.")
        return True

    def explorer_action(self, command):
        focused = re.fullmatch(r"(select|open) focused (folder|file)",command)
        if focused:
            path = explorer_control.active_items(focused=True)
            if path and os.path.isdir(path)==(focused[2]=="folder"):
                return self.run_file_action(path,focused[1])
            speak("Focus the item in Explorer or say its name.")
            return True
        listing = command in ("list folders","show folders","list files","show files","folder दिखाओ")
        match = re.fullmatch(r"(open|select) (?:the )?(?:(first|second|third|fourth|fifth|\d+) )?(folder|file)(?: (.+))?",command)
        if not listing and not match:
            return False
        items = explorer_control.active_items()
        if items is None:
            return False
        folders = "folder" in command if listing else match[3]=="folder"
        items = [item for item in items if item[2]==folders]
        self.last_listed_items = items
        self.pending_item_matches = []
        if listing:
            speak(". ".join(f"{i} {item[0]}" for i,item in enumerate(items[:10],1)) or "No items here")
            return True
        action, number, kind, name = match.groups()
        if number:
            index = int(number) if number.isdigit() else ordinal_number(number)
            items = items[index-1:index] if index else []
        elif name:
            if re.search(r" in [a-z] drive$", name):
                return False
            exact = [i for i in items if normalize_query(i[0])==name]
            items = exact or [i for i in items if name in normalize_query(i[0])]
        else:
            speak("Which " + kind + "?")
            return True
        if not items:
            speak("No matching item in this Explorer window.")
            return True
        if len(items)>1:
            return self.speak_match_choices(items,action)
        return self.run_file_action(items[0][1],action)

    def command_cycle(self):
        self.interrupted = False
        heard = self.takeCommand()
        self.busy = True
        if self.cancelled():
            return
        raw = re.sub(r"^(?:hey )?(?:darvik|dharmik|dravik)[, ]+", "", heard.lower())
        query = spoken_command(heard)
        destination = explorer_control.intent(raw) or explorer_control.intent(strip_polite_command_prefix(query))
        if destination and self.awake:
            self.open_location(destination)
            return
        if "none" == query or not query:
            return
        if re.fullmatch(r"(?:(?:thank you|thanks)(?: very much| so much| for watching)?\s*)+", query):
            return
        if self.awake:
            self.status.emit("Working", "You: " + heard)

        query = re.sub(r"^(?:(?:hey|ok|okay) )?(wake up )?(?:dravik|dharmik|dharmic|dar vic|[db] *a *r *v *i *k)\b", r"\1darvik", query)
        if self.is_wake_command(query):
            waking = not self.awake
            self.awake = True
            query = remove_words(query, ["darvik wake up", "wake up darvik", "darvik"])
            if waking or not query:
                speak("yes, i am awake")
            if not query:
                return

        if not self.awake:
            return
        if is_pause_command(query) or re.fullmatch(r"(?:please )?(?:stop|stop speaking|stop talking|stop now|stop it|stop everything|go quiet|sleep)(?: please)?",query):
            self.interrupt()
            return
        command = strip_polite_command_prefix(query)
        if command in ("hindi mode","speak hindi","हिंदी मोड","english mode","इंग्लिश मोड"):
            brain.language = "hi-IN" if command in ("hindi mode","speak hindi","हिंदी मोड") else "en-IN"
            brain.prefs.setValue("language", brain.language)
            speak("Hindi mode" if brain.language=="hi-IN" else "English mode")
            return
        if self.explorer_action(command):
            return
        if re.search(r"[\u0900-\u097f]", query):
            self.ask_brain(heard)
            return
        destination = explorer_control.intent(command)
        if destination:
            self.open_location(destination)
            return
        if screen_assist.transfer(self, command, KNOWN_FOLDERS, speak):
            return
        if screen_assist.monitor_command(self, command, speak):
            return
        if screen_assist.window_command(command, speak):
            return
        if screen_assist.assist(self, command, speak):
            return
        if is_exit_command(query):
            speak("closing darvik")
            self.stop()
            return

        query = remove_words(query, ["darvik"])

        if not self.awake:
            return

        if re.search(r"\b(?:don t|dont|do not|never)\b", query) and "volume" in query:
            speak("Leaving the volume unchanged.")
            return
        if volume_direction(query):
            self.handle_desktop_command(query)
            return
        if re.match(r"^(?:increase|decrease|raise|lower|reduce)\b", strip_polite_command_prefix(query)) and "volume" not in query:
            speak("Did you mean the volume? Say volume up or volume down.")
            return

        query = re.sub(r"\bdooms? day\b", "doomsday", query)
        if self.handle_design(query):
            return
        ai_request = re.fullmatch(r"(?:please )?ask (ai|a i|groq|grok|nvidia) (.+)", query)
        if ai_request:
            provider = {"groq": "GROQ", "grok": "GROQ", "nvidia": "NVIDIA"}.get(ai_request[1])
            self.ask_brain(ai_request[2], provider)
            return

        if is_exit_command(query):
            speak("closing darvik")
            self.stop()
            return

        command_query = strip_polite_command_prefix(query)
        lookup = re.fullmatch(r"(?:tell me about|what is|who is|look up|search about|search the internet for) (.+)", command_query)
        if lookup and not command_query.startswith(("what is ", "who is ")):
            self.lookup_and_answer(lookup[1], query)
            return
        if re.match(r"^(?:what|who|why|how|where|when|explain|describe|define|tell me about)\b", query):
            if query in ("how are you", "how are u", "how r you", "who are you", "what is your name"):
                self.handle_conversation(query)
                return
            if (self.handle_time_command(query) or self.handle_memory_command(query)
                    or self.handle_weather_command(query)):
                return
            if query not in ("what can you do", "what can i open", "what is available on this site", "what drives", "what folders"):
                self.ask_brain(query)
                return
        if command_query and command_query != query and self.handle_action_command(command_query):
            return

        if self.handle_conversation(query):
            return

        if self.handle_action_command(query):
            return

        if 2 <= len(query.split()) <= 5 and not re.match(r"^(i|you|can|could|please|why|explain|how|tell|what|where|when|who|pause|continue|internet|activate|wikipedia|set|stop)\b", query):
            self.lookup_and_answer(query, query, implicit=True)
            return
        if "wikipedia" in query:
            speak("searching wikipedia...")
            query = query.replace("wikipedia", "")
            results = wikipedia.summary(query, sentences=2)
            speak("According to wikipedia")
            print(results)
            speak(results)

        elif "open youtube" in query:
            open_web_url("https://youtube.com")
        elif "close youtube" in query:
            os.system("taskkill /f /im msedge.exe")
        elif "open google" in query:
            speak("sir, what should I search on google")
            cm = self.takeCommand().lower()
            open_web_url(f"https://www.google.com/search?q={cm.replace(' ', '+')}")
        elif "close google" in query:
            os.system("taskkill /f /im msedge.exe")
        elif "open stackoverflow" in query:
            open_web_url("https://stackoverflow.com")
        elif "close stackoverflow" in query:
            os.system("taskkill /f /im msedge.exe")
        elif "open instagram" in query:
            open_web_url("https://instagram.com")
        elif "close instagram" in query:
            os.system("taskkill /f /im msedge.exe")
        elif "open whatsapp" in query:
            open_web_url("https://web.whatsapp.com")
        elif "close whatsapp" in query:
            os.system("taskkill /f /im msedge.exe")
        elif "open meet" in query:
            open_web_url("https://meet.google.com")
        elif "close meet" in query:
            os.system("taskkill /f /im msedge.exe")
        elif "the time" in query:
            strTime = datetime.datetime.now().strftime("%H:%M:%S")
            speak(f"Babe, the time is {strTime} ")
        elif "set alarm" in query:
            speak("sir please tell me the time to set alarm")
            tt = self.takeCommand()
            tt = tt.replace("set alarm to", "")
            tt = tt.replace(".", "")
            tt = tt.upper()
            print(f"Alarm requested for {tt}")
        elif "open blender" in query:
            blenderPath = "C:\\Program Files\\Blender Foundation\\Blender 2.93\\blender.exe"
            os.startfile(blenderPath)
        elif "close blender" in query:
            os.system("taskkill /f /im blender.exe")
        elif "send whatsapp message" in query or "send a whatsapp message" in query:
            speak("Please name a contact and dictate your message.")
        elif "play" in query:
            song = query.split()
            talk("playing")
            if len(song) > 1:
                open_web_url(f"https://www.youtube.com/results?search_query={'+'.join(song[1:])}")
        elif "date" in query:
            talk("okay,Babe am coming")
        elif "how are you" in query:
            talk("i am good Babe, how are you")
        elif "what are you doing" in query:
            talk("I am Fallin Love with You")
        elif "tell me joke" in query:
            joke = pyjokes.get_joke()
            speak(joke)
        elif "shutdown the system" in query:
            os.system("shutdown /s /t 5")
        elif "restart the system" in query:
            os.system("shutdown /r /t 5")
        elif "take screenshort" in query or "take a screenshort" in query:
            speak("sir,please tell me the name for this screenshort file")
            name = self.takeCommand().lower()
            speak("please tell me the name for this screenshort files")
            time.sleep(3)
            img = pyautogui.screenshot()
            img.save(f"{name}.png")
            speak("i am done sir, the screenshort is saved in our main folder.")
        elif "temperature" in query:
            search = "temperature in vadodara"
            url = f"https://www.google.com/search?q={search}"
            response = requests.get(url, timeout=10)
            data = BeautifulSoup(response.text, "html.parser")
            temp = data.find("div", class_="BNeawe").text
            speak(f"current {search} is {temp}")
        elif "activate how to do mode" in query:
            speak("How to do mode is activate please tell me what you want to know")
            how = self.takeCommand()
            how_to = search_wikihow(how, 1)
            if how_to:
                how_to[0].print()
                speak(how_to[0].summary)
        elif "open camera" in query:
            speak("okay sir, opening camera")
            cap = cv2.VideoCapture(0)
            while True:
                ret, img = cap.read()
                if not ret:
                    break
                cv2.imshow("webcam", img)
                key = cv2.waitKey(50)
                if key == 27:
                    break
            cap.release()
            cv2.destroyAllWindows()
        elif "volume up" in query:
            speak("okay sir, increasing volume")
            pyautogui.press("volumeup")
        elif "volume down" in query:
            speak("okay sir, decreasing volume")
            pyautogui.press("volumedown")
        elif "mute" in query:
            speak("okay sir, muting volume")
            pyautogui.press("volumemute")
        elif "pause" in query or "continue" in query:
            speak("okay sir")
            pyautogui.press("k")
        elif "full screen" in query or "small screen" in query:
            speak("okay sir")
            pyautogui.press("f")
        elif "internet speed" in query:
            try:
                import speedtest

                st = speedtest.Speedtest()
                dl = st.download()
                up = st.upload()
                speak(f"sir we have {dl} bit per second downloading speed and {up} bit per second upload speed")
            except ImportError:
                speak("internet speed feature needs speedtest cli package installed")
        else:
            self.handle_unknown_command(query)


    def open_location(self, destination):
        self.status.emit("Working", destination)
        if destination == "This PC":
            success = open_this_pc()
        else:
            success = navigate_existing_explorer(explorer_control.HOME if destination == "Home" else None)
        if success:
            self.current_folder = None
            self.last_listed_items = []
            self.pending_item_matches = []
            speak(destination)
        else:
            speak("I couldn't bring File Explorer to the front.")

    def lookup_and_answer(self, topic, original, implicit=False):
        self.status.emit("Searching", "Looking up " + topic)
        answer = lookup_title(topic)
        if answer:
            speak("According to Wikipedia, " + answer)
        elif implicit:
            self.handle_unknown_command(original)
        else:
            open_web_url("https://www.google.com/search?q=" + quote_plus(topic))
            speak("I couldn't verify an exact match. Check the search results.")


class DeveloperChatWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Darvik Developer Mode")
        self.resize(760, 620)
        self.attachments = []
        self.project_path = ""
        self.last_log_path = ""

        layout = QtWidgets.QVBoxLayout(self)

        title = QtWidgets.QLabel("Android Development Chat")
        title.setStyleSheet("font-size: 20px; font-weight: 600;")
        layout.addWidget(title)

        self.log = QtWidgets.QTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlainText(
            "Developer mode ready.\n"
            "Attach screenshots/files, paste a Figma link, then write what Android app or screen you want.\n"
            "Darvik will save the request and generate a starter Android project package.\n"
        )
        layout.addWidget(self.log, 1)

        self.figma_input = QtWidgets.QLineEdit()
        self.figma_input.setPlaceholderText("Paste Figma link or design reference URL")
        layout.addWidget(self.figma_input)

        project_row = QtWidgets.QHBoxLayout()
        self.project_input = QtWidgets.QLineEdit()
        self.project_input.setPlaceholderText("Select project folder for Android Studio, Visual Studio, VS Code, builds, and logs")
        self.project_button = QtWidgets.QPushButton("Choose Project")
        project_row.addWidget(self.project_input, 1)
        project_row.addWidget(self.project_button)
        layout.addLayout(project_row)

        self.command_input = QtWidgets.QTextEdit()
        self.command_input.setPlaceholderText(
            "Example: Build this login screen in Android Kotlin, connect Firebase auth, and create backend API notes."
        )
        self.command_input.setFixedHeight(120)
        layout.addWidget(self.command_input)

        self.attachment_list = QtWidgets.QListWidget()
        self.attachment_list.setFixedHeight(90)
        layout.addWidget(self.attachment_list)

        button_row = QtWidgets.QHBoxLayout()
        self.attach_button = QtWidgets.QPushButton("Attach File")
        self.save_button = QtWidgets.QPushButton("Save Request")
        self.starter_button = QtWidgets.QPushButton("Generate Android Starter")
        self.workspace_button = QtWidgets.QPushButton("Open Workspace")
        button_row.addWidget(self.attach_button)
        button_row.addWidget(self.save_button)
        button_row.addWidget(self.starter_button)
        button_row.addWidget(self.workspace_button)
        layout.addLayout(button_row)

        ide_row = QtWidgets.QHBoxLayout()
        self.android_studio_button = QtWidgets.QPushButton("Android Studio")
        self.visual_studio_button = QtWidgets.QPushButton("Visual Studio")
        self.vscode_button = QtWidgets.QPushButton("VS Code")
        self.android_build_button = QtWidgets.QPushButton("Android Build")
        self.open_log_button = QtWidgets.QPushButton("Open Last Log")
        self.ask_ai_button = QtWidgets.QPushButton("Ask Coding AI")
        ide_row.addWidget(self.android_studio_button)
        ide_row.addWidget(self.visual_studio_button)
        ide_row.addWidget(self.vscode_button)
        ide_row.addWidget(self.android_build_button)
        ide_row.addWidget(self.open_log_button)
        ide_row.addWidget(self.ask_ai_button)
        layout.addLayout(ide_row)

        self.project_button.clicked.connect(self.choose_project)
        self.attach_button.clicked.connect(self.attach_file)
        self.save_button.clicked.connect(self.save_request)
        self.starter_button.clicked.connect(self.generate_android_starter)
        self.workspace_button.clicked.connect(self.open_workspace)
        self.android_studio_button.clicked.connect(self.open_android_studio)
        self.visual_studio_button.clicked.connect(self.open_visual_studio)
        self.vscode_button.clicked.connect(self.open_vscode)
        self.android_build_button.clicked.connect(self.run_android_build)
        self.open_log_button.clicked.connect(self.open_last_log)
        self.ask_ai_button.clicked.connect(self.ask_coding_ai)

    def append_log(self, message):
        self.log.append(message)

    def choose_project(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Select project folder", PROJECT_DIR)
        if folder:
            self.project_path = folder
            self.project_input.setText(folder)
            self.append_log(f"Selected project:\n{folder}")

    def current_project_path(self):
        path = self.project_input.text().strip() or self.project_path
        return path if path and os.path.exists(path) else ""

    def attach_file(self):
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self,
            "Attach screenshots, UI files, documents, or code",
            PROJECT_DIR,
            "All Files (*.*)",
        )
        for path in files:
            if path not in self.attachments:
                self.attachments.append(path)
                self.attachment_list.addItem(path)
        if files:
            self.append_log(f"Attached {len(files)} file(s).")

    def get_request_data(self):
        return (
            self.command_input.toPlainText().strip(),
            self.figma_input.text().strip(),
            list(self.attachments),
        )

    def save_request(self):
        command_text, figma_link, attachments = self.get_request_data()
        request_dir, copied_files = save_developer_request(command_text, figma_link, attachments)
        self.append_log(f"Saved developer request:\n{request_dir}")
        self.append_log(f"Copied {len(copied_files)} attachment(s).")
        speak("developer request saved")

    def generate_android_starter(self):
        command_text, figma_link, attachments = self.get_request_data()
        request_dir, copied_files = save_developer_request(command_text, figma_link, attachments)
        project_name = "DarvikAndroidApp"
        if command_text:
            project_name = command_text.split(".")[0].split(",")[0][:35].strip() or project_name
        project_dir = create_android_starter(project_name, command_text, figma_link, copied_files)
        self.project_path = project_dir
        self.project_input.setText(project_dir)
        self.append_log(f"Saved request:\n{request_dir}")
        self.append_log(f"Generated Android starter:\n{project_dir}")
        speak("android starter project generated")

    def open_workspace(self):
        os.makedirs(DEVELOPER_WORKSPACE, exist_ok=True)
        os.startfile(DEVELOPER_WORKSPACE)
        self.append_log(f"Opened workspace:\n{DEVELOPER_WORKSPACE}")

    def open_android_studio(self):
        path = self.current_project_path() or DEVELOPER_WORKSPACE
        if open_project_in_android_studio(path):
            self.append_log(f"Opened Android Studio:\n{path}")
            speak("opening android studio")
        else:
            speak("android studio was not found")

    def open_visual_studio(self):
        path = self.current_project_path() or DEVELOPER_WORKSPACE
        if open_project_in_visual_studio(path):
            self.append_log(f"Opened Visual Studio:\n{path}")
            speak("opening visual studio")
        else:
            speak("visual studio was not found")

    def open_vscode(self):
        path = self.current_project_path() or DEVELOPER_WORKSPACE
        if open_project_in_vscode(path):
            self.append_log(f"Opened VS Code:\n{path}")
            speak("opening vs code")
        else:
            speak("vs code was not found")

    def run_android_build(self):
        path = self.current_project_path()
        if not path:
            speak("please select a project folder first")
            return
        gradlew = os.path.join(path, "gradlew.bat")
        command = "gradlew.bat assembleDebug" if os.path.exists(gradlew) else "gradle assembleDebug"
        pid, log_path = run_project_command(path, command, f"android_build_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        self.last_log_path = log_path
        self.append_log(f"Android build started. Process id: {pid}\nLog:\n{log_path}")
        speak("android build started")

    def open_last_log(self):
        if self.last_log_path and os.path.exists(self.last_log_path):
            os.startfile(self.last_log_path)
            speak("opening last log")
        else:
            speak("no build log is available yet")

    def ask_coding_ai(self):
        command_text, figma_link, attachments = self.get_request_data()
        context_lines = []
        project_path = self.current_project_path()
        if project_path:
            context_lines.append(f"Project path: {project_path}")
        if figma_link:
            context_lines.append(f"Figma/design link: {figma_link}")
        if attachments:
            context_lines.append("Attachments:")
            context_lines.extend(f"- {path}" for path in attachments)
        if self.last_log_path and os.path.exists(self.last_log_path):
            try:
                with open(self.last_log_path, "r", encoding="utf-8", errors="ignore") as file:
                    context_lines.append("Latest build log:")
                    context_lines.append(file.read()[-8000:])
            except Exception as exc:
                context_lines.append(f"Could not read latest build log: {exc}")

        prompt = command_text or "Analyze this Android/development request and suggest the next implementation steps."
        self.append_log("Asking local coding AI. This can take time for a large local model...")
        speak("asking local coding model")
        response = ask_coding_model(prompt, "\n".join(context_lines))
        response_path = save_coding_ai_response(prompt, response)
        self.append_log(f"Coding AI response saved:\n{response_path}\n\n{response[:2000]}")
        speak("coding ai response is ready")


def main():
    global engine
    engine = None

    app = QtWidgets.QApplication(sys.argv)
    window = VoiceWidget(MainThread)
    window.show()
    QtCore.QTimer.singleShot(500, window.start_assistant)
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
