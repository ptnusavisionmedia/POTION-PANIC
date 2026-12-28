# Pelanggan
Kembali: [[00 Beranda]] · Aturan tip dan antrean: [[03 Pelanggan dan Kekacauan]]

10 jenis pelanggan. Catatan ini yang berlaku untuk daftar jenis, sabar, dan ulah.

## Ringkasan
| # | ID | Nama | Muncul | Sabar | Ulah atau keistimewaan |
|---|---|---|---|---|---|
| 1 | farmer | Petani | L1 | ×1,2 | tidak ada |
| 2 | knight | Ksatria | L2 | ×1,0 | tidak ada |
| 3 | witch | Penyihir Tua | L3 | ×1,1 | L11+: menukar dua bahan di rak |
| 4 | goblin | Goblin | L4 | ×0,8 | tidak sabaran |
| 5 | granny | Nenek Herbalis | L5 | ×1,4 | sangat sabar |
| 6 | dragon | Naga Kecil | L6 | ×0,9 | bersin api |
| 7 | pirate | Bajak Laut | L7 | ×0,9 | bonus +5 koin jika sabar > 60% |
| 8 | robot | Robot Tua | L9 | ×1,0 | sabar tidak berkurang 10 detik pertama |
| 9 | ghost | Hantu Kecil | L11 | ×1,0 | pesanan tersembunyi sampai diketuk |
| 10 | princess | Putri Bulan | L12 | ×0,8 | bonus +10 koin setiap dilayani |

## Cara kerja sekarang (dicocokkan dengan kode, 2026-12-28)
Sabar = sabar dasar bab (52 / 58 / 62 dtk) x pengali di atas, tanpa upgrade Kursi Empuk.

| Nama | Sabar saat pertama muncul | Cara menghadapinya |
|---|---|---|
| Petani | 62 dtk | cocok untuk belajar |
| Ksatria | 52 dtk | biasa |
| Penyihir | 57 dtk | L11+: setelah datang, lihat lagi letak bahan di rak |
| Goblin | 42 dtk | dahulukan |
| Nenek | 73 dtk | bisa belakangan |
| Naga | 52 dtk | saat sabar tinggal setengah, bersin ke satu kuali yang kosong atau berisi bahan (bukan yang merebus); ketuk kuali untuk memadamkan |
| Bajak Laut | 52 dtk | layani selagi sabar di atas 60% untuk bonus 5 koin |
| Robot | 58 dtk | sabar baru berkurang setelah 10 detik |
| Hantu | 62 dtk | ketuk sekali untuk membuka pesanan, lalu racik |
| Putri | 50 dtk | dahulukan; bonus 10 koin |

**Aturan umum**
- Tip: sabar di atas 60% dibayar 150%, 30-60% dibayar 120%, di bawah 30% harga biasa.
- Salah ramuan: sabar berkurang 5 detik, botol tetap di tangan.
- Ramuan gagal: ditolak; buang ke Tong.
- 3 pelanggan marah: toko tutup.
- "Biasanya membeli" di bawah berarti sering, bukan selalu.

## Profil
| Nama | Penampilan | Sifat | Kalimat datang | Senang | Marah |
|---|---|---|---|---|---|
| Petani | topi jerami, keranjang | ramah | "Halo! Bisa bantu aku?" | "Terima kasih, Nak!" | "Ladangku menunggu!" |
| Ksatria | helm berbulu, perisai | gagah tapi penakut | "Demi kehormatan... satu botol." | "Aku berani lagi!" | "Ini penghinaan!" |
| Penyihir Tua | topi runcing, tongkat | jahil | "Hihi, coba lihat racikanmu." | "Lumayan, muridku." | "Payah!" |
| Goblin | kecil, telinga panjang | terburu-buru | "Cepat! Cepat!" | "Nah, gitu!" | "Lama banget!" |
| Nenek Herbalis | kacamata bulat, syal | lembut | "Santai saja, Sayang." | "Persis resep nenek." | "Nenek pulang dulu." |
| Naga Kecil | hijau, sayap mungil | pilek | "Ha... ha... halo." | "Hidungku lega!" | "GRAAH!" |
| Bajak Laut | penutup mata, burung beo | royal | "Ahoy, peramu!" | "Ini emas tambahan!" | "Kujatuhkan jangkar!" |
| Robot Tua | berkarat, antena | kaku | "BIP. PESANAN DITERIMA." | "BIP. MEMUASKAN." | "BIP. BATERAI HABIS." |
| Hantu Kecil | melayang, tembus pandang | pemalu | "...permisi..." | "Hehe." | "Huuu..." |
| Putri Bulan | gaun perak, mahkota sabit | anggun dan menuntut | "Aku tak suka menunggu." | "Indah sekali." | "Cukup!" |

Kalimat ditampilkan di gelembung 2 detik dan diterjemahkan lewat `translations.csv`.

## Siapa membeli apa
| Pelanggan | Biasanya membeli | Alasannya |
|---|---|---|
| Petani | R01 Penyembuh Flu, R04 Tulang Kuat | sakit sehabis hujan, kerja berat |
| Ksatria | R02 Keberanian, R04 Tulang Kuat | takut sebelum bertarung |
| Penyihir Tua | R03 Tidur Nyenyak, R06 Cahaya | begadang meneliti |
| Goblin | R05 Super Lompat, R07 Tawa | untuk usil |
| Nenek Herbalis | R01 Penyembuh Flu, R03 Tidur Nyenyak | susah tidur |
| Naga Kecil | R01 Penyembuh Flu, R12 Napas Naga | pilek, apinya hilang |
| Bajak Laut | R02 Keberanian, R08 Raksasa | menghadapi badai |
| Robot Tua | R06 Cahaya, R10 Kilat | baterai lemah |
| Hantu Kecil | R09 Mimpi Indah, R11 Tak Terlihat | ingin tidur tanpa terlihat |
| Putri Bulan | R09 Mimpi Indah, R11 Tak Terlihat, R12 Napas Naga | ramuan langka |

Cara pasang: daftar pesanan level tetap dari [[04 Level]]. Tiap pesanan diberikan ke pelanggan di kolam level yang menyukainya; jika tidak ada, ke pelanggan mana saja di kolam itu. Aturan "wajib muncul" dan batas jumlah tetap berlaku.

## Komposisi per level
Jumlah pelanggan = jumlah pesanan di [[04 Level]]. Jenis dipilih dengan seed level dari kolam berikut.

| Level | Kolam | Wajib muncul |
|---|---|---|
| 1 | farmer | |
| 2 | farmer, knight | knight |
| 3 | farmer, knight, witch | witch |
| 4 | farmer, knight, witch, goblin | goblin |
| 5 | farmer, knight, witch, goblin, granny | granny |
| 6 | 1–6 | dragon ×2 |
| 7–8 | 1–7 | pirate (di L7) |
| 9–10 | 1–8 | robot (di L9) |
| 11 | 1–9 | ghost, witch |
| 12–15 | 1–10 | princess (di L12), dragon |

Batas: naga maksimal 2 dan putri maksimal 2 per level; jenis yang sama tidak datang dua kali berturut-turut (kecuali L1).

## Aturan ulah
- Bonus koin ditambahkan **setelah** tip, tidak ikut dikalikan.
- Robot: waktu 10 detik itu tetap dianggap sisa sabar 100%.
- Hantu: ketukan pertama hanya membuka pesanan; ketukan berikutnya menyerahkan botol. Sabar tetap berjalan.
- Penukaran rak oleh penyihir: sekali per kunjungan, berlangsung 8 detik, lalu kembali.
- Tidak ada ulah yang bisa membuat pelanggan tidak bisa dilayani.

## Data Godot
`CustomerData`: id, name_key, patience_mult, quirk, bonus_coins, bonus_min_patience, grace_seconds, line_keys, intro_level.
