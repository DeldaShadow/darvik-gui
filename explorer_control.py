import os
import re
import time
import pythoncom
import win32gui as win
import win32com.client

HOME = "shell:::{679f85cb-0220-4080-b29b-5540cc05aab6}"
PC = "shell:MyComputerFolder"
last = 0


def intent(text):
    text = text.lower().strip(" .?!")
    for source, dest in {"फाइल एक्सप्लोरर":"file explorer", "फ़ाइल एक्सप्लोरर":"file explorer",
                         "दिस पीसी":"this pc", "होम पेज":"home page", "ओपन करो":"open",
                         "में जाओ":"", "खोलो":"", "खोल दो":""}.items():
        text = text.replace(source, dest)
    text = re.sub(r"^(?:(?:please|can you|could you|also|open karo|open|access|show|go to|go on|take me to|the|my) )+", "", text.strip())
    text = re.sub(r" (?:mein jao|me jao|khol do|open karo|please|for me)$", "", text)
    if text in ("file explorer", "windows explorer", "file manager", "explorer", "files explorer"):
        return "Explorer"
    if text in ("this pc", "this p c", "my computer", "computer", "this pc mein"):
        return "This PC"
    if text in ("home", "home page", "homepage", "explorer home", "file explorer home", "quick access"):
        return "Home"


def windows(shell):
    for item in shell.Windows():
        try:
            if os.path.basename(item.FullName).lower() == "explorer.exe":
                yield int(item.HWND), item
        except (pythoncom.com_error, AttributeError):
            continue


def visible_views(shell):
    views = list(windows(shell))
    for h,w in views:
        if sum(other == h for other,_ in views)>1:
            title = win.GetWindowText(h).casefold()
            if not w.LocationName or not title.startswith(w.LocationName.casefold()):
                continue
        yield h,w


def active_items(select=None, focused=False):
    pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
    try:
        foreground = win.GetForegroundWindow()
        if win.GetClassName(foreground) != "CabinetWClass":
            return None
        views = [w for h,w in visible_views(win32com.client.Dispatch("Shell.Application")) if h == foreground]
        if len(views)!=1:
            return None
        view = views[0].Document
        if focused:
            return view.FocusedItem.Path
        result = []
        for item in view.Folder.Items():
            path = item.Path
            if not path or not os.path.isabs(path):
                continue
            if select is not None:
                if os.path.normcase(path) == os.path.normcase(select) and win.GetForegroundWindow()==foreground:
                    view.SelectItem(item, 1 | 4 | 8 | 16)
                    return any(os.path.normcase(i.Path)==os.path.normcase(path) for i in view.SelectedItems())
            else:
                result.append((item.Name, path, bool(item.IsFolder)))
        return result if select is None else False
    except (pythoncom.com_error, win.error, AttributeError, TypeError):
        return None
    finally:
        pythoncom.CoUninitialize()


def navigate(target):
    global last
    pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
    try:
        shell = win32com.client.Dispatch("Shell.Application")
        available = list(visible_views(shell))
        foreground = win.GetForegroundWindow()
        available.sort(key=lambda pair: (pair[0]!=foreground, pair[0]!=last, win.IsIconic(pair[0])))
        if not available:
            os.startfile(target or HOME)
            for _ in range(40):
                time.sleep(.1)
                available = list(visible_views(shell))
                if available:
                    break
        if not available:
            return False
        hwnd, window = available[0]
        if win.IsIconic(hwnd):
            win.ShowWindow(hwnd,9)
        if target:
            window.Navigate2(target)
        for attempt in range(30):
            if attempt in (0,10) and win.GetForegroundWindow()!=hwnd:
                try:
                    win.SetForegroundWindow(hwnd)
                except win.error:
                    win.BringWindowToTop(hwnd)
            time.sleep(.1)
            if win.GetForegroundWindow()!=hwnd:
                continue
            try:
                path = window.Document.Folder.Self.Path.lower()
                if (not target or (target==HOME and ("679f85cb" in path or "f874310e" in path))
                        or (target==PC and "20d04fe0" in path)
                        or os.path.normcase(os.path.normpath(target))==os.path.normpath(path)):
                    last = hwnd
                    return True
            except (pythoncom.com_error, AttributeError):
                continue
        return False
    except (OSError, pythoncom.com_error, win.error, AttributeError) as exc:
        print("Explorer navigation failed", exc)
        return False
    finally:
        pythoncom.CoUninitialize()
