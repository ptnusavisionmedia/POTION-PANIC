# Daftar Aset Lengkap
Kembali: [[00 Beranda]] · Gaya dan cara render: [[07 Aset Blender]] · Aturan HP: [[10 Mobile]]

Centang kalau sudah jadi **dan** sudah dicek di dalam game. Belum ada satu pun aset yang dibuat.

**Sumber:** `B` = Blender · `G` = dibuat di Godot · `C0` = unduhan berlisensi CC0 (catat sumbernya).
Ukuran dalam piksel pada dasar 1280×720. Animasi diberi nomor `_01`, `_02`, dan seterusnya.

## 1. Latar dan peta (1680×960)
Area 1280×720 di tengah harus memuat semua yang penting; sisanya hiasan untuk layar lebar.

| ✔ | File | Isi | Sumber |
|---|---|---|---|
| [ ] | `bg_shop_ch1.png` | Toko pertama: dinding batu, jendela siang, rak botol, lentera | B |
| [ ] | `bg_shop_ch1_wood.png` | Reward "Kayu Hangat": panel kayu, perapian, karpet | B |
| [ ] | `bg_shop_ch2.png` | Toko ramai: jendela sore, spanduk makhluk ajaib, tanaman aneh | B |
| [ ] | `bg_shop_ch3.png` | Festival Bulan: malam, bulan besar, lampion, bintang | B |
| [ ] | `bg_title.png` | Toko tampak depan malam hari, asap dari cerobong | B |
| [ ] | `bg_levelmap.png` | Peta desa: 3 wilayah (desa, hutan ajaib, alun-alun festival), jalan setapak 15 titik | B |
| [ ] | `bg_workshop.png` | Bengkel upgrade: meja kerja dan perkakas | B |

## 2. Peta level
| ✔ | File | Ukuran | Keterangan | Sumber |
|---|---|---|---|---|
| [ ] | `map_node_locked.png` | 96×96 | batu abu bergembok | B |
| [ ] | `map_node_open.png` | 96×96 | batu menyala, angka ditulis Godot | B |
| [ ] | `map_node_cleared.png` | 96×96 | batu berbendera | B |
| [ ] | `map_node_boss.png` | 128×128 | untuk level 5, 10, 15 | B |
| [ ] | `map_gate_ch2.png`, `map_gate_ch3.png` | 192×192 | gerbang terkunci "butuh N ★" | B |
| [ ] | `map_marker.png` | 96×128 | penanda posisi pemain | B |

## 3. Perabot dan alat toko
| ✔ | File | Ukuran | Frame | Keterangan |
|---|---|---|---|---|
| [ ] | `prop_counter.png` | 1680×200 | 1 | meja kasir, menutupi kaki pelanggan |
| [ ] | `prop_shelf.png` | 560×240 | 1 | rak 2×5 petak |
| [ ] | `prop_shelf_locked.png` | 96×96 | 1 | petak bahan belum terbuka |
| [ ] | `prop_stove.png` | 256×128 | 1 | tungku di bawah tiap kuali |
| [ ] | `prop_board.png` | 192×192 | 1 | talenan |
| [ ] | `prop_knife.png` | 192×192 | 3 | gerak memotong |
| [ ] | `prop_recipebook_closed.png` | 128×128 | 1 | tombol buku resep |
| [ ] | `prop_recipebook_open.png` | 960×600 | 1 | halaman kosong; isi ditulis Godot |
| [ ] | `prop_bin.png` | 128×160 | 2 | tertutup, terbuka |
| [ ] | `prop_cloth.png` | 128×128 | 1 | lap untuk kuali kotor |
| [ ] | `prop_broom.png` | 128×192 | 1 | Sapu Ajaib |
| [ ] | `prop_hand_slot.png` | 128×128 | 1 | tempat botol yang sedang dipegang |

Semua sumber: B.

## 4. Kuali dan api (256×256, B)
| ✔ | File | Frame | Keterangan |
|---|---|---|---|
| [ ] | `cauldron_empty.png` | 1 | kosong |
| [ ] | `cauldron_filled.png` | 1 | berisi bahan, belum direbus |
| [ ] | `cauldron_brewing_##.png` | 8 | gelembung; warna cairan diberi Godot |
| [ ] | `cauldron_ready_##.png` | 4 | berkilau |
| [ ] | `cauldron_warning_##.png` | 4 | bergetar merah, 3 detik terakhir |
| [ ] | `cauldron_burnt.png` | 1 | hangus |
| [ ] | `cauldron_dirty.png` | 1 | jelaga, bertahap hilang saat dilap |
| [ ] | `cauldron_onfire_##.png` | 6 | bersin naga |
| [ ] | `fire_low_##.png`, `fire_high_##.png` | 6 + 6 | api tungku |

## 5. Bahan (128×128, B)
| ✔ | File | Bentuk |
|---|---|---|
| [ ] | `ing_mushroom.png` | jamur merah berbintik |
| [ ] | `ing_mint.png` | tiga daun beku |
| [ ] | `ing_phoenix.png` | bulu jingga menyala |
| [ ] | `ing_crystal.png` | prisma biru pucat |
| [ ] | `ing_bone.png` | tulang utuh |
| [ ] | `ing_bone_chopped.png` | tiga potongan tulang |
| [ ] | `ing_slime.png` | gumpalan hijau bermata |
| [ ] | `ing_flower.png` | bunga kuncup ungu |
| [ ] | `ing_root.png` | akar zigzag kuning |
| [ ] | `ing_dew.png` | tetesan perak |
| [ ] | `ing_scale.png` | sisik merah tua |

## 6. Botol ramuan (96×128, B)
Bentuk botol berbeda tiap ramuan, supaya tidak hanya dibedakan warna.

| ✔ | File | Ramuan | Bentuk | Warna |
|---|---|---|---|---|
| [ ] | `potion_r01.png` | Penyembuh Flu | bulat | #8ED16A |
| [ ] | `potion_r02.png` | Keberanian | perisai | #E4586E |
| [ ] | `potion_r03.png` | Tidur Nyenyak | bulan sabit | #6F8FE8 |
| [ ] | `potion_r04.png` | Tulang Kuat | kotak tebal | #FFF4DC |
| [ ] | `potion_r05.png` | Super Lompat | pegas | #5AD1C8 |
| [ ] | `potion_r06.png` | Cahaya | bintang | #F2B84B |
| [ ] | `potion_r07.png` | Tawa | labu gemuk | #F59AC0 |
| [ ] | `potion_r08.png` | Raksasa | guci besar | #C07A45 |
| [ ] | `potion_r09.png` | Mimpi Indah | awan | #A77BF3 |
| [ ] | `potion_r10.png` | Kilat | zigzag | #FFE45C |
| [ ] | `potion_r11.png` | Tak Terlihat | ramping bening | #C9D6E3 |
| [ ] | `potion_r12.png` | Napas Naga | kepala naga | #D9432F |
| [ ] | `potion_failed.png` | Ramuan Gagal | retak, berasap | #6B6B5A |

## 7. Karakter (256×384, B)
Set pose tiap pelanggan: `idle` 8 frame, `happy` 4, `angry` 4.

| ✔ | Awalan file | Ciri |
|---|---|---|
| [ ] | `customer_farmer_` | topi jerami, ramah |
| [ ] | `customer_knight_` | helm, perisai kecil |
| [ ] | `customer_witch_` | topi runcing, tongkat; tambahan `cast` 6 frame |
| [ ] | `customer_goblin_` | kecil, telinga panjang, kaki mengetuk |
| [ ] | `customer_dragon_` | naga kecil; tambahan `sneeze` 6 frame |
| [ ] | `customer_granny_` | kacamata bulat, syal |
| [ ] | `customer_pirate_` | penutup mata, burung beo |
| [ ] | `customer_robot_` | berkarat, antena |
| [ ] | `customer_ghost_` | melayang, tembus pandang |
| [ ] | `customer_princess_` | gaun perak, mahkota sabit |
| [ ] | `apprentice_portrait.png` (192×192) | pemain |
| [ ] | `apprentice_portrait_hat.png` (192×192) | reward topi penyihir |
| [ ] | `apprentice_frog.png` (192×192) | efek jadi kodok |

## 8. Efek (256×256, B)
| ✔ | File | Frame | Dipakai saat |
|---|---|---|---|
| [ ] | `fx_smoke_##` | 8 | asap menutupi rak |
| [ ] | `fx_explosion_##` | 12 | kuali gosong |
| [ ] | `fx_transform_##` | 8 | jadi kodok |
| [ ] | `fx_splash_##` | 6 | bahan masuk kuali |
| [ ] | `fx_sparkle_##` | 8 | ramuan matang |
| [ ] | `fx_coin_##` | 8 | pembayaran |
| [ ] | `fx_heart_##` | 6 | tip penuh |
| [ ] | `fx_sneeze_##` | 6 | bersin naga |
| [ ] | `fx_confetti_##` | 12 | level lulus |

Efek tambahan dan rincian gerak ada di [[14 VFX]] (berlaku jika berbeda).

## 9. Ikon (128×128)
| ✔ | File | Sumber |
|---|---|---|
| [ ] | 8 ikon upgrade: `icon_up_fire`, `_pot_guard`, `_knife`, `_chair`, `_cauldron`, `_book`, `_register`, `_broom` | B |
| [ ] | `icon_coin`, `icon_star_full`, `icon_star_empty`, `icon_heart_angry`, `icon_clock` | B |
| [ ] | `icon_pause`, `icon_play`, `icon_restart`, `icon_home`, `icon_settings`, `icon_back`, `icon_close`, `icon_lock` | G |
| [ ] | `icon_music`, `icon_sfx`, `icon_vibrate`, `icon_language`, `icon_delete_save` | G |
| [ ] | `icon_heat_low`, `icon_heat_high`, `icon_stir`, `icon_empty_pot` | G |
| [ ] | `icon_tutorial_hand` (penunjuk ketuk) | B |

## 10. Antarmuka (G)
| ✔ | Elemen | Ukuran minimal |
|---|---|---|
| [ ] | Tombol utama (normal, ditekan, mati) | 240×96 |
| [ ] | Tombol bulat ikon | 96×96 |
| [ ] | Panel dan jendela dialog (9-slice) | — |
| [ ] | Gelembung pesanan | 160×120 |
| [ ] | Bar sabar (hijau, kuning, merah) | 160×20 |
| [ ] | Bar waktu rebus | 160×20 |
| [ ] | HUD: koin, waktu, penghitung marah, jeda | tinggi 96 |
| [ ] | Kartu resep | 400×160 |
| [ ] | Kartu upgrade (bisa beli, kurang koin, maksimal) | 560×140 |
| [ ] | Banner "Level Selesai" dan "Gagal" | 640×160 |
| [ ] | Bingkai kuali terpilih | 272×272 |
| [ ] | Logo judul (`logo.png`, 800×300) | B |

## 11. Layar yang harus dirakit
| ✔ | Layar | Isi utama |
|---|---|---|
| [ ] | Judul | logo, Main, Pengaturan |
| [ ] | Peta Level | titik level, bintang, koin, tombol Bengkel |
| [ ] | Brifing | pesanan, target bintang, hal baru |
| [ ] | Bermain | toko lengkap dan HUD |
| [ ] | Jeda | Lanjut, Ulang, Keluar, Pengaturan |
| [ ] | Hasil | penjualan, bintang, koin didapat |
| [ ] | Bengkel Upgrade | 8 kartu, konfirmasi beli |
| [ ] | Pengaturan | musik, efek, getar, bahasa, hapus progres |
| [ ] | Buku Resep | 12 resep, yang terkunci disamarkan |

## 12. Suara (C0 atau buatan sendiri), format OGG
| ✔ | File | Keterangan |
|---|---|---|
| [ ] | `mus_menu.ogg`, `mus_shop.ogg`, `mus_festival.ogg` | musik berulang (menu, bab 1–2, bab 3) |
| [ ] | `sfx_tap`, `sfx_deny` | ketuk sah, ditolak |
| [ ] | `sfx_add`, `sfx_chop`, `sfx_stir`, `sfx_bubble`, `sfx_ready` | meracik |
| [ ] | `sfx_warning`, `sfx_explode`, `sfx_wipe`, `sfx_bin` | gosong dan bersih |
| [ ] | `sfx_bottle`, `sfx_serve`, `sfx_coin`, `sfx_wrong` | melayani |
| [ ] | `sfx_door`, `sfx_happy`, `sfx_angry` | pelanggan |
| [ ] | `sfx_sneeze`, `sfx_frog`, `sfx_smoke`, `sfx_spell` | kekacauan |
| [ ] | `sfx_win`, `sfx_lose`, `sfx_star`, `sfx_buy` | hasil dan bengkel |

Rincian bunyi dan sumber: [[15 Audio]].

## 13. Font dan teks
| ✔ | Isi | Sumber |
|---|---|---|
| [ ] | Font judul (bulat, tebal) | berlisensi OFL, simpan file lisensinya |
| [ ] | Font isi (mudah dibaca, minimal 24 px) | berlisensi OFL |
| [ ] | `translations.csv` (`id`, `en`) | ditulis sendiri |

## 14. Ikon aplikasi Android
| ✔ | File | Ukuran |
|---|---|---|
| [ ] | `app_icon_fg.png`, `app_icon_bg.png` (adaptive icon) | 432×432 |
| [ ] | `app_icon.png` | 512×512 |
| [ ] | `splash.png` | 1280×720 |
| [ ] | Gambar toko aplikasi: feature graphic 1024×500 dan 4+ tangkapan layar | bila masuk Play Store |

## Urutan produksi
1. **Uji gaya:** `cauldron_empty`, `ing_mushroom`, `ing_mint`, `potion_r01`, `customer_farmer_idle`.
2. **Bab 1:** latar ch1, perabot, kuali, 5 bahan, 4 botol + gagal, 5 pelanggan (petani, ksatria, penyihir, goblin, nenek), UI inti.
3. **Bab 2:** naga, bajak laut, robot, slime, botol R05–R08, efek kekacauan, latar ch2.
4. **Bab 3:** bahan dan botol R09–R12, pose `cast`, hantu, putri, latar ch3.
5. **Poles:** peta, menu, reward, suara, ikon aplikasi.
