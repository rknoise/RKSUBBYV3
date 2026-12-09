# -*- coding: utf-8 -*-
"""A kártya képe a Qt-ablakban: SDL2 + Direct3D 11 egy natív Qt-widgetbe ágyazva.

A képkocka (NV12) közvetlenül a GPU-ra megy (SDL_UpdateNVTexture), a színátalakítás és a skálázás a
GPU-n történik, így 1080p120 mellett is alig terheli a processzort. A felirat egy előre megrajzolt
textúra: csak akkor rajzoljuk újra, ha a szöveg változik, képkockánként csak rámásoljuk."""

from __future__ import annotations

import ctypes
import threading
import time

import sdl2
from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget


class ScreenOverlay(QWidget):
    """Asztali módban a felirat a képernyő alján, minden ablak fölött; az egér átmegy rajta."""

    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                         | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.img = None
        self.pos = None
        self.bottom = 40

    def place(self, screen, bottom_px):
        g = screen.geometry()
        self.setGeometry(g)          # teljes monitor (átlátszó, az egér átmegy rajta): a letakaró felirat bárhol lehet
        self.bottom = bottom_px

    def set_image(self, img, pos=None):
        self.img = img
        self.pos = pos               # None: alul középen; (x, y): a monitor képpontjában a bal felső sarok
        self.update()

    def paintEvent(self, e):
        if self.img is None or self.img.isNull():
            return
        p = QPainter(self)
        dpr = self.devicePixelRatioF() or 1.0
        iw, ih = self.img.width() / dpr, self.img.height() / dpr
        if self.pos is not None:
            ox, oy = int(self.pos[0] / dpr), int(self.pos[1] / dpr)
        else:
            ox, oy = int((self.width() - iw) / 2), int(self.height() - self.bottom / dpr - ih)
        p.drawImage(ox, oy,
                    self.img.scaled(int(iw), int(ih), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
                    if dpr != 1.0 else self.img)
        p.end()

U8 = ctypes.POINTER(ctypes.c_uint8)


class _FrameBus(QObject):
    frame = Signal()


class VideoWidget(QWidget):
    double_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        for attr in (Qt.WA_NativeWindow, Qt.WA_PaintOnScreen, Qt.WA_NoSystemBackground, Qt.WA_OpaquePaintEvent):
            self.setAttribute(attr, True)
        self.setMinimumSize(320, 180)
        self.setFocusPolicy(Qt.StrongFocus)
        self._lock = threading.Lock()
        self._latest = None
        self._pending = False
        self._bus = _FrameBus()
        self._bus.frame.connect(self._on_frame, Qt.QueuedConnection)
        self.win = self.ren = None
        self.tex = None
        self.tex_size = None
        self.tex_fmt = None
        self.last_frame_t = 0.0
        self.health = None              # capture.StreamHealth: a megjelenítés megakadásainak mérése
        self.presented = 0
        self.fps = 0.0
        self._fps_n, self._fps_t = 0, time.perf_counter()
        self._sub_tex = None
        self._sub_rect = None
        self._msg_tex = None
        self._msg_size = (1920, 1080)
        self.message = ""
        self._idle = QTimer(self)
        self._idle.timeout.connect(self._idle_tick)
        self._idle.start(100)

    # ------------------------------------------------------------------ Qt
    def paintEngine(self):  # Qt ne fessen rá: az SDL rajzol
        return None

    def paintEvent(self, e):
        self._present()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._present()

    def mouseDoubleClickEvent(self, e):
        self.double_clicked.emit()

    def showEvent(self, e):
        super().showEvent(e)
        if self.win is None:
            self._init_sdl()

    # ------------------------------------------------------------------ SDL
    def _init_sdl(self):
        sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_DRIVER, b"direct3d11")
        sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_SCALE_QUALITY, b"1")
        sdl2.SDL_SetHint(b"SDL_WINDOWS_DPI_AWARENESS", b"unaware")  # a Qt már beállította
        if sdl2.SDL_WasInit(sdl2.SDL_INIT_VIDEO) == 0:
            sdl2.SDL_InitSubSystem(sdl2.SDL_INIT_VIDEO | sdl2.SDL_INIT_EVENTS)
        self.win = sdl2.SDL_CreateWindowFrom(ctypes.c_void_p(int(self.winId())))
        if not self.win:
            raise RuntimeError("SDL_CreateWindowFrom: " + sdl2.SDL_GetError().decode(errors="replace"))
        # vsync nélkül: a Qt felülete nem várakozik; ablakos módban a DWM úgyis szakadásmentesen komponál
        self.ren = sdl2.SDL_CreateRenderer(self.win, -1, sdl2.SDL_RENDERER_ACCELERATED)
        info = sdl2.SDL_RendererInfo()
        sdl2.SDL_GetRendererInfo(self.ren, ctypes.byref(info))
        self.renderer_name = info.name.decode()
        sdl2.SDL_SetRenderDrawColor(self.ren, 8, 8, 11, 255)
        self._present()

    def renderer_info(self):
        return getattr(self, "renderer_name", "?")

    # ------------------------------------------------------------------ frames (any thread)
    def push_frame(self, frame):
        with self._lock:
            self._latest = frame
            if self._pending:
                return
            self._pending = True
        self._bus.frame.emit()

    def _on_frame(self):
        with self._lock:
            frame, self._latest = self._latest, None
            self._pending = False
        if frame is None or self.ren is None:
            return
        self._upload(frame)
        self.last_frame_t = time.monotonic()
        self._present()
        h = self.health
        if h is not None:
            h.present(time.perf_counter())
        self._fps_n += 1
        now = time.perf_counter()
        if now - self._fps_t >= 1.0:
            self.fps = self._fps_n / (now - self._fps_t)
            self._fps_n, self._fps_t = 0, now

    def _upload(self, frame):
        w, h = frame.width, frame.height
        fmt = frame.format.name
        if self.tex_size != (w, h) or self.tex_fmt != fmt:
            if self.tex:
                sdl2.SDL_DestroyTexture(self.tex)
            sfmt = {"nv12": sdl2.SDL_PIXELFORMAT_NV12, "bgra": sdl2.SDL_PIXELFORMAT_ARGB8888}.get(
                fmt, sdl2.SDL_PIXELFORMAT_YUY2)
            self.tex = sdl2.SDL_CreateTexture(self.ren, sfmt, sdl2.SDL_TEXTUREACCESS_STREAMING, w, h)
            self.tex_size, self.tex_fmt = (w, h), fmt
            sdl2.SDL_RenderSetLogicalSize(self.ren, w, h)
        p = frame.planes
        if fmt == "nv12":
            sdl2.SDL_UpdateNVTexture(self.tex, None, ctypes.cast(p[0].buffer_ptr, U8), p[0].line_size,
                                     ctypes.cast(p[1].buffer_ptr, U8), p[1].line_size)
        else:
            sdl2.SDL_UpdateTexture(self.tex, None, ctypes.c_void_p(p[0].buffer_ptr), p[0].line_size)

    def has_video(self):
        return self.tex is not None and time.monotonic() - self.last_frame_t < 1.0

    def _present(self):
        if self.ren is None:
            return
        sdl2.SDL_RenderClear(self.ren)
        if self.has_video():
            sdl2.SDL_RenderCopy(self.ren, self.tex, None, None)
            if self._sub_tex is not None:
                sdl2.SDL_RenderCopy(self.ren, self._sub_tex, None, self._sub_rect)
        elif self._msg_tex is not None:
            if self.tex_size != self._msg_size:
                sdl2.SDL_RenderSetLogicalSize(self.ren, *self._msg_size)
                self.tex_size, self.tex_fmt = self._msg_size, None
                if self.tex:
                    sdl2.SDL_DestroyTexture(self.tex)
                    self.tex = None
            sdl2.SDL_RenderCopy(self.ren, self._msg_tex, None, None)
        sdl2.SDL_RenderPresent(self.ren)
        self.presented += 1

    def _idle_tick(self):
        if self.ren is None:
            return
        ev = sdl2.SDL_Event()
        while sdl2.SDL_PollEvent(ctypes.byref(ev)):
            pass
        if not self.has_video():
            self._present()

    # ------------------------------------------------------------------ overlays (GUI thread)
    def _texture_from_qimage(self, img: QImage):
        img = img.convertToFormat(QImage.Format_ARGB32)
        tex = sdl2.SDL_CreateTexture(self.ren, sdl2.SDL_PIXELFORMAT_ARGB8888, sdl2.SDL_TEXTUREACCESS_STATIC,
                                     img.width(), img.height())
        data = bytes(img.constBits())
        buf = ctypes.create_string_buffer(data, len(data))
        sdl2.SDL_UpdateTexture(tex, None, buf, img.bytesPerLine())
        sdl2.SDL_SetTextureBlendMode(tex, sdl2.SDL_BLENDMODE_BLEND)
        return tex

    def set_subtitle_image(self, img: QImage | None, video_size, bottom_px, pos=None):
        if self.ren is None:
            return
        if self._sub_tex is not None:
            sdl2.SDL_DestroyTexture(self._sub_tex)
            self._sub_tex = None
        if img is None or img.isNull():
            return
        vw, vh = video_size
        x = (vw - img.width()) // 2
        y = vh - bottom_px - img.height()
        if pos is not None:
            x, y = int(pos[0]), int(pos[1])
        self._sub_tex = self._texture_from_qimage(img)
        self._sub_rect = sdl2.SDL_Rect(x, y, img.width(), img.height())

    def set_message(self, text: str, sub: str = "", logo: QImage | None = None):
        """A 'nincs kép' állapot képe (pl. Nincs jel)."""
        if self.ren is None or (text, sub) == getattr(self, "_msg_key", None):
            return
        self._msg_key = (text, sub)
        w, h = self._msg_size
        img = QImage(w, h, QImage.Format_ARGB32)
        img.fill(QColor(10, 10, 13))
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        if logo is not None and not logo.isNull():
            lw = 360
            lg = logo.scaledToWidth(lw, Qt.SmoothTransformation)
            p.setOpacity(0.9)
            p.drawImage((w - lg.width()) // 2, h // 2 - lg.height() - 40, lg)
            p.setOpacity(1.0)
        f = QFont("Segoe UI Semibold", 44)
        p.setFont(f)
        p.setPen(QColor(240, 240, 245))
        p.drawText(0, h // 2, w, 80, Qt.AlignHCenter | Qt.AlignTop, text)
        if sub:
            p.setFont(QFont("Segoe UI", 26))
            p.setPen(QColor(160, 160, 175))
            p.drawText(160, h // 2 + 90, w - 320, 200, Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap, sub)
        p.end()
        if self._msg_tex is not None:
            sdl2.SDL_DestroyTexture(self._msg_tex)
        self._msg_tex = self._texture_from_qimage(img)
        self._present()

    def close_sdl(self):
        for t in (self.tex, self._sub_tex, self._msg_tex):
            if t:
                sdl2.SDL_DestroyTexture(t)
        self.tex = self._sub_tex = self._msg_tex = None
        if self.ren:
            sdl2.SDL_DestroyRenderer(self.ren)
            self.ren = None


# ---------------------------------------------------------------------- subtitle drawing
def render_subtitle(lines, partial, style, video_h, video_w):
    """A felirat képe (QImage, átlátszó háttérrel), a videó saját felbontásában.
    lines: [{"hu", "en"}], partial: szürke angol előnézet. None, ha nincs mit mutatni."""
    if not lines and not partial:
        return None
    scale = video_h / 1080.0
    fs = max(14, int(style.get("font_size", 40) * scale))
    font = QFont(style.get("font", "Segoe UI"), 1)
    font.setPixelSize(fs)
    font.setBold(True)
    en_font = QFont(style.get("font", "Segoe UI"), 1)
    en_font.setPixelSize(max(12, int(fs * 0.62)))
    fm, efm = QFontMetrics(font), QFontMetrics(en_font)
    max_w = min(video_w - 40, int(style.get("max_width", 1500) * scale))
    color = QColor(style.get("color", "#ffffff"))
    en_color = QColor(style.get("en_color", "#d0d0d0"))
    # Több mondat egyszerre: az új mondat az alsó helyen, élesen (oda nézel); a régi felette, halványan,
    # így látszik, hogy azt már nem kell olvasni. Egyetlen mondatnál minden a régi.
    dim_old = bool(style.get("dim_old", True)) and len(lines) >= 2
    items = []  # (text, font, fm, color, csoport)
    for gi, ln in enumerate(lines):
        items.append((ln["hu"], font, fm, color, gi))
        if ln.get("en"):
            items.append((ln["en"], en_font, efm, en_color, gi))
    if partial:
        items.append((partial, en_font, efm, QColor(170, 170, 180), -1))
    # sortördelés
    rows = []
    for text, f, m, c, g in items:
        words, cur = text.split(), ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if m.horizontalAdvance(t) > max_w and cur:
                rows.append((cur, f, m, c, g))
                cur = wd
            else:
                cur = t
        if cur:
            rows.append((cur, f, m, c, g))
    if not rows:
        return None
    pad = int(14 * scale)
    gap = int(4 * scale)
    y_pos, y = [], pad
    for t, f, m, c, g in rows:
        y_pos.append(y)
        y += m.height() + gap
    width = max(m.horizontalAdvance(t) for t, f, m, c, g in rows) + 2 * pad
    height = y - gap + pad
    img = QImage(width, height, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    if style.get("box"):
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, int(255 * float(style.get("box_opacity", 0.5)))))
        p.drawRoundedRect(0, 0, width, height, 12 * scale, 12 * scale)
    outline = max(2.0, fs * 0.09)
    newest = len(lines) - 1
    for i, (t, f, m, c, g) in enumerate(rows):
        old = dim_old and 0 <= g < newest          # a feljebb csúszott, már olvasott mondat
        x = (width - m.horizontalAdvance(t)) / 2
        path = QPainterPath()
        path.addText(x, y_pos[i] + m.ascent(), f, t)
        if not style.get("box"):
            p.setPen(QPen(QColor(0, 0, 0, 110 if old else 230), outline * 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)
        fill = QColor(c)
        if old:
            fill.setAlpha(120)
        p.setPen(Qt.NoPen)
        p.setBrush(fill)
        p.drawPath(path)
    p.end()
    return img


def render_cover(lines, rect, style, video_h, video_w):
    """Az angol képernyőfelirat letakarása: fekete háttér pontosan az OCR által látott felirat helyén, rajta a magyar
    szöveg (alapból sárga). rect: (x0, y0, x1, y1, sormagasság) a képkocka 0..1 arányában.
    Visszaad: (QImage, x, y) a képkocka képpontjában, vagy None. Ha a magyar szöveg hosszabb, a doboz felfelé nő."""
    if not lines or not rect:
        return None
    text = (lines[-1].get("hu") or "").strip()
    if not text:
        return None
    fx0, fy0, fx1, fy1, frh = rect
    scale = video_h / 1080.0
    rx0, ry0, rx1, ry1 = fx0 * video_w, fy0 * video_h, fx1 * video_w, fy1 * video_h
    row_h = max(10.0, frh * video_h)
    fs = int(max(16 * scale, min(float(style.get("font_size", 40)) * scale, row_h * 1.25)))
    font = QFont(style.get("font", "Segoe UI"), 1)
    font.setPixelSize(fs)
    font.setBold(True)
    fm = QFontMetrics(font)
    pad = max(4, int(10 * scale))
    max_w = int(min(video_w - 2 * pad, max(rx1 - rx0 + 2 * pad, video_w * 0.5)))
    rows, cur = [], ""
    for wd in text.split():
        t = (cur + " " + wd).strip()
        if fm.horizontalAdvance(t) > max_w - 2 * pad and cur:
            rows.append(cur)
            cur = wd
        else:
            cur = t
    if cur:
        rows.append(cur)
    text_w = max(fm.horizontalAdvance(t) for t in rows)
    text_h = fm.height() * len(rows)
    box_w = int(max(rx1 - rx0 + 2 * pad, text_w + 2 * pad))
    box_h = int(max(ry1 - ry0 + 2 * pad, text_h + 2 * pad))
    bx = int(min(max(0, (rx0 + rx1) / 2 - box_w / 2), max(0, video_w - box_w)))
    by = int(min(max(0, ry1 + pad - box_h), max(0, video_h - box_h)))
    img = QImage(box_w, box_h, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(0, 0, 0, 255))
    p.drawRoundedRect(0, 0, box_w, box_h, 4 * scale, 4 * scale)
    p.setFont(font)
    p.setPen(QColor(style.get("cover_color", "#ffe600")))
    y0 = (box_h - text_h) / 2
    for i, t in enumerate(rows):
        p.drawText(0, int(y0 + i * fm.height()), box_w, fm.height(), Qt.AlignHCenter | Qt.AlignVCenter, t)
    p.end()
    return img, bx, by
