"""
Gorev cubugu bildirim alanindaki (sistem tepsisi) simge. Gercek Windows
gorev cubugunun icine gommek mumkun degildir (Windows bunu 3. parti
uygulamalara acmaz); bu simge, cubugu elle gostermek/gizlemek ve programdan
cikmak icin kullanilir. Kisayolu gorev cubugune sabitlerseniz (sag tik ->
"Gorev cubugune sabitle"), tikladiginizda bu program baslar / on plana gelir.
"""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon


def _build_icon() -> QIcon:
    size = 64
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QColor("#2f6fed"))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(4, 4, size - 8, size - 8)
    painter.setBrush(QColor("#ffffff"))
    triangle = [
        (size * 0.38, size * 0.30),
        (size * 0.38, size * 0.70),
        (size * 0.72, size * 0.50),
    ]
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QPolygonF

    painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in triangle]))
    painter.end()
    return QIcon(pixmap)


def create_tray_icon(player_bar, app: QApplication) -> QSystemTrayIcon:
    tray = QSystemTrayIcon(_build_icon(), app)
    tray.setToolTip("Sound Player Bar")

    menu = QMenu()
    toggle_action = menu.addAction("Goster / Gizle")
    toggle_action.triggered.connect(
        lambda: (
            player_bar.reposition_bottom_left(),
            player_bar.setVisible(not player_bar.isVisible()),
        )
    )
    menu.addSeparator()
    quit_action = menu.addAction("Cikis")
    quit_action.triggered.connect(app.quit)

    tray.setContextMenu(menu)

    def _on_activated(reason):
        if reason == QSystemTrayIcon.Trigger:
            if player_bar.isVisible():
                player_bar.hide()
            else:
                player_bar.reposition_bottom_left()
                player_bar.show()

    tray.activated.connect(_on_activated)
    tray.show()
    return tray
