## Daftar pesanan tetap per level (catatan 12 dan 16 bagian 7).
const Data = preload("res://data/game_data.gd")

const MAX_PER_LEVEL := {"dragon": 2, "princess": 2}


static func build(n: int) -> Array:
	var info := Data.level(n)
	var rng := RandomNumberGenerator.new()
	rng.seed = n
	var ids: Array = info.orders.keys()
	ids.sort()
	var list: Array = []
	for id in ids:
		for i in info.orders[id]:
			list.append(id)
	for i in range(list.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp = list[i]
		list[i] = list[j]
		list[j] = tmp
	# pesanan pertama: resep yang paling lama terbuka (id terkecil)
	var first := list.find(ids[0])
	list[first] = list[0]
	list[0] = ids[0]

	var orders: Array = []
	var used := {}
	var prev := ""
	for id in list:
		var pick: Array = info.pool.filter(func(c): return _free(c, used, prev, n) and id in Data.CUSTOMERS[c].likes)
		if pick.is_empty():
			pick = info.pool.filter(func(c): return _free(c, used, prev, n))
		if pick.is_empty():
			pick = info.pool
		var who: String = pick[rng.randi_range(0, pick.size() - 1)]
		used[who] = used.get(who, 0) + 1
		prev = who
		orders.append({"recipe": id, "customer": who})
	_add_required(orders, info.must)
	return orders


static func _free(c: String, used: Dictionary, prev: String, n: int) -> bool:
	if n > 1 and c == prev:
		return false
	return used.get(c, 0) < MAX_PER_LEVEL.get(c, 999)


static func _add_required(orders: Array, must: Array) -> void:
	for who in must:
		if orders.any(func(o): return o.customer == who):
			continue
		var best := -1
		for i in range(1, orders.size()):
			if orders[i].customer in must:
				continue
			if orders[i - 1].customer == who or (i + 1 < orders.size() and orders[i + 1].customer == who):
				continue
			if best < 0 or orders[i].recipe in Data.CUSTOMERS[who].likes:
				best = i
			if orders[i].recipe in Data.CUSTOMERS[who].likes:
				break
		if best >= 0:
			orders[best].customer = who
