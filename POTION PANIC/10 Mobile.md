# Mobile
Kembali: [[00 Beranda]]

Target utama: **Android** (8.0 ke atas, RAM 3 GB). PC dipakai untuk pengembangan dan uji. iOS belum masuk versi 1 karena membangunnya butuh Mac.

## Layar
- **Landscape saja** (boleh berputar 180°).
- Dasar 1280×720, stretch `canvas_items` + aspect `expand`, mendukung 16:9 sampai 21:9 dan tablet 4:3.
- Latar digambar lebih lebar (1680×960) agar tidak ada bilah hitam; area tambahan hanya hiasan.
- HUD dan tombol berada di dalam **safe area** (`DisplayServer.get_display_safe_area()`), aman dari notch.

## Sentuh
- Ukuran sasaran minimal **96×96 px** pada dasar 1280×720, jarak antar tombol minimal 12 px.
- Hanya ketuk. Tidak perlu geser, cubit, atau tahan.
- Tidak ada hover: semua petunjuk harus terlihat lewat ketukan atau tampilan tetap.
- Hanya sentuhan pertama yang diproses; jari kedua diabaikan.
- Setiap ketukan punya umpan balik (membesar + bunyi); getar pendek untuk ledakan, bisa dimatikan.
- Rak 10 bahan (2×5) di kiri bawah, kuali di tengah bawah, tong di kanan bawah: terjangkau dua ibu jari.

## Perilaku aplikasi
| Kejadian | Tindakan |
|---|---|
| Pindah aplikasi, telepon masuk, layar mati | jeda otomatis, simpan progres permanen |
| Tombol Back Android, saat bermain | buka Jeda |
| Back di menu | kembali satu layar; di Judul: konfirmasi keluar |
| Aplikasi dimatikan sistem di tengah level | level batal, progres sebelumnya utuh |

Game berjalan penuh tanpa internet dan tanpa izin khusus selain getar.

## Kinerja
- 60 FPS; renderer Compatibility.
- Sprite dikemas dalam atlas, tekstur maksimal 2048×2048.
- Partikel dibatasi; ukuran APK diusahakan < 100 MB.

## Ekspor
Perlu: Godot export templates, JDK 17, Android SDK (cek versi yang diminta dokumentasi Godot saat memasang). APK untuk uji; AAB bila masuk Play Store (perlu akun pengembang berbayar dan kebijakan privasi).

## Uji di HP
- [ ] Jalan di minimal 2 HP dengan rasio layar berbeda
- [ ] Tidak ada tombol tertutup notch atau sudut bulat
- [ ] Tidak salah ketuk di layar ±5,5 inci
- [ ] Telepon masuk saat merebus lalu kembali: keadaan sama
- [ ] Tombol Back di semua layar
- [ ] Main 30 menit: tidak panas berlebihan, FPS stabil
