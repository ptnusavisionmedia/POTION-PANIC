# Audio
Kembali: [[00 Beranda]]

**Tugas yang harus dikerjakan:** carikan efek suara dan musik yang bebas hak cipta dan pas dengan kejadiannya. **Sudah terpasang** (27 Desember 2026): lihat `potion-panic-/assets/audio/LISENSI.md`. Nama berkas di game tanpa awalan `sfx_`.

## Aturan lisensi
1. Utamakan **CC0** (bebas dipakai, komersial, tanpa kredit).
2. CC BY boleh hanya kalau tidak ada CC0, dan wajib dicantumkan di layar Kredit.
3. Jangan pakai: CC NC, CC ND, rekaman dari game/film lain, sumber tanpa keterangan lisensi.
4. Cek lisensi **per file**, bukan per situs atau koleksi.
5. Catat di `assets/audio/LISENSI.md`: nama file, tautan sumber, pembuat, lisensi, tanggal unduh.

## Sumber
| Sumber | Catatan |
|---|---|
| [Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds) | CC0, ±100 file OGG; untuk tombol dan konfirmasi |
| [Kenney RPG Audio](https://kenney.nl/assets/rpg-audio) | CC0, 50 file; kain, buku, koin, pisau, logam |
| [Kenney Music Jingles](https://kenney.nl/assets/music-jingles) | CC0, 85 jingle; menang, kalah, bintang |
| [Freesound](https://freesound.org) | saring lisensi "Creative Commons 0" |
| [OpenGameArt](https://opengameart.org) | saring CC0; lisensi bisa beda antar file |

Gelembung kuali CC0 belum ditemukan pada pencarian awal; cari di Freesound dengan saringan CC0, atau rekam sendiri (tiup air dengan sedotan di panci).

## Daftar suara dan karakter bunyinya
"Kandidat" adalah tempat mulai mencari; cocok atau tidaknya harus didengarkan.

| File | Kejadian | Bunyi yang dicari | Lama | Kata cari | Kandidat |
|---|---|---|---|---|---|
| sfx_tap | ketuk tombol | "pop" lembut | 0,1 | click soft | Interface |
| sfx_deny | aksi ditolak | dua nada rendah pendek | 0,3 | error soft | Interface |
| sfx_add | bahan masuk | "plung" | 0,4 | plop water | Freesound |
| sfx_chop | potong | pisau di talenan kayu | 0,2 | knife chop wood | RPG Audio |
| sfx_stir | aduk | sendok kayu berputar di cairan | 1,0 | stir pot | Freesound |
| sfx_bubble | merebus (loop) | gelembung kental pelan | 3 loop | bubbling cauldron | Freesound |
| sfx_fire | api (loop) | retih api kecil | 3 loop | fire crackle | Freesound |
| sfx_ready | matang | denting ajaib naik | 0,8 | magic chime | Interface |
| sfx_warning | hampir gosong | tik-tik mendesak | 1,0 loop | alarm tick | Interface |
| sfx_explode | meledak | "buum" kartun, tidak keras | 1,0 | cartoon explosion | Freesound |
| sfx_wipe | lap | gesekan kain | 0,3 | cloth wipe | RPG Audio |
| sfx_bin | buang | tutup tong logam | 0,4 | trash lid | Freesound |
| sfx_bottle | botolkan | cairan dituang + gabus | 0,8 | pour cork | Freesound |
| sfx_serve | serahkan | botol kaca di meja | 0,4 | glass put | Freesound |
| sfx_coin | dibayar | gemerincing koin | 0,5 | coins | RPG Audio |
| sfx_wrong | salah ramuan | "weh-weh" lucu | 0,6 | wrong funny | Freesound |
| sfx_door | pelanggan datang | lonceng pintu toko | 0,8 | shop bell | Freesound |
| sfx_happy / angry | reaksi | gumaman pendek tanpa kata | 0,6 | cute voice / grumble | Freesound |
| sfx_sneeze | naga bersin | bersin + semburan api | 1,0 | sneeze + fire whoosh | gabung 2 file |
| sfx_frog | jadi kodok | kwok | 0,5 | frog croak | Freesound |
| sfx_smoke | asap | desis "puf" | 0,6 | puff | Freesound |
| sfx_spell | penyihir menukar | kilau berputar | 0,8 | spell cast | Freesound |
| sfx_win / lose | hasil level | jingle ceria / turun | 2 | — | Music Jingles |
| sfx_star / buy | bintang / beli | denting / kasir | 0,5 | cash register | Jingles, RPG |

## Musik (loop 60–90 dtk)
| File | Suasana |
|---|---|
| mus_menu | hangat, ajaib, tenang (marimba, pizzicato) |
| mus_shop | ceria dan sibuk, ±110 BPM |
| mus_festival | meriah, malam, ±120 BPM |

## Pengolahan
- OGG, 44,1 kHz; efek mono, musik stereo.
- Buang jeda hening di awal (efek harus bunyi seketika saat diketuk).
- Ratakan volume; musik lebih pelan ±10 dB daripada efek.
- Loop bersambung tanpa klik.
- Bus di Godot: Master → Music, SFX. Suara yang sama maksimal 3 sekaligus; pitch acak ±5% untuk tap dan coin.

## Uji
- [ ] Tiap kejadian penting tetap terlihat walau suara mati
- [ ] Terdengar jelas dari speaker HP
- [ ] Loop berhenti saat jeda, kuali kosong, atau level selesai
