"""
Sistem genelinde calan medyayi izler (Spotify masaustu uygulamasi, Chrome/Edge
sekmelerindeki video-muzik, Windows Media Player, vb.).

Bu modul yalnizca Windows'ta calisir: Windows'un ic ice gecen
GlobalSystemMediaTransportControlsSessionManager (SMTC) API'sini kullanir.
Ayni API, Windows'un kendi ses seviyesi / "simdi caliyor" panelini besler --
yani Spotify ozelinde degil, SMTC'ye kayitli HER uygulama icin calisir.
"""
import asyncio
import threading
from dataclasses import dataclass
from typing import Callable, Optional

from winsdk.windows.media import MediaPlaybackAutoRepeatMode
from winsdk.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionManager as MediaManager,
)
from winsdk.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionPlaybackStatus as PlaybackStatus,
)


@dataclass
class NowPlaying:
    has_session: bool = False
    title: str = ""
    artist: str = ""
    is_playing: bool = False
    is_shuffle_active: bool = False
    repeat_mode: int = 0  # 0=Kapali, 1=Tek parca, 2=Liste
    can_shuffle: bool = False
    can_repeat: bool = False
    can_next: bool = False
    can_previous: bool = False
    position_sec: float = 0.0
    duration_sec: float = 0.0


class MediaMonitor:
    """Arka planda kendi asyncio event loop'unu calistirir, periyodik olarak
    SMTC durumunu okur ve `on_update` callback'i ile (baska bir thread'den)
    haber verir. Cagiran taraf bu callback'i UI thread'ine guvenli sekilde
    tasimakla sorumludur (bkz. main.py -> Qt Signal koprusu)."""

    def __init__(self, on_update: Callable[[NowPlaying], None], poll_interval: float = 1.0):
        self._on_update = on_update
        self._poll_interval = poll_interval
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._session = None

    def start(self):
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._loop is not None:
            self._loop.call_soon_threadsafe(self._loop.stop)

    def _run_loop(self):
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._loop.create_task(self._poll_forever())
        self._loop.run_forever()

    async def _poll_forever(self):
        while not self._stop_event.is_set():
            try:
                await self._poll_once()
            except Exception:
                # Herhangi bir uygulama SMTC oturumunu beklenmedik sekilde
                # kapatirsa/degistirirse sessizce bir sonraki donguyu bekle.
                pass
            await asyncio.sleep(self._poll_interval)

    async def _poll_once(self):
        manager = await MediaManager.request_async()

        session = manager.get_current_session()
        if session is None:
            for candidate in manager.get_sessions():
                info = candidate.get_playback_info()
                if info is not None and info.playback_status == PlaybackStatus.PLAYING:
                    session = candidate
                    break

        self._session = session

        if session is None:
            self._on_update(NowPlaying(has_session=False))
            return

        info = session.get_playback_info()
        timeline = session.get_timeline_properties()

        title, artist = "", ""
        try:
            props = await session.try_get_media_properties_async()
            title = props.title or ""
            artist = props.artist or ""
        except Exception:
            pass

        position = timeline.position.total_seconds() if timeline.position else 0.0
        start = timeline.start_time.total_seconds() if timeline.start_time else 0.0
        end = timeline.end_time.total_seconds() if timeline.end_time else 0.0
        duration = max(end - start, 0.0)

        controls = info.controls
        state = NowPlaying(
            has_session=True,
            title=title,
            artist=artist,
            is_playing=(info.playback_status == PlaybackStatus.PLAYING),
            is_shuffle_active=bool(info.is_shuffle_active) if info.is_shuffle_active is not None else False,
            repeat_mode=int(info.auto_repeat_mode) if info.auto_repeat_mode is not None else 0,
            can_shuffle=bool(controls.is_shuffle_enabled),
            can_repeat=bool(controls.is_repeat_enabled),
            can_next=bool(controls.is_next_enabled),
            can_previous=bool(controls.is_previous_enabled),
            position_sec=max(position - start, 0.0),
            duration_sec=duration,
        )
        self._on_update(state)

    # ---------------- Kontrol komutlari (dugmelerden cagrilir) ----------------

    def _run_coro(self, coro):
        if self._loop is None:
            return
        asyncio.run_coroutine_threadsafe(coro, self._loop)

    def play_pause(self):
        async def _do():
            if self._session is None:
                return
            info = self._session.get_playback_info()
            if info.playback_status == PlaybackStatus.PLAYING:
                await self._session.try_pause_async()
            else:
                await self._session.try_play_async()

        self._run_coro(_do())

    def next_track(self):
        if self._session is not None:
            self._run_coro(self._session.try_skip_next_async())

    def previous_track(self):
        if self._session is not None:
            self._run_coro(self._session.try_skip_previous_async())

    def toggle_shuffle(self, new_state: bool):
        if self._session is not None:
            self._run_coro(self._session.try_change_shuffle_active_async(new_state))

    def set_repeat_mode(self, new_mode: int):
        """new_mode: 0=Kapali, 1=Tek parca, 2=Liste"""
        if self._session is not None:
            mode = MediaPlaybackAutoRepeatMode(new_mode)
            self._run_coro(self._session.try_change_auto_repeat_mode_async(mode))
