# Spesifikasi Sistem
Kembali: [[00 Beranda]] · Ringkasan: [[01 Gameplay Inti]] · Kode: [[06 Sistem Godot]]

Kalau berbeda dengan catatan lain, **catatan ini yang berlaku**.

## 1. Urutan proses tiap frame
1. Masukan pemain (satu ketukan per frame)
2. Kuali (rebus, matang, gosong)
3. Pelanggan (sabar berkurang, pergi)
4. Kekacauan (timer efek)
5. Spawn
6. Cek akhir level

Jeda menghentikan 2–6. `delta` dibatasi maksimal 0,1 dtk supaya lag tidak membuat kuali langsung gosong.

## 2. Kuali
| Dari | Kejadian | Syarat | Ke | Efek |
|---|---|---|---|---|
| KOSONG | tambah bahan | — | DIISI | |
| DIISI | tambah bahan | isi < 3 | DIISI | |
| DIISI | Kosongkan | — | KOSONG | bahan hilang |
| DIISI | Aduk | — | MEREBUS | cocokkan resep, kunci isi dan api |
| MEREBUS | waktu habis | — | MATANG | jika gagal: picu kekacauan (L6+) |
| MATANG | ketuk | tangan kosong | KOSONG | botol ke tangan |
| MATANG | jendela habis | — | KOTOR | ledakan (mulai L2; di L1 tidak gosong) |
| KOTOR | ketuk lap | ketukan cukup | KOSONG | |

Kejadian lain ditolak (bunyi `sfx_deny`), keadaan tidak berubah. MEREBUS tidak bisa dibatalkan.
**Api:** tanda `on_fire` pada kuali KOSONG/DIISI; selama menyala semua aksi ditolak kecuali memadamkan.
**Terpilih:** selalu tepat satu kuali terpilih; awalnya paling kiri. Mengetuk kuali KOSONG/DIISI memilihnya.

## 3. Pencocokan resep
- Isi dibandingkan sebagai {bahan: jumlah}. Mulai L4 api juga harus sama; L1–3 api diabaikan.
- Tulang harus sudah dipotong (tulang utuh tidak bisa masuk kuali).
- Resep yang belum terbuka tidak cocok → Gagal.
- Api bawaan kuali: kecil; kembali kecil setelah dikosongkan.

## 4. Rumus waktu
| Nilai | Rumus |
|---|---|
| Waktu rebus | dasar × (1 − Api Turbo) |
| Jendela matang | 8 + Anti Gosong (dtk) |
| Sabar | dasar bab × pengali pelanggan × (1 + Kursi) |
| Ketukan potong | 3 → 2 → 1 |
| Ketukan lap/padam | 3 → 2 → 1 |

## 5. Uang
```
penjualan = floor(harga × pengali_tip)
          + floor(harga × bonus_kasir)      # hanya jika sisa sabar >= 30%
          + bonus_pelanggan                 # Bajak Laut >60%, Putri selalu
pengali_tip: sisa > 60% → 1,5 ; 30–60% → 1,2 ; < 30% → 1,0
```
Skor bintang = total `penjualan` di level. Koin yang masuk dompet mengikuti [[05 Reward dan Upgrade]] (pecahan dibulatkan ke bawah). Hitung dengan bilangan bulat (persen), bukan float, untuk menghindari salah bulat.

## 6. Pelanggan
`DATANG (0,6 dtk) → MENUNGGU → SENANG | MARAH (0,8 dtk) → HILANG`
- Hanya MENUNGGU yang bisa diketuk dan yang sabarnya berkurang.
- Ketuk dengan botol benar → SENANG. Botol salah → −5 dtk, botol tetap. Botol Gagal → ditolak tanpa hukuman.
- Ketuk dengan tangan kosong → pelanggan itu jadi "terpilih" (untuk Buku Resep Pintar).
- Sabar habis → MARAH, penghitung marah +1. Ke-3 → level gagal.
- Slot yang kosong diisi pelanggan antre setelah 1 dtk.

## 7. Jadwal pesanan
1. Buat daftar dari `LevelData.orders`, urutkan menurut ID resep.
2. Acak dengan `RandomNumberGenerator`, seed = nomor level (Fisher–Yates buatan sendiri).
3. Perbaikan: pesanan pertama adalah resep yang paling lama sudah terbuka di level itu; resep yang baru dikenalkan tidak boleh muncul sebelum pesanan ke-2.
4. Pasangkan pelanggan sesuai [[12 Pelanggan]].
5. Waktu datang: detik 2, lalu tiap `spawn_interval`. Jika semua slot kosong, pelanggan berikutnya datang paling lambat 3 dtk kemudian.

## 8. Akhir level
Urutan cek: marah ≥ 3 → **gagal**. Selain itu, jika semua pesanan selesai atau waktu 0 → **hasil**; lulus bila skor ≥ ★1. Isi tangan dan kuali dibuang. Pelanggan yang tersisa tidak dihitung marah. Hasil dan koin disimpan **sebelum** animasi hasil diputar.

## 9. Kekacauan
Lihat [[03 Pelanggan dan Kekacauan]]. Tambahan:
- Urutan A→B→C mulai dari A di tiap level.
- Penukaran bahan hanya menukar posisi tampilan; ketukan selalu mengikuti ikon yang terlihat.
- Saat bahan sedang berpindah (0,3 dtk) ketukan rak diabaikan.

## 10. Kurva kesulitan yang harus dicapai
| Bab | Rasa | Ukuran saat uji main |
|---|---|---|
| 1 | belajar | ≥90% lulus percobaan pertama |
| 2 | sibuk | 60–80% |
| 3 | panik terkendali | 40–60% |

Tombol penyetel (urutan dipakai): `spawn_interval` → sabar dasar → jendela matang → target. Harga jangan diubah dulu.

## 11. Tutorial L1
| Langkah | Petunjuk | Lanjut saat |
|---|---|---|
| 1 | "Lihat pesanannya" | ketuk pelanggan |
| 2 | tunjuk Jamur | jamur masuk |
| 3 | tunjuk Mint | mint masuk |
| 4 | tunjuk Aduk | ditekan |
| 5 | tunjuk kuali matang | dibotolkan |
| 6 | tunjuk pelanggan | diserahkan |

Ketukan di luar petunjuk diabaikan selama langkah 1–6, dan jam level berhenti. Ada tombol Lewati.

## 12. Contoh satu pesanan (R01, tanpa upgrade)
Petani datang (sabar 38,4 dtk) → Jamur → Mint → Aduk → 6 dtk → botolkan → serahkan. Jika selesai di detik ke-10, sisa 74% → penjualan `floor(10×1,5)` = 15.

## 13. Arti "sistem sempurna" di proyek ini
Tidak ada kejadian tanpa aturan, semua angka ada di data, dan tiap aturan punya uji di [[08 Pengujian]]. Rasa serunya tetap harus dibuktikan lewat uji main.
