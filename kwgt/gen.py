#!/usr/bin/env python3
"""Genera il widget KWGT "Coreano" (.kwgt per Pro + clip per versione free).

Uso: python kwgt/gen.py  -> scrive kwgt/dist/Coreano.kwgt e kwgt/dist/Coreano_clip.txt
La lista di riserva (offline) incorporata nel widget e' liste/a1-base.txt.
"""
import json, zipfile, sys, os
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "dist"
OUT.mkdir(exist_ok=True)

FONT = "kfile://org.kustom.provider/fonts/{}"
F_BOLD, F_MED, F_REG = (FONT.format(f"Pretendard-{w}.otf") for w in ("Bold", "Medium", "Regular"))

# --- dati -------------------------------------------------------------------
rows = [l.strip() for l in (ROOT.parent / "liste" / "a1-base.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
for r in rows:
    parts = r.split(";")
    assert len(parts) == 5 and all(p.strip() for p in parts), r
    assert not any(c in r for c in "$#[]"), r
WORDS = "\n".join(rows)


def field(k):
    return f'tc(split, tc(split, gv(lista), tc(utf, a), gv(i)), ";", {k})'


# --- helper moduli ------------------------------------------------------------
def text(expr, size, font, color="#FFFFFFFF", **extra):
    m = {"internal_type": "TextModule", "text_expression": expr, "text_size": size,
         "text_family": font, "paint_color": color, "text_align": "LEFT"}
    m.update(extra)
    return m


def gtoggle(name):
    return {"type": "SINGLE_TAP", "action": "SWITCH_GLOBAL", "switch": name,
            "switch_text": f"$if(gv({name})=on, off, on)$"}


def pill(label, gname):
    return {
        "internal_type": "OverlapLayerModule",
        "internal_title": f"Pillola {label}",
        "internal_events": [gtoggle(gname)],
        "viewgroup_items": [
            {"internal_type": "ShapeModule", "internal_title": "Fondo", "shape_type": "RECT",
             "shape_width": 74, "shape_height": 26, "shape_corners": 13, "paint_color": "#33FFFFFF",
             "internal_toggles": {"paint_color": 10},
             "internal_formulas": {"paint_color": f"$if(gv({gname})=on, gv(pillon), gv(pill))$"}},
            {"internal_type": "TextModule", "internal_title": "Etichetta", "text_expression": label,
             "text_size": 11.5, "text_family": F_MED, "paint_color": "#FFFFFFFF", "text_align": "CENTER",
             "position_anchor": "CENTER"},
        ],
    }


SEP = "  [c=#59FFFFFF]|[/c]  "
HIDDEN = '"·  ·  ·"'


def info_row(title, gname, value_expr, label, extra=None):
    expr = f"$if(gv({gname})=on, {value_expr}, {HIDDEN})$" + SEP + f"[f=freg][c=#D9FFFFFF]{label}[/c][/f]"
    m = text(expr, 14, F_MED, internal_title=title,
             text_size_type="FIXED_WIDTH", text_width=330, text_lines=3,
             internal_events=[gtoggle(gname)])
    if extra:
        m.update(extra)
    return m


# riga esempio: frase coreana + traduzione piccola sotto
ex_expr = (f"$if(gv(uso)=on, {field(3)}, {HIDDEN})$" + SEP + "[f=freg][c=#D9FFFFFF]Esempio[/c][/f]"
           + f"$if(gv(uso)=on, tc(utf, a) + \"[s=0.85][f=freg][c=#99FFFFFF]\" + {field(4)} + \"[/c][/f][/s]\", \"\")$")

TRANSLATE = ("https://translate.google.com/?sl=ko&tl=it&op=translate&text="
             f"$tc(url, {field(3)})$")

MODE_LABEL = ('$if(gv(mode)=giorno, "Parola del giorno", gv(mode)=sblocco, "Cambia allo sblocco", '
              '"Cambia al tocco")$  ·  $gv(i)+1$/$gv(n)$')

stack = {
    "internal_type": "StackLayerModule",
    "internal_title": "Colonna",
    "config_stacking": "VERTICAL_LEFT",
    "config_margin": 0,
    "viewgroup_items": [
        text(f"${field(0)}$", 40, F_BOLD, internal_title="Parola (tocca = avanti)",
             internal_events=[{"type": "SINGLE_TAP", "action": "TRIGGER_FLOW", "flow_id": "Favanti"}]),
        text(MODE_LABEL, 14, F_MED, "#A6FFFFFF", internal_title="Modalità (tocca = cambia)",
             position_padding_top=2, position_padding_bottom=14,
             internal_events=[{"type": "SINGLE_TAP", "action": "SWITCH_GLOBAL", "switch": "mode",
                               "switch_list": "NEXT"}]),
        {"internal_type": "StackLayerModule", "internal_title": "Pulsanti",
         "config_stacking": "HORIZONTAL_CENTER", "config_margin": 8,
         "position_padding_bottom": 16,
         "viewgroup_items": [pill("가 → ga", "rom"), pill("Significato", "ita"), pill("Esempio", "uso"),
             {"internal_type": "FontIconModule", "internal_title": "Aggiorna lista",
              "icon_set": "iconify://custom?name=Aggiorna", "icon_icon": "refresh#H4sIALjsFmsC/1XOTQqDMBAF4KsM07X5M4oU46KL7noIqalJmyaiqfH41YIFh7f6ePCmnuYelrfzk0IT43CmNKVEUk7C2FPBGKNrA2G2Ol3CopABAyHXIDyscwp98BphimN4aYWn6+92yJLtolHISfEnZ72+t4PCMXx8d+BnsH73ph7aaKBTeBMMuGgrqNZtDjwTJJdZQcoS6bElZ2kyuen2dfMFBt6RtN0AAAA=",
              "icon_color_mode": "COLORIZE", "icon_size": 20, "paint_color": "#D9FFFFFF",
              "position_padding_left": 6, "position_padding_right": 6,
              "internal_events": [{"type": "SINGLE_TAP", "action": "TRIGGER_FLOW", "flow_id": "Fscarica"}]}]},
        info_row("Riga lettura", "rom", field(1), "Lettura", {"position_padding_bottom": 8}),
        info_row("Riga significato", "ita", field(2), "Significato", {"position_padding_bottom": 8}),
        text(ex_expr, 14, F_MED, internal_title="Riga esempio (tocca = Traduttore)",
             text_size_type="FIXED_WIDTH", text_width=330, text_lines=4,
             internal_events=[gtoggle("uso")]),
    ],
}

def reset_actions(prefix):
    return [
        {"id": f"{prefix}r0", "type": "A_FORMULA", "params": {"formula": "off"}},
        {"id": f"{prefix}r1", "type": "A_GLOBAL", "params": {"global": "rom"}},
        {"id": f"{prefix}r2", "type": "A_GLOBAL", "params": {"global": "ita"}},
        {"id": f"{prefix}r3", "type": "A_GLOBAL", "params": {"global": "uso"}},
    ]


def advance(prefix):
    return [
        {"id": f"{prefix}a1", "type": "A_FORMULA", "params": {"formula": "$gv(cnt)+1$"}},
        {"id": f"{prefix}a2", "type": "A_GLOBAL", "params": {"global": "cnt"}},
    ] + reset_actions(prefix)


flows = [
    {"id": "Favanti", "name": "Avanti (tocco)", "t": [{"id": "T1", "type": "T_MANUAL"}], "a": advance("A")},
    {"id": "Fsblocco", "name": "Avanti (sblocco)",
     "t": [{"id": "T1", "type": "T_FORMULA",
            "params": {"formula": "$si(visible)*10 + si(locked)$", "trigger": "ON_CHANGE"}}],
     "a": [{"id": "Bs", "type": "A_STOP_IF",
            "params": {"mode": "EMPTY",
                       "formula": "$if(gv(mode)=sblocco & si(visible)=1 & si(locked)=0, 1, 0)$"}}]
          + advance("B")},
    {"id": "Fscarica", "name": "Scarica lista da GitHub",
     "t": [{"id": "T1", "type": "T_ONCE"}, {"id": "T2", "type": "T_MANUAL"},
           {"id": "T3", "type": "T_CRON", "params": {"cron_string": "17 6 * * *"}}],
     "a": [{"id": "E1", "type": "A_WGET", "params": {"uri": "$gv(url)$", "method": "GET"}},
           {"id": "E2", "type": "A_GLOBAL", "params": {"global": "remoto", "store_mode": "TEXT"}}]},
    {"id": "Fgiorno", "name": "Nuovo giorno: nascondi",
     "t": [{"id": "T1", "type": "T_FORMULA", "params": {"formula": "$df(D)$", "trigger": "ON_CHANGE"}}],
     "a": reset_actions("C")},
]

globals_list = {
    "url":    {"index": 1, "type": "TEXT", "title": "URL lista (raw GitHub)",
               "value": "https://raw.githubusercontent.com/sam951/coreano-widget/main/widget.txt"},
    "locale": {"index": 15, "type": "TEXT", "title": "Lista di riserva (offline)", "value": WORDS},
    "remoto": {"index": 16, "type": "TEXT", "title": "(interno) lista scaricata", "value": "-"},
    "lista":  {"index": 17, "type": "TEXT", "title": "(interno) lista attiva", "value": "", "toggles": 10,
               "global_formula": '$if(tc(count, gv(remoto), ";") >= 4, gv(remoto), gv(locale))$'},
    "mode":   {"index": 2, "type": "LIST", "title": "Modalità",
               "entries": "giorno##Parola del giorno,sblocco##Cambia allo sblocco,tocco##Cambia solo al tocco",
               "value": "giorno"},
    "alone":  {"index": 3, "type": "COLOR", "title": "Colore alone", "value": "#E0000000"},
    "alonesf": {"index": 18, "type": "NUMBER", "title": "Intensità alone (sfocatura)", "min": 0, "max": 200, "value": 70},
    "pill":   {"index": 4, "type": "COLOR", "title": "Pillola", "value": "#33FFFFFF"},
    "pillon": {"index": 5, "type": "COLOR", "title": "Pillola attiva", "value": "#80FFFFFF"},
    "fbold":  {"index": 6, "type": "FONT", "title": "Font titolo", "value": F_BOLD},
    "fmed":   {"index": 7, "type": "FONT", "title": "Font testo", "value": F_MED},
    "freg":   {"index": 8, "type": "FONT", "title": "Font etichette", "value": F_REG},
    "cnt":    {"index": 9, "type": "TEXT", "title": "(interno) contatore", "value": "0"},
    "rom":    {"index": 10, "type": "TEXT", "title": "(interno) lettura", "value": "off"},
    "ita":    {"index": 11, "type": "TEXT", "title": "(interno) significato", "value": "off"},
    "uso":    {"index": 12, "type": "TEXT", "title": "(interno) esempio", "value": "off"},
    "n":      {"index": 13, "type": "TEXT", "title": "(interno) totale", "value": "1", "toggles": 10,
               "global_formula": '$mu(floor, tc(count, gv(lista), ";") / 4)$'},
    "i":      {"index": 14, "type": "TEXT", "title": "(interno) indice", "value": "0", "toggles": 10,
               "global_formula": "$(if(gv(mode)=giorno, df(D), 0) + gv(cnt)) % gv(n)$"},
}

# collega i font del testo ai FONT globali

def bind_fonts(m):
    if m.get("internal_type") == "TextModule":
        g = {F_BOLD: "fbold", F_MED: "fmed", F_REG: "freg"}[m["text_family"]]
        m.setdefault("internal_toggles", {})["text_family"] = 100
        m.setdefault("internal_globals", {})["text_family"] = g
    for c in m.get("viewgroup_items", []):
        bind_fonts(c)


bind_fonts(stack)


def add_shadow(m):
    if m.get("internal_type") in ("TextModule", "FontIconModule") and m.get("internal_title") != "Etichetta":
        m.update({"fx_shadow": "OUTER", "fx_shadow_color": "#E0000000", "fx_shadow_blur": 70,
                  "fx_shadow_distance": 0})
        m.setdefault("internal_toggles", {}).update({"fx_shadow_color": 100, "fx_shadow_blur": 100})
        m.setdefault("internal_globals", {}).update({"fx_shadow_color": "alone", "fx_shadow_blur": "alonesf"})
    for c in m.get("viewgroup_items", []):
        add_shadow(c)

# Riga esempio: testo (tocco = mostra/nascondi) + icona "ascolta" accanto, visibile solo se l'esempio
# è mostrato. Nessuna area sovrapposta: l'evento OPEN_LINK sta sull'icona stessa.
import gzip, base64
SPEAKER = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" '
           'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6"/>'
           '<path d="M18 6.5a7.5 7.5 0 0 1 0 11"/></svg>')
spk = base64.b64encode(gzip.compress(SPEAKER.encode(), mtime=0)).decode()
ex_text = stack["viewgroup_items"].pop()
ex_text["text_width"] = 300
ex_text["internal_events"] = [gtoggle("uso")]
ex_text["internal_title"] = "Testo esempio"
ex_group = {
    "internal_type": "StackLayerModule", "internal_title": "Riga esempio",
    "config_stacking": "HORIZONTAL_TOP", "config_margin": 4,
    "viewgroup_items": [
        ex_text,
        {"internal_type": "OverlapLayerModule", "internal_title": "Ascolta (visibile con esempio)",
         "internal_toggles": {"config_visible": 10},
         "internal_formulas": {"config_visible": "$if(gv(uso)=on, ALWAYS, REMOVE)$"},
         "viewgroup_items": [
             {"internal_type": "FontIconModule", "internal_title": "Ascolta su Traduttore",
              "icon_set": "iconify://custom?name=Ascolta", "icon_icon": "speaker#" + spk,
              "icon_color_mode": "COLORIZE", "icon_size": 20, "paint_color": "#D9FFFFFF",
              "internal_events": [{"type": "SINGLE_TAP", "action": "OPEN_LINK", "url": TRANSLATE}]}]},
    ],
}
stack["viewgroup_items"].append(ex_group)
add_shadow(stack)

komp = {
    "internal_type": "KomponentModule",
    "internal_title": "Coreano",
    "internal_description": "Parola coreana con lettura, significato ed esempio",
    "internal_locked": "false",
    "position_anchor": "TOPLEFT",
    "globals_list": globals_list,
    "internal_flows": flows,
    "viewgroup_items": [stack],
}

# --- output -------------------------------------------------------------------
clip = {"clip_version": 1, "clip_cut": [], "clip_modules": [komp]}
clip_txt = "##KUSTOMCLIP##\n" + json.dumps(clip, ensure_ascii=False, indent=1) + "\n##KUSTOMCLIP##\n"
(OUT / "Coreano_clip.txt").write_text(clip_txt, encoding="utf-8")

preset = {
    "preset_info": {"version": 17, "title": "Coreano", "description": "Widget studio coreano",
                    "author": "Sam", "email": "", "release": 382621115, "width": 0, "height": 0,
                    "features": "", "locked": False, "pflags": 0},
    "preset_root": {"internal_type": "RootLayerModule",
                    "internal_events": [{"type": "SINGLE_TAP", "action": "KUSTOM_ACTION"}],
                    "viewgroup_items": [komp]},
}
with zipfile.ZipFile(OUT / "Coreano.kwgt", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("preset.json", json.dumps(preset, ensure_ascii=False, indent=2))
    for f in sorted((ROOT / "fonts").glob("*.otf")):
        z.write(f, f"fonts/{f.name}")
    for t in ("preset_thumb_portrait.jpg", "preset_thumb_landscape.jpg"):
        if (OUT / t).exists():
            z.write(OUT / t, t)

print(len(rows), "parole;", "clip", len(clip_txt), "byte")
