
import os
import shutil
import ctypes
import webbrowser
import ctypes
from pathlib import Path
from datetime import datetime
from PIL import ImageGrab
from pathlib import Path
from urllib.parse import quote_plus
from ctypes import wintypes

import yt_dlp


class ComputerControl:

    def __init__(self):

        # ==================================
        # APPLICATIONS
        # ==================================

        self.applications = {
            "chrome": self.open_chrome,
            "vs code": self.open_vscode,
            "vscode": self.open_vscode,
            "calculator": self.open_calculator,
            "notepad": self.open_notepad,
            "file explorer": self.open_file_explorer,
            "explorer": self.open_file_explorer
        }

        # ==================================
        # WEBSITES
        # ==================================

        self.websites = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "github": "https://github.com",
            "gmail": "https://mail.google.com",
            "chatgpt": "https://chatgpt.com"
        }

        # ==================================
        # PROCESS NAMES
        # ==================================

        self.process_names = {
            "chrome": ["chrome.exe"],
            "vs code": ["code.exe"],
            "vscode": ["code.exe"],
            "calculator": [
                "calculator.exe",
                "calculatorapp.exe",
                "applicationframehost.exe"
            ],
            "notepad": ["notepad.exe"],
            "file explorer": ["explorer.exe"],
            "explorer": ["explorer.exe"]
        }

    # ======================================
    # OPEN APPLICATIONS
    # ======================================

    def open_application(self, app_name):

        app_name = app_name.lower().strip()

        if app_name in self.websites:
            return self.open_website(app_name)

        action = self.applications.get(app_name)

        if action:

            try:
                return action()

            except Exception as error:
                return f"Unable to open {app_name}: {error}"

        return f"I don't know how to open {app_name} yet."

    def open_chrome(self):

        candidates = [
            Path(os.environ.get("PROGRAMFILES", "C:/Program Files"))
            / "Google/Chrome/Application/chrome.exe",

            Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)"))
            / "Google/Chrome/Application/chrome.exe",

            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Google/Chrome/Application/chrome.exe"
        ]

        for path in candidates:

            if path.exists():
                os.startfile(str(path))
                return "Opening Google Chrome."

        executable = shutil.which("chrome")

        if executable:
            os.startfile(executable)
            return "Opening Google Chrome."

        return "Chrome was not found."

    def open_vscode(self):

        executable = shutil.which("code")

        if executable:
            os.startfile(executable)
            return "Opening Visual Studio Code."

        candidates = [
            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Programs/Microsoft VS Code/Code.exe",

            Path(os.environ.get("PROGRAMFILES", "C:/Program Files"))
            / "Microsoft VS Code/Code.exe"
        ]

        for path in candidates:

            if path.exists():
                os.startfile(str(path))
                return "Opening Visual Studio Code."

        return "Visual Studio Code was not found."

    def open_calculator(self):

        os.startfile("calc.exe")
        return "Opening Calculator."

    def open_notepad(self):

        os.startfile("notepad.exe")
        return "Opening Notepad."

    def open_file_explorer(self):

        os.startfile("explorer.exe")
        return "Opening File Explorer."

    # ======================================
    # OPEN WEBSITE
    # ======================================

    def open_website(self, website_name):

        website_name = website_name.lower().strip()

        url = self.websites.get(website_name)

        if not url:
            return f"I don't know the website {website_name}."

        webbrowser.open(url, new=2)

        return f"Opening {website_name}."

    # ======================================
    # GOOGLE SEARCH
    # ======================================

    def search_google(self, query):

        query = query.strip()

        if not query:
            return "Please tell me what you want to search."

        search_url = (
            "https://www.google.com/search?q="
            + quote_plus(query)
        )

        webbrowser.open(search_url, new=2)

        return f"Searching Google for {query}."

    # ======================================
    # YOUTUBE VIDEO PLAYBACK
    # ======================================

    def play_youtube(self, query):

        query = query.strip()

        if not query:
            return "Tell me which video you want to play."

        try:

            options = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": True,
                "skip_download": True
            }

            search_query = f"ytsearch1:{query}"

            with yt_dlp.YoutubeDL(options) as youtube:

                results = youtube.extract_info(
                    search_query,
                    download=False
                )

            entries = results.get("entries", [])

            if not entries:
                return "I couldn't find a matching YouTube video."

            video = entries[0]

            video_id = video.get("id")

            if not video_id:
                return "I couldn't retrieve the video address."

            video_url = (
                f"https://www.youtube.com/watch?v={video_id}&autoplay=1"
            )

            webbrowser.open(video_url, new=2)

            title = video.get("title", query)

            return f"Opening the first matching video: {title}."

        except Exception as error:

            print("YouTube error:", error)

            return (
                "I couldn't retrieve the YouTube video. "
                "Check your internet connection and yt-dlp installation."
            )

    # ======================================
    # GET PROCESS NAME
    # ======================================

    def get_process_name(self, process_id):

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

        kernel32 = ctypes.WinDLL(
            "kernel32",
            use_last_error=True
        )

        kernel32.OpenProcess.restype = wintypes.HANDLE

        kernel32.OpenProcess.argtypes = [
            wintypes.DWORD,
            wintypes.BOOL,
            wintypes.DWORD
        ]

        kernel32.QueryFullProcessImageNameW.argtypes = [
            wintypes.HANDLE,
            wintypes.DWORD,
            wintypes.LPWSTR,
            ctypes.POINTER(wintypes.DWORD)
        ]

        kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL

        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL

        handle = kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION,
            False,
            process_id
        )

        if not handle:
            return None

        try:

            buffer = ctypes.create_unicode_buffer(1024)
            size = wintypes.DWORD(len(buffer))

            success = kernel32.QueryFullProcessImageNameW(
                handle,
                0,
                buffer,
                ctypes.byref(size)
            )

            if success:
                return Path(buffer.value).name.lower()

            return None

        finally:
            kernel32.CloseHandle(handle)

    # ======================================
    # CLOSE APPLICATION
    # ======================================

    def close_application(self, app_name):

        app_name = app_name.lower().strip()

        allowed_processes = self.process_names.get(app_name)

        if not allowed_processes:
            return f"I don't know how to close {app_name} yet."

        # Never close the Windows desktop shell.
        if app_name in ["explorer", "file explorer"]:
            return (
                "I won't close File Explorer using a process-level "
                "operation because it can affect your Windows desktop."
            )

        user32 = ctypes.WinDLL(
            "user32",
            use_last_error=True
        )

        WM_CLOSE = 0x0010

        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsWindowVisible.restype = wintypes.BOOL

        user32.GetWindowTextW.argtypes = [
            wintypes.HWND,
            wintypes.LPWSTR,
            ctypes.c_int
        ]

        user32.GetWindowTextW.restype = ctypes.c_int

        user32.GetWindowThreadProcessId.argtypes = [
            wintypes.HWND,
            ctypes.POINTER(wintypes.DWORD)
        ]

        user32.GetWindowThreadProcessId.restype = wintypes.DWORD

        user32.PostMessageW.argtypes = [
            wintypes.HWND,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM
        ]

        user32.PostMessageW.restype = wintypes.BOOL

        closed_count = 0

        EnumWindowsProc = ctypes.WINFUNCTYPE(
            wintypes.BOOL,
            wintypes.HWND,
            wintypes.LPARAM
        )

        def callback(hwnd, lparam):

            nonlocal closed_count

            if not user32.IsWindowVisible(hwnd):
                return True

            title = ctypes.create_unicode_buffer(512)

            user32.GetWindowTextW(
                hwnd,
                title,
                512
            )

            window_title = title.value.lower().strip()

            process_id = wintypes.DWORD()

            user32.GetWindowThreadProcessId(
                hwnd,
                ctypes.byref(process_id)
            )

            process_name = self.get_process_name(
                process_id.value
            )

            is_calculator = (
                app_name == "calculator"
                and (
                    "calculator" in window_title
                    or process_name in allowed_processes
                )
            )

            is_other_app = (
                app_name != "calculator"
                and process_name in allowed_processes
            )

            if is_calculator or is_other_app:

                success = user32.PostMessageW(
                    hwnd,
                    WM_CLOSE,
                    0,
                    0
                )

                if success:
                    closed_count += 1

            return True

        callback_function = EnumWindowsProc(callback)

        user32.EnumWindows(
            callback_function,
            0
        )

        if closed_count:
            return f"Sent a normal close request to {app_name}."

        return f"No open window for {app_name} was found."
    
    # ======================================
    # WINDOWS KEY CONTROL
    # ======================================

    def press_windows_key(self, virtual_key):

        user32 = ctypes.WinDLL("user32", use_last_error=True)

        KEYEVENTF_KEYUP = 0x0002

        user32.keybd_event(
            virtual_key,
            0,
            0,
            0
        )

        user32.keybd_event(
            virtual_key,
            0,
            KEYEVENTF_KEYUP,
            0
        )

    # ======================================
    # VOLUME CONTROL
    # ======================================

    def volume_up(self):

        VK_VOLUME_UP = 0xAF

        for _ in range(5):
            self.press_windows_key(VK_VOLUME_UP)

        return "Volume increased."

    def volume_down(self):

        VK_VOLUME_DOWN = 0xAE

        for _ in range(5):
            self.press_windows_key(VK_VOLUME_DOWN)

        return "Volume decreased."

    def mute_volume(self):

        VK_VOLUME_MUTE = 0xAD

        self.press_windows_key(VK_VOLUME_MUTE)

        return "Volume muted."

    def unmute_volume(self):

        # Windows mute key toggles mute state.
        VK_VOLUME_MUTE = 0xAD

        self.press_windows_key(VK_VOLUME_MUTE)

        return "Mute toggle activated."

    # ======================================
    # MEDIA CONTROL
    # ======================================

    def media_play_pause(self):

        VK_MEDIA_PLAY_PAUSE = 0xB3

        self.press_windows_key(VK_MEDIA_PLAY_PAUSE)

        return "Play or pause command sent."

    def media_next(self):

        VK_MEDIA_NEXT_TRACK = 0xB0

        self.press_windows_key(VK_MEDIA_NEXT_TRACK)

        return "Moving to the next track."

    def media_previous(self):

        VK_MEDIA_PREV_TRACK = 0xB1

        self.press_windows_key(VK_MEDIA_PREV_TRACK)

        return "Moving to the previous track."
    
    # ======================================
    # WINDOW MANAGEMENT
    # ======================================

    def minimize_window(self):

        user32 = ctypes.windll.user32

        hwnd = user32.GetForegroundWindow()

        if not hwnd:
            return "No active window found."

        user32.ShowWindow(hwnd, 6)  # SW_MINIMIZE

        return "Current window minimized."

    def maximize_window(self):

        user32 = ctypes.windll.user32

        hwnd = user32.GetForegroundWindow()

        if not hwnd:
            return "No active window found."

        user32.ShowWindow(hwnd, 3)  # SW_MAXIMIZE

        return "Current window maximized."

    def switch_window(self):

        user32 = ctypes.windll.user32

        VK_MENU = 0x12
        VK_TAB = 0x09
        KEYEVENTF_KEYUP = 0x0002

        # Hold ALT
        user32.keybd_event(VK_MENU, 0, 0, 0)

        # Press TAB
        user32.keybd_event(VK_TAB, 0, 0, 0)

        # Release TAB
        user32.keybd_event(
            VK_TAB, 0, KEYEVENTF_KEYUP, 0
        )

        # Release ALT
        user32.keybd_event(
            VK_MENU, 0, KEYEVENTF_KEYUP, 0
        )

        return "Switched to another window."

    # ======================================
    # SCREENSHOT
    # ======================================

    def take_screenshot(self):

        try:

            screenshot_dir = (
                Path(__file__).resolve().parent / "screenshots"
            )

            screenshot_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            filename = (
                "screenshot_"
                + datetime.now().strftime("%Y%m%d_%H%M%S")
                + ".png"
            )

            file_path = screenshot_dir / filename

            screenshot = ImageGrab.grab()
            screenshot.save(file_path)

            return f"Screenshot saved: {file_path}"

        except Exception as error:

            return f"Screenshot failed: {error}"
