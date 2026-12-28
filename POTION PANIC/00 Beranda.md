# Potion Panic — Dokumen Desain

**Status:** DRAF, menunggu persetujuan. Belum ada kode maupun aset.
**Tanggal:** 2026-12-26

## Peta catatan
1. [[01 Gameplay Inti]]
2. [[02 Resep dan Bahan]]
3. [[03 Pelanggan dan Kekacauan]]
4. [[04 Level]]
5. [[05 Reward dan Upgrade]]
6. [[06 Sistem Godot]]
7. [[07 Aset Blender]]
8. [[08 Pengujian]]
9. [[09 Roadmap]]
10. [[10 Mobile]]
11. [[11 Daftar Aset Lengkap]]
12. [[12 Pelanggan]]
13. [[13 Gaya Toon dan Model Blender]]
14. [[14 VFX]]
15. [[15 Audio]]
16. [[16 Spesifikasi Sistem]]
17. [[17 Panduan Pengerjaan untuk Claude]] (mulai dari sini kalau mau membangun)

## Maksud
Game single player: penyihir magang menjaga toko ramuan sendirian. Serunya dari meracik di bawah tekanan dan membereskan kekacauan akibat salah sendiri. Ditujukan untuk pemain internasional, dimainkan di **HP** (lihat [[10 Mobile]]).

## Tujuan
- 15 level dalam 3 bab, dengan bintang dan reward.
- Upgrade yang membuat meracik makin mudah.
- Aset buatan sendiri dengan Blender, tampak profesional dan seragam.
- Jalan lancar di komputer pengembang (i5-6500, Intel HD 530, RAM 16 GB).

## Bukan tujuan (versi 1)
- Multiplayer, online, toko uang asli, iklan, akun.
- Dunia 3D yang bisa dijelajahi.

## Game dianggap gagal jika
- Pemain tidak tahu harus melakukan apa dalam 30 detik pertama.
- Ada keadaan macet (tidak bisa lanjut) atau progres tersimpan hilang.
- Level tidak bisa diselesaikan tanpa membeli upgrade.

## Batasan
- Engine: Godot 4.x (**belum terpasang**). Aset: Blender 4.5 LTS (terpasang).
- Seluruh nama, gambar, dan suara harus buatan sendiri atau berlisensi jelas (CC0). Nama "Potion Panic" **belum dicek** dan bisa saja sudah dipakai.

## Pendekatan yang dipertimbangkan
| Cara | Kelebihan | Kekurangan |
|---|---|---|
| **A. Model di Blender, dirender jadi sprite, dimainkan 2D (dipilih)** | Ringan, tampilan tetap bernuansa 3D, tabrakan dan klik sederhana | Ubah model berarti render ulang |
| B. 3D real-time (GLB) | Kamera dan animasi lebih bebas | Lebih berat untuk HD 530, lebih banyak sumber bug |
| C. Gambar 2D biasa | Paling ringan | Tidak memakai Blender |

Pilihan A adalah usulan penyusun dokumen; bisa diganti.

## Diserahkan ke pembuat
Komposisi warna detail, bentuk akhir model, pemilihan font dan efek suara (lisensi bebas), serta angka yang perlu disetel setelah uji main.

- [[18 Catatan Progres]]

**Melanjutkan pengerjaan?** Mulai dari [[19 Serah Terima untuk Model AI]].
