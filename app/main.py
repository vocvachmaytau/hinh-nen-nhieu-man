# -*- coding: utf-8 -*-
"""Hinh Nen Nhieu Man - dat hinh nen rieng / ghep chung cho PC nhieu man hinh.
Chi dung thu vien co san cua Python (khong can pip). Chay tren Windows 10/11.
"""
import ctypes
import ctypes.wintypes as wt
import glob
import json
import math
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import traceback
import urllib.parse
import urllib.request
import zipfile
import uuid
import webbrowser
import winreg
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(BASE, 'app')
UI = os.path.join(APP, 'ui')
DATA = os.path.join(BASE, 'data')
LIB = os.path.join(DATA, 'library')
CFG = os.path.join(DATA, 'config.json')
APPLIED = os.path.join(DATA, 'applied.json')
LIBJSON = os.path.join(DATA, 'library.json')
PORT = 47821
URL = 'http://127.0.0.1:%d/' % PORT
LIVE_TITLE = 'HNNM-LIVE'
APP_NAME = 'HinhNenNhieuMan'

os.makedirs(os.path.join(LIB, 'static'), exist_ok=True)
os.makedirs(os.path.join(LIB, 'live'), exist_ok=True)

# pythonw khong co cua so console: ghi loi ra file de con biet ma sua
if sys.stderr is None or 'pythonw' in os.path.basename(sys.executable).lower():
    _log = open(os.path.join(DATA, 'log.txt'), 'a', encoding='utf-8', buffering=1)
    sys.stdout = _log
    sys.stderr = _log


def log(*a):
    print(time.strftime('%Y-%m-%d %H:%M:%S'), *a, flush=True)


user32 = ctypes.WinDLL('user32', use_last_error=True)
try:
    ctypes.WinDLL('shcore').SetProcessDpiAwareness(2)
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass

# ---------------------------------------------------------------- Win32 ----
LRESULT = ctypes.c_ssize_t
user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
user32.GetWindowLongPtrW.argtypes = [wt.HWND, ctypes.c_int]
user32.SetWindowLongPtrW.restype = ctypes.c_ssize_t
user32.SetWindowLongPtrW.argtypes = [wt.HWND, ctypes.c_int, ctypes.c_ssize_t]
user32.FindWindowW.restype = wt.HWND
user32.FindWindowExW.restype = wt.HWND
user32.FindWindowExW.argtypes = [wt.HWND, wt.HWND, wt.LPCWSTR, wt.LPCWSTR]
user32.SetParent.restype = wt.HWND
user32.SetParent.argtypes = [wt.HWND, wt.HWND]
user32.GetParent.restype = wt.HWND
user32.GetParent.argtypes = [wt.HWND]
user32.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.UINT]
user32.SendMessageTimeoutW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM, wt.UINT, wt.UINT, ctypes.POINTER(ctypes.c_size_t)]
user32.IsWindow.argtypes = [wt.HWND]
user32.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
user32.SetLayeredWindowAttributes.argtypes = [wt.HWND, wt.DWORD, wt.BYTE, wt.DWORD]
user32.SystemParametersInfoW.argtypes = [wt.UINT, wt.UINT, ctypes.c_void_p, wt.UINT]
user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
user32.GetWindowTextLengthW.argtypes = [wt.HWND]
user32.GetWindowTextW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
user32.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
user32.GetMonitorInfoW.argtypes = [wt.HMONITOR, ctypes.c_void_p]
user32.ShowWindow.argtypes = [wt.HWND, ctypes.c_int]
user32.InvalidateRect.argtypes = [wt.HWND, wt.LPVOID, wt.BOOL]
user32.IsWindowVisible.argtypes = [wt.HWND]
user32.SetForegroundWindow.argtypes = [wt.HWND]

GWL_STYLE, GWL_EXSTYLE = -16, -20
WS_CHILD, WS_VISIBLE, WS_POPUP = 0x40000000, 0x10000000, 0x80000000
WS_CAPTION, WS_THICKFRAME, WS_SYSMENU = 0x00C00000, 0x00040000, 0x00080000
WS_MINIMIZEBOX, WS_MAXIMIZEBOX = 0x00020000, 0x00010000
WS_EX_LAYERED, WS_EX_APPWINDOW, WS_EX_TOOLWINDOW = 0x00080000, 0x00040000, 0x00000080
SWP_NOACTIVATE, SWP_SHOWWINDOW, SWP_NOZORDER, SWP_FRAMECHANGED = 0x10, 0x40, 0x4, 0x20


class MONITORINFOEXW(ctypes.Structure):
    _fields_ = [('cbSize', wt.DWORD), ('rcMonitor', wt.RECT), ('rcWork', wt.RECT),
                ('dwFlags', wt.DWORD), ('szDevice', wt.WCHAR * 32)]


class DISPLAY_DEVICEW(ctypes.Structure):
    _fields_ = [('cb', wt.DWORD), ('DeviceName', wt.WCHAR * 32), ('DeviceString', wt.WCHAR * 128),
                ('StateFlags', wt.DWORD), ('DeviceID', wt.WCHAR * 128), ('DeviceKey', wt.WCHAR * 128)]


class DEVMODEW(ctypes.Structure):
    _fields_ = [('dmDeviceName', wt.WCHAR * 32), ('dmSpecVersion', wt.WORD), ('dmDriverVersion', wt.WORD),
                ('dmSize', wt.WORD), ('dmDriverExtra', wt.WORD), ('dmFields', wt.DWORD),
                ('dmPositionX', wt.LONG), ('dmPositionY', wt.LONG), ('dmDisplayOrientation', wt.DWORD),
                ('dmDisplayFixedOutput', wt.DWORD), ('dmColor', ctypes.c_short), ('dmDuplex', ctypes.c_short),
                ('dmYResolution', ctypes.c_short), ('dmTTOption', ctypes.c_short), ('dmCollate', ctypes.c_short),
                ('dmFormName', wt.WCHAR * 32), ('dmLogPixels', wt.WORD), ('dmBitsPerPel', wt.DWORD),
                ('dmPelsWidth', wt.DWORD), ('dmPelsHeight', wt.DWORD), ('dmDisplayFlags', wt.DWORD),
                ('dmDisplayFrequency', wt.DWORD), ('dmICMMethod', wt.DWORD), ('dmICMIntent', wt.DWORD),
                ('dmMediaType', wt.DWORD), ('dmDitherType', wt.DWORD), ('dmReserved1', wt.DWORD),
                ('dmReserved2', wt.DWORD), ('dmPanningWidth', wt.DWORD), ('dmPanningHeight', wt.DWORD)]


MonitorEnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HMONITOR, wt.HDC, ctypes.POINTER(wt.RECT), wt.LPARAM)
EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
user32.GetWindowRect.argtypes = [wt.HWND, ctypes.POINTER(wt.RECT)]
user32.ClientToScreen.argtypes = [wt.HWND, ctypes.POINTER(wt.POINT)]
user32.EnumChildWindows.argtypes = [wt.HWND, EnumWindowsProc, wt.LPARAM]


def virtual_screen():
    g = user32.GetSystemMetrics
    return {'x': g(76), 'y': g(77), 'w': g(78), 'h': g(79)}


def read_edid(model, inst):
    try:
        k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                           r'SYSTEM\CurrentControlSet\Enum\DISPLAY\%s\%s\Device Parameters' % (model, inst))
        edid, _ = winreg.QueryValueEx(k, 'EDID')
        return bytes(edid)
    except OSError:
        return None


def edid_info(edid):
    """Tra ve (inch, ten) doc tu EDID cua man hinh."""
    if not edid or len(edid) < 128:
        return None, None
    hmm = edid[66] | ((edid[68] & 0xF0) << 4)
    vmm = edid[67] | ((edid[68] & 0x0F) << 8)
    if hmm < 100 or vmm < 50:
        hmm, vmm = edid[21] * 10, edid[22] * 10
    inch = None
    if hmm >= 100 and vmm >= 50:
        inch = round(math.hypot(hmm, vmm) / 25.4 * 2) / 2
        if inch < 10 or inch > 110:
            inch = None
    name = None
    for off in (54, 72, 90, 108):
        d = edid[off:off + 18]
        if d[0:3] == b'\0\0\0' and d[3] == 0xFC:
            name = d[5:18].decode('ascii', 'ignore').split('\n')[0].strip()
    return inch, name


def detect_monitors():
    res = []

    def cb(hm, hdc, rc, lp):
        mi = MONITORINFOEXW()
        mi.cbSize = ctypes.sizeof(mi)
        user32.GetMonitorInfoW(hm, ctypes.byref(mi))
        r = mi.rcMonitor
        res.append({'device': mi.szDevice, 'left': r.left, 'top': r.top,
                    'pw': r.right - r.left, 'ph': r.bottom - r.top, 'primary': bool(mi.dwFlags & 1)})
        return True

    user32.EnumDisplayMonitors(None, None, MonitorEnumProc(cb), 0)
    for m in res:
        dd = DISPLAY_DEVICEW()
        dd.cb = ctypes.sizeof(dd)
        did, label = '', ''
        if user32.EnumDisplayDevicesW(m['device'], 0, ctypes.byref(dd), 1):
            did, label = dd.DeviceID, dd.DeviceString
        parts = did.split('#')
        inch, name = None, None
        if len(parts) >= 3:
            inch, name = edid_info(read_edid(parts[1], parts[2]))
            m['id'] = (parts[1] + '_' + parts[2]).replace('&', '-')
        else:
            m['id'] = m['device'].replace('\\', '').replace('.', '')
        m['detInch'] = inch
        m['name'] = name or label or m['device']
        m['orient'] = monitor_orient(m['device'])
    res.sort(key=lambda m: (m['left'], m['top']))
    for i, m in enumerate(res):
        m['num'] = i + 1
    return res


def monitor_orient(device):
    """Huong hien tai giong Windows: 0 Ngang, 1 Doc, 2 Ngang (da lat), 3 Doc (da lat)."""
    try:
        dm = DEVMODEW()
        dm.dmSize = ctypes.sizeof(DEVMODEW)
        if user32.EnumDisplaySettingsW(device, -1, ctypes.byref(dm)):
            return int(dm.dmDisplayOrientation) % 4
    except Exception:
        pass
    return 0


def rotate_monitor(device, orient):
    """orient: 0 Ngang, 1 Doc (DMDO_90), 2 Ngang da lat (DMDO_180), 3 Doc da lat (DMDO_270)."""
    dm = DEVMODEW()
    dm.dmSize = ctypes.sizeof(DEVMODEW)
    if not user32.EnumDisplaySettingsW(device, -1, ctypes.byref(dm)):
        return 'Không đọc được thông số màn hình'
    cur = dm.dmDisplayOrientation
    new = int(orient) % 4
    if cur == new:
        return None
    if (cur % 2) != (new % 2):
        dm.dmPelsWidth, dm.dmPelsHeight = dm.dmPelsHeight, dm.dmPelsWidth
    dm.dmDisplayOrientation = new
    dm.dmFields |= 0x80 | 0x80000 | 0x100000
    r = user32.ChangeDisplaySettingsExW(device, ctypes.byref(dm), None, 1, None)
    return None if r == 0 else 'Windows không cho xoay (mã %d)' % r


def set_static_wallpaper(path):
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Control Panel\Desktop', 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(k, 'WallpaperStyle', 0, winreg.REG_SZ, '22')  # 22 = Trai dai (Span)
    winreg.SetValueEx(k, 'TileWallpaper', 0, winreg.REG_SZ, '0')
    winreg.SetValueEx(k, 'JPEGImportQuality', 0, winreg.REG_DWORD, 100)
    winreg.CloseKey(k)
    buf = ctypes.create_unicode_buffer(path)
    ok = user32.SystemParametersInfoW(20, 0, buf, 3)
    return bool(ok)


def startup_get():
    try:
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run')
        winreg.QueryValueEx(k, APP_NAME)
        return True
    except OSError:
        return False


def startup_set(on):
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0,
                       winreg.KEY_SET_VALUE)
    if on:
        exe = sys.executable
        if exe.lower().endswith('python.exe'):
            exe = exe[:-10] + 'pythonw.exe'
        winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ,
                          '"%s" "%s" --background' % (exe, os.path.abspath(__file__)))
    else:
        try:
            winreg.DeleteValue(k, APP_NAME)
        except OSError:
            pass


def find_edge():
    for base in (os.environ.get('ProgramFiles(x86)'), os.environ.get('ProgramFiles'),
                 os.environ.get('LOCALAPPDATA')):
        if base:
            p = os.path.join(base, 'Microsoft', 'Edge', 'Application', 'msedge.exe')
            if os.path.exists(p):
                return p
    return None


def window_title(h):
    n = user32.GetWindowTextLengthW(h)
    b = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(h, b, n + 1)
    return b.value


def find_window_by_title(part):
    """Tim cua so theo tieu de, ca cua so da duoc gan vao desktop."""
    found = []

    def cb(h, lp):
        if part in window_title(h):
            found.append(h)
        return True

    proc = EnumWindowsProc(cb)
    user32.EnumWindows(proc, 0)
    if not found:
        tops = []

        def cb2(h, lp):
            cls = ctypes.create_unicode_buffer(64)
            user32.GetClassNameW(h, cls, 64)
            if cls.value in ('Progman', 'WorkerW'):
                tops.append(h)
            return True

        user32.EnumWindows(EnumWindowsProc(cb2), 0)
        for t in tops:
            user32.EnumChildWindows(t, proc, 0)
    return found[0] if found else None


def desktop_target(mode='worker'):
    """Tim cua so nam duoi icon desktop. Tra ve (parent, insert_after, can_layered)."""
    progman = user32.FindWindowW('Progman', None)
    res = ctypes.c_size_t()
    user32.SendMessageTimeoutW(progman, 0x052C, 0xD, 0x1, 0, 1000, ctypes.byref(res))
    user32.SendMessageTimeoutW(progman, 0x052C, 0, 0, 0, 1000, ctypes.byref(res))
    defview = user32.FindWindowExW(progman, None, 'SHELLDLL_DefView', None)
    inner_worker = user32.FindWindowExW(progman, None, 'WorkerW', None)
    if defview and inner_worker:  # Windows 11 24H2 tro len: icon va WorkerW nam trong Progman
        if mode == 'progman':
            return progman, defview, True
        return inner_worker, None, False  # ve ngay trong WorkerW (lop ve hinh nen)
    box = {}

    def cb(h, lp):
        if user32.FindWindowExW(h, None, 'SHELLDLL_DefView', None):
            box['w'] = user32.FindWindowExW(None, h, 'WorkerW', None)
        return True

    user32.EnumWindows(EnumWindowsProc(cb), 0)
    if box.get('w'):
        return box['w'], None, False
    if defview:  # khong tim thay WorkerW: dat ngay duoi icon trong Progman
        return progman, defview, True
    return progman, None, False


# --------------------------------------------------------------- Data ----
lock = threading.RLock()


def jload(p, default):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def jsave(p, obj):
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


SETTINGS = os.path.join(DATA, 'settings.json')


def settings():
    return jload(SETTINGS, {})


def settings_set(**kw):
    st = settings()
    st.update(kw)
    jsave(SETTINGS, st)


def light_state(mons):
    c = settings().get('light', {})
    out = {}
    for m in mons:
        mc = dict(c.get(m['id'], {}))
        dev = m.get('device')
        if light.ddc.get(dev) is not False or 'bright' not in mc:
            if dev not in light.cur or time.time() - light.read_at.get(dev, 0) > 60:
                light.read_at[dev] = time.time()
                try:
                    light.read(m)
                except Exception:
                    pass
            mc['bright'] = light.cur.get(m.get('device'), mc.get('bright', 100))
        mc['ddc'] = light.ddc.get(m.get('device')) is not False
        out[m['id']] = mc
    return out


def library():
    lib = jload(LIBJSON, None)
    if lib is None:  # lan dau: lay vai hinh nen co san cua Windows lam mau
        lib = []
        files = sorted(glob.glob(r'C:\Windows\Web\Wallpaper\*\*.jpg'))[:8]
        for f in files:
            iid = uuid.uuid4().hex[:10]
            dst = iid + os.path.splitext(f)[1].lower()
            try:
                shutil.copy(f, os.path.join(LIB, 'static', dst))
            except OSError:
                continue
            lib.append({'id': iid, 'kind': 'static', 'name': os.path.splitext(os.path.basename(f))[0],
                        'file': dst, 'ratio': None})
        jsave(LIBJSON, lib)
    changed = False
    for it in lib:
        if it.get('kind') == 'live' and it.get('file') and 'codec' not in it \
                and not it['file'].lower().endswith(('.gif', '.webp')):
            it.update(sniff_video(os.path.join(LIB, 'live', it['file'])))
            changed = True
    if changed:
        jsave(LIBJSON, [{k: v for k, v in i.items() if k != 'url'} for i in lib])
    for it in lib:
        if it.get('kind') == 'live' and it.get('playable') is False and not it.get('converted'):
            st = conv.status.get(it['id'])
            if not st:
                conv.add(it['id'])
            it['conv'] = conv.status.get(it['id'])
        if it.get('file'):
            it['url'] = '/lib/%s/%s' % (it['kind'], urllib.parse.quote(it['file']))
    return lib


VIDEO_CODECS = [  # (ma trong file, ten, Edge phat duoc?, ghi chu)
    (b'hvc1', 'H.265/HEVC', False, 'Edge chỉ phát HEVC khi máy cài "HEVC Video Extensions" (Microsoft Store) và card đồ họa hỗ trợ.'),
    (b'hev1', 'H.265/HEVC', False, 'Edge chỉ phát HEVC khi máy cài "HEVC Video Extensions" (Microsoft Store) và card đồ họa hỗ trợ.'),
    (b'apch', 'Apple ProRes', False, 'Edge không phát ProRes.'), (b'apcn', 'Apple ProRes', False, 'Edge không phát ProRes.'),
    (b'apcs', 'Apple ProRes', False, 'Edge không phát ProRes.'), (b'apco', 'Apple ProRes', False, 'Edge không phát ProRes.'),
    (b'ap4h', 'Apple ProRes', False, 'Edge không phát ProRes.'),
    (b'mp4v', 'MPEG-4 cũ', False, 'Edge không phát MPEG-4 Part 2 (kiểu Xvid/DivX).'),
    (b'avc1', 'H.264', True, ''), (b'avc3', 'H.264', True, ''),
    (b'av01', 'AV1', True, 'Nếu không chạy: cài "AV1 Video Extension" từ Microsoft Store.'),
    (b'vp09', 'VP9', True, ''), (b'vp08', 'VP8', True, ''),
    (b'V_MPEGH/ISO/HEVC', 'H.265/HEVC', False, 'Edge chỉ phát HEVC khi máy cài "HEVC Video Extensions" (Microsoft Store) và card đồ họa hỗ trợ.'),
    (b'V_MPEG4/ISO/AVC', 'H.264', True, ''), (b'V_VP9', 'VP9', True, ''), (b'V_AV1', 'AV1', True, ''),
]


def sniff_video(path):
    """Doc dau va cuoi file de biet video nen bang chuan nao (khong can ffmpeg)."""
    try:
        size = os.path.getsize(path)
        with open(path, 'rb') as f:
            buf = f.read(8 << 20)
            if size > 16 << 20:
                f.seek(size - (8 << 20))
                buf += f.read()
    except OSError:
        return {'codec': '?', 'playable': True, 'note': ''}
    best = None
    for tag, name, ok, note in VIDEO_CODECS:
        i = buf.find(tag)
        if i >= 0 and (best is None or i < best[0]):
            best = (i, name, ok, note)
    if path.lower().endswith('.avi'):
        return {'codec': 'AVI', 'playable': False, 'note': 'Edge không phát file .avi.'}
    if not best:
        return {'codec': '?', 'playable': True, 'note': ''}
    return {'codec': best[1], 'playable': best[2], 'note': best[3]}


def dims(inch, pw, ph):
    a = pw / ph
    h = inch / math.sqrt(1 + a * a)
    return a * h, h


def win_sig(ms=None):
    """Chu ky bo cuc man hinh trong cai dat Windows (vi tri + do phan giai)."""
    ms = ms if ms is not None else detect_monitors()
    return '|'.join('%s:%d,%d,%d,%d' % (m['id'], m['left'], m['top'], m['pw'], m['ph']) for m in sorted(ms, key=lambda m: m['id']))


def default_layout(ms):
    for m in ms:
        m['dw'], m['dh'] = dims(m['inch'], m['pw'], m['ph'])
        m['ppi'] = m['pw'] / m['dw']
    placed = []
    for m in sorted(ms, key=lambda m: m['left']):
        nb = None
        for p in placed:
            if abs(p['left'] + p['pw'] - m['left']) <= 2:
                nb = p
        if nb:
            ppi = (nb['ppi'] + m['ppi']) / 2
            m['x'] = nb['x'] + nb['dw'] + 0.8
            cy_pix = (m['top'] + m['ph'] / 2) - (nb['top'] + nb['ph'] / 2)
            m['y'] = nb['y'] + nb['dh'] / 2 - m['dh'] / 2 + cy_pix / ppi
        else:
            m['x'] = m['left'] / m['ppi']
            m['y'] = m['top'] / m['ppi']
        placed.append(m)
    mx = min(m['x'] for m in ms)
    my = min(m['y'] for m in ms)
    for m in ms:
        m['x'] = round(m['x'] - mx + 1, 2)
        m['y'] = round(m['y'] - my + 1, 2)


def build_state(applied=False):
    with lock:
        cfg = jload(APPLIED if applied else CFG, {})
        lib = library()
        mons = detect_monitors()
        saved = cfg.get('monitors', {})
        groups = cfg.get('groups', {})
        first_static = next((i['id'] for i in lib if i['kind'] == 'static'), None)
        letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        new = [m for m in mons if 'x' not in saved.get(m['id'], {})]
        # May doi bo cuc man trong Windows (keo man, doi do phan giai): xep lai so do theo Windows
        if cfg.get('winsig') and cfg['winsig'] != win_sig(mons):
            new = mons
        for m in mons:
            s = saved.get(m['id'], {})
            m['inch'] = s.get('inch') or m['detInch'] or 24
            for k, d in (('zoom', 100), ('ox', 0), ('oy', 0)):
                m[k] = s.get(k, d)
            m['g'] = s.get('g')
            if 'x' in s and not new:
                m['x'], m['y'] = s['x'], s['y']
        if new:
            default_layout(mons)
        used = set(m['g'] for m in mons if m['g'])
        for m in mons:
            if not m['g']:
                m['g'] = next(l for l in letters if l not in used)
                used.add(m['g'])
            if m['g'] not in groups:
                groups[m['g']] = {'wp': first_static, 'fit': 'cover'}
            for k in ('dw', 'dh', 'ppi'):
                m.pop(k, None)
        return {'virtual': virtual_screen(), 'monitors': mons, 'groups': groups, 'library': lib,
                'startup': startup_get(), 'liveRunning': live.running(), 'liveWanted': live.wanted,
                'interval': cfg.get('interval', 5), 'linterval': cfg.get('linterval', 5), 'slideshowOn': slides.active(),
                'light': light_state(mons), 'align': cfg.get('align', {}), 'alignV': cfg.get('alignV'), 'offset': cfg.get('offset', 0),
                'version': cfg.get('version', 0)}


# ---------------------------------------------------------------- Live ----
class LiveEngine:
    def __init__(self):
        self.proc = None
        self.hwnd = None
        self.parent = None
        self.wanted = False
        self.vs = None
        self.started_at = 0
        self.after = None
        self.lock = threading.RLock()
        self.vs_new, self.vs_since = None, 0  # man ao vua doi, cho on dinh roi moi gan lai
        self.fitted = None  # (man ao, vi tri cua so da khop) de hien lai dung cho, khong lo thanh tieu de
        c = settings().get('liveCrop') or [0, 0]
        self.crop = (0, 0)

    def running(self):
        return bool(self.hwnd and user32.IsWindow(self.hwnd))

    def kill_window(self, h):
        pid = wt.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if pid.value:
            subprocess.run(['taskkill', '/PID', str(pid.value), '/T', '/F'],
                           creationflags=0x08000000, capture_output=True)

    def show(self, on):
        if self.running():
            self.place()
            if on:
                self.fit()

    def start(self, warm=False):
        """warm=True: mo san cua so an (khi dang mo app) de luc chon hinh dong la hien ngay."""
        if not warm:
            self.wanted = True
        if self.running():
            self.show(self.wanted)
            return
        if time.time() - self.started_at < 15:
            return
        edge = find_edge()
        if not edge:
            log('Khong tim thay Microsoft Edge de chay hinh nen dong')
            return
        old = find_window_by_title(LIVE_TITLE)
        if old:
            self.kill_window(old)
            time.sleep(1)
        vs = virtual_screen()
        args = [edge, '--app=' + URL + 'live', '--user-data-dir=' + os.path.join(DATA, 'edge-live'),
                '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--mute-audio',
                '--autoplay-policy=no-user-gesture-required', '--hide-crash-restore-bubble',
                '--disable-session-crashed-bubble', '--disable-backgrounding-occluded-windows',
                '--disable-renderer-backgrounding', '--disable-background-timer-throttling',
                '--disable-background-media-suspend',
                '--disable-features=CalculateNativeWinOcclusion,msEdgeStartupBoost',
                # Mo ngoai man hinh de khong thay cua so nhay len truoc khi gan vao hinh nen
                '--window-position=-32000,-32000', '--window-size=%d,%d' % (vs['w'], vs['h'])]
        si = subprocess.STARTUPINFO()
        si.dwFlags |= 1  # STARTF_USESHOWWINDOW
        si.wShowWindow = 4  # SW_SHOWNOACTIVATE: khong cuop focus
        self.proc = subprocess.Popen(args, startupinfo=si)
        self.hwnd = None
        self.started_at = time.time()
        log('Bat hinh nen dong, pid', self.proc.pid)
        threading.Thread(target=self.catch, args=(self.proc.pid,), daemon=True).start()

    def catch(self, pid):
        """Bat cua so Edge ngay khi vua hien (khoang 20ms), giau di roi gan vao hinh nen."""
        end = time.time() + 25
        while time.time() < end and not self.running():
            found = []

            def cb(h, lp):
                if not user32.IsWindowVisible(h):
                    return True
                cls = ctypes.create_unicode_buffer(64)
                user32.GetClassNameW(h, cls, 64)
                if cls.value != 'Chrome_WidgetWin_1':
                    return True
                t = window_title(h)
                wp = wt.DWORD()
                user32.GetWindowThreadProcessId(h, ctypes.byref(wp))
                if LIVE_TITLE in t or '47821/live' in t or (wp.value == pid and UI_TITLE not in t):
                    found.append(h)
                return True

            user32.EnumWindows(EnumWindowsProc(cb), 0)
            if found:
                h = found[0]
                try:
                    # Lam trong suot + dua ra ngoai ngay lap tuc, roi gan vao desktop
                    ex = user32.GetWindowLongPtrW(h, GWL_EXSTYLE)
                    user32.SetWindowLongPtrW(h, GWL_EXSTYLE, ex | WS_EX_LAYERED)
                    user32.SetLayeredWindowAttributes(h, 0, 0, 2)
                    user32.SetWindowPos(h, None, -32000, -32000, 0, 0, 0x0001 | 0x0004 | 0x0010)
                    with self.lock:
                        if not self.running():
                            self.attach(h)
                    log('Da bat cua so hinh nen dong sau', round(time.time() - self.started_at, 2), 'giay')
                except Exception:
                    log(traceback.format_exc())
                return
            time.sleep(0.02)

    def attach(self, h):
        self.fitted = None
        parent, after, layered = desktop_target(settings().get('liveMode', 'worker'))
        vs = virtual_screen()
        st = user32.GetWindowLongPtrW(h, GWL_STYLE)
        st = (st & ~(WS_POPUP | WS_CAPTION | WS_THICKFRAME | WS_SYSMENU | WS_MINIMIZEBOX | WS_MAXIMIZEBOX)) \
            | WS_CHILD | WS_VISIBLE
        user32.SetWindowLongPtrW(h, GWL_STYLE, st)
        ex = user32.GetWindowLongPtrW(h, GWL_EXSTYLE) & ~WS_EX_APPWINDOW & ~WS_EX_LAYERED
        if layered:
            ex |= WS_EX_LAYERED
        user32.SetWindowLongPtrW(h, GWL_EXSTYLE, ex)
        if layered:
            user32.SetLayeredWindowAttributes(h, 0, 255, 2)
        user32.SetParent(h, parent)
        self.after = after
        self.hwnd = h
        self.place(vs)
        user32.ShowWindow(h, 5)
        user32.InvalidateRect(parent, None, True)
        self.hwnd, self.parent, self.vs = h, parent, vs
        threading.Thread(target=self.fit_soon, daemon=True).start()
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(parent, cls, 64)
        log('Gan hinh nen dong vao desktop', h, '->', parent, cls.value, 'layered' if layered else '',
            'mode=' + settings().get('liveMode', 'worker'))

    def fit_soon(self):
        # Khop ngay sau khi gan de khong lo thanh tieu de trong luc doi
        for d in (0.1, 0.2, 0.3, 0.5, 1.0):
            time.sleep(d)
            try:
                if self.wanted:
                    self.fit()
            except Exception:
                pass

    def place(self, vs=None):
        """Dat cua so phu kin desktop; day thanh tieu de cua Edge ra ngoai de khong thay.
        Khong dung hinh dong thi dua cua so ra ngoai vung desktop (khong giau han, de Edge khong doi trang thai)."""
        vs = vs or virtual_screen()
        if self.fitted and self.fitted[0] == vs:
            x, y, w, h = self.fitted[1]
            flags = SWP_NOACTIVATE | SWP_SHOWWINDOW
        else:
            top, side = self.crop
            x, y, w, h = -side, -top, vs['w'] + 2 * side, vs['h'] + top + side
            flags = SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_FRAMECHANGED
        if not self.wanted:
            x += vs['w'] + 400
        user32.SetWindowPos(self.hwnd, self.after, x, y, w, h, flags)

    def content_rect(self):
        """Vi tri vung ve that su cua Edge (khong tinh vien/thanh tieu de), tinh theo toa do cua desktop."""
        best = []

        def cb(h, lp):
            cls = ctypes.create_unicode_buffer(64)
            user32.GetClassNameW(h, cls, 64)
            if cls.value == 'Chrome_RenderWidgetHostHWND' and user32.IsWindowVisible(h):
                r = wt.RECT()
                user32.GetWindowRect(h, ctypes.byref(r))
                best.append(((r.right - r.left) * (r.bottom - r.top), r))
            return True

        user32.EnumChildWindows(self.hwnd, EnumWindowsProc(cb), 0)
        if not best:
            return None
        r = max(best, key=lambda x: x[0])[1]
        org = wt.POINT(0, 0)
        user32.ClientToScreen(self.parent, ctypes.byref(org))
        return r.left - org.x, r.top - org.y, r.right - r.left, r.bottom - r.top

    def fit(self):
        """Chinh cho vung video khop dung 0,0 -> rong x cao cua desktop (day vien, thanh tieu de ra ngoai)."""
        if not self.running():
            return
        c = self.content_rect()
        if not c:
            return
        vs = self.vs or virtual_screen()
        x, y, w, h = c
        wr = wt.RECT()
        user32.GetWindowRect(self.hwnd, ctypes.byref(wr))
        org = wt.POINT(0, 0)
        user32.ClientToScreen(self.parent, ctypes.byref(org))
        wx, wy = wr.left - org.x, wr.top - org.y
        ww, wh = wr.right - wr.left, wr.bottom - wr.top
        if (x, y, w, h) == (0, 0, vs['w'], vs['h']):
            self.fitted = (vs, (wx, wy, ww, wh))
            return
        nx, ny = wx - x, wy - y
        nw, nh = ww + (vs['w'] - w), wh + (vs['h'] - h)
        self.fitted = (vs, (nx, ny, nw, nh))
        user32.SetWindowPos(self.hwnd, self.after, nx, ny, nw, nh, SWP_NOACTIVATE | SWP_SHOWWINDOW)
        log('Can khop video:', (x, y, w, h), '->', (nx, ny, nw, nh))

    def set_crop(self, top, side):
        top, side = max(0, min(200, int(round(top)))), max(0, min(50, int(round(side))))
        if (top, side) != self.crop:
            self.crop = (top, side)
            settings_set(liveCrop=[top, side])
            if self.running():
                self.place()
                log('Giau thanh tieu de video:', top, side)

    def stop(self, hard=False):
        self.wanted = False
        if not hard and self.running() and time.time() - ui_seen < 60:
            # App dang mo: chi giau cua so di, lan sau chon hinh dong la hien ngay
            self.show(False)
            self.refresh_static()
            return
        for h in (self.hwnd, find_window_by_title(LIVE_TITLE)):
            if h and user32.IsWindow(h):
                self.kill_window(h)
        if self.proc and self.proc.poll() is None:
            subprocess.run(['taskkill', '/PID', str(self.proc.pid), '/T', '/F'],
                           creationflags=0x08000000, capture_output=True)
        self.proc, self.hwnd, self.started_at = None, None, 0
        self.refresh_static()

    def refresh_static(self):
        try:  # ve lai hinh nen tinh cho sach
            p = ctypes.create_unicode_buffer(520)
            user32.SystemParametersInfoW(0x73, 520, p, 0)
            user32.SystemParametersInfoW(20, 0, p, 3)
        except Exception:
            pass

    def watch(self):
        if not self.wanted:
            ui_open = time.time() - ui_seen < 60
            if ui_open and not self.running():
                self.start(warm=True)
            elif self.running() and time.time() - ui_seen > 180:
                self.stop(hard=True)  # dong app lau roi, tat cua so an cho nhe may
            return
        if self.running():
            # Explorer khoi dong lai hoac doi man hinh -> gan lai
            vs = virtual_screen()
            if vs != self.vs:
                if vs != self.vs_new:
                    self.vs_new, self.vs_since = vs, time.time()
            else:
                self.vs_new = None
            moved = self.vs_new is not None and time.time() - self.vs_since >= 4
            if not user32.IsWindow(self.parent) or user32.GetParent(self.hwnd) != self.parent or moved:
                self.vs_new = None
                self.attach(self.hwnd)
            if self.vs_new is None:
                self.fit()
            return
        h = find_window_by_title(LIVE_TITLE)
        if h:
            with self.lock:
                if not self.running():
                    self.attach(h)
        else:
            self.start()


class Slideshow:
    """Doi hinh nen tinh theo thoi gian: cac khung hinh da ghep san, Python chi viec doi file."""
    def __init__(self):
        self.cur = None

    def frames(self):
        a = jload(APPLIED, {})
        fr = [f for f in a.get('frames', []) if os.path.exists(f)]
        return fr, max(1, float(a.get('interval', 5))) * 60, int(a.get('offset', 0))

    def active(self):
        return len(self.frames()[0]) > 1

    def tick(self):
        fr, sec, off = self.frames()
        if len(fr) < 2:
            self.cur = None
            return
        idx = (int(time.time() // sec) + off) % len(fr)
        if fr[idx] != self.cur:
            self.cur = fr[idx]
            set_static_wallpaper(fr[idx])
            log('Trinh chieu: doi sang anh', idx + 1, '/', len(fr))


slides = Slideshow()


def slide_step(step):
    """Chuyen sang hinh tiep theo / truoc do trong trinh chieu (ca anh tinh va hinh dong)."""
    with lock:
        a = jload(APPLIED, {})
        a['offset'] = int(a.get('offset', 0)) + step
        a['version'] = int(time.time() * 1000)
        jsave(APPLIED, a)
    slides.tick()
    log('Trinh chieu: chuyen', step)
live = LiveEngine()
last_ping = time.time() + 30
ui_seen = 0  # lan cuoi cua so app con mo (de giu san cua so hinh dong chay an)
background = '--background' in sys.argv


def _lib():
    return {i['id']: i for i in jload(LIBJSON, [])}


def _active_groups(cfg):
    used = set(m.get('g') for m in cfg.get('monitors', {}).values())
    return [(g, s) for g, s in cfg.get('groups', {}).items() if g in used]


def group_list(s, lib):
    """Danh sach trinh chieu dang dung: anh tinh (list) hoac hinh dong (llist) theo hinh dang dat."""
    if not s.get('slide'):
        return []
    kind = 'live' if lib.get(s.get('wp'), {}).get('kind') == 'live' else 'static'
    key = 'llist' if kind == 'live' else 'list'
    return [i for i in (s.get(key) or []) if lib.get(i, {}).get('kind') == kind]


def any_live(cfg):
    lib = _lib()
    for g, s in _active_groups(cfg):
        if any(lib.get(i, {}).get('kind') == 'live' for i in [s.get('wp')] + group_list(s, lib)):
            return True
    return False


def any_slide(cfg):
    lib = _lib()
    return any(len(group_list(s, lib)) > 1 for g, s in _active_groups(cfg))


def can_step(cfg):
    """Co the doi nhanh tu icon: dang trinh chieu, hoac dang chay hinh dong va thu vien co >1 video."""
    if any_slide(cfg):
        return True
    lib = _lib()
    if not live.wanted or sum(1 for i in lib.values() if i.get('kind') == 'live') < 2:
        return False
    return any(lib.get(s.get('wp'), {}).get('kind') == 'live' for g, s in _active_groups(cfg))


def quick_step(step):
    """Menu icon: trinh chieu -> hinh ke tiep; hinh dong khong trinh chieu -> doi sang video ke tiep trong thu vien."""
    lib = _lib()
    lives = [i for i, it in lib.items() if it.get('kind') == 'live']
    with lock:
        a = jload(APPLIED, {})
        c = jload(CFG, {})
        changed = False
        for g, s in _active_groups(a):
            cur = s.get('wp')
            if lib.get(cur, {}).get('kind') == 'live' and len(group_list(s, lib)) < 2 and len(lives) > 1:
                nxt = lives[(lives.index(cur) + step) % len(lives)] if cur in lives else lives[0]
                s['wp'] = nxt
                if g in c.get('groups', {}):
                    c['groups'][g]['wp'] = nxt
                changed = True
        if changed:
            jsave(CFG, c)
        a['version'] = int(time.time() * 1000)
        jsave(APPLIED, a)
    if any_slide(a):
        slide_step(step)
    log('Doi nhanh tu icon', step)


# ---------- Tu chuyen video Edge khong phat duoc (HEVC, ProRes...) sang MP4 H.264 ----------
FFMPEG_URL = 'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip'
FFMPEG = os.path.join(DATA, 'ffmpeg', 'ffmpeg.exe')


class Converter:
    def __init__(self):
        self.q = []
        self.cv = threading.Condition()
        self.status = {}  # id -> {'state': 'cho'|'tai'|'chuyen'|'loi', 'pct': n, 'msg': ''}
        threading.Thread(target=self.run, daemon=True).start()

    def add(self, iid):
        with self.cv:
            if iid in self.q or self.status.get(iid, {}).get('state') in ('tai', 'chuyen'):
                return
            self.q.append(iid)
            self.status[iid] = {'state': 'cho', 'pct': 0}
            self.cv.notify()

    def get_ffmpeg(self, iid):
        if os.path.exists(FFMPEG):
            return True
        os.makedirs(os.path.dirname(FFMPEG), exist_ok=True)
        tmp = FFMPEG + '.zip'
        log('Tai bo chuyen video ffmpeg...')
        req = urllib.request.Request(FFMPEG_URL, headers={'User-Agent': 'HinhNenNhieuMan'})
        with urllib.request.urlopen(req, timeout=60) as r, open(tmp, 'wb') as f:
            total = int(r.headers.get('Content-Length') or 0)
            got = 0
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
                got += len(b)
                if total:
                    self.status[iid] = {'state': 'tai', 'pct': int(got * 100 / total)}
        with zipfile.ZipFile(tmp) as z:
            name = next(n for n in z.namelist() if n.endswith('bin/ffmpeg.exe'))
            with z.open(name) as src, open(FFMPEG, 'wb') as dst:
                shutil.copyfileobj(src, dst)
        os.remove(tmp)
        log('Da tai xong ffmpeg')
        return True

    def run(self):
        while True:
            with self.cv:
                while not self.q:
                    self.cv.wait()
                iid = self.q.pop(0)
            try:
                self.convert(iid)
            except Exception as e:
                log('Loi chuyen video:', traceback.format_exc())
                self.status[iid] = {'state': 'loi', 'pct': 0, 'msg': str(e)[:120]}

    def convert(self, iid):
        it = next((i for i in jload(LIBJSON, []) if i['id'] == iid), None)
        if not it or not it.get('file'):
            self.status.pop(iid, None)
            return
        self.get_ffmpeg(iid)
        src = os.path.join(LIB, 'live', it['file'])
        out_name = iid + '_h264.mp4'
        out = os.path.join(LIB, 'live', out_name)
        dur = 0.0
        p = subprocess.run([FFMPEG, '-hide_banner', '-i', src], capture_output=True, text=True,
                           encoding='utf-8', errors='ignore', creationflags=0x08000000)
        for line in p.stderr.splitlines():
            if 'Duration:' in line:
                try:
                    h, m, sec = line.split('Duration:')[1].split(',')[0].strip().split(':')
                    dur = int(h) * 3600 + int(m) * 60 + float(sec)
                except ValueError:
                    pass
        # Thu card do hoa truoc (nhanh), khong duoc thi dung CPU
        encoders = [['-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '20', '-b:v', '0'],
                    ['-c:v', 'h264_qsv', '-global_quality', '20'],
                    ['-c:v', 'h264_amf', '-quality', 'quality', '-rc', 'cqp', '-qp_i', '20', '-qp_p', '20'],
                    ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20']]
        ok = False
        half = str(max(1, (os.cpu_count() or 4) // 2))
        for enc in encoders:
            self.status[iid] = {'state': 'chuyen', 'pct': 0}
            cpu = enc[1] == 'libx264'
            # Card do hoa giai ma luon cho nhe CPU; CPU chi dung mot nua so nhan, uu tien thap de may khong giat
            dec = ['-threads', half] if cpu else ['-hwaccel', 'auto']
            cmd = [FFMPEG, '-hide_banner', '-y'] + dec + ['-i', src, '-map', '0:v:0', '-an'] + enc + \
                  (['-threads', half] if cpu else []) + \
                  ['-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', '-progress', 'pipe:1', '-nostats', out]
            pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                  creationflags=0x08000000 | (0x40 if cpu else 0x4000))  # IDLE / BELOW_NORMAL
            for line in pr.stdout:
                if line.startswith('out_time_us=') and dur:
                    try:
                        self.status[iid]['pct'] = min(99, int(int(line.split('=')[1]) / 1e6 * 100 / dur))
                    except ValueError:
                        pass
            if pr.wait() == 0 and os.path.exists(out) and os.path.getsize(out) > 1000:
                ok = True
                log('Chuyen video xong bang', enc[1], it['name'])
                break
        if not ok:
            raise RuntimeError('ffmpeg không chuyển được file này')
        with lock:
            lib = jload(LIBJSON, [])
            for i in lib:
                if i['id'] == iid:
                    old = i['file']
                    i['file'] = out_name
                    i.update({'codec': 'H.264', 'playable': True, 'note': '', 'converted': True})
            jsave(LIBJSON, lib)
            cfg = jload(APPLIED, {})
            cfg['version'] = int(time.time() * 1000)  # cua so hinh dong tai lai file moi
            jsave(APPLIED, cfg)
        if old != out_name:
            try:
                os.remove(src)
            except OSError:
                pass
        self.status.pop(iid, None)


conv = Converter()


# ---------- Do sang (DDC/CI qua cap) va che do dem (gamma rieng tung man) ----------
class PHYSICAL_MONITOR(ctypes.Structure):
    _fields_ = [('hPhysicalMonitor', wt.HANDLE), ('szPhysicalMonitorDescription', wt.WCHAR * 128)]


class Light:
    def __init__(self):
        self.ddc = {}     # device -> True/False (man co cho chinh sang qua cap khong)
        self.cur = {}     # device -> do sang doc duoc
        self.read_at = {}  # device -> lan cuoi hoi man qua cap
        self.lock = threading.Lock()
        self.last_gamma = {}
        self.owned = set()  # man ma app dang dat mau/gamma (de khong dung vao man phan mem khac quan ly)
        try:
            self.dxva = ctypes.WinDLL('dxva2')
            self.gdi = ctypes.WinDLL('gdi32')
            self.dxva.GetNumberOfPhysicalMonitorsFromHMONITOR.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
            self.dxva.GetPhysicalMonitorsFromHMONITOR.argtypes = [wt.HANDLE, wt.DWORD, ctypes.c_void_p]
            self.dxva.GetMonitorBrightness.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD), ctypes.POINTER(wt.DWORD), ctypes.POINTER(wt.DWORD)]
            self.dxva.SetMonitorBrightness.argtypes = [wt.HANDLE, wt.DWORD]
            self.dxva.DestroyPhysicalMonitors.argtypes = [wt.DWORD, ctypes.c_void_p]
            self.gdi.CreateDCW.restype = wt.HDC
            self.gdi.CreateDCW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR, ctypes.c_void_p]
            self.gdi.SetDeviceGammaRamp.argtypes = [wt.HDC, ctypes.c_void_p]
            self.gdi.GetDeviceGammaRamp.argtypes = [wt.HDC, ctypes.c_void_p]
            self.gdi.DeleteDC.argtypes = [wt.HDC]
            user32.MonitorFromPoint.restype = wt.HANDLE
            user32.MonitorFromPoint.argtypes = [wt.POINT, wt.DWORD]
        except Exception:
            self.dxva = None
            log('Khong nap duoc dxva2/gdi32:', traceback.format_exc())

    def _physical(self, m):
        hm = user32.MonitorFromPoint(wt.POINT(m['left'] + m['pw'] // 2, m['top'] + m['ph'] // 2), 2)
        n = wt.DWORD()
        if not self.dxva.GetNumberOfPhysicalMonitorsFromHMONITOR(hm, ctypes.byref(n)) or not n.value:
            return None, 0
        arr = (PHYSICAL_MONITOR * n.value)()
        if not self.dxva.GetPhysicalMonitorsFromHMONITOR(hm, n.value, arr):
            return None, 0
        return arr, n.value

    def read(self, m):
        """Doc do sang hien tai qua DDC/CI. Tra ve % hoac None neu man khong ho tro."""
        if not self.dxva:
            return None
        with self.lock:
            arr, n = self._physical(m)
            if not arr:
                self.ddc[m['device']] = False
                return None
            try:
                mn, cur, mx = wt.DWORD(), wt.DWORD(), wt.DWORD()
                ok = self.dxva.GetMonitorBrightness(arr[0].hPhysicalMonitor, ctypes.byref(mn), ctypes.byref(cur), ctypes.byref(mx))
                self.ddc[m['device']] = bool(ok)
                if ok and mx.value > mn.value:
                    v = round((cur.value - mn.value) * 100 / (mx.value - mn.value))
                    self.cur[m['device']] = v
                    return v
                return None
            finally:
                self.dxva.DestroyPhysicalMonitors(n, arr)

    def set_ddc(self, m, pct):
        if not self.dxva:
            return False
        with self.lock:
            arr, n = self._physical(m)
            if not arr:
                return False
            try:
                mn, cur, mx = wt.DWORD(), wt.DWORD(), wt.DWORD()
                h = arr[0].hPhysicalMonitor
                if not self.dxva.GetMonitorBrightness(h, ctypes.byref(mn), ctypes.byref(cur), ctypes.byref(mx)):
                    return False
                val = mn.value + round((mx.value - mn.value) * pct / 100)
                ok = bool(self.dxva.SetMonitorBrightness(h, val))
                if ok:
                    self.cur[m['device']] = pct
                return ok
            finally:
                self.dxva.DestroyPhysicalMonitors(n, arr)

    def gamma(self, m, dim, warm):
        """dim 0..1 (1 = binh thuong), warm 0..1 (0 = mau goc). Windows gioi han muc lech cua gamma."""
        if not self.dxva:
            return False
        key = (round(dim, 3), round(warm, 3))
        rgb = (1.0, 1.0 - 0.22 * warm, 1.0 - 0.55 * warm)
        ramp = (wt.WORD * 768)()
        for c in range(3):
            k = dim * rgb[c]
            for i in range(256):
                ramp[c * 256 + i] = min(65535, int(i * 257 * k))
        hdc = self.gdi.CreateDCW('DISPLAY', m['device'], None, None)
        if not hdc:
            return False
        try:
            ok = bool(self.gdi.SetDeviceGammaRamp(hdc, ramp))
        finally:
            self.gdi.DeleteDC(hdc)
        if ok:
            self.last_gamma[m['device']] = key
        return ok

    def conf(self):
        return settings().get('light', {})

    def apply(self, m, cfg, ddc_too=True):
        """Ap do sang + che do dem cho 1 man theo cai dat da luu."""
        bright = int(cfg.get('bright', 100))
        night = bool(cfg.get('night'))
        warm = cfg.get('warm', 40) / 100 if night else 0.0
        dim = 1.0
        if ddc_too and cfg.get('bright') is not None:
            if not self.set_ddc(m, bright):
                self.ddc[m['device']] = False
        if self.ddc.get(m['device']) is False and cfg.get('bright') is not None:
            dim = max(0.45, bright / 100)  # khong chinh duoc qua cap: lam toi bang phan mem
        dev = m['device']
        if dim >= 0.999 and warm <= 0.001:
            # Khong bat gi: chi tra mau ve goc neu chinh app da doi truoc do, con lai de yen cho phan mem khac
            if dev in self.owned:
                self.owned.discard(dev)
                return self.gamma(m, 1.0, 0.0)
            return True
        self.owned.add(dev)
        return self.gamma(m, dim, warm)

    def is_identity(self, m):
        """Gamma cua man dang o mac dinh (chua phan mem nao doi)?"""
        hdc = self.gdi.CreateDCW('DISPLAY', m['device'], None, None)
        if not hdc:
            return False
        try:
            ramp = (wt.WORD * 768)()
            if not self.gdi.GetDeviceGammaRamp(hdc, ramp):
                return False
            return all(abs(ramp[c * 256 + i] - i * 257) <= 256 for c in range(3) for i in (64, 128, 255))
        finally:
            self.gdi.DeleteDC(hdc)

    def refresh(self):
        """Goi dinh ky. KHONG hoi man qua cap DDC o day: hoi lien tuc lam mot so man chop tat/mat ket noi.
        Chi dat lai che do dem khi Windows tra mau ve mac dinh; neu phan mem khac dang chinh mau thi nhuong."""
        if not self.dxva:
            return
        c = self.conf()
        if not self.owned:
            return
        for m in detect_monitors():
            mc = c.get(m['id'])
            if mc and m['device'] in self.owned and self.is_identity(m):
                self.apply(m, mc, ddc_too=False)


light = Light()


class Relayout:
    """Theo doi bo cuc man trong Windows. Doi thi ghep lai hinh nen theo bo cuc moi:
    cua so app dang mo thi no tu lam, khong thi mo ngam 1 Edge khong giao dien de ghep roi tat."""
    def __init__(self):
        self.proc = None
        self.started = 0
        self.handled = None
        self.since = 0
        self.last = None

    def check(self):
        if self.proc:
            if self.proc.poll() is not None or time.time() - self.started > 90:
                self.done()
            return
        a = jload(APPLIED, {})
        if not a.get('winsig') or not a.get('frames'):
            return
        sig = win_sig()
        if sig != self.last:  # doi Windows on dinh 8 giay (man chop tat thi bo qua) roi moi lam (dang keo man)
            self.last, self.since = sig, time.time()
            return
        if sig == a['winsig'] or sig == self.handled or time.time() - self.since < 8:
            return
        self.handled = sig
        if time.time() - ui_seen < 8:
            return  # cua so app dang mo, tu xu ly
        edge = find_edge()
        if not edge:
            return
        log('Bo cuc man doi, ghep lai hinh nen')
        self.started = time.time()
        self.proc = subprocess.Popen([edge, '--headless=new', '--disable-gpu', '--mute-audio', '--no-first-run',
                                      '--user-data-dir=' + os.path.join(DATA, 'edge-auto'), URL + '?auto=1'],
                                     creationflags=0x08000000)

    def done(self):
        p, self.proc = self.proc, None
        if p and p.poll() is None:
            try:
                p.kill()
            except Exception:
                pass


relayout = Relayout()


def watchdog():
    while True:
        time.sleep(2)
        try:
            if int(time.time()) % 10 < 2:
                light.refresh()
            relayout.check()
            live.watch()
            if not live.wanted:
                slides.tick()
            if not tray.ok and not live.wanted and not slides.active() and time.time() - last_ping > 25:
                log('Khong con cua so nao, thoat')
                os._exit(0)
        except Exception:
            log(traceback.format_exc())


# ---------------------------------------------------------------- HTTP ----
MIME = {'.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
        '.png': 'image/png', '.gif': 'image/gif', '.webp': 'image/webp', '.bmp': 'image/bmp',
        # .mov/.mkv bao cho Edge la mp4/webm: Edge tu choi phat khi nhan 'video/quicktime'
        '.mp4': 'video/mp4', '.webm': 'video/webm', '.mov': 'video/mp4', '.mkv': 'video/webm',
        '.m4v': 'video/mp4', '.avif': 'image/avif'}


class H(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get('Content-Length') or 0)
        return self.rfile.read(n) if n else b''

    def file(self, path):
        if not os.path.isfile(path):
            self.send_error(404)
            return
        size = os.path.getsize(path)
        ctype = MIME.get(os.path.splitext(path)[1].lower(), 'application/octet-stream')
        start, end = 0, size - 1
        rng = self.headers.get('Range')
        if rng and rng.startswith('bytes='):
            a, _, b = rng[6:].split(',')[0].partition('-')
            if a:
                start = int(a)
                end = int(b) if b else size - 1
            else:
                start = max(0, size - int(b))
            end = min(end, size - 1)
            self.send_response(206)
            self.send_header('Content-Range', 'bytes %d-%d/%d' % (start, end, size))
        else:
            self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(end - start + 1))
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        try:
            with open(path, 'rb') as f:
                f.seek(start)
                left = end - start + 1
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (ConnectionError, OSError):
            pass

    def do_GET(self):
        global last_ping, ui_seen
        u = urllib.parse.urlparse(self.path)
        p = urllib.parse.unquote(u.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if p == '/':
                if 'auto' not in q:
                    last_ping = ui_seen = time.time()
                return self.file(os.path.join(UI, 'index.html'))
            if p == '/live':
                return self.file(os.path.join(UI, 'live.html'))
            if p == '/api/state':
                return self.json(build_state(applied='applied' in q))
            if p == '/api/version':
                return self.json({'v': jload(APPLIED, {}).get('version', 0), 'vs': virtual_screen(), 'w': live.wanted, 'ws': win_sig()})
            if p == '/api/auto_done':
                relayout.done()
                return self.json({'ok': True})
            if p == '/api/ping':
                last_ping = ui_seen = time.time()
                return self.json({'ok': True, 'liveRunning': live.running(), 'liveWanted': live.wanted})
            if p.startswith('/lib/'):
                kind, _, name = p[5:].partition('/')
                if kind in ('static', 'live') and '/' not in name and '\\' not in name and '..' not in name:
                    return self.file(os.path.join(LIB, kind, name))
                return self.send_error(404)
            rel = os.path.normpath(p.lstrip('/'))
            if rel.startswith('..') or os.path.isabs(rel):
                return self.send_error(404)
            return self.file(os.path.join(UI, rel))
        except Exception:
            log(traceback.format_exc())
            try:
                self.json({'error': 'Lỗi máy chủ'}, 500)
            except Exception:
                pass

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        p = u.path
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        try:
            if p == '/api/upload':
                return self.upload(q)
            data = json.loads(self.body() or b'{}') if p != '/api/apply_static' else None
            with lock:
                if p == '/api/config':
                    cfg = jload(CFG, {})
                    cfg['monitors'] = data.get('monitors', {})
                    cfg['groups'] = data.get('groups', {})
                    cfg['interval'] = data.get('interval', cfg.get('interval', 5))
                    cfg['linterval'] = data.get('linterval', cfg.get('linterval', 5))
                    cfg['align'] = data.get('align', cfg.get('align', {}))
                    cfg['alignV'] = data.get('alignV', cfg.get('alignV'))
                    cfg['winsig'] = win_sig()
                    jsave(CFG, cfg)
                    return self.json({'ok': True})
                if p == '/api/meta':
                    lib = jload(LIBJSON, [])
                    for it in lib:
                        if it['id'] == data.get('id'):
                            it['ratio'] = float(data.get('ratio') or 0) or None
                    jsave(LIBJSON, lib)
                    return self.json({'ok': True})
                if p == '/api/light':
                    c = settings().get('light', {})
                    mons = detect_monitors()
                    ids = [m['id'] for m in mons] if data.get('all') else [data.get('id')]
                    for mid in ids:
                        mc = c.setdefault(mid, {})
                        for k in ('bright', 'night', 'warm'):
                            if k in data:
                                mc[k] = data[k]
                    settings_set(light=c)
                    res = {}
                    for m in mons:
                        if m['id'] in ids:
                            want_ddc = 'bright' in data
                            threading.Thread(target=light.apply, args=(m, c[m['id']], want_ddc), daemon=True).start()
                    return self.json({'ok': True})
                if p == '/api/convert':
                    st = conv.status.get(data.get('id'))
                    if st and st.get('state') == 'loi':
                        conv.status.pop(data.get('id'), None)
                    conv.add(data.get('id'))
                    return self.json({'ok': True})
                if p == '/api/delete':
                    lib = jload(LIBJSON, [])
                    keep = []
                    did = data.get('id')
                    for it in lib:
                        if it['id'] == did:
                            if it.get('file'):
                                try:
                                    os.remove(os.path.join(LIB, it['kind'], it['file']))
                                except OSError:
                                    pass
                        else:
                            if it.get('kind') == 'album':
                                it['items'] = [x for x in it.get('items', []) if x != did]
                            keep.append(it)
                    jsave(LIBJSON, keep)
                    return self.json({'ok': True})
                if p == '/api/album':
                    lib = jload(LIBJSON, [])
                    aid = data.get('id')
                    al = next((i for i in lib if i['id'] == aid and i.get('kind') == 'album'), None)
                    if not al:
                        al = {'id': uuid.uuid4().hex[:10], 'kind': 'album'}
                        lib.append(al)
                    al['name'] = (data.get('name') or 'Album')[:60]
                    al['items'] = [str(x) for x in data.get('items', [])]
                    jsave(LIBJSON, lib)
                    return self.json({'ok': True, 'id': al['id']})
                if p == '/api/next':
                    quick_step(int(data.get('step', 1)))
                    return self.json({'ok': True})
                if p == '/api/livemetrics':
                    live.set_crop(float(data.get('top', 0)), float(data.get('side', 0)))
                    return self.json({'ok': True})
                if p == '/api/rotate':
                    mon = next((m for m in detect_monitors() if m['id'] == data.get('id')), None)
                    if not mon:
                        return self.json({'error': 'Không thấy màn hình này'})
                    o = data.get('orient')
                    if o is None:
                        o = 1 if data.get('portrait') else 0
                    err = rotate_monitor(mon['device'], o)
                    time.sleep(1.0)
                    return self.json({'error': err} if err else {'ok': True})
                if p == '/api/startup':
                    startup_set(bool(data.get('on')))
                    return self.json({'ok': True, 'startup': startup_get()})
                if p == '/api/apply_live':
                    # Bat hinh dong ngay, khong doi ghep anh tinh xong
                    cfg = jload(CFG, {})
                    old = jload(APPLIED, {})
                    cfg['frames'] = old.get('frames', [])
                    cfg['interval'] = cfg.get('interval', 5)
                    cfg['offset'] = 0
                    cfg['version'] = int(time.time() * 1000)
                    jsave(APPLIED, cfg)
                    if any_live(cfg):
                        threading.Thread(target=live.start, daemon=True).start()
                    return self.json({'ok': True, 'version': cfg['version']})
                if p == '/api/live_off':
                    live.stop()
                    cfg = jload(APPLIED, {})
                    cfg['liveOff'] = True
                    jsave(APPLIED, cfg)
                    return self.json({'ok': True})
                if p == '/api/quit':
                    self.json({'ok': True})
                    live.stop()
                    tray.remove()
                    threading.Timer(0.5, lambda: os._exit(0)).start()
                    return
            if p == '/api/apply_static':
                return self.apply_static()
            self.send_error(404)
        except Exception:
            log(traceback.format_exc())
            self.json({'error': 'Có lỗi: ' + traceback.format_exc().splitlines()[-1]}, 500)

    def upload(self, q):
        kind = q.get('kind')
        if kind not in ('static', 'live'):
            return self.json({'error': 'Sai loại'}, 400)
        name = q.get('name', 'file')
        ext = os.path.splitext(name)[1].lower()
        if ext not in MIME:
            return self.json({'error': 'Không hỗ trợ đuôi file ' + ext}, 400)
        iid = uuid.uuid4().hex[:10]
        fn = iid + ext
        n = int(self.headers.get('Content-Length') or 0)
        with open(os.path.join(LIB, kind, fn), 'wb') as f:
            while n > 0:
                chunk = self.rfile.read(min(1 << 20, n))
                if not chunk:
                    break
                f.write(chunk)
                n -= len(chunk)
        item = {'id': iid, 'kind': kind, 'name': os.path.splitext(name)[0][:60], 'file': fn,
                'ratio': float(q.get('ratio') or 0) or None}
        with lock:
            lib = jload(LIBJSON, [])
            lib.append(item)
            jsave(LIBJSON, lib)
        return self.json({'ok': True, 'id': iid})

    def apply_static(self):
        q = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()}
        k, count, stamp = int(q.get('frame', 0)), int(q.get('count', 1)), q.get('stamp', str(int(time.time())))
        img = self.body()
        with lock:
            if k == 0:
                for old in glob.glob(os.path.join(DATA, 'wallpaper_*.jpg')):
                    try:
                        os.remove(old)
                    except OSError:
                        pass
            path = os.path.join(DATA, 'wallpaper_%s_%03d.jpg' % (stamp, k))
            with open(path, 'wb') as f:
                f.write(img)
            if k < count - 1:
                return self.json({'ok': True, 'frame': k})
            frames = [os.path.join(DATA, 'wallpaper_%s_%03d.jpg' % (stamp, i)) for i in range(count)]
            cfg = jload(CFG, {})
            # keep=version: da bat hinh dong truoc do, giu version de video khong phai tai lai
            cfg['version'] = int(q.get('keep') or 0) or int(time.time() * 1000)
            cfg['frames'] = frames
            cfg['interval'] = cfg.get('interval', 5)
            cfg['offset'] = 0
            jsave(CFG, cfg)
            jsave(APPLIED, cfg)
            want = any_live(cfg)
            idx = int(time.time() // (max(1, float(cfg['interval'])) * 60)) % count
            ok = set_static_wallpaper(frames[idx])
            slides.cur = frames[idx]
        if want:
            live.start()
        else:
            live.stop()
            slides.cur = None
            slides.tick()
        return self.json({'ok': ok, 'live': want, 'slideshow': count > 1})


UI_TITLE = 'Hình Nền Nhiều Màn'


def open_ui():
    found = []

    def cb(h, lp):
        if window_title(h) == UI_TITLE and user32.IsWindowVisible(h):
            found.append(h)
        return True

    user32.EnumWindows(EnumWindowsProc(cb), 0)
    if found:
        user32.ShowWindow(found[0], 9)
        user32.SetForegroundWindow(found[0])
        return
    edge = find_edge()
    if edge:
        subprocess.Popen([edge, '--app=' + URL, '--user-data-dir=' + os.path.join(DATA, 'edge-ui'),
                          '--no-first-run', '--no-default-browser-check', '--window-size=1360,900'])
    else:
        webbrowser.open(URL)


# ---------------------------------------------------------------- Tray ----
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [('style', wt.UINT), ('lpfnWndProc', WNDPROC), ('cbClsExtra', ctypes.c_int),
                ('cbWndExtra', ctypes.c_int), ('hInstance', wt.HINSTANCE), ('hIcon', wt.HICON),
                ('hCursor', wt.HANDLE), ('hbrBackground', wt.HBRUSH), ('lpszMenuName', wt.LPCWSTR),
                ('lpszClassName', wt.LPCWSTR)]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [('cbSize', wt.DWORD), ('hWnd', wt.HWND), ('uID', wt.UINT), ('uFlags', wt.UINT),
                ('uCallbackMessage', wt.UINT), ('hIcon', wt.HICON), ('szTip', wt.WCHAR * 128),
                ('dwState', wt.DWORD), ('dwStateMask', wt.DWORD), ('szInfo', wt.WCHAR * 256),
                ('uVersion', wt.UINT), ('szInfoTitle', wt.WCHAR * 64), ('dwInfoFlags', wt.DWORD),
                ('guidItem', ctypes.c_byte * 16), ('hBalloonIcon', wt.HICON)]


class Tray:
    WM_TRAY = 0x8000 + 1

    def __init__(self):
        self.ok = False
        self.hwnd = None

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()
        for _ in range(30):
            if self.ok:
                break
            time.sleep(0.1)

    def run(self):
        try:
            k32 = ctypes.WinDLL('kernel32')
            shell = ctypes.WinDLL('shell32')
            k32.GetModuleHandleW.restype = wt.HMODULE
            user32.DefWindowProcW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
            user32.DefWindowProcW.restype = LRESULT
            user32.CreateWindowExW.restype = wt.HWND
            user32.CreateWindowExW.argtypes = [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, ctypes.c_int, ctypes.c_int,
                                               ctypes.c_int, ctypes.c_int, wt.HWND, wt.HMENU, wt.HINSTANCE, wt.LPVOID]
            user32.LoadImageW.restype = wt.HANDLE
            user32.LoadImageW.argtypes = [wt.HINSTANCE, wt.LPCWSTR, wt.UINT, ctypes.c_int, ctypes.c_int, wt.UINT]
            user32.CreatePopupMenu.restype = wt.HMENU
            user32.AppendMenuW.argtypes = [wt.HMENU, wt.UINT, ctypes.c_size_t, wt.LPCWSTR]
            user32.TrackPopupMenu.argtypes = [wt.HMENU, wt.UINT, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.HWND, wt.LPVOID]
            user32.DestroyMenu.argtypes = [wt.HMENU]
            user32.SetForegroundWindow.argtypes = [wt.HWND]
            user32.ShowWindow.argtypes = [wt.HWND, ctypes.c_int]
            user32.InvalidateRect.argtypes = [wt.HWND, wt.LPVOID, wt.BOOL]
            user32.IsWindowVisible.argtypes = [wt.HWND]
            shell.Shell_NotifyIconW.argtypes = [wt.DWORD, ctypes.c_void_p]
            self.shell = shell
            hinst = k32.GetModuleHandleW(None)
            self._proc = WNDPROC(self.wndproc)
            wc = WNDCLASSW()
            wc.lpfnWndProc = self._proc
            wc.hInstance = hinst
            wc.lpszClassName = 'HNNMTrayWindow'
            user32.RegisterClassW(ctypes.byref(wc))
            self.hwnd = user32.CreateWindowExW(0, 'HNNMTrayWindow', 'HNNM', 0, 0, 0, 0, 0, None, None, hinst, None)
            self.taskbar_msg = user32.RegisterWindowMessageW('TaskbarCreated')
            self.hicon = user32.LoadImageW(None, os.path.join(UI, 'icon.ico'), 1, 0, 0, 0x10 | 0x40)
            self.harrow = {2: user32.LoadImageW(None, os.path.join(UI, 'prev.ico'), 1, 0, 0, 0x10 | 0x40),
                           3: user32.LoadImageW(None, os.path.join(UI, 'next.ico'), 1, 0, 0, 0x10 | 0x40)}
            self.add()
            self.ok = True
            log('Da hien icon o khay he thong')
            msg = wt.MSG()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
        except Exception:
            log('Loi icon khay:', traceback.format_exc())
            self.ok = False

    # uID 1 = logo app, 2 = nut Hinh truoc, 3 = nut Hinh tiep theo (keo ra thanh tac vu de bam nhanh)
    TIPS = {1: UI_TITLE, 2: 'Hình nền trước ◀', 3: 'Hình nền tiếp theo ▶'}

    def nid(self, uid=1):
        n = NOTIFYICONDATAW()
        n.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        n.hWnd = self.hwnd
        n.uID = uid
        n.uFlags = 1 | 2 | 4  # message, icon, tip
        n.uCallbackMessage = self.WM_TRAY
        n.hIcon = self.hicon if uid == 1 else self.harrow[uid]
        n.szTip = self.TIPS[uid]
        return n

    def arrows_on(self):
        return settings().get('arrows', True)

    def add(self):
        self.shell.Shell_NotifyIconW(0, ctypes.byref(self.nid(1)))
        if self.arrows_on():
            self.add_arrows()

    def add_arrows(self):
        # Them theo thu tu de nut truoc nam ben trai nut tiep theo
        for uid in (3, 2):
            self.shell.Shell_NotifyIconW(0, ctypes.byref(self.nid(uid)))

    def remove_arrows(self):
        for uid in (2, 3):
            try:
                self.shell.Shell_NotifyIconW(2, ctypes.byref(self.nid(uid)))
            except Exception:
                pass

    def remove(self):
        if self.ok:
            self.remove_arrows()
            try:
                self.shell.Shell_NotifyIconW(2, ctypes.byref(self.nid(1)))
            except Exception:
                pass

    def menu(self):
        m = user32.CreatePopupMenu()
        user32.AppendMenuW(m, 0, 1, 'Mở Hình Nền Nhiều Màn')
        user32.AppendMenuW(m, 0x800, 0, None)
        if can_step(jload(APPLIED, {})):
            user32.AppendMenuW(m, 0, 5, 'Hình tiếp theo  ▶')
            user32.AppendMenuW(m, 0, 6, 'Hình trước  ◀')
            user32.AppendMenuW(m, 0x800, 0, None)
        if live.wanted:
            user32.AppendMenuW(m, 0, 2, 'Tắt hình nền động')
            mode = settings().get('liveMode', 'worker')
            user32.AppendMenuW(m, 0, 3, 'Không thấy video? Đổi cách hiện (đang: %s)' % ('1' if mode == 'worker' else '2'))
        user32.AppendMenuW(m, 0, 7, ('Ẩn' if self.arrows_on() else 'Hiện') + ' nút đổi hình nhanh ◀ ▶')
        user32.AppendMenuW(m, 0, 4, ('Tắt' if startup_get() else 'Bật') + ' chạy cùng Windows')
        user32.AppendMenuW(m, 0x800, 0, None)
        user32.AppendMenuW(m, 0, 9, 'Thoát')
        pt = wt.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        user32.SetForegroundWindow(self.hwnd)
        cmd = user32.TrackPopupMenu(m, 0x100 | 0x2, pt.x, pt.y, 0, self.hwnd, None)
        user32.DestroyMenu(m)
        threading.Thread(target=self.do, args=(cmd,), daemon=True).start()

    def do(self, cmd):
        try:
            if cmd == 1:
                open_ui()
            elif cmd == 2:
                live.stop()
                cfg = jload(APPLIED, {})
                cfg['liveOff'] = True
                jsave(APPLIED, cfg)
            elif cmd == 3:
                mode = 'progman' if settings().get('liveMode', 'worker') == 'worker' else 'worker'
                settings_set(liveMode=mode)
                if live.running():
                    live.attach(live.hwnd)
            elif cmd == 4:
                startup_set(not startup_get())
            elif cmd == 5:
                quick_step(1)
            elif cmd == 6:
                quick_step(-1)
            elif cmd == 7:
                on = not self.arrows_on()
                settings_set(arrows=on)
                if on:
                    self.add_arrows()
                else:
                    self.remove_arrows()
            elif cmd == 9:
                live.stop()
                self.remove()
                os._exit(0)
        except Exception:
            log(traceback.format_exc())

    def arrow(self, step):
        try:
            if can_step(jload(APPLIED, {})):
                quick_step(step)
            else:
                log('Nut doi hinh: chua co gi de doi (bat trinh chieu hoac them video)')
                self.notify('Chưa có hình để đổi', 'Bật Trình chiếu (chọn từ 2 hình trở lên) hoặc dùng hình nền động khi thư viện có từ 2 video.')
        except Exception:
            log(traceback.format_exc())

    def notify(self, title, text):
        n = self.nid(1)
        n.uFlags = 0x10  # NIF_INFO
        n.szInfoTitle = title
        n.szInfo = text
        self.shell.Shell_NotifyIconW(1, ctypes.byref(n))

    def wndproc(self, hwnd, msg, wp, lp):
        try:
            if msg == self.WM_TRAY:
                uid = wp & 0xFFFF
                if uid in (2, 3):  # nut doi hinh nhanh
                    if lp == 0x202:
                        threading.Thread(target=self.arrow, args=(1 if uid == 3 else -1,), daemon=True).start()
                    elif lp == 0x205:
                        self.menu()
                    return 0
                if lp in (0x202, 0x203):  # bam chuot trai
                    threading.Thread(target=open_ui, daemon=True).start()
                elif lp == 0x205:  # bam chuot phai
                    self.menu()
                return 0
            if msg == getattr(self, 'taskbar_msg', -1):  # Explorer khoi dong lai
                self.add()
                return 0
        except Exception:
            log(traceback.format_exc())
        return user32.DefWindowProcW(hwnd, msg, wp, lp)


tray = Tray()


def main():
    try:
        srv = ThreadingHTTPServer(('127.0.0.1', PORT), H)
    except OSError:
        # App dang chay san (vd chay ngam cho hinh nen dong) -> chi mo giao dien
        if not background:
            open_ui()
        return
    log('Khoi dong', 'ngam' if background else 'giao dien')
    tray.start()
    threading.Thread(target=watchdog, daemon=True).start()
    cfg = jload(APPLIED, {})
    def restore_light():
        c = settings().get('light', {})
        for m in detect_monitors():
            if m['id'] in c:
                light.apply(m, c[m['id']], ddc_too=False)
    threading.Thread(target=restore_light, daemon=True).start()
    if cfg and not cfg.get('liveOff') and any_live(cfg):
        live.start()
    if not background:
        threading.Timer(0.3, open_ui).start()
    srv.serve_forever()


if __name__ == '__main__':
    main()
