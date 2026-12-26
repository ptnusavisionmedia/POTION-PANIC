# Sistem Godot
Kembali: [[00 Beranda]]

Godot 4.x, GDScript bertipe, renderer **Compatibility**, 1280×720 landscape, stretch `canvas_items` + `expand`, target Android ([[10 Mobile]]).

## Struktur folder
```
res://
  autoload/   game_state.gd  save_manager.gd  event_bus.gd  audio_manager.gd
  data/       ingredients/ recipes/ customers/ levels/ upgrades/   (.tres)
  logic/      recipe_matcher.gd  economy.gd  upgrade_math.gd  cauldron_model.gd
  scenes/     main_menu level_map game hud cauldron customer shelf result shop settings
  assets/     sprites/ ui/ audio/ fonts/ locale/
  tests/
```
`logic/` tidak bergantung pada node, sehingga bisa diuji otomatis.

## Data (Resource)
- `IngredientData`: id, name_key, icon, chop_clicks
- `RecipeData`: id, ingredients{id:jumlah}, heat, brew_time, price
- `CustomerData`: id, patience_mult, quirk
- `LevelData`: number, orders{recipe_id:jumlah}, duration, spawn_interval, slots, customer_pool
- `UpgradeData`: id, prices[], values[], unlock_level

Semua angka ada di data, **tidak ditulis di kode**.

## Tanggung jawab
| Modul | Tugas |
|---|---|
| LevelController | jam level, antrean, spawn, hitung marah, akhir level |
| Cauldron | mesin status di [[01 Gameplay Inti]] |
| Customer | DATANG → MENUNGGU → (DILAYANI / MARAH) → PERGI |
| HeldBottle | satu slot botol |
| ChaosManager | efek dan timernya |
| GameState | koin, bintang, upgrade, level terbuka |
| SaveManager | baca/tulis progres |

Komunikasi lewat sinyal EventBus: `order_served`, `customer_left_angry`, `potion_failed`, `cauldron_burned`, `level_finished`.

## Aturan anti-bug
1. Status pakai `enum`; tiap perpindahan lewat satu fungsi yang menolak perpindahan tidak sah.
2. Waktu dihitung di `_process(delta)` pada node yang ikut jeda; jangan pakai `SceneTreeTimer` untuk hal yang harus berhenti saat jeda.
3. Pelanggan yang sudah DILAYANI/MARAH mengabaikan klik. Pada frame yang sama, **serah diproses lebih dulu** daripada habis sabar.
4. `level_finished` hanya boleh terpancar sekali (penjaga boolean).
5. Koin level baru dipindah ke GameState saat layar Hasil, sekali saja.
6. Keluar di tengah level = level batal, tanpa koin.
7. Aplikasi kehilangan fokus atau masuk latar belakang → jeda otomatis.

## Simpan data
File `user://save.json`:
```json
{"version":1,"coins":0,"stars":{"1":0},"cleared":[],"upgrades":{"fire":0},"settings":{"music":0.8,"sfx":0.8,"vibrate":true,"lang":"id"}}
```
- Tulis ke `save.tmp`, lalu ganti nama; simpan salinan `save.bak`.
- File rusak → pakai `.bak`; jika juga rusak → progres baru, file rusak disimpan sebagai `.corrupt`.
- Nilai di luar batas (koin negatif, tingkat upgrade berlebih) dijepit.
- Simpan setelah: hasil level, pembelian, ubah pengaturan.

## Bahasa
Semua teks lewat kunci terjemahan (CSV): `id` dan `en`.
