# Catatan Progres
Kembali: [[00 Beranda]] · Cara kerja: [[17 Panduan Pengerjaan untuk Claude]]

Keadaan per 2026-12-26.

## Ringkasan
Potion Panic sudah bisa dimainkan penuh dalam 3D: 15 level, bengkel 8 upgrade, 10 pelanggan, 12 resep, tutorial, pengaturan, bahasa ID/EN. APK sudah pernah dipasang dan dimainkan di HP Samsung Galaxy A53. Belum siap rilis.

## Urutan pengerjaan
1. **Desain** — catatan 00-16: gameplay, resep, pelanggan, level, hadiah, sistem, aset, VFX, audio, mobile.
2. **Gaya** — stylized toon; contoh kuali, jamur, botol disetujui pemilik.
3. **Game 2D** — logika di `logic/`, layar, sprite dari Blender. Sudah digantikan 3D; skripnya disimpan di `cadangan_2d/`.
4. **Contoh 3D** — Petani, kuali, jamur, toko (`scenes3d/contoh.tscn`).
5. **Seluruh game 3D** — 55 model GLB, panggung 3D, efek partikel 3D.
6. **HP** — APK dibuat, dipasang, crash suara diperbaiki, level 1 dimainkan.

## Yang sudah jadi
### Permainan
- Aturan di `logic/` tidak bergantung tampilan; angka di `data/game_data.gd`.
- 15 level dalam 3 bab, koin, bintang, simpan otomatis dengan cadangan.
- Kekacauan: asap, katak, tukar rak, naga bersin, penyihir, hantu, putri.

### Tampilan 3D
- 10 pelanggan bertulang dengan animasi diam, datang, senang, marah.
- Bahan, botol, kuali, talenan, tong, buku, peti, meja, ikon upgrade: semua model 3D.
- Kuali menampilkan warna cairan sesuai resep, api, gelembung, uap, gosong.
- Tombol berupa papan 3D; angka dan tulisan tetap huruf.
- Toko berubah tampilan tiap bab.

### Suara
- Efek dan musik disintesis di game (`scenes/audio.gd`), tanpa file unduhan.
- **Belum pernah dinilai dengan telinga.**

## Hasil uji
| Uji | Hasil |
|---|---|
| Aturan permainan (`tests/run_tests.gd`) | 282 lulus, 0 gagal |
| Layar lewat tombol (`tests/ui_smoke.gd`) | 0 gagal |
| PC (i5-6500, HD 530), level 12 ramai | sekitar 57 FPS, MSAA 2x |
| HP A53 (Mali-G68), menu dan level 1 | umumnya 120 FPS, sesekali turun ke 99-104 |
| HP A53, memori | sekitar 385 MB (grafis 177 MB) |
| HP A53, memuat model saat buka | 0,5 detik |

## Masalah yang ditemukan dan perbaikannya
| Masalah | Perbaikan |
|---|---|
| Level ramai hanya 40 FPS | warna tiap model digabung jadi satu permukaan (jadi 57 FPS) |
| Sorotan toon hilang setelah digabung | warna dibawa lewat tabel warna, bukan `CUSTOM0/1` |
| Aplikasi di HP menutup sendiri saat musik mengulang | mode loop `AudioStreamWAV` dibuang; musik diputar ulang lewat sinyal `finished` |
| Petunjuk menimpa bar kesabaran | dipindah sedikit ke bawah |
| Gelembung pesanan menutupi topi | pelanggan diperkecil sedikit |
| HP bisa cepat panas | dibatasi 60 FPS di HP |

## Belum selesai
- [ ] Pasang APK terbaru di HP dan pastikan tiga perbaikan terakhir (petunjuk, ukuran pelanggan, batas 60 FPS) benar. APK uji level ramai mungkin masih terpasang.
- [ ] Ukur FPS level ramai (level 12, 3 kuali) di HP.
- [ ] Matikan `debug/settings/stdout/print_fps` sebelum rilis.
- [ ] Pemilik menilai tampilan, suara, kesulitan.
- [ ] Setel ulang kesulitan: pemain lambat (2,5 detik per ketukan) gagal di level 4-5 dan banyak di 7-15 menurut simulasi.
- [ ] Coba di HP kelas bawah.
- [ ] Hadiah bab: latar kayu dan potret topi penyihir.
- [ ] Keystore rilis sendiri, APK/AAB rilis, halaman toko.

## Cara membangun
- Godot 4.7.2; preset "Android" memakai templat ekspor 4.7.1 yang terpasang (jalur templat di `export_presets.cfg` khusus komputer ini).
- Butuh JDK 17 dan Android SDK.
- Variabel `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER`, `_PASSWORD` diisi dengan debug keystore Godot, lalu:
```
godot --headless --path potion-panic- --export-release Android <folder>\PotionPanic.apk
```
- Folder `build/` (APK) tidak disimpan di git.
