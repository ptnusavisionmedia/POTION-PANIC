# Pengujian
Kembali: [[00 Beranda]]

Tidak ada game yang bisa dijamin 100% bebas bug. Sasarannya: **tidak ada crash, macet, atau progres hilang** yang diketahui saat rilis.

## Otomatis (logic/)
- [ ] 12 resep cocok; urutan bahan diacak tetap cocok
- [ ] Kombinasi lain → gagal
- [ ] Tip tepat di batas 60% dan 30%
- [ ] Koin tidak bisa negatif; beli tanpa cukup koin ditolak
- [ ] Efek tiap tingkat upgrade benar
- [ ] Tiap LevelData: resep yang dipakai sudah terbuka di level itu
- [ ] Simpan lalu muat menghasilkan data sama
- [ ] File rusak / kosong / versi asing tidak membuat crash

## Manual
| # | Skenario | Harapan |
|---|---|---|
| 1 | Klik bahan ke-4 | ditolak |
| 2 | Klik Aduk pada kuali kosong | tidak terjadi apa-apa |
| 3 | Jeda saat merebus, saat kekacauan | semua timer berhenti |
| 4 | Serahkan tepat saat sabar habis | dihitung terlayani |
| 5 | Klik cepat berulang pada pelanggan | dibayar sekali |
| 6 | 3 kuali matang, tangan penuh | bisa buang botol, tidak macet |
| 7 | Semua kuali kotor/terbakar | selalu bisa dibersihkan |
| 8 | Alt-Tab | jeda otomatis |
| 9 | Tutup game di tengah level | progres lama utuh |
| 10 | Waktu habis saat botol di tangan | level berakhir bersih |
| 11 | Ganti bahasa | tidak ada teks terpotong |
| 12 | Level 1–15 tanpa upgrade | semua bisa ★1 |

## Kinerja
60 FPS di HP Android RAM 3 GB dan di PC pengembang pada level 15; tidak turun setelah main 30 menit.

## Mobile
Jalankan daftar uji di [[10 Mobile]].

## Uji pemain
Minimal 3 orang: apakah paham tanpa dibantu, di level mana frustrasi.
