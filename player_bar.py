"""
Onaylanan mockup tasarimina gore kompakt, cerceveiz, her zaman ustte kalan
oynatici cubugu. Ekranin sol alt kosesine, gorev cubugunun hemen ustune
konumlanir ve bir sarki calmaya basladiginda kendiliginden belirir.
"""
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from media_monitor import NowPlaying

BG = "#ffffff"
BORDER = "#e3e3e0"
TEXT_PRIMARY = "#1a1a18"
TEXT_SECONDARY = "#6b6b66"
TEXT_MUTED = "#9a9a94"
ACCENT = "#2f6fed"
TRACK = "#f1efe8"

HIDE_DELAY_MS = 5000


def _fmt_time(seconds: float) -> str:
    seconds = max(0, int(seconds))
    m, s = divmod(seconds, 60)
    return f"{m}:{s:02d}"


def _icon_button(text: str, size: int = 22, bg: str = "transparent", fg: str = TEXT_PRIMARY, font_size: int = 13) -> QPushButton:
    btn = QPushButton(text)
    btn.setFixedSize(size, size)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(
        f"""
        QPushButton {{
            border: none;
            border-radius: {size // 2}px;
            background: {bg};
            color: {fg};
            font-size: {font_size}px;
            padding: 0px;
        }}
        QPushButton:hover {{ background: #00000010; }}
        """
    )
    return btn


class PlayerBar(QWidget):
    play_pause_clicked = Signal()
    next_clicked = Signal()
    previous_clicked = Signal()
    shuffle_clicked = Signal(bool)
    repeat_clicked = Signal(int)
    volume_changed = Signal(float)

    def __init__(self):
        super().__init__()
        self._repeat_mode = 0
        self._build_ui()
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self.hide)

    # ------------------------------------------------------------------ UI

    def _build_ui(self):
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setFixedWidth(266)
        self.setStyleSheet(
            f"""
            PlayerBar {{
                background: {BG};
                border: 1px solid {BORDER};
                border-radius: 10px;
            }}
            QLabel {{ color: {TEXT_PRIMARY}; }}
            """
        )

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 6, 12, 8)
        outer.setSpacing(4)

        # --- Ust satir: album ikonu, baslik, kontroller, ses seviyesi ---
        top = QHBoxLayout()
        top.setSpacing(8)

        self.album_icon = QLabel("♪")  # nota simgesi
        self.album_icon.setFixedSize(18, 18)
        self.album_icon.setAlignment(Qt.AlignCenter)
        self.album_icon.setStyleSheet(
            f"background: {TRACK}; border-radius: 4px; color: {TEXT_MUTED}; font-size: 11px;"
        )
        top.addWidget(self.album_icon)

        self.title_label = QLabel("Sarki adi")
        self.title_label.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {TEXT_PRIMARY};")
        self.title_label.setMinimumWidth(0)
        top.addWidget(self.title_label, 1)

        self.btn_shuffle = _icon_button("⇄", font_size=11, fg=TEXT_SECONDARY)
        self.btn_prev = _icon_button("⏮", font_size=12)
        self.btn_play = _icon_button("▶", font_size=14)
        self.btn_next = _icon_button("⏭", font_size=12)
        self.btn_repeat = _icon_button("↻", font_size=11, fg=TEXT_SECONDARY)
        for b in (self.btn_shuffle, self.btn_prev, self.btn_play, self.btn_next, self.btn_repeat):
            top.addWidget(b)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setFixedWidth(40)
        self.volume_slider.setFixedHeight(14)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(65)
        self.volume_slider.setStyleSheet(
            f"""
            QSlider::groove:horizontal {{ height: 2px; background: {TRACK}; border-radius: 1px; }}
            QSlider::handle:horizontal {{ width: 8px; height: 8px; margin: -3px 0; border-radius: 4px; background: {TEXT_MUTED}; }}
            QSlider::sub-page:horizontal {{ background: {TEXT_MUTED}; border-radius: 1px; }}
            """
        )
        top.addWidget(self.volume_slider)

        outer.addLayout(top)

        # --- Alt satir: gecen sure, ilerleme cubugu, toplam sure ---
        bottom = QHBoxLayout()
        bottom.setSpacing(6)

        self.position_label = QLabel("0:00")
        self.position_label.setStyleSheet(f"font-size: 11px; color: {TEXT_MUTED};")
        bottom.addWidget(self.position_label)

        self.progress = QProgressBar()
        self.progress.setFixedHeight(3)
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 1000)
        self.progress.setValue(0)
        self.progress.setStyleSheet(
            f"""
            QProgressBar {{ background: {TRACK}; border: none; border-radius: 2px; }}
            QProgressBar::chunk {{ background: {ACCENT}; border-radius: 2px; }}
            """
        )
        bottom.addWidget(self.progress, 1)

        self.duration_label = QLabel("0:00")
        self.duration_label.setStyleSheet(f"font-size: 11px; color: {TEXT_MUTED};")
        bottom.addWidget(self.duration_label)

        outer.addLayout(bottom)

        # --- Sinyal baglantilari ---
        self.btn_play.clicked.connect(self.play_pause_clicked.emit)
        self.btn_next.clicked.connect(self.next_clicked.emit)
        self.btn_prev.clicked.connect(self.previous_clicked.emit)
        self.btn_shuffle.clicked.connect(self._on_shuffle_clicked)
        self.btn_repeat.clicked.connect(self._on_repeat_clicked)
        self.volume_slider.valueChanged.connect(lambda v: self.volume_changed.emit(v / 100.0))

    def _on_shuffle_clicked(self):
        active = self.btn_shuffle.property("active") or False
        self.shuffle_clicked.emit(not active)

    def _on_repeat_clicked(self):
        next_mode = (self._repeat_mode + 1) % 3
        self.repeat_clicked.emit(next_mode)

    # ------------------------------------------------------------ Konumlama

    def reposition_bottom_left(self):
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            return
        geo = screen.availableGeometry()
        x = geo.left() + 10
        y = geo.bottom() - self.sizeHint().height() - 6
        self.move(x, y)

    # ------------------------------------------------------------ Durum

    def set_volume_silent(self, value_0_1: float):
        self.volume_slider.blockSignals(True)
        self.volume_slider.setValue(int(value_0_1 * 100))
        self.volume_slider.blockSignals(False)

    def apply_state(self, state: NowPlaying):
        if not state.has_session:
            self._schedule_hide()
            return

        if state.is_playing:
            self._hide_timer.stop()
            if not self.isVisible():
                self.reposition_bottom_left()
                self.show()
        else:
            self._schedule_hide()

        title = state.title or "Caliyor"
        artist = f" — {state.artist}" if state.artist else ""
        self.title_label.setText(f"{title}{artist}")
        self.title_label.setToolTip(f"{title}{artist}")

        self.btn_play.setText("⏸" if state.is_playing else "▶")

        self._repeat_mode = state.repeat_mode
        repeat_active = state.repeat_mode != 0
        self.btn_repeat.setStyleSheet(self.btn_repeat.styleSheet())
        self._set_toggle_look(self.btn_repeat, repeat_active)
        self.btn_shuffle.setProperty("active", state.is_shuffle_active)
        self._set_toggle_look(self.btn_shuffle, state.is_shuffle_active)

        self.btn_prev.setEnabled(state.can_previous)
        self.btn_next.setEnabled(state.can_next)
        self.btn_shuffle.setEnabled(state.can_shuffle)
        self.btn_repeat.setEnabled(state.can_repeat)

        self.position_label.setText(_fmt_time(state.position_sec))
        self.duration_label.setText(_fmt_time(state.duration_sec))
        if state.duration_sec > 0:
            ratio = max(0.0, min(1.0, state.position_sec / state.duration_sec))
            self.progress.setValue(int(ratio * 1000))
        else:
            self.progress.setValue(0)

    def _set_toggle_look(self, btn: QPushButton, active: bool):
        color = ACCENT if active else TEXT_SECONDARY
        size = btn.width()
        btn.setStyleSheet(
            f"""
            QPushButton {{
                border: none; border-radius: {size // 2}px; background: transparent;
                color: {color}; font-size: 11px;
            }}
            QPushButton:hover {{ background: #00000010; }}
            """
        )

    def _schedule_hide(self):
        if self.isVisible() and not self._hide_timer.isActive():
            self._hide_timer.start(HIDE_DELAY_MS)
