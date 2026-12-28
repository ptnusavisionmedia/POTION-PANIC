## Semua angka permainan. Sumber: catatan 02, 04, 05, 12, 16.

const INGREDIENTS := {
	"mushroom": {"name": "Jamur", "unlock": 1, "color": "E4586E"},
	"mint": {"name": "Mint", "unlock": 1, "color": "8ED16A"},
	"phoenix": {"name": "Phoenix", "unlock": 2, "color": "FF9A3C"},
	"crystal": {"name": "Kristal", "unlock": 3, "color": "9CC4F5"},
	"bone": {"name": "Tulang", "unlock": 4, "color": "E9DFC8", "chop": true},
	"slime": {"name": "Slime", "unlock": 6, "color": "5AD1C8"},
	"flower": {"name": "Bunga", "unlock": 11, "color": "A77BF3"},
	"root": {"name": "Akar", "unlock": 12, "color": "FFE45C"},
	"dew": {"name": "Embun", "unlock": 13, "color": "C9D6E3"},
	"scale": {"name": "Sisik", "unlock": 14, "color": "D9432F"},
}

const RECIPES := {
	"r01": {"name": "Penyembuh Flu", "items": ["mushroom", "mint"], "heat": "low", "brew": 6.0, "price": 10, "unlock": 1, "color": "8ED16A"},
	"r02": {"name": "Keberanian", "items": ["mushroom", "phoenix"], "heat": "high", "brew": 7.0, "price": 14, "unlock": 2, "color": "E4586E"},
	"r03": {"name": "Tidur Nyenyak", "items": ["mint", "crystal"], "heat": "low", "brew": 7.0, "price": 14, "unlock": 3, "color": "6F8FE8"},
	"r04": {"name": "Tulang Kuat", "items": ["bone_chopped", "mushroom"], "heat": "high", "brew": 8.0, "price": 16, "unlock": 4, "color": "FFF4DC"},
	"r05": {"name": "Super Lompat", "items": ["slime", "mint"], "heat": "low", "brew": 8.0, "price": 16, "unlock": 6, "color": "5AD1C8"},
	"r06": {"name": "Cahaya", "items": ["crystal", "phoenix"], "heat": "high", "brew": 9.0, "price": 20, "unlock": 7, "color": "F2B84B"},
	"r07": {"name": "Tawa", "items": ["mushroom", "slime", "mint"], "heat": "low", "brew": 9.0, "price": 24, "unlock": 8, "color": "F59AC0"},
	"r08": {"name": "Raksasa", "items": ["bone_chopped", "bone_chopped", "mushroom"], "heat": "high", "brew": 10.0, "price": 26, "unlock": 9, "color": "C07A45"},
	"r09": {"name": "Mimpi Indah", "items": ["flower", "crystal", "mint"], "heat": "low", "brew": 10.0, "price": 28, "unlock": 11, "color": "A77BF3"},
	"r10": {"name": "Kilat", "items": ["root", "phoenix", "slime"], "heat": "high", "brew": 11.0, "price": 32, "unlock": 12, "color": "FFE45C"},
	"r11": {"name": "Tak Terlihat", "items": ["dew", "crystal", "mint"], "heat": "low", "brew": 11.0, "price": 34, "unlock": 13, "color": "C9D6E3"},
	"r12": {"name": "Napas Naga", "items": ["scale", "phoenix", "root"], "heat": "high", "brew": 12.0, "price": 45, "unlock": 14, "color": "D9432F"},
}

const CUSTOMERS := {
	"farmer": {"name": "Petani", "patience": 1.2, "likes": ["r01", "r04"], "color": "7DBB62"},
	"knight": {"name": "Ksatria", "patience": 1.0, "likes": ["r02", "r04"], "color": "8C87A8"},
	"witch": {"name": "Penyihir", "patience": 1.1, "likes": ["r03", "r06"], "color": "7A55C0"},
	"goblin": {"name": "Goblin", "patience": 0.8, "likes": ["r05", "r07"], "color": "5F8F4A"},
	"granny": {"name": "Nenek", "patience": 1.4, "likes": ["r01", "r03"], "color": "D88FA0"},
	"dragon": {"name": "Naga", "patience": 0.9, "likes": ["r01", "r12"], "color": "3FA99F"},
	"pirate": {"name": "Bajak Laut", "patience": 0.9, "likes": ["r02", "r08"], "color": "9E2A35", "bonus": 5, "bonus_min": 0.6},
	"robot": {"name": "Robot", "patience": 1.0, "likes": ["r06", "r10"], "color": "B4844A", "grace": 10.0},
	"ghost": {"name": "Hantu", "patience": 1.0, "likes": ["r09", "r11"], "color": "B7C8E8"},
	"princess": {"name": "Putri", "patience": 0.8, "likes": ["r09", "r11", "r12"], "color": "C9D6E3", "bonus": 10, "bonus_min": 0.0},
}

# jumlah pesanan, durasi, jeda datang. Jeda tidak lebih pendek dari lama meracik satu pesanan dengan satu kuali.
const LEVELS := [
	[{"r01": 4}, 110, 18],
	[{"r01": 3, "r02": 2}, 130, 18],
	[{"r01": 2, "r02": 2, "r03": 2}, 160, 19],
	[{"r01": 2, "r02": 2, "r03": 2, "r04": 1}, 180, 20],
	[{"r01": 2, "r02": 2, "r03": 2, "r04": 3}, 220, 20],
	[{"r05": 3, "r01": 2, "r02": 2, "r04": 1}, 210, 20],
	[{"r05": 3, "r06": 2, "r03": 2, "r04": 2}, 240, 21],
	[{"r05": 2, "r06": 3, "r07": 2, "r02": 2}, 240, 22],
	[{"r06": 2, "r07": 3, "r08": 2, "r05": 2, "r01": 1}, 270, 22],
	[{"r07": 3, "r08": 3, "r06": 3, "r05": 2}, 300, 23],
	[{"r09": 3, "r07": 3, "r06": 2, "r04": 2}, 280, 23],
	[{"r09": 3, "r10": 3, "r08": 2, "r05": 2}, 300, 25],
	[{"r10": 3, "r11": 3, "r09": 2, "r07": 2}, 290, 24],
	[{"r11": 3, "r12": 2, "r10": 3, "r08": 2, "r06": 1}, 320, 25],
	[{"r12": 4, "r11": 3, "r10": 3, "r09": 2}, 340, 24],
]

const POOL_ORDER := ["farmer", "knight", "witch", "goblin", "granny", "dragon", "pirate", "robot", "ghost", "princess"]
const POOL_SIZE := [1, 2, 3, 4, 5, 6, 7, 7, 8, 8, 9, 10, 10, 10, 10]
const MUST := {2: ["knight"], 3: ["witch"], 4: ["goblin"], 5: ["granny"], 6: ["dragon"], 7: ["pirate"], 9: ["robot"], 11: ["ghost", "witch"], 12: ["princess", "dragon"]}

const UPGRADES := {
	"fire": [10, 20, 30], "pot_guard": [3, 6], "knife": [2, 1], "chair": [10, 20, 30],
	"cauldron": [1, 2], "book": [1], "register": [10, 20], "broom": [2, 1],
}

const UPGRADE_INFO := {
	"fire": {"name": "Api Turbo", "desc": "Merebus lebih cepat", "prices": [80, 200, 450], "unlock": 2},
	"pot_guard": {"name": "Kuali Anti Gosong", "desc": "Matang tahan lebih lama", "prices": [100, 300], "unlock": 2},
	"knife": {"name": "Pisau Tajam", "desc": "Potong lebih sedikit ketukan", "prices": [60, 180], "unlock": 4},
	"chair": {"name": "Kursi Empuk", "desc": "Pelanggan lebih sabar", "prices": [120, 280, 550], "unlock": 2},
	"cauldron": {"name": "Kuali Tambahan", "desc": "Meracik bersamaan, antrean lebih ramai", "prices": [250, 700], "unlock": 3},
	"book": {"name": "Buku Resep Pintar", "desc": "Bahan pesanan berkedip", "prices": [150], "unlock": 3},
	"register": {"name": "Meja Kasir Emas", "desc": "Tip lebih besar", "prices": [200, 500], "unlock": 5},
	"broom": {"name": "Sapu Ajaib", "desc": "Lap dan padam lebih cepat", "prices": [90, 220], "unlock": 6},
}

const BASE_PATIENCE := [52.0, 58.0, 62.0]
# persen nilai dasar untuk bintang 1, 2, 3 per bab
const TARGET_PCT := [[75, 115, 142], [75, 115, 140], [70, 110, 138]]
const READY_WINDOW := 12.0
const CHOP_TAPS := 3
const WIPE_TAPS := 3
const MAX_ITEMS := 3
const MAX_ANGRY := 3


static func level(n: int) -> Dictionary:
	var row: Array = LEVELS[n - 1]
	return {
		"orders": row[0], "duration": float(row[1]), "interval": float(row[2]),  # disetel dengan tests/tune.gd

		"slots": 2 if n <= 3 else (3 if n <= 8 else 4),
		"pool": POOL_ORDER.slice(0, POOL_SIZE[n - 1]),
		"must": MUST.get(n, []),
		"chapter": (n - 1) / 5,
	}


static func upgrade(owned: Dictionary, id: String, base: int) -> int:
	var tier: int = clampi(owned.get(id, 0), 0, UPGRADES[id].size())
	return base if tier == 0 else UPGRADES[id][tier - 1]
