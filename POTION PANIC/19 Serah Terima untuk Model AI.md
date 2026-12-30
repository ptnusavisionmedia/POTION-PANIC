# Serah Terima untuk Model AI
Kembali: [[00 Beranda]] · Aturan kerja: [[17 Panduan Pengerjaan untuk Claude]] · Riwayat: [[18 Catatan Progres]]

Keadaan per **2026-12-30**. Sepuluh pelanggan baru sudah terpasang di Godot. Terbaru: pembaruan 36 (ulah Penyihir, Naga, Hantu dan tutorial pertemuan pertama) dan 35 di [[18 Catatan Progres]] (tutorial dirapikan, pelanggan diringankan, bug diperbaiki). Karakter: [[18 Catatan Progres#Pembaruan 2026-12-30 (34) — Penyempurnaan karakter dan uji toko|pembaruan 34]]. Pemilik menginginkan model dari nol dengan wajah berbeda, lebih realistis dan terperinci. Bagian 6b memuat file kerja, hasil visual dan cara uji. Pembaruan 35 sudah terpasang di Galaxy A53.

## 1. Proyek dalam satu paragraf
Potion Panic: game HP Android landscape, single player, orisinal. Pemain menjaga toko ramuan: pelanggan datang memesan, pemain memasukkan bahan ke kuali, mengaduk, lalu mengetuk pelanggan untuk menyerahkan. 15 level dalam 3 bab, koin, bintang, bengkel 8 upgrade, 10 pelanggan, 12 resep, bahasa Indonesia dan Inggris. Godot 4.8, renderer Compatibility, **semua tampilan 3D**, aset dibuat dengan Blender 4.5. Sudah bisa dimainkan penuh di HP; belum dirilis.

## 2. Cara bekerja dengan pemilik
- Balas dalam bahasa Indonesia sederhana (pemilik menulis santai, memanggil "bro").
- Satu tahap: kerjakan, uji, **lihat gambarnya**, perbarui catatan, lapor.
- Kebiasaan yang diminta berulang kali: pasang ke HP, catat di Obsidian, lalu commit dan push kalau diminta.
- Minta izin sebelum memasang perangkat lunak atau mengunduh berkas. Suara harus bebas hak cipta (CC0) dan dicatat.
- Mutu yang diminta: detail, rapi, profesional, "tidak AI slop", tidak ada UI yang melenceng atau tulisan keluar kotak, mudah diketuk di HP.
- Di HP: hanya sentuh aplikasi ini; **jangan tekan "Hapus progres"**, jangan copot aplikasi tanpa izin, berhenti mengetuk kalau pemilik sedang bermain.
- Repo **publik**: jangan commit keystore, kata sandi, APK, atau data pribadi.
- `POTION PANIC/.obsidian/graph.json` sering berubah sendiri (zoom Obsidian); tidak perlu di-commit.
- Kalau editor Godot pemilik terbuka (`--editor`), jangan dimatikan.

## 3. Git
- Remote: `github.com/ptnusavisionmedia/POTION-PANIC`.
- Cabang kerja: `gaya-stylized-pelanggan-baru`. **`main` belum diperbarui** dengan pekerjaan di cabang ini; menggabungkannya menunggu keputusan pemilik.
- Pesan commit dalam bahasa Indonesia, satu kalimat perintah.

## 4. Peta kode (`potion-panic-/`)
| Berkas | Isi |
|---|---|
| `data/game_data.gd` | semua angka: bahan, resep, pelanggan, level, upgrade, sabar, target |
| `data/text.gd` | kamus `EN`; `T.t("teks Indonesia")` mengembalikan Inggris kalau bahasa `en` |
| `logic/level_model.gd` | aturan satu level tanpa node: antrean, kuali, kekacauan, skor |
| `logic/cauldron_model.gd` | status kuali (kosong, merebus, matang, gosong) |
| `logic/guide.gd` | tutorial terpandu: tahap dan ketukan berikutnya |
| `logic/save_data.gd` | koin, bintang, upgrade, pengaturan, `replay`; disimpan `user://save.json` |
| `logic/economy.gd`, `level_schedule.gd`, `recipe_matcher.gd` | uang, jadwal pesanan, cocok resep |
| `scenes/main.gd` | semua layar (satu berkas besar, dibagi komentar `# ----`) |
| `scenes/audio.gd`, `fx.gd` | suara dan efek |
| `scenes3d/panggung.gd` | kamera, ruang toko, meja, dan "kembaran" 3D tiap Control |
| `scenes3d/benda.gd`, `bentuk.gd`, `gaya.gd` | model buatan kode dan warnanya |
| `scenes3d/pelanggan.gd`, `aktor.gd`, `hidup.gd` | pelanggan dan animasi |
| `assets/{pelanggan,bahan,ikon,models}` | GLB hasil Blender |
| `assets/audio` | `.ogg` CC0; sumber di `LISENSI.md` |
| `tests/` | uji (bagian 7) |
| `cadangan_2d/` | versi 2D lama, tidak dipakai |

Aset Blender ada di `blender/tiga_d/` (`ikon3d.py` ikon, botol, logo, tangan tutorial; `bahan3d.py` bahan; `pelanggan3d.py` pelanggan). Skrip di luar `tiga_d/` (`benda.py`, `latar.py`, dst.) milik versi 2D lama. `blender/suara/rakit_suara.py` merakit suara.

## 5. Cara kerja tampilan (penting sebelum mengubah UI)
- `main.gd` membuat Control tak terlihat di kanvas 1280x720 sebagai area sentuh. `panggung.gd` membuat model 3D yang menempel padanya. **Jangan menggambar UI 2D.**
- Tombol: `_button`, `_medal`; tulisan: `_label`, `_ink`; papan: `_panel`; model 3D: `_image(parent, rect, "nama_glb")`.
- Meta `front` pada Control memajukan modelnya (dipakai lapisan tutorial); meta `tint` mewarnai lapisan gelap.
- `_show(node, nama)` mengganti model. Nama berawalan `ico_`, `up_`, `potion_` atau `coin/heart/star/book/bin/logo` diambil dari `assets/ikon`; `ing_` dari `assets/bahan`.
- Layar lebar: `_center()` memberi zoom sampai `PLAY_ZOOM` 1.17; `_edge()` bagian atas/bawah yang terpotong.
- Data `CUSTOM0/1` tidak sampai ke shader di renderer Compatibility.
- Kelas dalam (`class ...`) di GDScript tidak bisa membaca `static var` kelas luar.

## 6. Tutorial terpandu
- Muncul di level yang membuka resep baru (1-4, 6-9, 11-14) kalau belum dimenangkan **atau** nomornya ada di `save.replay`. Level 5, 10, 15 tanpa tutorial.
- Tombol **Pengaturan → Ulang tutorial** mengisi `replay` dan memulai Level 1; nomor level dihapus dari daftar setelah tutorialnya tamat.
- Tahap di `guide.gd`: `intro`/`lesson` (kartu) → latihan (`wrong` L1, `burn` L2, `smoke` L6) → `cook` (memasak resep baru sampai terjual) → `done` (L1).
- `guide.target(model)` menentukan ketukan berikutnya; `main._allowed()` menolak ketukan lain (jeda tetap bisa). Waktu dan sabar berhenti (`model.tutorial`). Tidak ada tombol lewati.
- Tampilan: `_spotlight`/`_light` (lapisan gelap berlubang, `scenes3d/sorot.gdshader`), `_pointer`/`_point` (panah, label, tangan `ico_hand`), `_card`/`_place_card` (kartu yang sama untuk semua langkah), `_phase` (tahap di `STEPS`), `_refresh_tip`, `_step` (judul dan alasan tiap ketukan).
- Layar lebar memotong atas dan bawah kanvas: posisi kartu harus memakai `_edge()`.
- **Lapisan:** meta `front` hanya berlaku kalau dipasang sebelum model dibuat. Buat wadah dengan `_layer(parent, front)`, baru isi.
- Kalimat baru harus menjelaskan *apa* dan *kenapa*, dan punya terjemahan Inggris.
- **Menambah level atau mekanik baru:** isi `LESSONS` di `main.gd`, tahapnya di `guide.gd`, teks Inggris di `text.gd`, lalu jalankan `run_tests.gd` (memainkan tiap tutorial sampai tamat).

**Tutorial pertemuan pertama** (Penyihir, Naga, Hantu): `Guide.MEET`, `_meet_check` dan `_meet_pages` di `main.gd`, disimpan di `save.met`. Bisa mulai di tengah permainan (`guide.mid`), jadi kuali dan pelanggan yang dipakai ada di `guide.pot` dan `guide.slot`, bukan selalu yang pertama.

**Tutorial Bengkel** (`shop_due`, `_teach` di `main.gd`): wajib membeli Kuali Tambahan sebelum Level 3; lihat catatan 18, pembaruan 31. Akibatnya keseimbangan Level 3+ dihitung dengan dua kuali.

## 6b. Pelanggan (karakter)

File kerja gabungan ada di `blender/tiga_d/Pelanggan.blend`. Pemeriksaan ulang di Blender 4.5.10 menemukan 10 koleksi karakter × 13 objek mesh dan 16 objek mata dengan shape key. Kamera `Jajaran` menampilkan [[pelanggan_34_galeri.png|seluruh karakter]]. Untuk tampak dekat, pilih salah satu dari 10 kamera di koleksi `Kamera Potret` lalu tekan Ctrl + Numpad 0 di 3D Viewport. Kembali ke kamera `Jajaran` sebelum merender galeri. Tokoh manusia dibuat dari pinggul ke atas karena tampil di balik meja.

Skrip utama `blender/tiga_d/pelanggan3d.py` memanggil `pahat.py` (geometri), `wajah.py` (anatomi dan ekspresi), `atelier.py` (rambut, topi, perhiasan, Hantu), `busana.py` (badan dan pakaian), `naga.py`, `automaton.py` dan `galeri.py` (studio). Edit sumber yang tepat agar hasil bisa dibuat ulang. Jangan edit GLB langsung.

**Membangun ulang** (dari akar proyek, PowerShell). Ekspor ke folder sementara lalu salin: menulis langsung ke `assets/pelanggan` pernah gagal (`Errno 22`) saat file terkunci, misalnya editor Godot sedang terbuka.

```powershell
$tmp = Join-Path $env:TEMP "pelanggan"; New-Item -ItemType Directory -Force $tmp | Out-Null
```

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --factory-startup --python-exit-code 1 --python blender/tiga_d/pelanggan3d.py -- "$tmp" --studio
```

```powershell
Copy-Item "$tmp\*.glb" potion-panic-\assets\pelanggan\
```

Nama pelanggan boleh ditulis setelah folder untuk membangun sebagian. Gunakan folder bersih dan salin hanya GLB yang dimaksud. `--studio` juga membuat `Pelanggan.blend` di folder keluaran. Tambahkan `--render` untuk membuat `Galeri.png`. Hanya ganti .blend gabungan setelah membuat semua 10 model dan memeriksa hasilnya. Perubahan manual pada .blend perlu disimpan terpisah sebelum menggantinya. Sesudah menyalin GLB, jalankan `& $godot --headless --path potion-panic- --import`.

**Memeriksa bentuk:**
- `& $godot --path potion-panic- -s tests/jajaran.gd -- <folder>` menampilkan 10 pelanggan pada waktu yang sama ketika diam, senang, marah dan berkedip.
- Tambah `knight,witch` di belakang folder untuk tampilan dekat (dua nama paling pas).
- Jalankan `-s tests/shot_pelanggan.gd -- <folder> 1280` dan ulangi dengan `1600` di folder terpisah. Bandingkan tiga susunan pelanggan per lebar layar. Susunan C menempatkan topi Petani dan Penyihir bersebelahan.

**Sambungan ke `aktor.gd`** memakai nama objek GLB `body, head, armL/R, elbowL/R, lidL/R, browL/R, mouth_idle/happy/angry`. Shape key pertama pada kelopak adalah `Kedip` untuk delapan wajah organik. Naga dan Robot memakai rotasi kelopak pada poros mata.

**Hasil pemeriksaan di PC** ada pada gambar [[pelanggan_34_senang.png|senang]], [[pelanggan_34_marah.png|marah]], [[pelanggan_34_kedip.png|kedip]], [[pelanggan_34_judul.png|menu judul]] dan [[pelanggan_34_toko.png|antrean penuh]]. Saat mengubah tinggi model, periksa `CUSTOMER_LIFT`, posisi dasar gambar dan batas balon di `scenes/main.gd`. Sudut bahu dan siku per ID ada di `GREETINGS` dan `PROTESTS` pada `scenes3d/aktor.gd`.

## 7. Menjalankan dan menguji
Jalankan dari folder `potion-panic-` (PowerShell):
```powershell
$godot = "C:\Users\User\Documents\Godot_v4.8-stable_win64.exe\Godot_v4.8-stable_win64_console.exe"
```
Hasil berikut berasal dari pembaruan 35 di PC. Untuk mengulang uji antarmuka secara cepat gunakan `--audio-driver Dummy --disable-vsync --fixed-fps 10` sebelum `-s`. Hapus `--fixed-fps` saat mengukur kinerja.

| Uji | Perintah | Hasil terakhir |
|---|---|---|
| Aturan | `& $godot --headless --path . -s tests/run_tests.gd` | 482 lulus, 0 gagal |
| Pertemuan pertama | `& $godot --path . --audio-driver Dummy -s tests/ui_temu.gd -- <folder_gambar> 1600` (tambah `en` untuk Inggris) | 0 gagal |
| Tombol acak | `& $godot --headless --path . --fixed-fps 20 --audio-driver Dummy -s tests/acak.gd -- <benih> 5` (sekitar 1 menit; tiap benih memulai dari level berbeda) | 0 gagal |
| Layar lewat tombol | `& $godot --path . -s tests/ui_smoke.gd -- <folder_gambar> a` lalu `... b` | 0 gagal |
| Ketukan sungguhan | `& $godot --path . -s tests/ui_tap.gd` | 0 gagal |
| Tutorial Bengkel | `& $godot --path . -s tests/ui_shop.gd -- <folder_gambar>` | 0 gagal |
| Kinerja di PC | `& $godot --path . --disable-vsync --audio-driver Dummy -s tests/fps3d.gd -- <folder>\penuh.png penuh hemat` | Intel HD 530, 1600×720, 4 pelanggan di depan dan 5 menunggu. 56-60 FPS dengan MSAA 4×, 80 FPS tanpa MSAA |

- Jalankan pengujian bergantian. Opsi `penuh` mengisi antrean dengan susunan tetap, sedangkan `hemat` mengaktifkan pengaturan grafis HP di PC.
- Folder gambar harus sudah ada. **Buka gambarnya**; uji lulus belum berarti tampilannya benar.
- Galat skrip Godot tidak selalu menghentikan proses: cari `SCRIPT ERROR` di keluaran dan beri batas waktu.
- Aset baru: `& $godot --headless --path . --import`.
- Membuat ulang satu ikon (dari folder utama):
```powershell
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --factory-startup --python blender\tiga_d\ikon3d.py -- "$PWD\potion-panic-\assets\ikon" ico_hand
```

## 8. Membuat APK dan memasang di HP
1. Isi variabel lingkungan `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER`, `_PASSWORD` dengan debug keystore Godot (`%APPDATA%\Godot\keystores\debug.keystore`).
2. `& $godot --headless --path . --export-release Android ..\build\PotionPanic.apk` (preset "Android"; `build/` tidak masuk git).
3. `C:\Android\Sdk\platform-tools\adb.exe install -r ..\build\PotionPanic.apk`
4. Jalankan: `adb shell am start -S -n com.potionpanic.game/com.godot.game.GodotAppLauncher`
5. Galat di HP: `adb logcat -d -s godot`; layar: `adb exec-out screencap -p`.

Samsung Galaxy A53 memakai layar 2400×1080 (kanvas sekitar 1600×720, poni di kiri). Bahasa game di HP terakhir kali Inggris. Pembaruan 35: 60 FPS di tutorial Level 2; level 12 belum diukur. APK terbaru `build/PotionPanic.apk`, bertanda tangan kunci debug dan tidak disimpan di Git.

## 9. Keadaan sekarang
Game 3D memiliki 15 level, bengkel, simpan, suara dan musik CC0, meja bahan dan kuali tambahan, antrean yang makin ramai, kartu resep cepat, layar persiapan level, tutorial terpandu dan tombol Ulang tutorial. **Pembaruan 36 sudah diuji di PC dan terpasang di A53. Pemilik belum menilai desain terbaru.**

**Belum diperiksa:** di HP, tutorial baru dicek dari awal Level 2 sampai langkah Tunggu. Tutorial level lain, tutorial Bengkel dan pertemuan pertama baru diuji di komputer.

**Sisa pekerjaan:**
- [ ] Di A53, periksa tutorial level lain, gerak pelanggan, tombol dekat poni dan kinerja level 12 dengan tiga kuali serta antrean penuh. Bandingkan pengaturan Jernih dan Mulus.
- [ ] Pemilik menilai tutorial, tampilan, suara, dan kesulitan.
- [ ] Keseimbangan disetel ulang dengan simulasi (catatan 18, pembaruan 30); perlu dicoba pemain sungguhan. Setiap mengubah angka waktu, jalankan `tests/tune.gd` dan `test_balance` di `run_tests.gd`.
- [ ] Buka tautan di `assets/audio/LISENSI.md` untuk memastikan masih CC0 sebelum rilis.
- [ ] Coba di HP kelas bawah.
- [ ] Hadiah bab: latar kayu dan potret topi penyihir.
- [ ] Keystore rilis sendiri, APK/AAB rilis, ikon dan halaman toko.
- [ ] Gabungkan ke `main` (tanya pemilik dulu).

**Usul yang belum dijawab pemilik (jangan dikerjakan tanpa persetujuan):** tulisan di layar saat dapat tip dan saat tiap kekacauan terjadi.
