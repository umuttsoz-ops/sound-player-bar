"""
Sound Player Bar - baslangic noktasi.

Spotify, tarayici veya Windows'un SMTC (System Media Transport Controls)
API'sine kayitli herhangi bir uygulamada muzik caldiginda ekranin sol alt
kosesinde, gorev cubugunun hemen ustunde beliren kompakt oynatici cubugu.

Calistirmak icin:  python main.py
Exe olarak derlemek icin: build_exe.bat dosyasina bakin.
"""
import sys

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtWidgets import QApplication

from media_monitor import MediaMonitor, NowPlaying
from player_bar import PlayerBar
from tray import create_tray_icon
from volume_control import VolumeControl


class _Bridge(QObject):
    """MediaMonitor arka plan thread'inden gelen durumu, Qt'nin ana (GUI)
    thread'ine guvenli sekilde tasimak icin kullanilan basit koprü."""

    state_updated = Signal(object)


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    player_bar = PlayerBar()

    try:
        volume = VolumeControl()
        player_bar.set_volume_silent(volume.get_volume())
    except Exception:
        volume = None

    bridge = _Bridge()
    bridge.state_updated.connect(player_bar.apply_state, Qt.QueuedConnection)

    monitor = MediaMonitor(on_update=lambda state: bridge.state_updated.emit(state))

    player_bar.play_pause_clicked.connect(monitor.play_pause)
    player_bar.next_clicked.connect(monitor.next_track)
    player_bar.previous_clicked.connect(monitor.previous_track)
    player_bar.shuffle_clicked.connect(monitor.toggle_shuffle)
    player_bar.repeat_clicked.connect(monitor.set_repeat_mode)
    if volume is not None:
        player_bar.volume_changed.connect(volume.set_volume)

    tray = create_tray_icon(player_bar, app)

    monitor.start()

    def _cleanup():
        monitor.stop()

    app.aboutToQuit.connect(_cleanup)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
