# Aset Blender
Kembali: [[00 Beranda]]

## Gaya
> **Diganti:** gaya sekarang *stylized toon detail*, lihat [[13 Gaya Toon dan Model Blender]]. Batas poligon di bawah tidak berlaku ketat karena aset dirender jadi sprite.
Low-poly membulat ("mainan kayu"), bentuk besar dan jelas, warna hangat, tanpa tekstur foto. Siluet harus terbaca pada 64 px.

| Peran | Warna |
|---|---|
| Latar toko | #2B2140 |
| Kayu | #8A5A3B |
| Aksen emas | #F2B84B |
| Ramuan | #5AD1C8 #E4586E #8ED16A #A77BF3 |
| Teks terang | #FFF4DC |

## Standar adegan
- Kamera **ortografik**, miring 20° dari depan; sama untuk semua aset.
- Cahaya: key hangat dari kiri atas, fill dingin lemah dari kanan.
- Latar render transparan (`film_transparent`), PNG RGBA.
- Mesin: EEVEE; jika bermasalah di HD 530, Cycles CPU 64 sampel + denoise.
- Skala diterapkan, origin di dasar objek. Batas: props ≤ 1.500 tris, karakter ≤ 5.000 tris.

## Daftar aset
Ringkasan di bawah; rincian per file ada di [[11 Daftar Aset Lengkap]] dan itu yang berlaku jika berbeda.
| Kelompok | Isi | Ukuran render | Frame |
|---|---|---|---|
| Latar | toko (3 tema bab + 1 "Kayu Hangat"), meja kasir | 1680×960 | 1 |
| Bahan | 10 (lihat [[02 Resep dan Bahan]]) | 128×128 | 1 |
| Kuali | kosong, merebus, matang, gosong, kotor | 256×256 | merebus 8 |
| Botol | 12 ramuan + gagal | 96×128 | 1 |
| Pelanggan | 10 jenis: diam, senang, marah | 256×384 | diam 8 |
| Properti | talenan, pisau, buku, tong, lap, sapu | 192×192 | 1 |
| Potret penyihir magang | tanpa topi, bertopi | 192×192 | 1 |
| Ikon upgrade | 8 | 128×128 | 1 |
| Efek | asap, api, ledakan, bintang | 256×256 | 8–12 |
| UI | tombol, panel, bar (boleh dibuat di Godot) | — | — |

## Penamaan
`kategori_nama_status_frame.png`, contoh `customer_dragon_idle_01.png`.

## Alur kerja
1. Satu file `.blend` per kelompok, pencahayaan di-*link* dari `studio.blend`.
2. Skrip `render_all.py` merender semua:
```
blender --background item.blend --python render_all.py -- --out ../assets/sprites
```
3. Periksa hasil berdampingan sebelum masuk Godot.

## Urutan produksi
1. **Uji gaya dulu:** 1 kuali, 3 bahan, 1 pelanggan. Lanjut hanya kalau tampilannya disetujui.
2. Sisa aset Bab 1 → Bab 2 → Bab 3 → efek.

## Suara (bukan dari Blender)
Musik 2 trek dan ±15 efek, berlisensi CC0; catat sumber tiap file di `assets/audio/LISENSI.md`.
