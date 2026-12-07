"""
Windows ana ses seviyesini okur/yazar (pycaw -> Windows Core Audio API).

Not: Bu, sistemin GENEL ses seviyesini kontrol eder (Windows'un ses simgesine
tikladiginizda gordugunuz kaydirici ile ayni). Yalnizca caldigi uygulamanin
sesini degil, tum sistemi etkiler -- uygulama bazli ses kontrolu (ör. yalnizca
Spotify'in sesi) icin ek gelistirme gerekir (pycaw'in oturum/ session bazli
API'si ile mumkundur, bu ilk surumde dahil edilmedi).
"""
from ctypes import POINTER, cast

from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


class VolumeControl:
    def __init__(self):
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        self._volume = cast(interface, POINTER(IAudioEndpointVolume))

    def get_volume(self) -> float:
        """0.0 - 1.0 arasinda deger doner."""
        try:
            return float(self._volume.GetMasterVolumeLevelScalar())
        except Exception:
            return 0.0

    def set_volume(self, value: float):
        """value: 0.0 - 1.0 arasinda olmali."""
        value = max(0.0, min(1.0, value))
        try:
            self._volume.SetMasterVolumeLevelScalar(value, None)
        except Exception:
            pass

    def is_muted(self) -> bool:
        try:
            return bool(self._volume.GetMute())
        except Exception:
            return False

    def toggle_mute(self):
        try:
            self._volume.SetMute(0 if self.is_muted() else 1, None)
        except Exception:
            pass
