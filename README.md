# Sound Player Bar

Spotify, Chrome/Edge, Windows Media Player gibi Windows'un "Simdi caliyor"
API'sine (SMTC) kayitli herhangi bir uygulamada muzik caldiginda, ekranin sol
alt kosesinde -- gorev cubugunun hemen ustunde -- otomatik beliren kompakt
oynatici cubugu. Oynat/duraklat, ileri/geri, karisik calma, tekrarlama, ses
seviyesi ve ilerleme cubugu icerir.

## Onemli iki sinirlama

1. **Gercekten gorev cubugunun icine girmez.** Windows, 3. parti
   uygulamalarin gorev cubugunun kendi alanina (saat, Baslat, simge siralarinin
   oldugu serit) bir parca gommesine izin vermez; boyle bir ozel API yoktur.
   Bunun yerine program, ekranin kullanilabilir alaninin sol-alt kosesine,
   gorev cubugunun tam ustune oturur -- gorsel olarak istediginiz konuma en
   yakin, teknik olarak desteklenen cozum budur.
2. **"Basili tutma" yerine tek tiklama.** Masaustu programlarda gorev
   cubugu simgelerinde "basili tutunca acilan mini pencere" gibi bir sistem
   davranisi yoktur. Bunun yerine sistem tepsisindeki simgeye tek tikladiginizda
   cubuk gosterilir/gizlenir.

## Gereksinimler

- Windows 10 veya 11
- Python 3.10+ (python.org adresinden kurarken "Add python.exe to PATH" kutusunu isaretleyin)

## Hizlica deneme (exe olmadan)

`run.bat` dosyasina cift tiklayin. Ilk calistirmada gerekli paketleri kurar,
sonra programi baslatir.

## Tek tikla kurulabilir exe olusturma

`build_exe.bat` dosyasina cift tiklayin. Birkac dakika surebilir. Bitince
`dist\SoundPlayerBar.exe` dosyasi olusur -- bu dosyayi istediginiz yere
(orn. Masaustu) tasiyabilir, kisayolunu olusturup sag tik ->
**"Gorev cubugune sabitle"** diyebilirsiniz. Simgeye tikladiginizda program
calisir ve arka planda muzik takibine baslar.

## Nasil calisir

- Muzik baslayinca cubuk kendiliginden belirir, durdurulunca/bitince birkac
  saniye sonra kendiliginden gizlenir.
- Sistem tepsisindeki (saat yaninda, gizli simgeler) mavi daire simgesine
  tiklayarak her an elle gosterip gizleyebilirsiniz.
- Ses seviyesi kaydiricisi **sistemin genel ses seviyesini** degistirir
  (uygulamaya ozel degil).
- Karisik calma / tekrarlama butonlari, yalnizca o an caldigi uygulama bu
  ozellikleri destekliyorsa aktif olur (butun uygulamalar desteklemez).

## Bilinen eksikler / gelecekte eklenebilir

- Albüm kapagi gorseli alinmiyor (mockup'taki gibi genel bir nota simgesi
  kullaniliyor).
- Ilerleme cubugu su an yalnizca gosterge; tiklayarak sarki icinde
  ileri/geri sarma eklenmedi.
- Ses seviyesi uygulama bazli degil, sistem geneli.
