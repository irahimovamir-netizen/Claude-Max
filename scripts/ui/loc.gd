class_name Loc
extends RefCounted
## Two languages. Loc.t("key") returns the text for the current one.

static var ru := OS.get_locale_language() in ["ru", "be", "uk", "kk", "ky", "uz", "tg", "hy", "az", "ka"]
static var _d := {}


static func t(k: String) -> String:
	if _d.is_empty():
		_d = JSON.parse_string(FileAccess.get_file_as_string("res://data/text.json"))
	if not _d.has(k):
		return k
	return _d[k][0 if ru else 1]


## One of a pair [russian, english] from a data file.
static func pick(a: Array) -> String:
	return a[0 if ru else 1]
