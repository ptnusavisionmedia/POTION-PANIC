# Gameplay Inti
Kembali: [[00 Beranda]]

## Loop berulang
- **Loop mikro (±20 detik):** baca pesanan → masukkan bahan → atur api → tunggu → botolkan → serahkan.
- **Loop level (1–5 menit):** buka toko → layani semua pelanggan → hasil (koin, bintang).
- **Loop jangka panjang:** koin → [[05 Reward dan Upgrade|upgrade]] → level lebih sulit → resep baru.

## Layar
`Judul → Peta Level → Brifing → Bermain ⇄ Jeda → Hasil → Peta Level / Bengkel Upgrade`
Dari Judul juga: Pengaturan (volume musik, volume efek, getar, bahasa ID/EN, hapus progres dengan konfirmasi).

## Tata letak layar bermain (1280×720)
```
 [marah ●●●]        [koin]   [waktu]   [jeda]
      [pelanggan 1] [2] [3] [4]   + gelembung pesanan + bar sabar
 ──────────────── meja kasir ────────────────
 [rak bahan 2×5]  [talenan]  [kuali 1-3]  [buku resep]  [tong]
```

## Kontrol
Dirancang untuk **ketukan jari** di HP (di PC: klik kiri). Di tabel ini "klik" berarti ketuk. Aturan sentuh: [[10 Mobile]]. Tidak ada aksi yang butuh tahan atau ketepatan waktu di bawah 0,5 detik.
| Aksi | Cara |
|---|---|
| Tambah bahan | Klik bahan, masuk ke kuali yang sedang dipilih |
| Pilih kuali | Klik badan kuali (bingkai menyala) |
| Potong bahan | Klik bahan yang perlu dipotong, ia pindah ke talenan; klik talenan sampai selesai. Potongan jadi masuk ke kuali terpilih. Jika kuali itu tidak bisa menerima (penuh, merebus, matang, kotor, terbakar), potongan menunggu di talenan sampai talenan diketuk lagi saat kuali yang sah dipilih; atau ketuk talenan lalu tong untuk membuangnya |
| Api kecil/besar (mulai level 4) | Tombol api di bawah kuali |
| Mulai rebus | Tombol Aduk |
| Botolkan | Klik kuali yang matang |
| Serahkan | Klik pelanggan saat botol ada di tangan |
| Buang | Klik tong (isi botol di tangan), atau tombol Kosongkan pada kuali |
| Jeda | Tombol jeda, Back Android, atau Esc |

"Tangan" hanya memuat **satu botol**. Selama tangan penuh, kuali matang tidak bisa dibotolkan.

## Status kuali
```
KOSONG → DIISI → (Aduk) → MEREBUS → MATANG → GOSONG(meledak) → KOTOR → (klik lap ×3) → KOSONG
```
- DIISI: maksimal 3 bahan. Bahan ke-4 ditolak dengan bunyi, tidak hilang.
- Saat Aduk ditekan, resep dicocokkan. Tidak cocok → hasil **Ramuan Gagal** (tetap direbus 6 detik).
- MATANG: jendela aman **8 detik**; 3 detik terakhir ada peringatan bunyi dan kedip.

## Akhir level
- Level selesai saat **semua pelanggan sudah dilayani atau pergi**, atau waktu habis.
- **Gagal seketika** jika 3 pelanggan pergi marah.
- Lulus jika koin level ≥ target bintang 1 dan tidak gagal seketika.
- Waktu habis: pelanggan yang tersisa pergi tanpa dihitung marah.

## Tutorial
- L1: panah menuntun satu pesanan lengkap. Kesabaran pelanggan pertama tidak berkurang.
- L2: bunga api dan gosong. L4: atur api. L6: kekacauan. L4 juga memperkenalkan talenan (Tulang Kuat).
