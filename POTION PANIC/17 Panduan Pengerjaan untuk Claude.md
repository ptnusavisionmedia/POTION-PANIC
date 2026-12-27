# Panduan Pengerjaan untuk Claude
Kembali: [[00 Beranda]]

## MULAI DI SINI
**Proyek:** Potion Panic, game HP (Android, landscape) single player. Godot 4.8. Sejak 2026-12-27 semua aset dibuat dari kode Godot (`scenes3d/benda.gd`, `pelanggan.gd`) dengan gaya stylized berwarna; pelanggan dan bahan dimodelkan di Blender (`blender/tiga_d/pelanggan3d.py` → `assets/pelanggan`, `bahan3d.py` → `assets/bahan`, `ikon3d.py` → `assets/ikon` untuk ikon, botol, dan logo; animasi dan VFX bahan di `scenes3d/hidup.gd`). Batang dan kapsul digambar `scenes3d/batang.gdshader`; resep dalam game ada di `scenes/main.gd`. Keadaan terbaru: [[18 Catatan Progres]]. Catatan lama di bawah tentang toon hanya riwayat.

**Keadaan sekarang:** seluruh game **3D**, semua uji lulus, sudah dimainkan di HP Samsung A53. Rincian lengkap di [[18 Catatan Progres]]. APK terbaru di `build/PotionPanic.apk`, **belum dipastikan terpasang di HP**.

**Langkah berikutnya, berurutan:**
1. Pasang APK terbaru (`adb install -r`), cek petunjuk, ukuran pelanggan, batas 60 FPS.
2. Ukur FPS level ramai di HP.
3. Matikan `debug/settings/stdout/print_fps` sebelum rilis.
4. Pemilik meninjau tampilan, suara, kesulitan.

**Yang belum ada:** hadiah bab berupa latar kayu dan potret topi penyihir (koin bonus bab sudah ada).
**Kode:** folder `potion-panic-/`. `logic/` aturan tanpa node, `data/game_data.gd` angka, `data/text.gd` terjemahan, `scenes/main.gd` layar, `scenes/audio.gd` suara, `scenes/fx.gd` efek, `tests/` uji.

**Menjalankan uji** (dari folder `potion-panic-`):
```
& "C:\Users\User\Documents\Godot_v4.8-stable_win64.exe\Godot_v4.8-stable_win64_console.exe" --headless --path . -s tests/run_tests.gd
```
Uji layar: `... --path . -s tests/ui_smoke.gd -- <folder_untuk_gambar>` (tanpa `--headless`).
Setelah gambar baru ditambahkan: `... --headless --path . --import`.

## Tampilan 3D
- `scenes3d/panggung.gd`: kamera, ruang toko, meja, dan "kembaran" 3D untuk tiap Control. Control di `scenes/main.gd` hanya area sentuh tak terlihat.
- `scenes3d/gaya.gd` + `toon_vc.gdshader`: warna menurut nama material (atau `cRRGGBB`); satu model digabung jadi satu permukaan memakai tabel warna (40 -> 57 FPS di PC). Data `CUSTOM0/1` tidak sampai ke shader di renderer Compatibility, jangan dipakai.
- Model: `blender/tiga_d/` (`dasar.py`, `tokoh.py`, `benda3d.py`, `toko3d.py`) -> `assets/models/` (55 GLB).
- Uji gambar pelanggan: `tests/jajaran.gd`; kinerja: `tests/fps3d.gd`. Jalankan uji satu per satu, jangan saat komputer sibuk.
- Gambar 2D lama di `assets/sprites/` tidak ikut APK.

**Membuat APK:** preset "Android" di `export_presets.cfg` memakai templat bawaan Godot 4.8. Isi variabel `GODOT_ANDROID_KEYSTORE_RELEASE_PATH/USER/PASSWORD` dengan debug keystore Godot, lalu `--headless --export-release Android ..\build\PotionPanic.apk`. Untuk rilis toko perlu keystore sendiri.
## Cara kerja tiap sesi
1. Baca "MULAI DI SINI" dan "Status".
2. Baca **hanya** catatan yang disebut pada tahap aktif.
3. Kerjakan satu tahap → uji → lihat hasilnya → perbarui "MULAI DI SINI" dan "Status" → laporkan → tunggu persetujuan.

## Aturan
- Balas dalam bahasa Indonesia yang sederhana.
- Jangan mengubah desain diam-diam. Ada celah → tanyakan, lalu catat di "Keputusan".
- Angka game hanya di file data, tidak di kode.
- Tulis uji untuk `logic/` sebelum kodenya.
- Jangan bilang "selesai" sebelum menjalankan dan melihat hasilnya.
- Aset buatan sendiri atau berlisensi jelas.
- Minta izin sebelum memasang perangkat lunak atau mengunduh file.
- Jangan menimpa aset yang sudah disetujui tanpa diminta.

## Cari apa, baca mana
| Butuh | Catatan |
|---|---|
| Gambaran game | [[00 Beranda]], [[01 Gameplay Inti]] |
| **Aturan permainan rinci** | [[16 Spesifikasi Sistem]] |
| Bahan dan resep | [[02 Resep dan Bahan]] |
| Pelanggan | [[12 Pelanggan]], [[03 Pelanggan dan Kekacauan]] |
| Isi tiap level | [[04 Level]] |
| Koin dan upgrade | [[05 Reward dan Upgrade]] |
| Struktur kode, simpan data | [[06 Sistem Godot]] |
| Gaya dan model Blender | [[13 Gaya Toon dan Model Blender]] |
| Nama dan ukuran file aset | [[11 Daftar Aset Lengkap]], [[07 Aset Blender]] |
| Efek visual, suara | [[14 VFX]], [[15 Audio]] |
| Uji, urutan rilis, HP | [[08 Pengujian]], [[09 Roadmap]], [[10 Mobile]] |

**Kalau bertentangan**, yang lebih atas menang: 16 → 12, 13, 14, 15 → 11 → 00–10. Urutan tahap di catatan ini menggantikan [[09 Roadmap]].

## Aset yang sudah ada
Semua gambar game ada di `potion-panic-/assets/sprites/` (170 file): pelanggan, bahan, botol, kuali, perabot, latar, ikon upgrade, efek, ikon aplikasi.

| Skrip di `blender/` | Membuat | Keadaan |
|---|---|---|
| `uji_gaya.py` | patokan gaya (`contoh_toon_v2.png`) | **disetujui** |
| `studio.py`, `umum.py` | material, bentuk, bingkai bersama | jalan |
| `pelanggan.py` (memakai `petani.py`) | 10 pelanggan × 3 ekspresi, 256×384 | belum ditinjau pemilik |
| `benda.py` | bahan, botol, kuali, perabot, ikon | belum ditinjau pemilik |
| `latar.py` | 4 latar, 1680×960 | belum ditinjau pemilik |
| `efek.py` | frame efek | belum ditinjau pemilik |

Titik lemah yang dilaporkan: selendang Nenek, hidung Penyihir terlalu dekat mulut, sayap Naga menyatu, Hantu polos, gambar Embun kurang terbaca.

**Menjalankan skrip aset** (PowerShell, dari folder proyek):
```
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --factory-startup --python blender\benda.py -- - cauldron_
```
(`-` berarti folder sprite bawaan; setelahnya awalan nama. `pelanggan.py` memakai `-- <folder_hasil> [id ...]`.)

Suara: berkas CC0 di `assets/audio/` (sumber di `LISENSI.md` di folder itu). Untuk mengganti: timpa `assets/audio/<nama>.ogg`, atau ubah resepnya di `blender/suara/rakit_suara.py`. Suara baru: tambah namanya ke `IDS` di `scenes/audio.gd`.

## Lingkungan
| Hal | Keadaan per 2026-12-26 |
|---|---|
| Komputer | Windows 11, i5-6500, Intel HD 530, RAM 16 GB |
| Blender | 4.5.10 LTS terpasang |
| Godot | 4.8 di `Documents\Godot_v4.8-stable_win64.exe\` (4.7.2 masih ada sebagai cadangan) |
| JDK, Android SDK | JDK 17, Android SDK di `C:\Android\Sdk`, templat Godot 4.8 |
| Git | satu repo di folder utama, remote `github.com/ptnusavisionmedia/POTION-PANIC` (publik) |
| Folder game | `potion-panic-/` |

## Urutan tahap
| Tahap | Baca | Kerjakan | Selesai jika |
|---|---|---|---|
| 0 Persiapan | 06, 10 | pasang Godot 4 + export templates; git init; struktur folder; landscape, Compatibility, expand | proyek kosong jalan di PC |
| 1 Logika inti | 16, 02 | uji lalu kode: resep, status kuali, rumus waktu dan uang | uji otomatis lulus |
| 2 Prototipe | 01, 16 | kotak polos (boleh pakai sprite yang ada): rak, 1 kuali, 1 pelanggan, R01; JDK, Android SDK, APK uji | satu pesanan selesai di HP |
| 3 Level Bab 1 | 04, 12, 16 | antrean, jadwal pesanan, gosong, api, talenan, hasil, L1–L5 | ditinjau pemilik |
| 4 Uji gaya | 13 | sisa contoh: mint dan botol R01 versi game | disetujui pemilik |
| 5 Aset Bab 1 | 11, 13, 14 | model, render, pasang, VFX | tidak ada kotak polos di L1–L5 |
| 6 Progres | 05, 06 | koin, bintang, bengkel, simpan, peta level | uji simpan lulus |
| 7 Bab 2 | 03, 04 | L6–L10, naga, kekacauan, aset | skenario manual lulus |
| 8 Bab 3 | 04, 12 | L11–L15, ulah baru, aset | L1–L15 bisa ★1 tanpa upgrade |
| 9 Suara | 15 | cari CC0, catat lisensi, pasang | tiap kejadian berbunyi tepat |
| 10 Poles | 08, 10 | menu, bahasa, tutorial, pengaturan, kinerja | semua daftar uji lulus |
| 11 Rilis | 10 | ikon, APK/AAB | jalan di HP lain |

Uji pemain di tiap akhir bab. Kalau Bab 1 belum seru, perbaiki desain sebelum membuat aset lebih banyak.

## Status
- [x] Desain ditulis
- [x] Gaya dan tingkat detail disetujui (kuali, jamur, botol)
- [x] Tahap 0-1: proyek, logika inti; uji otomatis lulus (282)
- [x] Tahap 2: jalan di PC dan di HP (Samsung A53)
- [x] Tahap 3, 6, 7, 8: 15 level, progres, bengkel, kekacauan; uji layar lulus
- [x] Tahap 4-5: aset dibuat dan terpasang (menunggu tinjauan pemilik)
- [ ] Tahap 9: suara CC0 terpasang, **belum didengar pemilik**
- [ ] Tahap 10: menu, bahasa, tutorial, pengaturan, safe area ada; di HP level 1 sekitar 120 FPS, level ramai belum diukur
- [ ] Tahap 11: rilis

## Keputusan
(tanggal — keputusan — alasan)
- 2026-12-26 — Single player, mobile Android, Godot 4 — permintaan pemilik.
- 2026-12-26 — Gaya stylized toon detail — permintaan pemilik.
- 2026-12-26 — Kuali, jamur, botol di `contoh_toon_v2.png` jadi patokan — disetujui pemilik.
- 2026-12-26 — Model 3D dirender jadi sprite 2D — usulan Claude, agar ringan.
- 2026-12-26 — Angka disimpan di satu file `data/game_data.gd`, bukan `.tres` seperti di catatan 06: lebih mudah diuji dan disetel.
- 2026-12-26 — Renderer proyek diubah dari Mobile ke Compatibility sesuai catatan 06.
- 2026-12-26 — Pemilik: Bab 1 terlalu mudah. Sabar dasar Bab 1 60 -> 32 dtk, target 70/100/125% -> 80/115/140%. Simulasi: pemain sedang lulus L1-L5, pemain lambat gagal di L5. **Bab 2 (55 dtk) sekarang lebih longgar dari Bab 1; setel ulang sebelum membuka L6** (alat: `tests/tune.gd`).
- 2026-12-26 — Pemilik menyetujui semua dan minta langsung dikerjakan sampai selesai.
- 2026-12-26 — Sabar dasar Bab 2 = 40 dtk, Bab 3 = 44 dtk. Simulasi tanpa upgrade: pemain cepat ★3 hampir di semua level, pemain sedang (1,5 dtk per ketukan) lulus L1-L15, **pemain lambat (2,5 dtk) gagal di L4-L5 dan sebagian besar L7-L15**, dengan upgrade sedang masih gagal di beberapa level. Perlu diuji pemain sungguhan.
- 2026-12-26 — Suara disintesis di game, bukan diunduh — bebas hak cipta dan tanpa unduhan.
- 2026-12-26 — Game diubah ke 3D (permintaan pemilik); menggantikan keputusan sprite 2D. Mulai dari satu contoh dulu.
- 2026-12-26 — Seluruh gameplay jadi 3D, tidak ada gambar 2D (permintaan pemilik).
