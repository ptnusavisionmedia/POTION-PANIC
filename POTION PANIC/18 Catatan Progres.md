# Catatan Progres
Kembali: [[00 Beranda]] · Cara kerja: [[17 Panduan Pengerjaan untuk Claude]]

Bagian awal di bawah ditulis 2026-12-26; perubahan sesudahnya ada di bagian "Pembaruan". Keadaan terbaru yang ringkas: [[19 Serah Terima untuk Model AI]].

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

## Pembaruan 2026-12-27: Godot 4.8
- Naik dari 4.7.2 ke 4.8 stable. Uji aturan 282 lulus; uji layar lulus 3 kali berturut-turut.
- Jalan pertama setelah pembaruan sempat gagal 2 langkah uji layar (cache belum siap, pemuatan 1,5 dtk).
- PC level ramai 53 FPS (sebelumnya 57, selisih kecil).
- APK 4.8 jadi (60 MB), belum dipasang di HP.

## Pembaruan 2026-12-27: semua aset dibuat di Godot, gaya realistis

Permintaan pemilik: tanpa Blender, dan gaya realistis (bukan toon).

- **Aset:** semua model dibangun dari kode. `scenes3d/benda.gd` (toko, kuali, bahan, botol, barang, ikon, logo, efek, potongan UI), `scenes3d/pelanggan.gd` (10 pelanggan), `scenes3d/bentuk.gd` (pembuat mesh), `scenes3d/aktor.gd` (animasi).
- **Bahan:** satu shader `scenes3d/karakter.gdshader` (kulit, kayu, logam, kaca, batu, kain).
- **Font:** `assets/font/Ramuan.ttf`, dibuat skrip `blender/tiga_d/font_ramuan.py` (Python biasa, tidak memakai model Blender). Teks mengecil otomatis agar muat di kotaknya.
- **Model Blender lama** masih ada di `assets/models` tetapi diabaikan Godot (`.gdignore`) dan tidak ikut ekspor. Belum dihapus.
- **Hasil uji di PC:** logika 282 lulus 0 gagal; uji layar GAGAL: 0; level ramai 48 FPS (MSAA 2x) dan 72 FPS (MSAA mati); model siap dalam kira-kira 3 detik.
- **Belum diuji di HP.** Shader baru lebih berat daripada toon.
- **Kekurangan yang terlihat:** tepi motif baju bajak laut dan ksatria masih bergerigi; wajah masih semi-realistis, bukan foto.

## Pembaruan 2026-12-27 (2): gaya stylized berwarna, pelanggan baru dari Blender

Permintaan pemilik: tampilan stylized detail dan lebih berwarna; pelanggan dimodelkan ulang di Blender, lebih fantasi dan tidak aneh. Ini menggantikan pembaruan "realistis" di atas untuk gaya dan pelanggan.

- **Pelanggan:** `blender/tiga_d/pelanggan3d.py` membuat `assets/pelanggan/*.glb` (10 tokoh, gaya chibi). `scenes3d/pelanggan.gd` sekarang hanya memuat dan merangkai. Benda lain tetap dari `scenes3d/benda.gd`.
- **Bangun ulang satu tokoh:** `blender --background --factory-startup --python blender/tiga_d/pelanggan3d.py -- potion-panic-/assets/pelanggan witch`
- **Gaya:** shader `karakter.gdshader` baru (dua nada, kilap, cahaya tepi warna) dan palet lebih cerah di `gaya.gd`, `panggung.gd`, `main.gd`.
- **Belum diuji di HP.**

## Pembaruan 2026-12-27 (3): semua layar dipoles, suara asli CC0
**Tampilan**
- Potongan UI baru di `benda.gd`: tombol permen, papan perkamen (`ui_paper`), pita judul (`ui_ribbon`), kapsul (`ui_pill`), balon pesanan (`ui_bubble`), titik (`ui_dot`), cekungan ikon (`ui_pad`). Tombol punya ikon di kiri (meta `icon`).
- Warna tombol menurut peran (tetapan di atas `main.gd`): emas = aksi utama, ungu = kembali/biasa, toska = pilihan lain, merah = berbahaya.
- Peta: satu baris berwarna per bab, level berikutnya emas dan berdenyut. Resep digambar dengan ikon bahan. Skor jadi batang menuju tiga bintang.
- Cahaya lentera, bulan, dan api (`cahaya.gdshader`), bayangan lantai (`bayang.gdshader`), pinggir layar gelap (`tirai.gdshader`), debu berkilau, guncangan saat meledak, angka "+12" melayang, bagian layar muncul membesar, bintang hasil muncul satu per satu.
- Teks di pinggir layar dulu melenceng dari tengah tombol karena perspektif; diperbaiki dengan `Twin.centred()`.

**Suara**
- 34 efek dan 3 musik CC0 di `assets/audio/` (2,4 MB), daftar sumber di `assets/audio/LISENSI.md`, dirakit dengan `blender/suara/rakit_suara.py`. Suara sintesis dihapus.
- Kejadian baru di `level_model.gd`: `place`, `heat`, `pour`, `fan`. Gelembung dan api berbunyi terus selama ada kuali yang merebus.
- **Belum didengar telinga manusia.** Berkas dipilih dari nama, lama, keras, dan nadanya.

**Hasil uji:** logika lulus 282; uji layar dua bagian lulus; FPS level ramai 76 (MSAA 2x) di Intel HD 530, sebelumnya 83. Belum dicoba di HP.
- Uji layar bisa dibagi: tambah huruf `a` atau `b` setelah folder gambar, boleh jalan bersamaan.
- Kegagalan sesekali "salah racik memunculkan asap" ternyata soal waktu uji (delta dibatasi 0,1 dtk saat FPS rendah); uji kini menunggu kejadiannya.

## Pembaruan 2026-12-27 (4): tombol medali
Pemilik tidak suka tombol warna-warni berisi tulisan. Menggantikan "tombol permen" dan "warna menurut peran" di bagian (3).
- **Medali bundar** (`ui_round`, dibuat dengan `_medal()` di `main.gd`): cincin emas, muka kayu, gambar besar, keterangan kecil di bawah. Dipakai untuk hampir semua tombol.
- **Papan berukir** (`ui_button`): bingkai emas bersudut cekung. Hanya untuk aksi utama (MAIN, Buka Toko, Lanjut), kotak level, harga, dan bahasa.
- Bahan: emas = aksi utama, kayu = lainnya, kayu merah = berbahaya, abu-abu = terkunci. Jangan tambah warna lain.
- Ikon baru: aduk, kosongkan, api besar, tambah, kurang, centang, silang, lewati, bola dunia. Getar jadi sakelar geser.
- Keterangan di atas perkamen memakai meta `ink` (teks gelap tanpa garis tepi).
- `main.auto_pause` dimatikan saat uji: jendela uji yang kehilangan fokus dulu membuat game jeda dan uji gagal.

## Pembaruan 2026-12-27 (5): warna nyaman di mata, gambar jernih, ramuan baru
- **Silau:** kepekatan warna di `karakter.gdshader` turun dari 1,22 ke 0,90; bagian terang dilandaikan supaya tidak putih penuh; kilap, cahaya tepi, dan halo dikurangi. Dinding, lantai, dan meja lebih redup supaya pelanggan dan bahan menonjol (`gaya.gd`, `CHAPTER_LOOK`). Jangan menaikkan kepekatan lagi.
- **Buram:** tulisan dicetak 2x (`HD` di `panggung.gd`), penghalus tepi 4x di PC (2x di HP), bercak acak di dinding dan perkamen dihapus, serat kayu dihaluskan menurut jarak. Game terbuka memenuhi layar.
- **Pengaturan Gambar:** Jernih (bawaan) atau Mulus (tanpa penghalus tepi), disimpan sebagai `sharp`. FXAA tidak berpengaruh di mode Compatibility.
- **Ramuan R05 Pelicin diganti Super Lompat** (Inggris: Super Jump), label botol bergambar pegas. Bahan, harga, dan level tetap.
- Uji layar memakai jendela 1280x720 dan menunggu kejadian (`until`), bukan lama tetap.
- FPS level ramai di layar penuh 1080p, Intel HD 530: Jernih 35-37, Mulus 61-71. Belum dicoba di HP.

## Pembaruan 2026-12-27 (6): logo dan kerapian posisi
- **Logo:** "O" kembali jadi huruf (dulu botol, terbaca "P TION"), botol jadi pemisah kedua kata, tiap huruf bergaris tepi gelap, logo diperbesar.
- Nama pelanggan dan status kuali diberi kapsul (tidak lagi menimpa laci atau tertimpa efek).
- Ikon di balon pesanan diberi jarak dari tepi; bintang target kosong di HUD lebih terang; petunjuk tidak menempel batang sabar.
- Pengaturan: tombol Bahasa dan Gambar berjarak, "Hapus progres" pindah ke pojok kanan atas.
- Diukur dengan proyeksi model ke layar: gambar dan teks UI pas di kotaknya (selisih 1-2 px). Layar Inggris juga dicek.

## Pembaruan 2026-12-27 (7): bahan baru dari Blender, beranimasi dan ber-VFX

- 11 model bahan (termasuk tulang cincang) dibuat ulang bergaya fantasi: `blender/tiga_d/bahan3d.py` → `potion-panic-/assets/bahan/*.glb`, paling banyak 10.000 segitiga per model. Kode bahan lama di `benda.gd` dihapus.
- Bangun ulang: `blender --background --factory-startup --python blender/tiga_d/bahan3d.py -- potion-panic-/assets/bahan [nama ...]`
- Gerak khas tiap bahan dan partikel sihir: `scenes3d/hidup.gd` + `kilau.gdshader`. Partikel hanya di peti dan talenan supaya ringan.
- Bahan yang diketuk melompat, terbang ke kuali (atau talenan) dengan jejak bintang, lalu memercik. Tiap cincangan tulang juga memercik.
- Uji: logika 282 lulus, uji layar 0 gagal. FPS PC level ramai: Jernih 34 (sebelumnya 35-37), Mulus 59 (sebelumnya 61-71). Belum diuji di HP.

## Pembaruan 2026-12-27 (8): ikon, botol, dan logo dibuat ulang di Blender

- 49 model: 22 ikon tombol, 8 ikon peningkatan, 13 botol ramuan, koin, hati, bintang, buku, tong, dan logo judul. Skrip `blender/tiga_d/ikon3d.py` → `potion-panic-/assets/ikon/*.glb` (sekitar 12 MB).
- Gaya lencana: alas gelap, bingkai emas, muka bergradasi, permata.
- Bangun ulang: `blender --background --factory-startup --python blender/tiga_d/ikon3d.py -- potion-panic-/assets/ikon [nama ...]`
- Kode ikon lama di `benda.gd` dihapus. Bentuk tombol, papan, dan pita tidak diubah.
- Uji: logika 282 lulus, uji layar 0 gagal, FPS PC sama (Jernih 34, Mulus 59). Belum diuji di HP.

## Pembaruan 2026-12-27 (9): batang indikator dan kapsul baru

- `scenes3d/batang.gdshader` menggambar semua kapsul (papan nama, papan angka, petunjuk) dan batang indikator: bingkai emas timbul, isi mengilap dengan garis bergerak dan gelembung, permata di ujung papan besar.
- Batang kesabaran pelanggan diberi ikon hati (berdenyut bila hampir habis) dan garis batas di 30% dan 60%.
- Model lama `ui_pill`, `ui_bar_back`, `ui_bar_fill` dihapus.
- Uji: logika 282 lulus, uji layar 0 gagal, FPS PC: Jernih 34, Mulus 57. Belum diuji di HP.

## Pembaruan 2026-12-27 (10): melihat resep saat bermain

Permintaan pemilik: pemain yang lupa bisa melihat resep di dalam game.

**Kartu resep cepat**
- Cara buka: ketuk pelanggan atau balon pesanannya **saat tangan kosong**. Balon bertanda ikon buku kecil.
- Tampil di bawah rak: botol, nama, bahan, dan besar api (api mulai level 4).
- Bahan yang sudah masuk kuali terpilih diberi centang; api yang sudah cocok juga dicentang.
- Tutup: tombol silang, atau ketuk pelanggan itu lagi. Hilang sendiri bila pelanggannya pergi.
- Game **tidak** berhenti. Tidak muncul selama tutorial, dan pesanan hantu harus diketuk dulu.
- Kalau tangan memegang botol, ketukan pelanggan tetap berarti menyerahkan ramuan.

**Buku Resep (tombol "Resep")**
- 12 kartu dalam 3 kolom: botol besar, nama, api, gambar bahan beserta namanya.
- Ramuan yang sedang dipesan disorot emas dan diberi label "Dipesan".
- Resep terkunci tampil sebagai "???" dengan level pembukanya.
- Game tetap berjalan saat buku terbuka (seperti sebelumnya).

**Kode:** `scenes/main.gd` (`show_book`, `_recipe_card`, `_pin`, `_refresh_pin`, `_build_pin`), teks Inggris di `data/text.gd`, uji baru di `tests/ui_smoke.gd`.

**Uji:** logika 282 lulus, uji layar dua bagian 0 gagal (termasuk buka, centang, tutup). FPS PC level ramai: Jernih 34, Mulus 57. Belum diuji di HP.

## Rangkuman kerja 2026-12-27 (bagian 7 sampai 10)

| Yang dikerjakan | Berkas utama |
| --- | --- |
| 11 model bahan fantasi | `blender/tiga_d/bahan3d.py` → `assets/bahan/` |
| Gerak dan partikel bahan, bahan terbang ke kuali | `scenes3d/hidup.gd`, `kilau.gdshader`, `panggung.gd` (`fly`, `splash`) |
| 49 ikon, botol, dan logo | `blender/tiga_d/ikon3d.py` → `assets/ikon/` |
| Batang indikator dan kapsul | `scenes3d/batang.gdshader` |
| Kartu resep cepat dan Buku Resep | `scenes/main.gd` |

**Cara uji ulang** (dari folder `potion-panic-`):
- Aturan: `godot --headless --path . -s tests/run_tests.gd`
- Layar: `godot --path . -s tests/ui_smoke.gd -- <folder_gambar> a` dan `b`
- FPS: `godot --path . -s tests/fps3d.gd`

**Catatan untuk sesi berikutnya**
- Semua bahan, ikon, dan pelanggan kini model Blender; toko, kuali, perabot, efek, dan bentuk tombol masih dibuat di `benda.gd`.
- FPS mode Jernih turun dari 35-37 ke 34 sejak bahan baru; ukur di HP sebelum menambah efek.
- Balon pesanan dan bentuk tombol belum dirancang ulang.

## Pembaruan 2026-12-27 (11): suara lebih fantasy

Permintaan pemilik: pastikan efek suara cocok, fantasy, dan bebas hak cipta.

- **12 efek diganti:** tombol dan kembali (kaca + kayu), jendela muncul (denting sihir), tidak bisa (dua ketukan kayu), matang, hampir gosong, ramuan diterima, salah, pelanggan marah, bintang, menang, dan kalah (rangkaian lonceng + sihir). Drum baja dan bunyi elektronik tidak dipakai lagi.
- Tidak ada unduhan baru; semua dari paket CC0 yang sudah ada. Resep olahan di `blender/suara/rakit_suara.py` (fungsi `chime`).
- **Lisensi:** semua sumber CC0, daftar di `assets/audio/LISENSI.md`.
- **Dengarkan semua:** `potion-panic-/build/cek_suara.mp3`, urutannya di `cek_suara.txt` (tidak disimpan di git).
- **Belum didengar telinga manusia** dan belum dicoba di HP. Musik tidak diganti.
- Uji: logika 282 lulus, uji layar 0 gagal.

### Riwayat commit 2026-12-27 (cabang `gaya-stylized-pelanggan-baru`, sudah di-push)

| Commit | Isi |
| --- | --- |
| `b938061` | Bahan, ikon, dan logo dari Blender; animasi dan VFX |
| `6224e7b` | Berkas otomatis Godot 4.8 |
| `4c63e4e` | Batang indikator dan kapsul baru |
| `732f2df` | Lihat resep saat bermain |
| `9f85852` | 12 efek suara lebih fantasy |
| `bf7728d` | Riwayat commit dan sisa pekerjaan suara |
| `48ca3dc` | Tutorial tiap level, musik baru, suara jeda |
| `80fbfa6` | Ringan di HP, ramuan sekali ketuk, uji ketukan |

Cabang `main` belum berisi perubahan ini.

## Pembaruan 2026-12-27 (12): suara tombol jeda

- Pemilik menilai suara tombol jeda berlebihan. Penyebab: denting sihir saat jendela muncul, ditambah bunyi tombolnya sendiri.
- Kini hanya satu ketukan kayu pendek dan pelan (`popup.ogg`, 0,12 dtk). Berlaku juga untuk jendela lain.
- Uji layar 0 gagal.
- Musik diganti, lihat bagian (13).

## Pembaruan 2026-12-27 (13): musik saat bermain

- Pemilik mengizinkan unduhan. Level 1-10 memakai "Hot Springs Town" (Kistol, 160 dtk), level 11-15 memakai "Medieval: The Old Tower Inn" (RandomMind, 50 dtk). Keduanya CC0.
- Sumber di `assets/audio/LISENSI.md`; diolah `blender/suara/rakit_suara.py` (-18 LUFS). Musik menu tetap.
- Belum didengar telinga manusia.

## Pembaruan 2026-12-27 (14): tutorial tiap level

Permintaan pemilik: level 1 diberi tutorial lengkap, dan hal baru dijelaskan di level tempat ia muncul.

- **Level 1:** 6 kartu pengenalan (pesanan, kesabaran, koin dan bintang, batas marah, waktu, rak dan kuali), langkah meracik dengan bingkai emas, lalu 4 kartu penutup (resep, kosongkan dan tong, jeda).
- **Level lain:** 2 (gosong), 3 (antrean, resep), 4 (api, talenan), 6 (naga, kekacauan), 7 (bajak laut), 8 (tiga bahan, 4 antrean), 9 (robot), 11 (penyihir, hantu), 12 (putri), 13 dan 14 (resep baru). Level 5, 10, 15 tanpa kartu.
- Waktu berhenti selama kartu terbuka; ada tombol Lewati. Pelajaran level tidak muncul lagi setelah level itu dimenangkan.
- Kode: `LESSONS` dan `_coach*` di `scenes/main.gd`, teks Inggris di `data/text.gd`.
- **Menambah hal baru di level:** tambahkan barisnya di `LESSONS`.
- Uji: logika 282 lulus, uji layar 0 gagal, FPS PC: Jernih 33, Mulus 57. Belum diuji di HP.

## Pembaruan 2026-12-27 (15): ramuan matang langsung diserahkan

- Permintaan pemilik: cukup ketuk pelanggan, tanpa memindahkan ramuan ke tangan dulu.
- Tangan kosong + kuali matang berisi pesanannya: pelanggan diketuk, ramuan diambil dan dibayar sekaligus. Mengetuk kuali untuk membotolkan tetap bisa.
- Kalau belum ada yang cocok, ketukan pelanggan tetap menampilkan resep.
- Tutorial level 1 mengajarkan cara baru ini.

## Pembaruan 2026-12-27 (16): dipasang dan diringankan di HP (Galaxy A53)

**Ukuran FPS level paling ramai (level 12, 3 kuali), vsync dimatikan**

| Setelan | FPS |
| --- | --- |
| Sebelum, gambar Jernih | 33-38 |
| Sebelum, gambar Mulus | 41-53 |
| Shader tanpa pola serat, tanpa penghalus | 61 |
| Warna dihitung per titik model, penghalus 2x | **76** |
| Warna dihitung per titik model, tanpa penghalus | 85 |

- **Dipakai:** khusus HP, `karakter.gdshader` menghitung warna per titik model (`#define HEMAT`, dipasang `_lighten()` di `panggung.gd`) dan model kecil memakai tingkat detail lebih ringan. Penghalus tepi tetap menyala; PC tidak berubah.
- **Yang berubah di mata:** serat kayu hilang dan kilap sedikit lebih rata.
- Game asli di HP: stabil 60 FPS (batas) di menu dan level 1.
- **Ketukan:** jari kedua dulu tidak terbaca; kini jari kedua juga menekan tombol (`_input`, `button_at`). Uji baru `tests/ui_tap.gd` memeriksa semua tombol pada layar 20:9, 0 gagal.
- Dicoba di HP: MAIN, level, Buka Toko, Lewati, bahan, ADUK, pelanggan, Resep, tutup, Jeda.
- APK 94 MB (model 3D 42 MB, mesin untuk 32-bit dan 64-bit 49 MB). `print_fps` dimatikan.
- `build/` tidak ikut diekspor.

**Cara membuat APK:** setelah ekspor, Godot mematikan `adb`; jalankan `adb start-server` lalu `adb wait-for-device` sebelum `adb install -r`.

## Pembaruan 2026-12-27 (17): tampilan terasa kecil di HP

- Keluhan pemilik: tampilan game terlalu kecil di HP, minta seperti semula.
- Dibandingkan dengan versi pertama: kamera dan kanvas sama; yang mengecil pelanggan (5,15 pernah diturunkan ke 4,6). Dikembalikan ke 5,15; gelembung tidak menutupi topi.
- Pencegahan: area aman yang tidak masuk akal (mis. posisi tegak) diabaikan, dan ukuran dihitung ulang saat game dibuka lagi (`_center` di `main.gd`). Penyebab ini belum pernah terbukti di HP.
- Tombol medali tidak diubah (memang lebih kecil dari tombol kotak lama).

## Pembaruan 2026-12-27 (18): tombol dan tulisan dibesarkan

- Permintaan pemilik: tombol dan tulisan lebih besar di HP.
- Tulisan +15% (`BIG_TEXT` di `panggung.gd`); tetap mengecil sendiri kalau tidak muat.
- Tombol medali +13% (`_medal` di `main.gd`). Di layar main, kuali, talenan, dan baris tombol digeser agar tidak bertumpuk.
- Diperbaiki setelahnya: papan kalimat di bawah judul diperlebar (teks Inggris turun dua baris), dan nama bahan di buku resep dirapikan.
- Diperiksa lewat tangkapan layar 20:9 di PC (Indonesia dan Inggris); uji ketukan, uji layar, dan uji aturan 0 gagal. Terpasang di A53.

## Pembaruan 2026-12-27 (19): celah kiri dan kanan di HP

- Keluhan pemilik: ada celah di kiri dan kanan layar HP.
- Sebab: ruangan 3D dan meja layan lebih sempit daripada layar 20:9.
- Perbaikan (`panggung.gd`): dinding dan lantai disambung di kedua sisi, meja layan dilebarkan 1,4x; gelap di pinggir layar dikurangi (`tirai.gdshader`).
- Layar main (`_spread_to_edges`, `_shelf_pos`): rak bahan menempel ke tepi kiri, kolom tombol kanan dan indikator atas ke tepi masing-masing. Layar 16:9 tidak berubah.
- Dicek di A53 (judul dan level 1); uji ketukan, layar, dan aturan 0 gagal.

## Pembaruan 2026-12-27 (20): tombol Kosongkan

- Keluhan pemilik: Kosongkan tidak berfungsi setelah diaduk.
- Sebab: kuali hanya bisa dikosongkan sebelum diaduk.
- Sekarang isi kuali bisa dibuang saat diisi, merebus, atau matang. Kuali gosong tetap dilap; kuali terbakar tetap dipadamkan.
- Kalau kuali lebih dari satu: ketuk kuali yang merebus untuk memilihnya. Kalau kuali terpilih kosong, racikan salah di kuali lain yang dibuang.
- Uji aturan 287 lulus; dicoba di A53.

## Pembaruan 2026-12-27 (21): meja kerja, sudut lebih dekat, antrean, kuali tambahan

**Tata letak layar main**
- Bahan dan talenan di atas meja kerja 3D (`worktable` di `benda.gd`, `table()` di `panggung.gd`); kuali berderet di sebelahnya, kolom tombol menempel di dekatnya.
- Indikator atas dan rak tidak lagi disebar ke tepi (permintaan: jangan terlalu lebar).
- Sudut pandang lebih dekat (`FOV` 31, dulu 35); pelanggan, kotak bahan, dan kuali lebih besar; botol pajangan di meja layan.

**Antrean**
- Jarak kedatangan berkurang 1% tiap level; tempat antre 2 (L1), 3 (L2-5), 4 (L6 ke atas).
- Barisan yang menunggu terlihat di belakang (paling banyak 5, hanya pajangan).
- Uji: bot lulus semua level tanpa upgrade; pemain sedang lulus L1-5.

**Kuali tambahan**
- Cacat: sesudah diaduk, bahan berikutnya masih diarahkan ke kuali yang merebus dan ditolak.
- Sekarang pindah sendiri ke kuali yang bisa diisi; ADUK mengenai kuali yang berisi.

**Ukuran di A53:** level 12, antrean penuh, 3 kuali: 95 FPS (Jernih), 101 (Mulus). Uji aturan 294 lulus.

## Pembaruan 2026-12-27 (22): layar main diperbesar (zoom)

Permintaan: kiri-kanan di HP kosong, tampilan diperbesar; meja jangan terpotong di kiri.

- Layar main diperbesar 1,17x di layar lebar (`PLAY_ZOOM` di `main.gd`); kamera ikut mendekat lewat `set_view_zoom` di `panggung.gd`. Di layar 16:9 tetap 1x.
- Karena atas-bawah rancangan jadi terpotong, indikator atas mengikuti `_edge()` dan baris bawah, meja, serta kuali dinaikkan.
- Jendela (jeda, buku resep, bengkel) dikecilkan balik supaya tetap utuh.
- Meja digeser ke dalam sehingga ada jarak di tepi kiri.
- Uji aturan 294 lulus; uji tombol dan uji layar tanpa gagal; dicek di A53.

## Pembaruan 2026-12-27 (23): kuali tidak tertutup tombol, ketukan lebih mudah

- Kuali dinaikkan dan diberi jarak lebih lebar (154 per kuali); ADUK, Kosongkan, dan Api berada di baris sendiri di bawahnya.
- Kotak bahan lebih besar (112x118, dulu 106x106) dan dua barisnya lebih renggang; meja mengikuti, tetap ada jarak di kiri.
- Petunjuk dan kartu resep pindah ke atas meja layan supaya tidak menutupi bahan; sorotan tutorial mengikuti posisi baru.
- Uji tombol dan uji layar tanpa gagal; dipasang di A53.

## Pembaruan 2026-12-27 (24): layar persiapan level dihias ulang

- Tiap ramuan jadi kartu besar (`_order_card` di `main.gd`): botol, nama, jumlah pesanan, bahan beserta namanya, dan api; ramuan baru diberi tanda "Baru!".
- Waktu level di pojok kanan atas; pengumuman diapit bintang; target bintang dan koin lebih besar.
- Kartu membesar kalau resepnya sedikit (1-3).
- Uji aturan 294 lulus, uji tombol dan layar tanpa gagal, dicek di A53.

## Pembaruan 2026-12-27 (25): perbaikan barisan antre

- Cacat: orang di barisan belakang muncul sejak detik pertama level dan diam saja.
- Sekarang barisan kosong di awal, baru datang satu per satu (sambil berjalan) kalau meja layan penuh, dan berkurang saat yang terdepan maju (`_refresh_line` di `main.gd`).
- Di layar yang agak sempit, zoom dikurangi supaya tulisan "Tangan kosong" tidak terpotong.
- Uji aturan 294 lulus, uji tombol dan layar tanpa gagal.

## Pembaruan 2026-12-27 (26): kartu resep bisa ditutup dengan ketukan

- Ketuk bagian layar yang kosong untuk menutup kartu resep; tombol silang tetap ada.
- Ketukan pada bahan, kuali, dan tombol tidak menutupnya, supaya centang bahan tetap bisa dilihat sambil memasak.
- Diperbaiki galat di belakang layar saat kartu resep tampil di level 1-3 (tanpa keterangan api).
- Uji aturan 294 lulus, uji tombol dan layar tanpa gagal; dipasang di A53.

## Pembaruan 2026-12-28 (27): tutorial terpandu yang wajib diikuti

**Kapan muncul:** level yang membawa hal baru (1-4, 6-9, 11-14), selama level itu belum dimenangkan. Level 5, 10, 15 tanpa tutorial.

**Bentuknya**
- Layar digelapkan, sasaran disorot dan dibingkai, jari penunjuk mengetuk-ngetuk, kalimat petunjuk untuk tiap ketukan.
- Hanya tombol yang ditunjuk yang diterima (jeda tetap bisa). Waktu dan kesabaran berhenti; tidak ada tombol Lewati.
- Pelanggan pertama memesan ramuan baru, lalu pemain memasaknya sampai terjual.
- Latihan tambahan: L1 salah bahan lalu Kosongkan; L2 kuali gosong lalu dibersihkan; L6 asap diusir dengan sapu.

**Berkas:** `logic/guide.gd` (tahap dan sasaran), tampilan di `scenes/main.gd` (`_spot`, `_point`, `_step_text`), jari 3D `hand_guide` di `benda.gd`.

**Uji:** 366 uji aturan lulus (tiap tutorial dimainkan sampai tamat); uji layar menyelesaikan 11 tutorial lewat tombol; dipasang di A53.

## Pembaruan 2026-12-28 (28): tangan petunjuk baru dan tombol Ulang tutorial

- Jari penunjuk tutorial dimodelkan ulang di Blender (`ico_hand` di `ikon3d.py`): telunjuk beruas dan berkuku, ibu jari, tiga jari menekuk, manset dan lengan jubah ungu bergelang emas. Model lama di `benda.gd` dibuang.
- Pengaturan punya tombol **Ulang tutorial**: semua tutorial muncul lagi (mulai Level 1) tanpa menghapus progres. Disimpan di `replay` pada file simpan; level hilang dari daftar setelah tutorialnya tamat.

**Uji:** 368 uji aturan lulus, uji layar lulus, dipasang di A53.

## Pembaruan 2026-12-28 (29): petunjuk tutorial jelas dan beralasan

- Tiap ketukan punya kartu krem besar: **apa** yang diketuk (judul) dan **kenapa** (penjelasan), ID dan EN.
- Bingkai kotak kuning diganti **cincin hijau berdenyut**, **panah besar** (`ico_ring`, `ico_arrow_down/up` di `ikon3d.py`), label "KETUK DI SINI", dan tangan.
- Perbaikan: tulisan petunjuk tertutup lapisan gelap. Penyebabnya meta `front` dipasang setelah model 3D dibuat; sekarang dipasang di wadah (`_layer`) sebelum isinya.
- Kartu penjelasan diperbesar, sasarannya ditunjuk cincin dan panah.

**Uji:** 368 uji aturan dan uji layar lulus; kartu dan langkah "ketuk Mint" dilihat di A53.

## Pembaruan 2026-12-28 (30): keseimbangan pelanggan dan waktu meracik

Pemilik: kesabaran mepet, dan di awal pelanggan datang terlalu cepat padahal kuali cuma satu. Simulasi membenarkan: pemain 1,8 dtk per ketukan gagal di L5, L11, L12, L14, L15.

| Hal | Lama | Baru |
|---|---|---|
| Sabar dasar Bab 1/2/3 | 32 / 40 / 44 dtk | 52 / 58 / 62 dtk |
| Jeda datang | 13-18 dtk, makin rapat per level | 18-25 dtk, tidak lebih pendek dari lama meracik |
| Slot pelanggan | L1: 2, L2-5: 3, L6+: 4 | L1-3: 2, L4-8: 3, L9+: 4 |
| Ramuan matang sebelum gosong | 8 dtk | 12 dtk |
| Target bintang | Bab 1 80/115/140%, lainnya 70/100/125% | Bab 1 75/115/142%, Bab 2 75/115/140%, Bab 3 70/110/138% |
| Durasi level | tetap | jeda x jumlah pesanan + cadangan |

Hasil simulasi tanpa upgrade: pemain 1,8 dtk dapat bintang 2-3 di semua level; pemula 2,6 dtk lulus semua level. Keputusan 2026-12-26 "Bab 1 diperketat" digantikan. Alat: `tests/tune.gd`. Uji aturan 412 lulus, uji layar lulus. **Belum dicoba pemain sungguhan.**

## Pembaruan 2026-12-28 (31): tutorial toko wajib dan antrean lebih ramai

**Tutorial Bengkel** muncul kalau pemain sudah sampai Level 3 dan belum punya kuali tambahan (`shop_due()` di `main.gd`):
1. Di peta hanya tombol Bengkel yang bisa diketuk.
2. Di Bengkel hanya Kuali Tambahan (250 koin). Kalau koin kurang, toko menambah selisihnya.
3. Di jendela konfirmasi hanya "Beli"; tombol kembali HP tidak membatalkan.
4. Setelah terbeli: penjelasan, lalu ketuk panah kembali ke peta.

Level 3 ke atas tidak bisa dibuka sebelum membeli. Pemain lama yang belum punya kuali tambahan juga diarahkan.

**Antrean setelah punya kuali tambahan:** jeda datang x0,8 (dua tambahan x0,72), minimal 3 tempat antre, pelanggan kedua menyusul 5 detik setelah yang pertama (`RUSH`, `SECOND_AFTER` di `level_model.gd`).

**Uji:** pemain otomatis kini memakai semua kuali; dari Level 3 simulasi memakai dua kuali. Pemain 1,8 dtk bintang 2-3, pemula 2,6 dtk lulus semua. 414 uji aturan, `tests/ui_shop.gd` (10 cek), uji layar, semua lulus.

## Pembaruan 2026-12-28 (32): pelanggan didesain ulang, wajah realis dan berbeda-beda

**Permintaan pemilik:** semua karakter lebih realis, bentuk wajah tidak sama, bagus dan profesional, dikerjakan di Blender.

**Sebelumnya:** 10 pelanggan memakai kepala bulat, mata besar, dan hidung yang sama.

**Sekarang** (`blender/tiga_d/pelanggan3d.py`):
- Kepala dibentuk dari parameter `WAJAH`; tiap pelanggan menimpa yang membedakannya lewat `spec(...)` di fungsinya (rahang, dagu, tulang pipi, pipi cekung, tonjolan alis, hidung, mata, bibir, telinga, keriput, janggut tipis, bekas luka).
- Hidung dan telinga sungguhan, dilebur ke kepala (voxel remesh 0,0125, sekitar 17.000 sisi).
- Mata lebih kecil: lekuk mata, kelopak atas (bergerak), kelopak bawah, garis lipatan, iris bercorak.
- Bibir atas dan bawah bervolume; ekspresi diam, senang (gigi, lidah), marah.
- Alis mengikuti tulang alis, dengan helai halus (robot dan naga tanpa helai).
- Rambut diberi alur helai (`strands`).
- Robot: pelat hidung, sambungan, baut, kisi dagu.
- Proporsi: badan berpinggang dan lebih panjang, leher terlihat, kepala `HEAD_K = 0.93`, poros `NECK_UP` z = 2.27, badan atas x1,12 (`shape_body`, `shape_head`).
- Kulit di `karakter.gdshader`: terang-gelap bertahap dan cahaya tepi lebih lembut.
- `aktor.gd`: sudut kelopak terbuka -0,66 (dulu -0,82), gerak alis dikecilkan.

| Pelanggan | Ciri wajah |
|---|---|
| Petani | wajah hati, pipi penuh, hidung pendek, bintik |
| Ksatria | rahang persegi, dagu kuat, hidung lurus, alis tebal |
| Penyihir | panjang tirus, tulang pipi tinggi, hidung bengkok tipis, mata naik |
| Goblin | kepala lebar, hidung panjang berkutil, mulut lebar, dagu lancip |
| Nenek | bulat bergelambir, hidung besar, mata turun, keriput |
| Naga | moncong, sisik, mata celah |
| Bajak laut | lebar, hidung besar, alis lebat, bekas luka, janggut |
| Robot | rahang kotak, pelat dan baut logam |
| Hantu | halus, mata besar, hidung kecil |
| Putri | oval halus, hidung kecil, bibir penuh |

**Ukuran di dalam toko** (`main.gd`, `start_level`): argumen terakhir `_image` adalah satuan model per tinggi kotak, jadi **lebih kecil = lebih besar**. Pelanggan depan: `Rect2(22, 124, 200, 320)`, 4,5. Barisan belakang: `Rect2(x - 75, 178, 150, 240)`, 4,3. Balon pesanan naik ke `top + 40`.

**Sudah diuji:** 414 uji aturan lulus, `ui_tap` 0 gagal. `ui_shop` 0 gagal (dijalankan sebelum posisi pelanggan diubah).

**Belum diuji (dihentikan atas permintaan pemilik):**
1. `ui_smoke` bagian a dan b belum selesai.
2. `ui_shop` belum diulang setelah posisi pelanggan berubah.
3. Posisi terakhir barisan belakang belum dilihat gambarnya.
4. Belum dipasang ke HP; kelancaran dengan model baru (sekitar 33.000 sampai 75.000 titik per pelanggan) belum diukur.
5. Topi tinggi masih sebagian tertutup balon pesanan.

## Pembaruan 2026-12-28 (33) — Sepuluh model pelanggan baru di Blender

**Titik berhenti atas permintaan pemilik.** Simpan progres, commit dan push ke `gaya-stylized-pelanggan-baru`. Lanjutkan besok, 29 Desember 2026. Bentuk dan hasil akhir belum disetujui.

**Arahan terbaru pemilik** menggantikan pendekatan pada pembaruan 32. Buat model baru dari nol dengan wajah berbeda, lebih realistis, detail dan akurat. Pertahankan identitas di [[12 Pelanggan]] dan sambungan animasi Godot. Bentuk lama dari commit `7511003` hanya riwayat. Model manusia dibuat dari pinggul ke atas untuk penempatan di balik meja. Arah visual saat ini fantasi semi-realistis.

![[pelanggan_33_diam.png]]

### Isi berkas dan cara kerja

- Buka `blender/tiga_d/Pelanggan.blend` di Blender 4.5.10. Satu koleksi per ID, nama objek berawalan ID. Kamera Jajaran, material Pigmen, tata cahaya dan tiga bentuk mulut tersedia. Mulut senang dan marah disembunyikan saat diam.
- `blender/tiga_d/pelanggan3d.py` merakit dan mengekspor. `pahat.py` berisi alat geometri dasar dan pewarnaan yang dipakai bersama. `galeri.py` menyusun studio Blender. Perintah ada di [[19 Serah Terima untuk Model AI]] bagian 6b. Perubahan manual di .blend tidak otomatis masuk ke skrip. Simpan salinan sebelum membangun ulang.
- `wajah.py` mengatur penampang tengkorak, profil dagu, pipi dan rongga mata, hidung yang menyatu dengan wajah, warna kulit, telinga, iris, garis kelopak, alis dan bibir. Ubah parameter tiap tokoh di `STUDY`. Di `atelier.py` ada rambut, penutup kepala, perhiasan dan Hantu. Di `busana.py` ada tujuh pola badan, lengan, tangan lima jari, pakaian dan aksesori.
- `naga.py` dan `automaton.py` membangun Naga dan Robot terpisah. Keduanya punya kepala, badan dan anggota gerak sendiri.
- Sepuluh GLB di `potion-panic-/assets/pelanggan/`. Setiap pelanggan punya 13 objek gerak. `scenes3d/aktor.gd` menjalankan bentuk kedip untuk delapan wajah organik serta rotasi kelopak untuk Naga dan Robot. `scenes3d/pelanggan.gd` membersihkan pemilik node sebelum memindahkan badan dari hasil impor. Tidak ada perubahan aturan permainan.

### Desain dan jumlah titik per model di Blender

| ID | Profil dan ciri utama | Titik |
|---|---|---:|
| farmer | Petani dewasa, wajah lebar berbintik, hidung pendek, kumis, topi jerami dengan gandum, celemek hijau | 76.793 |
| knight | Rahang persegi, dagu maju, alis rendah, helm baja berjambul merah dan zirah berlapis | 75.058 |
| witch | Wajah panjang tirus, pangkal hidung tinggi, mata naik, rambut perak, topi bengkok dan jubah ungu | 87.405 |
| goblin | Pipi tinggi, telinga meruncing, hidung miring, dua taring, rambut diikat dan selempang botol | 74.752 |
| granny | Pipi berisi, mata turun, keriput, sanggul, kacamata bulat, syal hijau dan bros bunga | 67.380 |
| dragon | Naga giok duduk, rahang bertaring, sisik, tanduk, pupil vertikal, cakar, sayap terlipat dan ekor melingkar | 47.553 |
| pirate | Hidung bengkok, bekas luka, penutup mata, kumis dan janggut, topi tiga sudut, mantel dan beo | 90.011 |
| robot | Badan mesin kuningan berpatina, lensa, panel ekspresi, manometer dan jari mekanis | 23.773 |
| ghost | Dagu kecil, mata besar turun, tudung biru pucat, cahaya di antara tangan dan ekor kain melayang | 59.176 |
| princess | Wajah oval, bibir penuh, rambut gelap bergelombang, tiara bulan sabit dan gaun perak biru | 92.389 |

### Yang sudah dilihat

- Blender Cycles menampilkan kedelapan wajah dasar, dua kelompok kostum dan karakter, serta tampak dekat Naga dan Robot. Ekspor sepuluh GLB dan impor Godot 4.8 berhasil. Saat impor headless ada pesan akses penyimpanan sertifikat sistem. Semua aset berhasil dimuat oleh pengujian visual lokal.
- `tests/jajaran.gd` menghasilkan gambar diam, senang dan marah. Rata-rata 71.453 titik per model yang dibaca Godot, waktu membuat jajaran 351 ms pada satu percobaan PC. Angka ini bukan pengukuran FPS.
- `tests/shot_pelanggan.gd` menghasilkan dua tampilan toko, keduanya sudah dilihat. Gambar kedua memperlihatkan petunjuk Hantu. Balon pesanan memotong bagian atas kepala, terutama hiasan tinggi.

[[pelanggan_33_senang.png|Ekspresi senang]] · [[pelanggan_33_marah.png|Ekspresi marah]] · [[pelanggan_33_toko_a.png|Toko A]] · [[pelanggan_33_toko_b.png|Toko B]]

### Lanjutkan dari sini besok

1. Perbaiki rambut perak yang menembus tepi topi Penyihir. Cek rambut dan mahkota topi Petani dari atas saat marah. Periksa sambungan rambut, tudung Hantu dan ikatan Goblin dari samping.
2. Periksa lebar ayunan lengan saat senang. Pada gambar jajaran, tangan karakter yang bersebelahan bertumpuk. Cek beo Bajak Laut dan bahu Ksatria saat gerakan penuh. Periksa juga ekspresi dekat saat berkedip.
3. Atur posisi balon pesanan terhadap topi dan mahkota di toko tanpa mengganggu tombol. Ulangi `jajaran.gd` dan `shot_pelanggan.gd`. Tinjau kemiripan anatomi dan siluet bersama pemilik sebelum menganggap desain final.
4. Ulangi `run_tests`, `ui_tap`, `ui_shop`, `ui_smoke` a dan b. Belum ada hasil rangkaian ini untuk model pembaruan 33. Ukur kinerja antrean penuh, terutama Putri dan Bajak Laut. Belum membuat APK atau memasang versi ini ke A53.

## Pembaruan 2026-12-30 (34) — Penyempurnaan karakter dan uji toko

Melanjutkan sepuluh model baru dari commit `1a66d6d` di cabang `gaya-stylized-pelanggan-baru`. Pemilik meminta pekerjaan diteruskan sampai tuntas. Seluruh karakter sudah terpasang di permainan dan diperiksa di PC. Desain memakai gaya fantasi semi-realistis. Karakter manusia dimodelkan dari pinggul ke atas sesuai bingkai kamera di balik meja.

![[pelanggan_34_galeri.png]]

### Blender 4.5.10

- File kerja `blender/tiga_d/Pelanggan.blend` dibuka ulang dan diperiksa. Ada 10 koleksi karakter dengan 13 mesh per karakter, 16 objek dengan bentuk kedip, satu kamera Jajaran dan 10 kamera di koleksi Kamera Potret. Gambar di atas dirender dengan Cycles. Cara memilih kamera dan membangun ulang ada di [[19 Serah Terima untuk Model AI#6b. Pelanggan (karakter)]].
- Di `atelier.py`, rambut perak Penyihir dan rambut Petani mengikuti ruang di bawah topi. Kumis Petani mengikuti bibir dan pipi. Pangkal ikatan rambut Goblin dan poni di bawah tudung Hantu dirapikan. Sambungan rambut dan penutup kepala diperiksa dari beberapa sudut.
- Di `wajah.py`, kontur otot leher menyatu dengan permukaan kulit. Kelopak atas dan bawah menutup di depan kornea tanpa memipihkan iris dan pantulan. Naga dan Robot tetap memakai kelopak mekanis yang berputar. Jumlah titik di bagian mata dikurangi.
- Kesepuluh GLB diekspor ulang ke folder sementara lalu dicocokkan dengan `potion-panic-/assets/pelanggan/`. Naga sama persis dengan versi 33 sehingga Git hanya mencatat sembilan GLB yang berubah.

| Karakter | Titik di Blender | Karakter | Titik di Blender |
|---|---:|---|---:|
| Petani | 73.867 | Naga | 47.553 |
| Ksatria | 71.488 | Bajak Laut | 86.445 |
| Penyihir | 83.843 | Robot | 23.773 |
| Goblin | 72.117 | Hantu | 55.177 |
| Nenek | 63.822 | Putri | 88.803 |

### Gerak dan tampilan di Godot 4.8

- Setiap ID punya sudut bahu dan siku sendiri saat senang dan marah di `scenes3d/aktor.gd`. Tangan bergerak di depan dada. Bahu yang menopang beo Bajak Laut tetap rendah. Ayunan saat senang tidak lagi masuk ke karakter sebelah pada gambar jajaran.
- Di `scenes/main.gd`, posisi saat pelanggan datang mengikuti tinggi awal setiap gambar. Sebelumnya pembaruan posisi mengganti tinggi itu dengan angka tetap. Ukuran pelanggan kini mengikuti ruang yang tersisa antara ekor balon dan meja. Area ketuk mencakup balon. Posisi topi, tiara, antena dan jambul helm diperiksa pada 1280×720 dan 1600×720.
- Di `scenes3d/panggung.gd`, tinggi meja layan dan pajangan botol diselaraskan. Di menu judul Penyihir dan Goblin berdiri terpisah di belakang meja ramuan agar lengan tidak bertumpuk dan batas bawah badan tertutup.
- Aturan resep, skor, harga dan waktu level tidak diubah.

[[pelanggan_34_senang.png|Senang]] · [[pelanggan_34_marah.png|Marah]] · [[pelanggan_34_kedip.png|Kedip]] · [[pelanggan_34_judul.png|Menu judul]]

![[pelanggan_34_toko.png]]

### Hasil uji dan batas pengukuran

| Pemeriksaan | Hasil |
|---|---|
| `jajaran.gd` | 10 karakter pada kondisi diam, senang, marah dan berkedip. Periksa mulut aktif tiap kondisi dan lihat hasil render. Rata-rata 68.713 titik per model terbaca di Godot, sebelumnya 71.453. Satu kali pembuatan jajaran memakan 370 ms. |
| `shot_pelanggan.gd` | Tiga susunan pelanggan pada tiap lebar layar, termasuk Petani dan Penyihir berdampingan. |
| `run_tests.gd` | 414 lulus, 0 gagal. |
| `ui_tap.gd`, `ui_shop.gd`, `ui_smoke.gd` A dan B | 0 gagal pada uji ketukan, tutorial Bengkel, navigasi dan tutorial level. Tes tangkapan toko dan navigasi kini melepas adegan sebelum keluar. |
| `fps3d.gd` dengan `penuh hemat` | PC Intel HD 530 melalui ANGLE, 1600×720, level 12 dengan tiga kuali, empat pelanggan aktif dan lima menunggu. Pengukuran 4 detik per mode dengan VSync mati menghasilkan 20 FPS pada MSAA 4× dan 26 FPS tanpa MSAA. |

Uji antarmuka memakai langkah waktu tetap untuk mempercepat pemeriksaan. Uji FPS memakai waktu nyata. Angka PC dengan setelan grafis HP belum mewakili kecepatan pada Galaxy A53.

### APK uji dan langkah berikutnya

- Ekspor Android lokal di `build/PotionPanic-Pelanggan.apk`. Verifikasi `apksigner` lulus untuk skema v2 dan v3. Isi paket memuat sepuluh model hasil impor. APK menggunakan kunci debug Godot untuk pengujian. APK dan kunci tidak masuk repositori.
- Galaxy A53 tidak muncul di daftar ADB. Belum ada pemasangan atau pengukuran versi ini di HP. Saat perangkat tersedia, uji antrean penuh dengan pengaturan Jernih dan Mulus, tampilan bahasa Inggris, area dekat poni dan tutorial. Jangan hapus progres pemain.
- Minta penilaian pemilik atas bentuk wajah dan siluet menggunakan galeri dan gambar toko di atas. Cabang utama tetap terpisah sampai pemilik memutuskan penggabungan.

## Pembaruan 2026-12-30 (35): tutorial dirapikan, pelanggan diringankan, bug permainan

Permintaan pemilik: tutorial lebih rapi dan profesional, model pelanggan tidak berat, permainan tanpa bug.

![[tutorial_35_hp.png]]

### Tutorial
- Semua langkah (kartu penjelasan, ketukan terpandu, tutorial Bengkel) memakai satu bentuk kartu: judul, alasan, dan tanda kemajuan. Tahapnya Pesanan, Bahan, Aduk, Tunggu, Sajikan.
- Sasaran disorot lubang terang bergaris hijau di lapisan gelap (`scenes3d/sorot.gdshader`, sampai 4 lubang), ditambah panah, label "KETUK DI SINI" dan tangan. Kartu pindah ke atas atau bawah supaya tidak menutupi sasaran.
- Di jendela beli hanya ada garis hijau dan tangan, supaya harga tetap terbaca. Label tidak lagi keluar dari tepi layar 16:9.
- Level 3 mendapat kartu "Dua kuali" kalau pemain punya kuali kedua.

### Pelanggan lebih ringan
![[pelanggan_35_ringan.png]]
- `lighten()` di `pelanggan3d.py` mengurangi titik tiap bagian menurut ukurannya. Rata-rata di game: 68.713 → 30.123 titik.
- Penyebab lambat yang utama ternyata kelopak mata: bentuk kedip dihitung ulang tiap bingkai. Sekarang hanya saat nilainya berubah (`aktor.gd`). Lapisan 2D yang tidak terlihat juga dimatikan (`panggung.gd`).

| Ukuran | Sebelum | Sesudah |
|---|---:|---:|
| PC, antrean penuh, MSAA 4× | 20 FPS | 56-60 FPS |
| PC, antrean penuh, tanpa MSAA | 28 FPS | 80 FPS |
| APK | 107,7 MB | 85,3 MB |

Di Galaxy A53, tutorial Level 2 (satu pelanggan) berjalan 60 FPS tanpa bingkai terlambat. **Level 12 dengan antrean penuh belum diukur di HP** karena progres di HP baru sampai Level 2.

`blender/tiga_d/Pelanggan.blend` masih versi detail penuh dan belum dibangun ulang; GLB di game sudah versi ringan.

### Bug permainan yang diperbaiki
1. ADUK ditolak kalau kuali terpilih terbakar, padahal kuali lain siap diaduk.
2. Talenan diam saja saat kuali penuh; sekarang memberi tanda ditolak dan potongan menunggu.
3. Potongan tulang tidak terlihat terbang ke kuali setelah cincangan terakhir, atau menuju kuali yang salah.
4. Kartu resep tetap terbuka saat pelanggannya sudah pergi.
5. Sisa tutorial terbawa ke layar lain setelah keluar dari level.
6. Keterangan Kuali Tambahan di Bengkel menimpa titik tingkat.
7. Kotak petunjuk menutupi pelanggan dan kartu resep. Kotaknya dikecilkan, dan pesanan hantu kini bertuliskan "??? Ketuk!".

### Uji
- `run_tests.gd` 419 lulus (5 baru), `ui_smoke` a dan b, `ui_shop`, `ui_tap`: 0 gagal. Semuanya diulang pada kode akhir.
- Uji baru `tests/acak.gd`: menekan tombol acak di semua 15 level (termasuk jeda, keluar, mengulang), lalu memastikan level bisa diselesaikan. 0 pelanggaran aturan.

## Pembaruan 2026-12-30 (36): ulah Penyihir, Naga, dan Hantu, serta tutorial pertemuan pertama

Permintaan pemilik: ulah Penyihir dan Naga pasti terjadi setiap mereka datang dan dijelaskan saat pertama bertemu; Hantu lebih sulit; rak kembali normal setelah Penyihir dilayani.

![[temu_36_penyihir.png]]
![[temu_36_naga.png]]

### Aturan baru
- **Penyihir** (mulai Level 3, sebelumnya hanya Level 11 ke atas): setiap datang mengacak semua bahan yang terbuka; tidak ada yang tetap di tempatnya. Rak pulih setelah dia dilayani atau pergi marah. Kalau ada dua Penyihir, rak pulih setelah yang terakhir selesai.
- **Naga** (mulai Level 6): setiap datang langsung bersin dan membakar satu kuali, dulu hanya saat sabarnya tinggal setengah. Kuali menganggur didahulukan; kalau semua sibuk, yang memasak pun kena, tetapi masakannya berhenti dan lanjut setelah api padam.
- **Hantu** (mulai Level 11): pesanan hilang lagi setelah 5 detik (`PEEK_TIME`). Setiap mengintip ulang mengurangi sabar 3 detik (`PEEK_COST`). Kartu resep dan sorotan Buku Resep Pintar ikut hilang. Ramuan yang benar tetap bisa diserahkan tanpa mengintip lagi.

### Tutorial pertemuan pertama
- Muncul saat pelanggan itu pertama kali tiba, di level mana pun, jadi pemain lama juga mendapatkannya. Waktu, kesabaran, dan kedatangan berhenti.
- Isinya: siapa dia dan ulahnya, cara mengatasinya, latihan wajib (Penyihir: meracik pesanannya; Naga: memadamkan api; Hantu: mengintip pesanan), lalu penutup untuk Penyihir dan Naga.
- Yang sudah dikenal disimpan di `save.met`. **Ulang tutorial** menghapusnya, jadi perkenalan muncul lagi.
- Kode: `MEET` dan `for_customer`/`introduce` di `logic/guide.gd`; `_meet_check`, `_meet_pages`, `MEET_DONE` di `scenes/main.gd`.

### Uji
- `run_tests.gd` 482 lulus, `ui_smoke` a dan b, `ui_shop`, `ui_tap`, `acak.gd` (3 benih), dan uji baru `ui_temu.gd` (1600×720 Indonesia, 1280×720 Inggris): 0 gagal.
- Simulasi `tune.gd`: pemain dengan 1,8 detik per ketukan lulus semua level dengan minimal 2 bintang; 2,6 detik per ketukan tetap lulus semua. **Simulasi tidak menghitung waktu mencari bahan di rak teracak atau mengingat pesanan Hantu**, jadi kesulitannya perlu dicoba pemain sungguhan.
- Terpasang dan terbuka normal di Galaxy A53. Ulah dan tutorial barunya belum dilihat di HP karena progres di sana baru sampai Level 2.

## Belum selesai
- [ ] Pemilik mendengarkan `cek_suara.mp3` dan menyebut suara yang kurang pas.
- [ ] Sebelum rilis, buka tautan di `assets/audio/LISENSI.md` di browser untuk memastikan masih CC0.
- [ ] Pemilik menilai tampilan, suara, kesulitan.
- [ ] Setel ulang kesulitan: pemain lambat (2,5 detik per ketukan) gagal di level 4-5 dan banyak di 7-15 menurut simulasi.
- [ ] Coba di HP kelas bawah.
- [ ] Hadiah bab: latar kayu dan potret topi penyihir.
- [ ] Keystore rilis sendiri, APK/AAB rilis, halaman toko.

## Cara membangun
- Godot 4.8 dengan templat ekspor 4.8; preset "Android" tidak lagi memakai jalur khusus komputer.
- Butuh JDK 17 dan Android SDK.
- Variabel `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER`, `_PASSWORD` diisi dengan debug keystore Godot, lalu:
```
godot --headless --path potion-panic- --export-release Android <folder>\PotionPanic.apk
```
- Folder `build/` (APK) tidak disimpan di git.
