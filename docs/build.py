#!/usr/bin/env python3
"""
Builds docs/index.html - a browsable list of unique items and runewords -
straight from the mod's own data files.

Run from anywhere:   python docs/build.py

Reads (relative to the repository root):
  data/global/excel/*.txt           game tables
  data/local/lng/eng/*.tbl          string tables (string, expansionstring, patchstring)
  images/*.png                      item pictures, named like the invfile column
  AnimData.txt                      animation lengths, for attack speed

Writes:
  docs/index.html                   the documentation (open it with a double click)
  docs/img/*.png                    copies of the pictures that the page uses

Only the Python standard library is needed.

The display rules (which text belongs to which property, how values are
formatted, the engine's built-in strings, the attack speed formula) follow the
old d2doc project: Strings.php, Hardcoded.php and AttackSpeedHandler.php.
"""
import json
import math
import re
import shutil
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = Path(__file__).resolve().parent

# Lines that exist in no game file; wording kept from the old d2doc project.
PLAIN_TEXT = {
    "dur": "adds %s durability",
    "bloody": "shreds flesh of enemies",
    "fade": "hides in the shadows",
}
ETHEREAL_TEXT = "ethereal (cannot be repaired)"

# Horadric Cube recipes of this mod. Copied by hand from readme.md ("Recipes"),
# not read from CubeMain.txt - update both places together.
RECIPE_NOTES = [
    "Please use socket recipes after corrupting the item. Amount of items needed in the recipes is balanced!",
    "If you feel like you have too many rare jewels, just reroll them, the same applies to charms.",
    "Rule number 1: there is always not enough jewels and charms.",
]
# words in the recipe text that get a small picture in front (picture file name without .png)
RECIPE_ICONS = [
    ("jewel", "invjw1"), ("ring", "invrin1"), ("amulet", "invamu1"),
    ("small charm", "invch1"), ("large charm", "invch2"), ("grand charm", "invch3"),
    ("Perfect Amethyst", "invgsve"), ("Perfect Topaz", "invgsye"), ("Perfect Sapphire", "invgsbe"),
    ("Perfect Ruby", "invgsre"), ("Perfect Emerald", "invgsge"), ("Perfect Diamond", "invgswe"),
    ("Perfect Skull", "invskz"), ("Ist Rune", "invrist"),
]
RECIPES_SOCKETS = [
    ("any socketed item + Ist Rune", "the same item without runes (runes are lost)"),
    ("rare jewel + any weapon + [1-6] Perfect Amethyst", "[1-6] socketed same weapon"),
    ("rare jewel + any armor + [1-4] Perfect Topaz", "[1-4] socketed same armor"),
    ("rare jewel + any helm + [1-4] Perfect Sapphire", "[1-4] socketed same helm"),
    ("rare jewel + any shield + [1-4] Perfect Ruby", "[1-4] socketed same shield"),
    ("rare jewel + any boots + [1-4] Perfect Emerald", "[1-4] socketed same boots"),
    ("rare jewel + any gloves + [1-4] Perfect Diamond", "[1-4] socketed same gloves"),
    ("rare jewel + any belt + [1-2] Perfect Skull", "[1-2] socketed same belt"),
    ("rare jewel + any ring + 1 rare jewel", "1 socketed same ring"),
    ("rare jewel + any amulet + 1 rare jewel", "1 socketed same amulet"),
]
RECIPES_REROLL = [
    ("10 rare jewel", "1 unique jewel (random Rainbow Facet)"),
    ("3 magic jewel", "1 rare jewel"),
    ("3 rare jewel", "1 rare jewel"),
    ("3 rare ring", "1 rare ring"),
    ("3 rare amulet", "1 rare amulet"),
    ("5 magic small charms", "1 rare small charm"),
    ("4 magic large charms", "1 rare large charm"),
    ("3 magic grand charms", "1 rare grand charm"),
    ("3 rare small charms", "1 rare small charm"),
    ("3 rare large charms", "1 rare large charm"),
    ("3 rare grand charms", "1 rare grand charm"),
]

PROBLEMS = {}          # category -> set of messages, printed at the end


def problem(kind, msg):
    PROBLEMS.setdefault(kind, set()).add(msg)


def find_ci(base, *parts):
    """Case-insensitive path lookup (the game does not care about case)."""
    cur = base
    for part in parts:
        if cur is None or not cur.is_dir():
            return None
        hit = [p for p in cur.iterdir() if p.name.lower() == part.lower()]
        if not hit:
            return None
        cur = hit[0]
    return cur


# --------------------------------------------------------------------------
# .txt tables
# --------------------------------------------------------------------------
class Row(dict):
    def __missing__(self, key):
        return ""


def read_rows(path):
    lines = path.read_text(encoding="latin-1").split("\n")
    head = lines[0].rstrip("\r").split("\t")
    rows = []
    for line in lines[1:]:
        line = line.rstrip("\r")
        if line:
            rows.append(Row(zip(head, line.split("\t"))))
    return rows


def load_table(name):
    path = find_ci(DATA, "global", "excel", name)
    if path is None:
        sys.exit(f"Missing table: data/global/excel/{name}")
    return read_rows(path)


def to_int(text, default=None):
    try:
        return int(str(text).strip())
    except ValueError:
        return default


# --------------------------------------------------------------------------
# .tbl string tables
# --------------------------------------------------------------------------
def read_tbl(path):
    raw = path.read_bytes()
    _crc, count, _hash_size, _ver, _start, _tries, _size = struct.unpack_from("<HHIBIII", raw, 0)
    index = struct.unpack_from(f"<{count}H", raw, 21)
    nodes_at = 21 + 2 * count
    out = {}
    for node_no in index:
        used, _idx, _hash, key_at, val_at, val_len = struct.unpack_from("<BHIIIH", raw, nodes_at + 17 * node_no)
        if not used:
            continue
        key = raw[key_at:raw.index(b"\0", key_at)].decode("latin-1")
        val = raw[val_at:val_at + max(val_len - 1, 0)]
        try:
            val = val.decode("utf-8")
        except UnicodeDecodeError:
            val = val.decode("latin-1")
        out.setdefault(key, val)        # the game uses the first of duplicate keys
    return out


def load_strings():
    strings = {}
    folder = find_ci(DATA, "local", "lng", "eng")
    found = []
    for name in ("string.tbl", "expansionstring.tbl", "patchstring.tbl"):   # later files win
        path = find_ci(folder, name)
        if path:
            strings.update(read_tbl(path))
            found.append(name)
        else:
            problem("Missing string table", name)
    print("String tables:", ", ".join(found) or "none", f"({len(strings)} keys)")
    return strings


COLOUR = re.compile("ÿc.")


def clean(text):
    """Remove colour codes; multi-line strings are stored bottom line first."""
    text = COLOUR.sub("", text)
    if "\n" in text:
        text = " ".join(p for p in reversed(text.split("\n")) if p.strip())
    return text.strip()


class Strings:
    def __init__(self, table):
        self.table = table

    def has(self, key):
        return key in self.table

    def get(self, key, default=None):
        if key in self.table:
            return clean(self.table[key])
        if default is not None:
            return default
        problem("Missing text key", key)
        return f"[{key}]"


def sprintf(fmt, *args):
    """Small printf: %d %i %s %S %+d %% and positional %0..%9."""
    args = list(args)
    pos = [0]

    def repl(m):
        tok = m.group(0)
        if tok == "%%":
            return "%"
        if tok[1].isdigit():
            i = int(tok[1])
            return str(args[i]) if i < len(args) else ""
        if pos[0] >= len(args):
            return ""
        val = args[pos[0]]
        pos[0] += 1
        if tok == "%+d" and isinstance(val, int) and val >= 0:
            return f"+{val}"
        return str(val)

    return re.sub(r"%%|%\+?[dis]|%S|%\d", repl, fmt)


# --------------------------------------------------------------------------
# value helpers
# --------------------------------------------------------------------------
def span(lo, hi):
    """'5' or '5-9'. A range below zero is written -10-15 (from -10 to -15)."""
    if lo == hi:
        return str(lo)
    if hi < 0:
        return f"-{-hi}-{-lo}"
    a = f"({lo})" if lo < 0 else str(lo)
    return f"{a}-{hi}"


def signed(lo, hi):
    if lo < 0:
        return span(lo, hi)
    return f"+{span(lo, hi)}"


def with_value(text, value):
    """Fill %d in a string; strings without a placeholder get the value in front."""
    if "%" in text:
        return sprintf(text, value)
    return f"+{value} {text}"


def num(x):
    """Trim float noise: 0.375 stays, 2.0 becomes 2."""
    return f"{x:.3f}".rstrip("0").rstrip(".")


# --------------------------------------------------------------------------
# game data
# --------------------------------------------------------------------------
CLASS_CODES = ["ama", "sor", "nec", "pal", "bar", "dru", "ass"]
CLASS_NAMES = ["Amazon", "Sorceress", "Necromancer", "Paladin", "Barbarian", "Druid", "Assassin"]
# "+N to <class> Skill Levels": one stat, seven strings, chosen by class number
CLASS_SKILL_KEYS = ["ModStr3a", "ModStr3d", "ModStr3c", "ModStr3b", "ModStr3e", "ModStre8a", "ModStre8b"]
CLASS_ONLY_KEYS = {"ama": "AmaOnly", "sor": "SorOnly", "nec": "NecOnly", "pal": "PalOnly",
                   "bar": "BarOnly", "dru": "DruOnly", "ass": "AssOnly"}
# skill tab number (class * 3 + tab) -> number in the StrSklTabItemN key
TAB_KEYS = [3, 2, 1, 15, 14, 13, 8, 7, 9, 6, 5, 4, 11, 12, 10, 16, 17, 18, 19, 20, 21]

# stats that the game shows together as one damage line
DAMAGE_GROUPS = [
    ("mindamage", "maxdamage", None, "strModMinDamageRange", None),
    ("firemindam", "firemaxdam", None, "strModFireDamageRange", "strModFireDamage"),
    ("lightmindam", "lightmaxdam", None, "strModLightningDamageRange", "strModLightningDamage"),
    ("magicmindam", "magicmaxdam", None, "strModMagicDamageRange", "strModMagicDamage"),
    ("coldmindam", "coldmaxdam", "coldlength", "strModColdDamageRange", "strModColdDamage"),
    ("poisonmindam", "poisonmaxdam", "poisonlength", "strModPoisonDamageRange", "strModPoisonDamage"),
]


class Game:
    def __init__(self):
        self.s = Strings(load_strings())
        self.props = {r["code"].lower(): r for r in load_table("Properties.txt") if r["code"]}
        self.isc = {r["Stat"]: r for r in load_table("ItemStatCost.txt") if r["Stat"]}
        self.skilldesc = {r["skilldesc"]: r for r in load_table("Skilldesc.txt") if r["skilldesc"]}
        self.skills = {}
        for r in load_table("Skills.txt"):
            if r["skill"]:
                self.skills[r["skill"].lower()] = r
                if r["Id"] != "":
                    self.skills[r["Id"]] = r
        self.monsters = {}
        for r in load_table("MonStats.txt"):
            if r["Id"]:
                self.monsters[r["Id"].lower()] = r
                if r["hcIdx"] != "":
                    self.monsters[r["hcIdx"]] = r
        self.types = {r["Code"]: r for r in load_table("ItemTypes.txt") if r["Code"]}
        self.bases = {}
        for fname, kind in (("Weapons.txt", "Weapon"), ("Armor.txt", "Armor"), ("Misc.txt", "Other")):
            for r in load_table(fname):
                if r["code"]:
                    r["_kind"] = kind
                    self.bases[r["code"]] = r
        self.dgrp = {}
        for name, r in self.isc.items():
            if r["dgrp"]:
                self.dgrp.setdefault(r["dgrp"], []).append(name)

    # ---- names ---------------------------------------------------------
    def skill_row(self, param):
        return self.skills.get(str(param).strip().lower())

    def skill_name(self, param):
        row = self.skill_row(param)
        if not row:
            problem("Unknown skill", str(param))
            return str(param)
        desc = self.skilldesc.get(row["skilldesc"])
        if desc and desc["str name"] and self.s.has(desc["str name"]):
            return self.s.get(desc["str name"])
        return row["skill"]

    def class_only(self, param):
        row = self.skill_row(param)
        cls = row["charclass"] if row else ""
        return self.s.get(CLASS_ONLY_KEYS[cls]) if cls in CLASS_ONLY_KEYS else ""

    def monster_name(self, param):
        row = self.monsters.get(str(param).strip().lower())
        if not row:
            return str(param)
        return self.s.get(row["NameStr"], row["NameStr"] or row["Id"])

    def base_name(self, code):
        row = self.bases.get(code)
        if not row:
            return code
        return self.s.get(row["namestr"] or code, row["name"] or code)

    def type_name(self, code):
        row = self.types.get(code)
        return row["ItemType"] if row else code

    def prio(self, stat):
        row = self.isc.get(stat)
        return to_int(row["descpriority"], 0) if row else 0

    # ---- one property -> stat entries ---------------------------------
    def expand(self, code, par, lo, hi):
        prop = self.props.get(code.lower())
        if not prop:
            problem("Unknown property code", code)
            return [dict(kind="raw", text=f"{code} {par} {lo} {hi}".strip())]
        lo_i, hi_i = to_int(lo), to_int(hi)
        if lo_i is None and hi_i is not None:
            lo_i = hi_i
        if hi_i is None and lo_i is not None:
            hi_i = lo_i
        par_i = to_int(par)
        # plain values: when max is below min the game always gives min
        plain_lo, plain_hi = lo_i, hi_i
        if lo_i is not None and lo_i > hi_i:
            plain_hi = lo_i

        out = []
        last = None
        for n in range(1, 8):
            func = to_int(prop[f"func{n}"])
            if func is None:
                continue
            stat = prop[f"stat{n}"]
            val = prop[f"val{n}"]
            e = dict(kind="stat", stat=stat, lo=lo_i, hi=hi_i, par=par, code=code, func=func)

            if code.lower() in PLAIN_TEXT and not (self.isc.get(stat) or Row())["descfunc"]:
                value = span(plain_lo, plain_hi) if plain_lo is not None else str(par)
                out.append(dict(kind="text", prio=0, text=sprintf(PLAIN_TEXT[code.lower()], value)))
                continue

            if func in (1, 2, 8):
                e["lo"], e["hi"] = plain_lo, plain_hi
                last = (plain_lo, plain_hi)
            elif func == 3:                     # same roll as the stat before
                if last:
                    e["lo"], e["hi"] = last
            elif func == 5:                     # dmg-min; with dmg-max it becomes "Adds X-Y damage"
                e.update(stat="mindamage", lo=plain_lo, hi=plain_hi)
            elif func == 6:
                e.update(stat="maxdamage", lo=plain_lo, hi=plain_hi)
            elif func == 7:                     # dmg%: text is built by the engine
                e.update(stat="item_maxdamage_percent", lo=plain_lo, hi=plain_hi, label="strModEnhancedDamage")
            elif func == 15:                    # uses min only
                e["hi"] = lo_i
            elif func == 16:                    # uses max only
                e["lo"] = hi_i
            elif func == 17:                    # uses the parameter
                if par_i is not None:
                    e["lo"] = e["hi"] = par_i
            elif func == 21:                    # class comes from Properties.txt
                e["par"] = val
            elif func == 12:
                e["kind"] = "skillrand"
            elif func == 36:
                e["kind"] = "randclass"
                e["par"] = val
            elif func in (10, 11, 14, 19, 22, 24):
                pass                            # skill tab, skill on event, sockets, charges, skill, monster
            elif func == 20:
                e = dict(kind="text", text=self.s.get("ModStre9s"), prio=0)
            elif func == 23:
                e = dict(kind="text", text=ETHEREAL_TEXT, prio=0)
            else:
                problem("Property function not handled", f"func {func} (property {code})")
                e = dict(kind="raw", text=f"{code} {par} {lo} {hi}".strip())
            out.append(e)
        return out

    # ---- all properties of an item -> text lines ------------------------
    def describe(self, props):
        entries = []
        for code, par, lo, hi in props:
            entries.extend(self.expand(code, par, lo, hi))

        lines = []          # (priority, order, text)

        def add(prio, text):
            if text:
                lines.append((prio, len(lines), text))

        stats = []
        for e in entries:
            if e["kind"] == "stat":
                stats.append(e)
            elif e["kind"] == "randclass":
                add(self.prio("item_addclassskills"), self.rand_class(e))
            elif e["kind"] == "skillrand":
                add(self.prio("item_singleskill"), self.rand_skill(e))
            else:
                add(e.get("prio", 0), e["text"])
                if e["kind"] == "raw":
                    problem("Property shown as raw text", e["text"])

        stats = self.merge_same(stats)
        stats = self.merge_damage(stats, add)
        stats = self.merge_groups(stats, add)
        for e in stats:
            add(self.prio(e["stat"]), self.stat_line(e))

        lines.sort(key=lambda t: (-t[0], t[1]))
        return [t[2] for t in lines]

    @staticmethod
    def merge_same(stats):
        """The same stat given twice on one item is added together."""
        seen = {}
        out = []
        for e in stats:
            if e["func"] in (1, 2, 3, 5, 6, 7, 8, 15, 16) and e["lo"] is not None:
                key = (e["stat"], e.get("label"), e.get("solo"))
                if key in seen:
                    seen[key]["lo"] += e["lo"]
                    seen[key]["hi"] += e["hi"]
                    continue
                seen[key] = e
            out.append(e)
        return out

    def merge_damage(self, stats, add):
        by = {}
        for e in stats:
            if e["lo"] is not None and not e.get("label") and not e.get("solo"):
                by.setdefault(e["stat"], e)
        used = set()
        for smin, smax, slen, key_range, key_one in DAMAGE_GROUPS:
            a, b = by.get(smin), by.get(smax)
            ln = by.get(slen) if slen else None
            if not (a and b):
                continue
            used.update(id(x) for x in (a, b, ln) if x)
            lo_a, hi_a, lo_b, hi_b = a["lo"], a["hi"], b["lo"], b["hi"]
            extra = []
            if smin == "poisonmindam":
                # the tables hold damage per frame * 256; the game shows the total
                frames = ln["lo"] if ln else 0
                if not frames:
                    problem("Poison damage without duration", a["code"])
                    frames = 25

                def total(v, frames=frames):
                    return int(round(v * frames / 256))

                lo_a, hi_a, lo_b, hi_b = total(lo_a), total(hi_a), total(lo_b), total(hi_b)
                extra = [num(frames / 25)]
            left, right = span(lo_a, hi_a), span(lo_b, hi_b)
            if lo_a != hi_a:
                left = f"({left})"
            if lo_b != hi_b:
                right = f"({right})"
            if key_one and left == right:
                text = sprintf(self.s.get(key_one), left, *extra)
            else:
                text = sprintf(self.s.get(key_range), left, right, *extra)
            add(self.prio(smax), text)
        return [e for e in stats if id(e) not in used]

    def merge_groups(self, stats, add):
        """All four resistances / all four attributes with one value -> one line."""
        by = {}
        for e in stats:
            by.setdefault(e["stat"], e)
        used = set()
        for members in self.dgrp.values():
            got = [by.get(m) for m in members]
            if not all(got) or any(g["lo"] is None for g in got):
                continue
            if len({(g["lo"], g["hi"]) for g in got}) != 1:
                continue
            row = self.isc[members[0]]
            if not row["dgrpfunc"]:
                continue
            text = self.format(to_int(row["dgrpfunc"]), to_int(row["dgrpval"], 0), row["dgrpstrpos"],
                               row["dgrpstrneg"], row["dgrpstr2"], dict(got[0]), row)
            add(self.prio(members[0]), text)
            used.update(id(g) for g in got)
        return [e for e in stats if id(e) not in used]

    def rand_class(self, e):
        """Skill levels of one class picked at random; min..max is the range of classes."""
        amount = to_int(e["par"], 1)
        lo, hi = (e["lo"], e["hi"]) if e["lo"] is not None else (0, 6)
        names = [CLASS_NAMES[c] for c in range(max(lo, 0), min(hi, 6) + 1)]
        return f"+{amount} to {'|'.join(names)} skill levels"

    def rand_skill(self, e):
        """+par to one skill picked at random from the skill ids min..max."""
        classes = set()
        for skill_id in range(e["lo"] or 0, (e["hi"] or 0) + 1):
            row = self.skills.get(str(skill_id))
            if row:
                classes.add(row["charclass"])
        only = ""
        if len(classes) == 1 and next(iter(classes)) in CLASS_ONLY_KEYS:
            only = self.s.get(CLASS_ONLY_KEYS[next(iter(classes))])
        else:
            problem("Random skill range covers several classes", e["code"])
        return f"+{to_int(e['par'], 1)} to random skill {only}".strip()

    def stat_line(self, e):
        row = self.isc.get(e["stat"])
        if not row:
            if e["stat"]:
                problem("Stat missing in ItemStatCost", e["stat"])
            return ""
        stat = e["stat"]
        if stat == "item_numsockets":                       # parameter, or min-max
            n = to_int(e["par"])
            value = str(n) if n is not None else span(e["lo"] or 0, e["hi"] or 0)
            return f"{self.s.get('Socketable')} ({value})"
        if stat in ("coldlength", "poisonlength"):          # no text of their own in the tables
            key = "StrSkill13" if stat == "coldlength" else "StrSkill14"
            secs = span((e["lo"] or 0) // 25, (e["hi"] or 0) // 25)
            return f"{self.s.get(key)} {secs} {self.s.get('StrSkill16')}"
        if stat == "item_charged_skill":                    # min = charges, max = level
            return (f"{sprintf(self.s.get('strChatLevel'), e['hi'])} {self.skill_name(e['par'])} "
                    f"{sprintf(self.s.get('ModStre10d'), e['lo'], e['lo'])}")
        if e.get("label"):                                  # enhanced damage
            return f"{signed(e['lo'], e['hi'])}% {self.s.get(e['label'])}"
        func = to_int(row["descfunc"])
        if func is None:
            return ""       # the game does not show this stat either
        return self.format(func, to_int(row["descval"], 0), row["descstrpos"], row["descstrneg"],
                           row["descstr2"], e, row)

    def format(self, func, descval, key_pos, key_neg, key_2, e, row):
        lo, hi, par = e["lo"], e["hi"], e["par"]
        if lo is None:
            lo = hi = to_int(par, 0)
        key = key_neg if (hi < 0 and key_neg) else key_pos
        text = self.s.get(key) if key else ""
        text2 = self.s.get(key_2) if key_2 else ""

        def place(value, extra=""):
            body = f"{text} {extra}".strip()
            if descval == 1:
                return f"{value} {body}".strip()
            if descval == 2:
                return f"{body} {value}".strip()
            return body

        if func in (1, 12):
            return place(signed(lo, hi))
        if func == 2:
            return place(span(lo, hi) + "%")
        if func == 3:
            return place(span(lo, hi))
        if func == 4:
            return place(signed(lo, hi) + "%")
        if func == 5:
            return place(span(lo * 100 // 128, hi * 100 // 128) + "%")
        if func in (6, 7, 8, 9):
            if row["op base"] == "level":
                return self.per_level(func, place, lo, row, text2)
            pct = "%" if func in (7, 8) else ""
            value = signed(lo, hi) if func in (6, 8) else span(lo, hi)
            return place(value + pct, text2)
        if func == 10:
            return place(span(lo * 100 // 128, hi * 100 // 128) + "%", text2)
        if func == 11:                                      # repairs 1 durability in 100/par seconds
            return sprintf(self.s.get("ModStre9u"), 1, 100 // lo if lo else 0)
        if func == 13:
            cls = to_int(par)
            if cls is None or not 0 <= cls < 7:
                return ""
            return with_value(self.s.get(CLASS_SKILL_KEYS[cls]), span(lo, hi))
        if func == 14:
            tab = to_int(par)
            if tab is None or not 0 <= tab < len(TAB_KEYS):
                problem("Unknown skill tab", str(par))
                return ""
            line = with_value(self.s.get(f"StrSklTabItem{TAB_KEYS[tab]}"), span(lo, hi))
            return f"{line} {self.s.get(CLASS_ONLY_KEYS[CLASS_CODES[tab // 3]])}".strip()
        if func == 15:                                      # min = chance, max = level
            return sprintf(text, lo, hi, self.skill_name(par))
        if func == 16:
            return sprintf(text, span(lo, hi), self.skill_name(par))
        if func in (17, 18):
            return place(signed(lo, hi) + ("%" if func == 18 else ""), "over time")
        if func == 19:
            return sprintf(text, span(lo, hi))
        if func == 20:
            return place(span(-hi, -lo) + "%")
        if func == 21:
            return place(span(-hi, -lo))
        if func == 22:
            return place(span(lo, hi) + "%", str(par))
        if func == 23:
            return place(span(lo, hi) + "%", self.monster_name(par))
        if func == 24:
            return sprintf(text, hi, self.skill_name(par), lo, lo)
        if func == 27:
            return f"{signed(lo, hi)} to {self.skill_name(par)} {self.class_only(par)}".strip()
        if func == 28:
            return f"{signed(lo, hi)} to {self.skill_name(par)}"
        problem("Description function not handled", f"descfunc {func} (stat {e['stat']})")
        return place(span(lo, hi))

    def per_level(self, func, place, param, row, text2):
        """Per-level stats: the table value is divided by 2^(op param)."""
        per = param / (2 ** to_int(row["op param"], 0))
        pct = "%" if func in (7, 8) else ""
        sign = "+" if func in (6, 8) else ""
        value = f"{sign}{math.floor(per)}-{math.floor(per * 99)}{pct}"
        return f"{place(value, text2)} ({num(per)} per level)"


# --------------------------------------------------------------------------
# item pictures
# --------------------------------------------------------------------------
class Pictures:
    def __init__(self):
        folder = find_ci(ROOT, "images")
        self.files = {}
        if folder:
            self.files = {p.stem.lower(): p for p in folder.iterdir() if p.suffix.lower() == ".png"}
        if not self.files:
            problem("Pictures skipped", "no PNG files in images/")
        self.done = {}

    def get(self, name):
        name = (name or "").lower()
        if not name or not self.files:
            return ""
        if name not in self.done:
            src = self.files.get(name)
            self.done[name] = ""
            if src is None:
                problem("Picture file missing", f"{name}.png")
            else:
                (OUT / "img").mkdir(exist_ok=True)
                shutil.copyfile(src, OUT / "img" / f"{name}.png")
                self.done[name] = f"img/{name}.png"
        return self.done[name]


    def get_cutout(self, name):
        """Same picture with the black background made see-through (saved as <name>_a.png)."""
        name = (name or "").lower()
        src = self.files.get(name)
        if src is None:
            if name:
                problem("Picture file missing", f"{name}.png")
            return ""
        try:
            width, height, pixels = png_read(src.read_bytes())
        except ValueError as err:
            problem("Picture kept with black background", f"{name}.png ({err})")
            return self.get(name)
        # only black that touches the edge is background; dark spots inside the item stay
        todo = [(x, y) for x in range(width) for y in (0, height - 1)]
        todo += [(x, y) for y in range(height) for x in (0, width - 1)]
        while todo:
            x, y = todo.pop()
            at = (y * width + x) * 4
            if 0 <= x < width and 0 <= y < height and pixels[at:at + 4] == b"\x00\x00\x00\xff":
                pixels[at + 3] = 0
                todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        (OUT / "img").mkdir(exist_ok=True)
        (OUT / "img" / f"{name}_a.png").write_bytes(png_write(width, height, pixels))
        return f"img/{name}_a.png"


def png_read(raw):
    """Minimal PNG reader: 8-bit RGB or RGBA, not interlaced. Returns width, height, RGBA bytes."""
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    at, data, head = 8, b"", None
    while at < len(raw):
        size, tag = struct.unpack_from(">I4s", raw, at)
        body = raw[at + 8:at + 8 + size]
        if tag == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif tag == b"IDAT":
            data += body
        at += 12 + size
    width, height, depth, colour, _comp, _filt, interlace = head
    if depth != 8 or colour not in (2, 6) or interlace:
        raise ValueError("unsupported PNG variant")
    n = 4 if colour == 6 else 3
    stride = width * n
    flat = zlib.decompress(data)
    out = bytearray()
    prev = bytearray(stride)
    for y in range(height):
        kind = flat[y * (stride + 1)]
        line = bytearray(flat[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            left = line[i - n] if i >= n else 0
            up = prev[i]
            up_left = prev[i - n] if i >= n else 0
            if kind == 1:
                line[i] = (line[i] + left) & 255
            elif kind == 2:
                line[i] = (line[i] + up) & 255
            elif kind == 3:
                line[i] = (line[i] + (left + up) // 2) & 255
            elif kind == 4:
                p = left + up - up_left
                pa, pb, pc = abs(p - left), abs(p - up), abs(p - up_left)
                best = left if pa <= pb and pa <= pc else up if pb <= pc else up_left
                line[i] = (line[i] + best) & 255
        prev = line
        if n == 4:
            out += line
        else:
            for i in range(0, stride, 3):
                out += line[i:i + 3] + b"\xff"
    return width, height, out


def png_write(width, height, rgba):
    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))

    rows = b"".join(b"\x00" + bytes(rgba[y * width * 4:(y + 1) * width * 4]) for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


# --------------------------------------------------------------------------
# attack speed
# --------------------------------------------------------------------------
ANIM_CLASSES = [("AM", "Amazon"), ("SO", "Sorceress"), ("NE", "Necromancer"), ("PA", "Paladin"),
                ("BA", "Barbarian"), ("DZ", "Druid"), ("AI", "Assassin")]


def load_animdata():
    """CofName = character (2 letters) + animation mode (2) + weapon class (3)."""
    path = find_ci(ROOT, "AnimData.txt") or find_ci(DATA, "global", "AnimData.txt")
    if path is None:
        problem("Attack speed skipped", "AnimData.txt not found")
        return {}
    out = {}
    for r in read_rows(path):
        cof = r["CofName"].upper()
        frames, speed = to_int(r["FramesPerDirection"]), to_int(r["AnimationSpeed"])
        if len(cof) >= 7 and frames and speed:
            out[(cof[:2], cof[2:4], cof[4:7])] = (frames, speed)
    return out


def attack_frames(frames_per_dir, anim_speed, weapon_speed, gear_ias=0, skill_ias=0, start_frame=0):
    """Frames per attack. Formula from AttackSpeedHandler.php of the old d2doc project."""
    rate = math.floor(anim_speed * (100 + skill_ias + math.floor(120 * gear_ias / (120 + gear_ias))
                                    - weapon_speed) / 100)
    if rate <= 0:
        return None
    return math.ceil(256 * (frames_per_dir - start_frame) / rate) - 1


def weapon_speeds(base, anim):
    """For one weapon: per weapon class and character, frames per attack and the IAS steps."""
    out = []
    speed = to_int(base["speed"], 0)
    for wclass in dict.fromkeys(w.upper() for w in (base["wclass"], base["2handedwclass"]) if w):
        rows = []
        for code, cls in ANIM_CLASSES:
            got = anim.get((code, "A1", wclass))
            if not got:
                continue
            steps, last = [], None
            for ias in range(0, 501):
                frames = attack_frames(got[0], got[1], speed, ias)
                if frames and frames != last:
                    steps.append([ias, frames])
                    last = frames
            if steps:
                rows.append([cls, steps])
        if rows:
            out.append(dict(wclass=wclass, rows=rows))
    return out


# --------------------------------------------------------------------------
# collect items
# --------------------------------------------------------------------------
TIER_ORDER = {"Normal": 0, "Exceptional": 1, "Elite": 2, "": 3}


def is_a(g, code, target, depth=0):
    """ItemTypes.txt hierarchy: is type `code` the same as, or a child of, `target`?"""
    if code == target:
        return True
    row = g.types.get(code)
    if not row or depth > 8:
        return False
    return any(is_a(g, parent, target, depth + 1) for parent in (row["Equiv1"], row["Equiv2"]) if parent)


def load_automods(g):
    """AutoMagic.txt: bonuses every item of a base gets (column 'auto prefix')."""
    groups = {}
    for r in load_table("AutoMagic.txt"):
        if r["group"]:
            mods = [(r[f"mod{n}code"], r[f"mod{n}param"], r[f"mod{n}min"], r[f"mod{n}max"])
                    for n in range(1, 4) if r[f"mod{n}code"]]
            groups.setdefault(r["group"], []).append((to_int(r["level"], 1), g.describe(mods)))
    return groups


def base_entry(g, pics, anim, automods, code):
    b = g.bases[code]
    kind = b["_kind"]
    type_row = g.types.get(b["type"]) or Row()
    tier = ""
    if b["normcode"]:
        tier = ("Elite" if code == b["ultracode"] != b["normcode"] else
                "Exceptional" if code == b["ubercode"] != b["normcode"] else "Normal")

    stats = []

    def dmg(label, lo, hi):
        lo, hi = to_int(b[lo], 0), to_int(b[hi], 0)
        if hi:
            stats.append(f"{label}: {lo} to {hi}")

    if kind == "Weapon":
        if b["2handed"] != "1" or b["1or2handed"] == "1":
            dmg("One-Hand Damage", "mindam", "maxdam")
        dmg("Two-Hand Damage", "2handmindam", "2handmaxdam")
        dmg("Throw Damage", "minmisdam", "maxmisdam")
    elif kind == "Armor":
        lo, hi = to_int(b["minac"], 0), to_int(b["maxac"], 0)
        if hi:
            stats.append(f"Defense: {span(lo, hi)}")
        if to_int(b["block"], 0):
            stats.append(f"Chance to Block: {b['block']}%")
        if is_a(g, b["type"], "boot"):
            dmg("Kick Damage", "mindam", "maxdam")
        elif is_a(g, b["type"], "shld"):
            dmg("Smite Damage", "mindam", "maxdam")
    if kind in ("Weapon", "Armor"):
        if b["nodurability"] == "1":
            stats.append("Indestructible")
        elif to_int(b["durability"], 0):
            stats.append(f"Durability: {b['durability']}")
    if kind == "Weapon":
        stats.append(f"Weapon Speed: {to_int(b['speed'], 0)}")

    mods = []
    if kind == "Weapon" and is_a(g, b["type"], "blun"):
        mods.extend(g.describe([("dmg-undead", "", "50", "50")]))      # built into the game for blunt weapons
    rows = automods.get(b["auto prefix"], [])
    if len(rows) == 1:
        mods.extend(rows[0][1])
    else:
        for level, lines in rows:
            mods.append(f"Item level {level}+: " + ", ".join(lines))

    gems = to_int(b["gemsockets"], 0)
    caps = [to_int(type_row[c], 0) for c in ("MaxSock1", "MaxSock25", "MaxSock40")]
    sockets = [min(gems, c) for c in caps] if kind in ("Weapon", "Armor") else [0, 0, 0]

    only = type_row["Class"]
    return dict(
        code=code,
        name=g.base_name(code),
        # rings, amulets, jewels and charms take their picture from the item type, not from the base
        img=pics.get(type_row["InvGfx1"] if to_int(type_row["VarInvGfx"], 0) else b["invfile"]),
        kind=kind,
        type=g.type_name(b["type"]),
        tier=tier,
        qlvl=to_int(b["level"], 0),
        req=to_int(b["levelreq"], 0),
        str=to_int(b["reqstr"], 0),
        dex=to_int(b["reqdex"], 0),
        sock=sockets,
        stats=stats,
        mods=mods,
        only=g.s.get(CLASS_ONLY_KEYS[only]) if only in CLASS_ONLY_KEYS else "",
        speed=dict(speed=to_int(b["speed"], 0), sets=weapon_speeds(b, anim)) if kind == "Weapon" and anim else None,
        listed=kind in ("Weapon", "Armor") and b["spawnable"] == "1",
    )


def requirement_change(g, props):
    """'Requirements -X%' on the item: returns (lowest, highest) percent."""
    lo = hi = 0
    for code, _par, pmin, pmax in props:
        prop = g.props.get(code.lower())
        if prop and prop["stat1"] == "item_req_percent":
            a, b = to_int(pmin, 0), to_int(pmax, 0)
            lo, hi = lo + min(a, b), hi + max(a, b)
    return lo, hi


def scaled(value, pct):
    return max(int(value + value * pct / 100), 0)


def collect_uniques(g, bases):
    out = []
    for r in load_table("UniqueItems.txt"):
        if r["enabled"] != "1" or not r["code"]:
            continue
        if r["code"] not in bases:
            problem("Unique item with unknown base", f"{r['index']} ({r['code']})")
            continue
        base = bases[r["code"]]
        props = [(r[f"prop{n}"], r[f"par{n}"], r[f"min{n}"], r[f"max{n}"])
                 for n in range(1, 13) if r[f"prop{n}"] and not r[f"prop{n}"].startswith("*")]
        pct_lo, pct_hi = requirement_change(g, props)
        out.append(dict(
            name=g.s.get(r["index"], r["index"]),
            bc=r["code"],
            kind=base["kind"], type=base["type"], tier=base["tier"],
            lvl=to_int(r["lvl"], 0),
            req=to_int(r["lvl req"], 0),
            str=[scaled(base["str"], pct_lo), scaled(base["str"], pct_hi)],
            dex=[scaled(base["dex"], pct_lo), scaled(base["dex"], pct_hi)],
            img=g.pics.get(r["invfile"] or g.bases[r["code"]]["uniqueinvfile"]) or base["img"],
            props=g.describe(props),
        ))
    return out


def collect_runewords(g):
    out = []
    for r in load_table("Runes.txt"):
        if r["complete"] != "1":
            continue
        runes = [r[f"Rune{n}"] for n in range(1, 7) if r[f"Rune{n}"]]
        props = [(r[f"T1Code{n}"], r[f"T1Param{n}"], r[f"T1Min{n}"], r[f"T1Max{n}"])
                 for n in range(1, 8) if r[f"T1Code{n}"]]
        reqs = [to_int(g.bases[c]["levelreq"], 0) for c in runes if c in g.bases]
        out.append(dict(
            name=g.s.get(r["Name"], r["Rune Name"] or r["Name"]),
            runes=[g.base_name(c).replace(" Rune", "") for c in runes],
            types=[g.type_name(r[f"itype{n}"]) for n in range(1, 7) if r[f"itype{n}"]],
            sockets=len(runes),
            req=max(reqs) if reqs else 0,
            props=g.describe(props),
        ))
    return out


def collect_socketables(g):
    """Gems.txt holds both gems and runes: what each gives in a weapon, armor/helm, shield."""
    runes, gems = [], []
    for r in load_table("Gems.txt"):
        b = g.bases.get(r["code"])
        if not b:
            continue

        def mods(prefix):
            return g.describe([(r[f"{prefix}Mod{n}Code"], r[f"{prefix}Mod{n}Param"],
                                r[f"{prefix}Mod{n}Min"], r[f"{prefix}Mod{n}Max"])
                               for n in range(1, 4) if r[f"{prefix}Mod{n}Code"]])

        entry = dict(
            name=g.base_name(r["code"]),
            img=g.pics.get(b["invfile"]),
            type=g.type_name(b["type"]),
            req=to_int(b["levelreq"], 0),
            weapon=mods("weapon"), armor=mods("helm"), shield=mods("shield"),
        )
        (runes if b["type"] == "rune" else gems).append(entry)
    return runes, gems


# --------------------------------------------------------------------------
# page
# --------------------------------------------------------------------------
PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Item documentation</title>
<style>
  :root { --bg:#111; --card:#1b1b1b; --line:#3a3a3a; --text:#d6d6d6; --dim:#9a9a9a;
          --unique:#d2bc82; --magic:#8f8fff; --rune:#ffa500; --white:#f2f2f2; --red:#ff6b6b; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font:18px/1.45 serif; }
  header { position:sticky; top:0; background:#000; border-bottom:1px solid var(--line); padding:12px 18px; z-index:2; }
  h1 { margin:0 0 10px; font-size:24px; color:var(--unique); font-weight:normal; }
  .bar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-top:8px; }
  button, select, input { background:#222; color:var(--text); border:1px solid var(--line); padding:8px 12px;
                          font:inherit; border-radius:3px; }
  button { cursor:pointer; }
  button.on { border-color:var(--unique); color:var(--unique); }
  input[type=search] { flex:1 1 260px; min-width:0; }
  input[type=checkbox] { width:18px; height:18px; vertical-align:-3px; padding:0; }
  label { color:var(--dim); font-size:15px; white-space:nowrap; }
  .ilvl { display:none; }
  .show-ilvl .ilvl { display:block; }
  #count { color:var(--dim); font-size:15px; }
  .wrap { display:flex; align-items:flex-start; }
  main { flex:0 0 66%; display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:12px; padding:16px; }
  aside { flex:1 1 0; min-width:0; position:sticky; padding:16px 18px 40px 18px; overflow:auto;
          border-left:2px solid #b0b0b0; min-height:100vh; }
  .card { background:var(--card); border:1px solid var(--line); padding:14px 10px; text-align:center; overflow-wrap:anywhere; }
  .card img, aside img { display:block; margin:0 auto 10px; image-rendering:pixelated; }
  .name { color:var(--unique); font-size:22px; line-height:1.25; }
  .white .name { color:var(--white); }
  .base { color:var(--unique); opacity:.85; }
  a.base, .name.link { cursor:pointer; text-decoration:underline dotted; text-underline-offset:4px; }
  a.base:hover, .name.link:hover { opacity:1; color:#fff; }
  .req { color:var(--white); margin:8px 0; }
  .stat { color:var(--white); }
  .runes { color:var(--rune); margin:4px 0; }
  .prop { color:var(--magic); }
  .only { color:var(--red); }
  .slot { color:var(--dim); margin-top:8px; font-size:15px; text-transform:uppercase; letter-spacing:.06em; }
  .hint { color:var(--dim); padding:40px 10px; text-align:center; }
  .crumb { color:var(--dim); font-size:15px; margin:2px 0 8px; }
  aside h2 { font-size:19px; font-weight:normal; color:var(--unique); margin:22px 0 4px; text-align:center; }
  aside .box { background:var(--card); border:1px solid var(--line); padding:18px; text-align:center; }
  table { border-collapse:collapse; width:100%; margin-top:6px; font-size:16px; text-align:left; }
  td, th { border-top:1px solid var(--line); padding:6px 8px; vertical-align:top; font-weight:normal; }
  th { color:var(--dim); }
  td.n { white-space:nowrap; color:var(--white); }
  .empty { padding:40px; color:var(--dim); grid-column:1/-1; text-align:center; }
  /* background of the cube recipes panel only: change this one value */
  .wide { --recipes-bg:#000; background:var(--recipes-bg); grid-column:1/-1; padding:20px; text-align:left; color:#f1ead9; }
  .wide h2 { font-size:22px; font-weight:normal; color:var(--unique); margin:26px 0 0; }
  .wide table { font-size:18px; margin-top:8px; width:auto; }
  .wide td, .wide th { padding:6px 14px 6px 0; white-space:nowrap; vertical-align:middle; }
  .ico { display:inline-block; vertical-align:middle; margin:0 8px 0 4px; }
  .q-magic { --glow:rgb(20,150,255); }
  .q-rare { --glow:rgb(255,238,0); }
  .q-unique { --glow:rgb(176,112,48); }
  .ico[class*="q-"] img { filter:drop-shadow(0 0 3px var(--glow)) drop-shadow(0 0 3px var(--glow)); }
  .qw { color:var(--glow); }
  .qw.q-rare { color:rgb(157 150 0); }
  img.mini { display:block; height:32px; width:auto; margin:0; image-rendering:pixelated; }
  @media (max-width:1300px) { .wrap { display:block; } main { grid-template-columns:repeat(2, minmax(0, 1fr)); }
                              aside { position:static; padding:16px; border-left:none; min-height:0; border-top:2px solid #b0b0b0; } }
</style>
</head>
<body>
<header>
  <h1>Item documentation</h1>
  <div class="bar" id="tabs"></div>
  <div class="bar">
    <select id="f-kind"></select>
    <select id="f-type"></select>
    <select id="f-tier"></select>
    <label>Sort <select id="sort"></select></label>
    <label><input id="ilvl" type="checkbox"> Item level</label>
    <input id="q" type="search" placeholder="Search name or property...">
    <span id="count"></span>
  </div>
</header>
<div class="wrap">
  <main id="list"></main>
  <aside id="side"></aside>
</div>
<script>
const DATA = /*DATA*/;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const TABS = [["u", "Unique items"], ["r", "Runewords"], ["b", "Base items"], ["n", "Runes"], ["g", "Gems"],
              ["c", "Cube recipes"]];
const BASE_LIST = Object.values(DATA.bases).filter(b => b.listed);
const SOURCE = { u: DATA.uniques, r: DATA.runewords, b: BASE_LIST, n: DATA.runes, g: DATA.gems, c: DATA.recipes };
const SORTS = [["", "Default"], ["req+", "Required level, low first"], ["req-", "Required level, high first"],
               ["str+", "Strength, low first"], ["str-", "Strength, high first"],
               ["dex+", "Dexterity, low first"], ["dex-", "Dexterity, high first"]];
const TIERS = ["Normal", "Exceptional", "Elite"];
let tab = "u";

const top1 = v => Array.isArray(v) ? v[1] : (v || 0);
const range = v => Array.isArray(v) ? (v[0] === v[1] ? String(v[0]) : Math.min(...v) + "-" + Math.max(...v)) : String(v);
const img = src => src ? `<img src="${esc(src)}" alt="" onload="this.width=this.naturalWidth*2">` : "";
const lines = (list, cls) => list.map(p => `<div class="${cls}">${esc(p)}</div>`).join("");

function reqs(i, sock, ilvl) {
  const out = [];
  if (ilvl) out.push(`<div class="ilvl">Item Level: ${ilvl}</div>`);
  if (i.req) out.push(`<div>Required Level: ${i.req}</div>`);
  if (top1(i.str)) out.push(`<div>Required Strength: ${esc(range(i.str))}</div>`);
  if (top1(i.dex)) out.push(`<div>Required Dexterity: ${esc(range(i.dex))}</div>`);
  if (sock && sock[2]) out.push(`<div>Max Sockets: ${sock[2]}</div>`);
  return `<div class="req">${out.join("")}</div>`;
}

function card(i) {
  if (tab === "u") {
    const b = DATA.bases[i.bc];
    return `<div class="card">${img(i.img)}<div class="name">${esc(i.name)}</div>
      <a class="base" data-base="${esc(i.bc)}">${esc(b.name)}</a>${reqs(i, b.sock, i.lvl)}${lines(i.props, "prop")}</div>`;
  }
  if (tab === "r") {
    return `<div class="card"><div class="name">${esc(i.name)}</div>
      <div class="runes">${esc(i.runes.join(" + "))}</div>
      <div class="req">${esc(i.types.join(", "))}<br>Sockets: ${i.sockets}<br>Required Level: ${i.req}</div>${lines(i.props, "prop")}</div>`;
  }
  if (tab === "b") {
    return `<div class="card white">${img(i.img)}<div class="name link" data-base="${esc(i.code)}">${esc(i.name)}</div>
      ${lines(i.stats, "stat")}${i.only ? `<div class="only">${esc(i.only)}</div>` : ""}${reqs(i, i.sock, i.qlvl)}${lines(i.mods, "prop")}</div>`;
  }
  const part = (title, list) => list.length ? `<div class="slot">${title}</div>${lines(list, "prop")}` : "";
  return `<div class="card white">${img(i.img)}<div class="name">${esc(i.name)}</div>
    ${i.req ? `<div class="req">Required Level: ${i.req}</div>` : ""}
    ${part("Weapons", i.weapon)}${part("Armor and helms", i.armor)}${part("Shields", i.shield)}</div>`;
}

function speedTables(s) {
  if (!s || !s.sets.length) return "";
  return s.sets.map(set => {
    const rows = set.rows.map(([cls, steps]) => {
      const first = steps[0][1];
      const rest = steps.slice(1).map(([ias, f]) => `<span class="n">${ias}%</span> &rarr; ${f}`).join(" &nbsp;·&nbsp; ");
      return `<tr><td class="n">${esc(cls)}</td><td class="n">${first} &nbsp;(${(25 / first).toFixed(2)}/s)</td><td>${rest}</td></tr>`;
    }).join("");
    return `<h2>Attack speed &ndash; ${esc(set.wclass)} (weapon speed ${s.speed})</h2>
      <table><tr><th>Class</th><th>Frames per attack</th><th>Increased Attack Speed needed &rarr; frames</th></tr>${rows}</table>`;
  }).join("");
}

function showBase(code) {
  const b = DATA.bases[code];
  if (!b) return;
  const crumb = [b.kind, b.type, b.tier].filter(Boolean).join(" · ");
  $("side").innerHTML = `<div class="box white">${img(b.img)}<div class="name">${esc(b.name)}</div>
    <div class="crumb">${esc(crumb)}</div>
    ${lines(b.stats, "stat")}${b.only ? `<div class="only">${esc(b.only)}</div>` : ""}${reqs(b, b.sock, b.qlvl)}${lines(b.mods, "prop")}</div>
    ${speedTables(b.speed)}`;
  $("side").scrollTop = 0;
}

function fill(sel, first, values) {
  const keep = sel.value;
  sel.innerHTML = `<option value="">${first}</option>` + values.map(v => `<option>${esc(v)}</option>`).join("");
  sel.value = values.includes(keep) ? keep : "";
}

function filters() {
  const all = SOURCE[tab], withKind = tab === "u" || tab === "b";
  $("f-kind").hidden = $("f-tier").hidden = !withKind;
  $("f-type").hidden = tab === "n" || tab === "c";
  if (withKind) {
    fill($("f-kind"), "All categories", [...new Set(all.map(i => i.kind))].sort());
    fill($("f-tier"), "All tiers", TIERS);
  }
  const kind = withKind ? $("f-kind").value : "";
  const set = new Set();
  all.forEach(i => { if (tab === "r") i.types.forEach(t => set.add(t)); else if (i.type && (!kind || i.kind === kind)) set.add(i.type); });
  fill($("f-type"), "All item types", [...set].sort());
  const canSort = k => k === "" || (k.startsWith("req") && tab !== "c") || withKind;
  const keep = $("sort").value;
  $("sort").innerHTML = SORTS.filter(s => canSort(s[0])).map(s => `<option value="${s[0]}">${s[1]}</option>`).join("");
  $("sort").value = canSort(keep) ? keep : "";
}

function draw() {
  const words = $("q").value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const kind = $("f-kind").hidden ? "" : $("f-kind").value, tier = $("f-tier").hidden ? "" : $("f-tier").value;
  const type = $("f-type").hidden ? "" : $("f-type").value;
  const all = SOURCE[tab];
  let hit = all.filter(i => {
    if (kind && i.kind !== kind) return false;
    if (tier && i.tier !== tier) return false;
    if (type && !(tab === "r" ? i.types.includes(type) : i.type === type)) return false;
    if (!words.length) return true;
    const hay = [i.name, i.out || "", i.bc ? DATA.bases[i.bc].name : "", ...(i.runes || []), ...(i.props || []), ...(i.stats || []),
                 ...(i.mods || []), ...(i.weapon || []), ...(i.armor || []), ...(i.shield || [])].join("\n").toLowerCase();
    return words.every(w => hay.includes(w));
  });
  const sort = $("sort").value;
  if (sort) {
    const key = sort.slice(0, 3), dir = sort.endsWith("+") ? 1 : -1;
    hit = hit.slice().sort((a, b) => dir * (top1(a[key]) - top1(b[key])));
  }
  $("count").textContent = hit.length + " of " + all.length;
  if (tab === "c" && hit.length) {
    const icons = DATA.recipeIcons.filter(i => i[1]).sort((a, b) => b[0].length - a[0].length);
    const find = new RegExp("\\b(?:(magic|rare|unique) )?(" + icons.map(i => i[0]).join("|") + ")", "gi");
    const pics = text => esc(text).replace(find, (all, quality, word) =>
      `<span class="ico${quality ? " q-" + quality.toLowerCase() : ""}"><img class="mini" src="${
        esc(icons.find(i => i[0].toLowerCase() === word.toLowerCase())[1])}" alt=""></span>${
        quality ? `<span class="qw q-${quality.toLowerCase()}">${quality}</span> ` : ""}${word}`);
    const tables = [...new Set(hit.map(r => r.group))].map(group => {
      const rows = hit.filter(r => r.group === group)
        .map(r => `<tr><td>${pics(r.name)}</td><td>&rarr;</td><td>${pics(r.out)}</td></tr>`).join("");
      return `<h2>${esc(group)}</h2><table><tr><th>Put into the Horadric Cube</th><th></th><th>Result</th></tr>${rows}</table>`;
    }).join("");
    $("list").innerHTML = `<div class="card wide">${DATA.recipeNotes.map(n => `<div>${esc(n)}</div>`).join("")}${tables}</div>`;
    return;
  }
  $("list").innerHTML = hit.map(card).join("") || '<div class="empty">Nothing found.</div>';
}

function pick(next) {
  tab = next;
  $("tabs").innerHTML = TABS.map(([id, text]) => `<button data-tab="${id}" class="${id === tab ? "on" : ""}">${text}</button>`).join("");
  filters(); draw();
}

function place() {
  const h = document.querySelector("header").offsetHeight;
  $("side").style.top = h + "px";
  $("side").style.maxHeight = "calc(100vh - " + h + "px)";
}

document.addEventListener("click", e => {
  const t = e.target.closest("[data-tab], [data-base]");
  if (!t) return;
  if (t.dataset.tab) pick(t.dataset.tab); else showBase(t.dataset.base);
});
$("q").oninput = draw;
$("ilvl").onchange = () => document.body.classList.toggle("show-ilvl", $("ilvl").checked);
$("sort").onchange = draw;
$("f-tier").onchange = draw;
$("f-type").onchange = draw;
$("f-kind").onchange = () => { filters(); draw(); };
window.addEventListener("resize", place);
$("side").innerHTML = '<div class="hint">Click the base name of an item (for example <i>Plate Mail</i>) to see the base item here, with its attack speed.</div>';
pick("u");
place();
</script>
</body>
</html>
"""


def main():
    g = Game()
    g.pics = Pictures()
    anim = load_animdata()
    automods = load_automods(g)

    bases = {}
    for code, row in g.bases.items():
        if row["_kind"] in ("Weapon", "Armor") and row["spawnable"] == "1":
            bases[code] = base_entry(g, g.pics, anim, automods, code)
    for r in load_table("UniqueItems.txt"):
        if r["enabled"] == "1" and r["code"] in g.bases and r["code"] not in bases:
            bases[r["code"]] = base_entry(g, g.pics, anim, automods, r["code"])
    bases = dict(sorted(bases.items(), key=lambda kv: (kv[1]["kind"], kv[1]["type"], kv[1]["qlvl"], kv[1]["name"])))

    uniques = sorted(collect_uniques(g, bases), key=lambda i: (i["kind"], i["type"], i["req"], i["name"]))
    runewords = sorted(collect_runewords(g), key=lambda i: (i["req"], i["name"]))
    runes, gems = collect_socketables(g)

    recipes = [dict(name=a, out=b, group=title)
               for title, rows in (("Sockets", RECIPES_SOCKETS), ("Reroll", RECIPES_REROLL)) for a, b in rows]
    data = json.dumps(dict(uniques=uniques, runewords=runewords, bases=bases, runes=runes, gems=gems,
                           recipes=recipes, recipeNotes=RECIPE_NOTES,
                           recipeIcons=[[word, g.pics.get_cutout(pic)] for word, pic in RECIPE_ICONS]),
                      ensure_ascii=False, separators=(",", ":"))
    (OUT / "index.html").write_text(PAGE.replace("/*DATA*/", data.replace("</", "<\\/")), encoding="utf-8")

    listed = sum(1 for b in bases.values() if b["listed"])
    print(f"Unique items: {len(uniques)}   Runewords: {len(runewords)}   Base items: {listed}   "
          f"Runes: {len(runes)}   Gems: {len(gems)}   Pictures: {sum(1 for v in g.pics.done.values() if v)}")
    print(f"Written: {OUT / 'index.html'}")
    if PROBLEMS:
        print("\nThings to look at:")
        for kind in sorted(PROBLEMS):
            items = sorted(PROBLEMS[kind])
            shown = ", ".join(items[:12]) + (f", ... (+{len(items) - 12} more)" if len(items) > 12 else "")
            print(f"  {kind} ({len(items)}): {shown}")


if __name__ == "__main__":
    main()
