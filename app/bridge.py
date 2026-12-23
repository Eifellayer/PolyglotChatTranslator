"""Oyun penceresinin sol üst köşesindeki piksel karesini ekrandan okur ve çözer.

İki biçim okunur: eski büyük kare (64 sütun, 4 piksellik hücreler) ve ince şerit (pencerenin en üst
kenarı boyunca tüm genişlikte, 2 piksellik hücreler, en çok 2 satır). İçerik ve sağlama aynıdır.

Protokol addon/PolyglotChatTranslator/Core.lua ile birebir aynı olmalı. Oyunun belleği okunmaz,
oyuna hiçbir girdi gönderilmez; yalnızca ekranın küçük bir bölgesi kopyalanır.
"""
from __future__ import annotations

import binascii
import ctypes
import struct
import threading
import time
from ctypes import wintypes
from dataclasses import dataclass

COLS, MAX_ROWS, CELL = 64, 16, 4
LOCATOR = (7, 0, 4, 2, 1, 0, 7, 0)
HEADER_BYTES, CRC_BYTES = 4, 2
MAX_PAYLOAD = (COLS * MAX_ROWS - len(LOCATOR)) * 3 // 8 - HEADER_BYTES - CRC_BYTES
WIDTH, HEIGHT = COLS * CELL, MAX_ROWS * CELL
STRIP_CELL, STRIP_ROWS = 2, 2
STRIP_ROW_CELLS = COLS * MAX_ROWS          # tek satırda bütün kare: 2048 pikselden geniş pencerelerde
STRIP_WIDTH, STRIP_HEIGHT = STRIP_ROW_CELLS * STRIP_CELL + 2, STRIP_ROWS * STRIP_CELL + 2   # 1 piksel kayma payı
KIND_INCOMING, KIND_OUTGOING, KIND_PING, KIND_OUTGOING_AUTO, KIND_REQUEST, KIND_APP_TOGGLE, KIND_TYPE = range(1, 8)
KIND_PART = 8            # "no\nsıra\ntoplam\nparça": tek kareye sığmayan isteğin parçası (görev çevirisi)
KIND_LANGS = 9           # "benim dilim\noyun dili": dilleri eklenti seçer, köprü kendi ayarını buna göre düzeltir
KIND_OUTGOING_TO = 10    # "dil\netiket\nönek\nmetin": KIND_OUTGOING_AUTO gibi, hedef dil karede yazar (fork)
KIND_PREFETCH = 11       # fork: "label\ntext": translate an incoming line ahead, nothing is pasted
KIND_READY = 12          # fork: the addon's receiver box has the keyboard: paste now (push);
                         # with the text "chat": the chat box is open and empty, type the own message now
KIND_HOLD = 13           # fork: "seconds": the player is typing, keep the own message that much longer
KIND_RP_PROFILE = 14     # fork: "text": the RP character as Total RP 3 describes it
KIND_CANCEL = 15         # fork: "no" (one per line): the addon gave these requests up, nothing is pasted for them
KINDS = tuple(range(1, 16))   # eski köprü 9, 10 ve 11'i tanımaz: kareyi okumadan atlar

POLL_SECONDS = 0.04
MISSES_TO_RESET = 3


@dataclass(frozen=True)
class Frame:
    kind: int
    seq: int
    text: str
    strip: bool = False      # ince şeritten okundu (eklenti yeni: yanıtta ":s" ile bildirilir)


def _pixel(pixels, width: int, x: int, y: int) -> int:
    o = (y * width + x) * 4
    return ((pixels[o + 2] > 127) << 2) | ((pixels[o + 1] > 127) << 1) | (pixels[o] > 127)


def decode(pixels) -> Frame | None:
    """Büyük kare. pixels: WIDTH x HEIGHT, yukarıdan aşağı BGRA bayt dizisi."""

    def symbol(index: int) -> int:
        col, row = index % COLS, index // COLS
        return _pixel(pixels, WIDTH, col * CELL + CELL // 2, row * CELL + CELL // 2)

    return _decode(symbol, COLS * MAX_ROWS)


def decode_strip(pixels, client_width: int = 0) -> Frame | None:
    """İnce şerit. pixels: STRIP_WIDTH x STRIP_HEIGHT. Şerit pencerenin tüm genişliğindedir: kare tek
    satıra sığıyorsa sütun sayısı önemsizdir; sığmıyorsa (dar pencere) sütun sayısı pencere genişliğinin
    yarısıdır. Şerit bir piksel kaymış olsa da okunur."""
    layouts = [STRIP_ROW_CELLS]
    base = client_width // STRIP_CELL
    for cols in (base, base - 1, base + 1, 512):
        if 0 < cols < STRIP_ROW_CELLS and cols not in layouts:
            layouts.append(cols)
    for cols in layouts:
        rows = 1 if cols >= STRIP_ROW_CELLS else STRIP_ROWS
        for oy in (0, 1):
            for ox in (0, 1):
                def symbol(index: int, ox=ox, oy=oy, cols=cols) -> int:
                    col, row = index % cols, index // cols
                    return _pixel(pixels, STRIP_WIDTH, ox + col * STRIP_CELL, oy + row * STRIP_CELL)

                frame = _decode(symbol, cols * rows)
                if frame:
                    return Frame(frame.kind, frame.seq, frame.text, True)
    return None


def _decode(symbol, cells: int) -> Frame | None:
    for i, expected in enumerate(LOCATOR):
        if symbol(i) != expected:
            return None

    def read(nbytes: int) -> bytes:
        nsym = -(-nbytes * 8 // 3)
        acc = 0
        for i in range(nsym):
            acc = (acc << 3) | symbol(len(LOCATOR) + i)
        return (acc >> (nsym * 3 - nbytes * 8)).to_bytes(nbytes, "big")

    head = read(HEADER_BYTES)
    kind, seq, length = head[0], head[1], int.from_bytes(head[2:4], "big")
    if kind not in KINDS or length > MAX_PAYLOAD:
        return None
    if len(LOCATOR) + -(-(HEADER_BYTES + length + CRC_BYTES) * 8 // 3) > cells:
        return None
    body = read(HEADER_BYTES + length + CRC_BYTES)
    if binascii.crc_hqx(body[:-CRC_BYTES], 0xFFFF) != int.from_bytes(body[-CRC_BYTES:], "big"):
        return None
    return Frame(kind, seq, body[HEADER_BYTES:-CRC_BYTES].decode("utf-8", "replace"))


# ---------------------------------------------------------------------------------------
# Win32
# ---------------------------------------------------------------------------------------
user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD),
    ]


def _prototype(func, restype, *argtypes):
    func.restype, func.argtypes = restype, argtypes


_prototype(user32.GetDC, wintypes.HDC, wintypes.HWND)
_prototype(user32.EnumWindows, wintypes.BOOL, WNDENUMPROC, wintypes.LPARAM)
_prototype(user32.IsWindow, wintypes.BOOL, wintypes.HWND)
_prototype(user32.IsWindowVisible, wintypes.BOOL, wintypes.HWND)
_prototype(user32.IsIconic, wintypes.BOOL, wintypes.HWND)
_prototype(user32.GetWindowTextW, ctypes.c_int, wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
_prototype(user32.GetClientRect, wintypes.BOOL, wintypes.HWND, ctypes.POINTER(wintypes.RECT))
_prototype(user32.ClientToScreen, wintypes.BOOL, wintypes.HWND, ctypes.POINTER(wintypes.POINT))
_prototype(user32.GetWindowThreadProcessId, wintypes.DWORD, wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
_prototype(user32.SetForegroundWindow, wintypes.BOOL, wintypes.HWND)
_prototype(gdi32.CreateCompatibleDC, wintypes.HDC, wintypes.HDC)
_prototype(gdi32.CreateDIBSection, wintypes.HBITMAP, wintypes.HDC, ctypes.POINTER(BITMAPINFOHEADER),
           wintypes.UINT, ctypes.POINTER(ctypes.c_void_p), wintypes.HANDLE, wintypes.DWORD)
_prototype(gdi32.SelectObject, wintypes.HGDIOBJ, wintypes.HDC, wintypes.HGDIOBJ)
_prototype(gdi32.BitBlt, wintypes.BOOL, wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
           wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.DWORD)
_prototype(kernel32.OpenProcess, wintypes.HANDLE, wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
_prototype(kernel32.CloseHandle, wintypes.BOOL, wintypes.HANDLE)
_prototype(kernel32.QueryFullProcessImageNameW, wintypes.BOOL, wintypes.HANDLE, wintypes.DWORD,
           wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))

SRCCOPY = 0x00CC0020
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


def enable_dpi_awareness() -> None:
    """Koordinatların fiziksel piksel olması için; pencere oluşturulmadan önce çağrılmalı."""
    try:
        ctypes.WinDLL("shcore").SetProcessDpiAwareness(2)
    except OSError:
        user32.SetProcessDPIAware()


class Capture:
    """Ekranın WIDTH x HEIGHT'lik bir bölgesini kopyalar (katmanlı pencereler hariç)."""

    def __init__(self, width: int = WIDTH, height: int = HEIGHT):
        self.width, self.height = width, height
        self._screen = user32.GetDC(None)
        self._dc = gdi32.CreateCompatibleDC(self._screen)
        header = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER), width, -height, 1, 32, 0)
        bits = ctypes.c_void_p()
        self._bitmap = gdi32.CreateDIBSection(self._dc, ctypes.byref(header), 0, ctypes.byref(bits), None, 0)
        if not self._bitmap or not bits.value:
            raise OSError("Ekran yakalama tamponu oluşturulamadı")
        gdi32.SelectObject(self._dc, self._bitmap)
        self.pixels = (ctypes.c_ubyte * (width * height * 4)).from_address(bits.value)

    def grab(self, x: int, y: int):
        if not gdi32.BitBlt(self._dc, 0, 0, self.width, self.height, self._screen, x, y, SRCCOPY):
            return None
        return self.pixels


def save_bmp(path: str, pixels, width: int = WIDTH, height: int = HEIGHT) -> None:
    data = bytes(pixels)
    header = struct.pack("<2sIHHI", b"BM", 54 + len(data), 0, 0, 54)
    info = struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0, len(data), 2835, 2835, 0, 0)
    with open(path, "wb") as f:
        f.write(header + info + data)


_exe_cache: dict[int, str] = {}
_GAME_EXES = ("wow.exe", "wowclassic.exe", "wowt.exe", "wowb.exe", "wowclassict.exe", "wowclassicb.exe")


def _exe_name(pid: int) -> str:
    """Yalnızca çalıştırılabilir dosyanın adını sorar; sürecin belleğine erişmez."""
    if pid not in _exe_cache:
        name = ""
        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if handle:
            buf = ctypes.create_unicode_buffer(1024)
            size = wintypes.DWORD(len(buf))
            if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
                name = buf.value.replace("/", "\\").rsplit("\\", 1)[-1].lower()
            kernel32.CloseHandle(handle)
        _exe_cache[pid] = name
    return _exe_cache[pid]


def game_exe_path(title: str = "World of Warcraft") -> str:
    """Fork: full path of the running game's program ("" when the game is not running). Tells the
    addon installer which game folder is in use; only the file name of the process is asked."""
    hwnd = find_game_window(title)
    if not hwnd:
        return ""
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not handle:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(len(buf))
        return buf.value if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)) else ""
    finally:
        kernel32.CloseHandle(handle)


def find_game_window(title: str = "World of Warcraft") -> int | None:
    """Başlığı eşleşen (yoksa oyunun exe'sine ait) en büyük görünür pencereyi döndürür."""
    by_title: list[tuple[int, int]] = []
    by_exe: list[tuple[int, int]] = []

    def visit(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        rect = wintypes.RECT()
        if not user32.GetClientRect(hwnd, ctypes.byref(rect)) or rect.right < WIDTH or rect.bottom < HEIGHT:
            return True
        area = rect.right * rect.bottom
        buf = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(hwnd, buf, len(buf))
        if title and buf.value.strip().lower() == title.lower():
            by_title.append((area, hwnd))
        else:
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if _exe_name(pid.value) in _GAME_EXES:
                by_exe.append((area, hwnd))
        return True

    user32.EnumWindows(WNDENUMPROC(visit), 0)
    found = by_title or by_exe
    return max(found)[1] if found else None


def client_width(hwnd: int) -> int:
    rect = wintypes.RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
        return 0
    return rect.right - rect.left


def client_origin(hwnd: int) -> tuple[int, int]:
    point = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(point))
    return point.x, point.y


def focus_window(hwnd: int | None) -> None:
    if hwnd and user32.IsWindow(hwnd):
        user32.SetForegroundWindow(hwnd)


# ---------------------------------------------------------------------------------------
# Otomatik yapıştır-gönder: oyuna Ctrl+V ve Enter tuşlarını yollar
# ---------------------------------------------------------------------------------------
class _KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class _MOUSEINPUT(ctypes.Structure):  # yalnızca INPUT birleşiminin boyutu doğru olsun diye
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class _INPUT(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [("ki", _KEYBDINPUT), ("mi", _MOUSEINPUT)]

    _anonymous_ = ("u",)
    _fields_ = [("type", wintypes.DWORD), ("u", _U)]


_prototype(user32.SendInput, wintypes.UINT, wintypes.UINT, ctypes.POINTER(_INPUT), ctypes.c_int)
_prototype(user32.GetForegroundWindow, wintypes.HWND)
_prototype(user32.GetAsyncKeyState, ctypes.c_short, ctypes.c_int)
_prototype(user32.MapVirtualKeyW, wintypes.UINT, wintypes.UINT, wintypes.UINT)
_prototype(user32.GetAncestor, wintypes.HWND, wintypes.HWND, wintypes.UINT)
_prototype(user32.ShowWindow, wintypes.BOOL, wintypes.HWND, ctypes.c_int)
_prototype(user32.GetWindowLongPtrW, ctypes.c_ssize_t, wintypes.HWND, ctypes.c_int)
_prototype(user32.SetWindowLongPtrW, ctypes.c_ssize_t, wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t)

VK_RETURN, VK_SHIFT, VK_CONTROL, VK_ALT, VK_LWIN, VK_RWIN = 0x0D, 0x10, 0x11, 0x12, 0x5B, 0x5C
VK_A, VK_C, VK_V = 0x41, 0x43, 0x56
VK_F11 = 0x7A
VK_F12 = 0x7B
_prototype(user32.GetClipboardSequenceNumber, wintypes.DWORD)
INPUT_KEYBOARD, KEYEVENTF_KEYUP = 1, 0x0002


def _key(vk: int, up: bool = False) -> _INPUT:
    scan = user32.MapVirtualKeyW(vk, 0)
    return _INPUT(type=INPUT_KEYBOARD, ki=_KEYBDINPUT(vk, scan, KEYEVENTF_KEYUP if up else 0, 0, 0))


def _send_keys(*inputs: _INPUT) -> bool:
    array = (_INPUT * len(inputs))(*inputs)
    return user32.SendInput(len(inputs), array, ctypes.sizeof(_INPUT)) == len(inputs)


last_failure = ""        # son tuş gönderiminin neden yapılamadığı (günlük için)


def _fail(reason: str) -> bool:
    global last_failure
    last_failure = reason
    return False


def _keys_released(timeout: float = 0.8) -> bool:
    """Kullanıcının bastığı Enter ve değiştirici tuşlar bırakılana kadar bekler."""
    deadline = time.monotonic() + timeout
    while any(user32.GetAsyncKeyState(vk) & 0x8000
              for vk in (VK_RETURN, VK_SHIFT, VK_CONTROL, VK_ALT, VK_LWIN, VK_RWIN)):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.02)
    return True


def type_into_chat(hwnd: int | None) -> bool:
    """Oyunu öne alır, Enter ile sohbet kutusunu açar, panodakini yapıştırıp gönderir."""
    if not hwnd or not user32.IsWindow(hwnd) or user32.IsIconic(hwnd):
        return _fail("oyun penceresi yok")
    if user32.GetForegroundWindow() != hwnd:
        user32.SetForegroundWindow(hwnd)
        deadline = time.monotonic() + 1.0
        while user32.GetForegroundWindow() != hwnd:
            if time.monotonic() > deadline:
                return _fail("oyun öne alınamadı")
            time.sleep(0.02)
        time.sleep(0.15)                       # oyun klavye odağını alsın
    if not _keys_released():
        return _fail("Shift/Ctrl/Alt/Enter basılı")
    if user32.GetForegroundWindow() != hwnd:
        return _fail("oyun önde değil")
    if not _send_keys(_key(VK_RETURN), _key(VK_RETURN, up=True)):
        return _fail("tuş gönderilemedi")
    time.sleep(0.2)                            # sohbet kutusu açılsın
    return paste_and_enter(hwnd)


def copy_selection(window: int, timeout: float = 0.6) -> bool:
    """Oyun dışı çeviri: öndeki programda seçili metni Ctrl+C ile panoya alır.
    Yalnızca window hâlâ öndeyse tuş yollar; pano değişmezse (seçili metin yok) False."""
    if not _keys_released(1.5):                # kısayolun Ctrl/Shift'i bırakılmadan Ctrl+C gitmesin
        return _fail("Shift/Ctrl/Alt basılı")
    if user32.GetAncestor(user32.GetForegroundWindow(), 2) != window:
        return _fail("pencere önde değil")
    before = user32.GetClipboardSequenceNumber()
    if not _send_keys(_key(VK_CONTROL), _key(VK_C), _key(VK_C, up=True), _key(VK_CONTROL, up=True)):
        return _fail("tuş gönderilemedi")
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if user32.GetClipboardSequenceNumber() != before:
            time.sleep(0.05)                       # program panoya yazmayı bitirsin
            return True
        time.sleep(0.02)
    return _fail("seçili metin yok")


def paste_into(window: int) -> bool:
    """Oyun dışı çeviri, "Yerine yaz": metnin alındığı pencereyi öne alıp panodakini yapıştırır.
    Pencere öne gelmezse hiçbir tuş yollanmaz."""
    if not window or not user32.IsWindow(window):
        return _fail("pencere kapanmış")
    user32.SetForegroundWindow(window)
    deadline = time.monotonic() + 1.0
    while user32.GetAncestor(user32.GetForegroundWindow(), 2) != window:
        if time.monotonic() > deadline:
            return _fail("pencere öne alınamadı")
        time.sleep(0.02)
    time.sleep(0.1)                                # pencere klavye odağını alsın
    if not _keys_released():
        return _fail("Shift/Ctrl/Alt/Enter basılı")
    if user32.GetAncestor(user32.GetForegroundWindow(), 2) != window:
        return _fail("pencere önde değil")
    sent = _send_keys(_key(VK_CONTROL), _key(VK_V), _key(VK_V, up=True), _key(VK_CONTROL, up=True))
    return sent or _fail("tuş gönderilemedi")


def paste_and_enter(hwnd: int | None, wanted=lambda: True) -> bool:
    """Oyun öndeyse odaktaki kutunun içeriğini panodakiyle değiştirip Enter'a basar.
    Başka bir pencereye asla tuş yollamaz.

    wanted: fork, asked right before the keys; False (the addon gave up meanwhile) = no key is pressed.

    Ctrl+A, Ctrl+V ve Enter tek seferde sıraya konur: kullanıcı o sırada yürümek için W'ye
    basıyor olsa bile araya harf giremez, önceden girmiş olanlar da Ctrl+A ile silinir."""
    if not hwnd or user32.GetForegroundWindow() != hwnd:
        return _fail("oyun önde değil")
    if not _keys_released():
        return _fail("Shift/Ctrl/Alt/Enter basılı")
    if user32.GetForegroundWindow() != hwnd:
        return _fail("oyun önde değil")
    if not wanted():
        return _fail("cancelled by the addon")
    sent = _send_keys(
        _key(VK_CONTROL), _key(VK_A), _key(VK_A, up=True), _key(VK_V), _key(VK_V, up=True), _key(VK_CONTROL, up=True),
        _key(VK_RETURN), _key(VK_RETURN, up=True),
    )
    return sent or _fail("tuş gönderilemedi")


def press_push_key(hwnd: int | None) -> bool:
    """Fork: presses Ctrl+Alt+Shift+F12, which the addon binds to its hidden "ready" button. Only while
    the game is in front and the user holds no modifier key or Enter (it does not wait for that)."""
    if not hwnd or user32.GetForegroundWindow() != hwnd:
        return _fail("oyun önde değil")
    if not _keys_released(0.0):
        return _fail("Shift/Ctrl/Alt/Enter basılı")
    sent = _send_keys(
        _key(VK_CONTROL), _key(VK_ALT), _key(VK_SHIFT), _key(VK_F12), _key(VK_F12, up=True),
        _key(VK_SHIFT, up=True), _key(VK_ALT, up=True), _key(VK_CONTROL, up=True),
    )
    return sent or _fail("tuş gönderilemedi")


def press_send_key(hwnd: int | None) -> bool:
    """Fork: brings the game to the front and presses Ctrl+Alt+Shift+F11. The addon answers with a
    "ready" frame saying "chat" once it has opened an empty chat box, and not at all while the player
    is typing. Unlike type_into_chat, no Enter goes into the game before that answer."""
    if not hwnd or not user32.IsWindow(hwnd) or user32.IsIconic(hwnd):
        return _fail("oyun penceresi yok")
    if user32.GetForegroundWindow() != hwnd:
        user32.SetForegroundWindow(hwnd)
        deadline = time.monotonic() + 1.0
        while user32.GetForegroundWindow() != hwnd:
            if time.monotonic() > deadline:
                return _fail("oyun öne alınamadı")
            time.sleep(0.02)
        time.sleep(0.15)                       # the game takes the keyboard
    if not _keys_released(0.3):
        return _fail("Shift/Ctrl/Alt/Enter basılı")
    sent = _send_keys(
        _key(VK_CONTROL), _key(VK_ALT), _key(VK_SHIFT), _key(VK_F11), _key(VK_F11, up=True),
        _key(VK_SHIFT, up=True), _key(VK_ALT, up=True), _key(VK_CONTROL, up=True),
    )
    return sent or _fail("tuş gönderilemedi")


def paste_replace(hwnd: int | None, wanted=lambda: True) -> bool:
    """Fork: like paste_and_enter without the Enter, for an addon that takes the text as it is pasted.
    A stray Enter could otherwise open the chat box when the addon no longer waits."""
    if not hwnd or user32.GetForegroundWindow() != hwnd:
        return _fail("oyun önde değil")
    if not _keys_released():
        return _fail("Shift/Ctrl/Alt/Enter basılı")
    if user32.GetForegroundWindow() != hwnd:
        return _fail("oyun önde değil")
    if not wanted():
        return _fail("cancelled by the addon")
    sent = _send_keys(_key(VK_CONTROL), _key(VK_A), _key(VK_A, up=True), _key(VK_V), _key(VK_V, up=True),
                      _key(VK_CONTROL, up=True))
    return sent or _fail("tuş gönderilemedi")


def paste_only(hwnd: int | None) -> bool:
    """Fork: Ctrl+V into the game and nothing else (no Enter): the addon takes a pushed text as it arrives."""
    if not hwnd or user32.GetForegroundWindow() != hwnd:
        return _fail("oyun önde değil")
    sent = _send_keys(_key(VK_CONTROL), _key(VK_V), _key(VK_V, up=True), _key(VK_CONTROL, up=True))
    return sent or _fail("tuş gönderilemedi")


class BridgeReader(threading.Thread):
    """Oyun penceresini izler; yeni bir kare çözülünce on_frame, durum değişince on_status çağırır."""

    def __init__(self, on_frame, on_status, title: str = "World of Warcraft"):
        super().__init__(daemon=True, name="bridge-reader")
        self.on_frame, self.on_status, self.title = on_frame, on_status, title
        self.hwnd: int | None = None
        self._halt = threading.Event()

    def stop(self) -> None:
        self._halt.set()

    def run(self) -> None:
        capture = Capture()
        strip = Capture(STRIP_WIDTH, STRIP_HEIGHT)
        last_search = 0.0
        last_key = None
        misses = 0
        reported = None
        while not self._halt.is_set():
            now = time.monotonic()
            if now - last_search > 2 or (self.hwnd and not user32.IsWindow(self.hwnd)):
                last_search = now
                self.hwnd = find_game_window(self.title)
                if (self.hwnd is not None) != reported:
                    reported = self.hwnd is not None
                    self.on_status(reported)
            frame = None
            if self.hwnd and not user32.IsIconic(self.hwnd):
                origin = client_origin(self.hwnd)
                pixels = strip.grab(*origin)
                if pixels is not None:
                    frame = decode_strip(pixels, client_width(self.hwnd))
                if frame is None:
                    pixels = capture.grab(*origin)
                    if pixels is not None:
                        frame = decode(pixels)
            if frame is None:
                misses += 1
                if misses >= MISSES_TO_RESET:
                    last_key = None
            else:
                misses = 0
                key = (frame.kind, frame.seq, frame.text)      # şerit ve ardından gelen büyük kare aynıdır
                if key != last_key:
                    last_key = key
                    self.on_frame(frame)
            self._halt.wait(POLL_SECONDS if self.hwnd else 1.0)
