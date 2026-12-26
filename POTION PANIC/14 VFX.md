# VFX
Kembali: [[00 Beranda]] · Gaya: [[13 Gaya Toon dan Model Blender]] · Suara: [[15 Audio]]

## Aturan
- Dibuat di Blender sebagai **mesh toon beranimasi** (bukan simulasi asap/api Mantaflow: berat di komputer ini dan tidak cocok dengan gaya toon).
- Render 256×256 transparan, lalu disusun jadi sprite sheet. Kamera sama dengan aset lain.
- Gerak: **muncul cepat, hilang pelan**; ada squash and stretch.
- Sekali main kecuali ditandai *loop*. Tidak boleh berkedip penuh layar.
- VFX tidak pernah menghalangi ketukan.

## Daftar rinci
| File | Frame@fps | Urutan gerak | Cara buat di Blender | Warna | Suara |
|---|---|---|---|---|---|
| fx_splash | 6@18 | cincin muncul → 6 tetes terlempar → jatuh mengecil | ikosfer + keyframe parabola | ikut cairan | sfx_add |
| fx_chop | 4@18 | garis tebas → 5 serpihan terbang | plane + serpihan | krem | sfx_chop |
| fx_bubble (loop) | 8@12 | gelembung naik, membesar, pecah | bola, skala ke 0 | ikut cairan | sfx_bubble |
| fx_sparkle | 8@12 | 4 bintang 4-sisi berputar bergantian | plane bintang | emas, putih | sfx_ready |
| fx_warning (loop) | 4@8 | tanda seru memantul | mesh teks tebal | merah | sfx_warning |
| fx_explosion | 12@24 | kilat bintang (f1–2) → bola api (f3–5) → 8 gumpal asap menyebar (f6–12) + 6 puing | ikosfer di-displace | kuning→jingga→ungu asap | sfx_explode |
| fx_smoke | 8@10 (loop) | gumpal naik, membesar, menipis | metaball dijadikan mesh | abu ungu | sfx_smoke |
| fx_fire_low / high (loop) | 6@12 | lidah api meliuk | kerucut + Simple Deform | merah, jingga, kuning | sfx_fire |
| fx_sneeze | 6@18 | tarik → semburan kerucut → percikan | kerucut + bola | jingga | sfx_sneeze |
| fx_transform | 8@16 | pusaran → asap "puf" → bintang | curve spiral + gumpal | hijau, ungu | sfx_frog |
| fx_swap | 6@16 | 2 panah melingkar + serbuk | curve bevel | ungu | sfx_spell |
| fx_coin | 8@16 | koin melompat berputar, menuju HUD | silinder berputar | emas | sfx_coin |
| fx_heart | 6@12 | hati membesar lalu naik | mesh hati | merah muda | sfx_happy |
| fx_angry | 6@12 | urat marah + uap | curve | merah | sfx_angry |
| fx_wipe | 4@16 | sapuan busur + kilau | plane busur | krem | sfx_wipe |
| fx_confetti | 12@15 | potongan jatuh berputar | 30 plane, rotasi acak ber-seed | campur | sfx_win |
| fx_star_pop | 6@18 | bintang membesar 0→1,3→1 | mesh bintang | emas | sfx_star |
| fx_tap | 4@24 | cincin mengembang | torus tipis | putih | sfx_tap |

## Dikerjakan di Godot (bukan Blender)
Membesar tombol saat diketuk, guncang layar (maks 6 px selama 0,25 dtk, bisa dimatikan), angka koin melayang, kedip bingkai, warna cairan (`modulate` pada sprite netral).

## Batas kinerja
Maksimal 6 VFX aktif; yang paling lama dihapus dulu. Sheet maksimal 2048×2048.

## Uji
- [ ] Loop tidak terlihat melompat
- [ ] Titik pusat tepat pada objek sumber
- [ ] Jeda menghentikan VFX
- [ ] 60 FPS saat ledakan bersamaan dengan asap
