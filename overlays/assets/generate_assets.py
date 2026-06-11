"""
ICC Prayer Kit — Générateur d'assets PNG
Génère : previews overlays, fonds, logos, éléments séparés
"""

from PIL import Image, ImageDraw, ImageFilter
import os, math

BASE   = os.path.dirname(os.path.abspath(__file__))
ROOT   = os.path.dirname(BASE)
W, H   = 1920, 1080
THUMB  = (960, 540)

# ── Palette ICC ──────────────────────────────────────────────
DARK    = (13, 4, 0)
DARK2   = (16, 6, 0)
DARK3   = (26, 8, 0)
ORANGE  = (255, 140, 0)
ORANGE2 = (255, 107, 0)
GOLD    = (255, 179, 71)
WHITE   = (255, 255, 255)
RED     = (192, 57, 43)
TRANS   = (0, 0, 0, 0)

# ── Utilitaires ──────────────────────────────────────────────

def new_opaque(w=W, h=H):
    return Image.new("RGBA", (w, h), DARK + (255,))

def new_transparent(w=W, h=H):
    return Image.new("RGBA", (w, h), TRANS)

def add_radial(img, cx_pct, cy_pct, rx, ry, color, alpha_max=60):
    cx, cy = int(img.width * cx_pct), int(img.height * cy_pct)
    layer  = Image.new("RGBA", img.size, (0,0,0,0))
    dr     = ImageDraw.Draw(layer)
    steps  = 30
    for i in range(steps, 0, -1):
        t = i / steps
        a = int(alpha_max * (1 - t**1.5))
        ellipse = [cx - rx*t, cy - ry*t, cx + rx*t, cy + ry*t]
        dr.ellipse(ellipse, fill=color + (a,))
    return Image.alpha_composite(img, layer)

def draw_orange_bars(img):
    draw = ImageDraw.Draw(img)
    for y, h_bar in [(0, 5), (H-5, 5)]:
        for x in range(W):
            t   = x / W
            fac = max(0.0, min(1.0, (0.5 - abs(t - 0.5)) / 0.35))
            r   = int(ORANGE[0] * fac + GOLD[0] * fac * 0.3)
            g   = int(ORANGE[1] * fac)
            b   = int(ORANGE[2] * fac)
            a   = int(255 * fac)
            draw.line([(x, y), (x, y + h_bar - 1)], fill=(r, g, b, a))
    return img

def draw_label(img, text, x, y, size=28, color=WHITE, alpha=255):
    draw = ImageDraw.Draw(img)
    rgba = color + (alpha,) if len(color) == 3 else color
    draw.text((x, y), text, fill=rgba)
    return img

def icc_bg_main():
    """Fond brun-orange centré (utilisé par 08_verse, 12_pause…)"""
    img = new_opaque()
    img = add_radial(img, 0.5, 0.5, 1000, 600, (255,100,0), 55)
    img = add_radial(img, 0.1, 0.2,  500, 400, (255, 80,0), 25)
    img = add_radial(img, 0.9, 0.8,  400, 400, (200, 60,0), 18)
    return img

def icc_bg_split():
    """Fond brun-orange gauche (utilisé par 09_prayer)"""
    img = new_opaque()
    img = add_radial(img, 0.2, 0.5,  900, 700, (255,100,0), 45)
    img = add_radial(img, 0.9, 0.3,  600, 500, (180, 60,0), 30)
    return img

def icc_bg_warm():
    """Fond très chaud avec soleil (01_waiting, 05_outro)"""
    img = new_opaque()
    img = add_radial(img, 0.5, 0.45, 500, 500, (255,140, 0), 80)
    img = add_radial(img, 0.5, 0.45, 800, 700, (255, 80, 0), 50)
    img = add_radial(img, 0.5, 0.45,1100, 900, (200, 50, 0), 25)
    return img

def draw_badge(img, text1, text2, x, y):
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([x, y, x+180, y+56], radius=10,
                            fill=(255,149,0,230))
    draw.text((x+90, y+10), text1, fill=(255,255,255,200), anchor="mt")
    draw.text((x+90, y+28), text2, fill=WHITE+(255,), anchor="mt")

def draw_icc_logo(img, x=60, y=20):
    draw = ImageDraw.Draw(img)
    draw.ellipse([x, y+8, x+40, y+48], outline=WHITE+(100,), width=1)
    draw.text((x+52, y+8),  "IMPACT CENTRE CHRÉTIEN", fill=WHITE+(120,))
    draw.text((x+52, y+26), "BORDEAUX-VILLE",          fill=WHITE+(220,))

def draw_live_badge(img):
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([W-260, 20, W-60, 60], radius=20,
                            fill=(255,68,68,50), outline=(255,68,68,120), width=1)
    draw.ellipse([W-240, 34, W-224, 50], fill=(255,68,68,255))
    draw.text((W-216, 40), "EN DIRECT", fill=(255,102,102,255), anchor="lm")

def save(img, path, thumb=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if thumb:
        t = img.resize(THUMB, Image.LANCZOS)
        t.save(path)
    else:
        img.save(path)
    print(f"  ✓ {os.path.relpath(path, ROOT)}")

# ══════════════════════════════════════════════════════════════
#  FONDS RÉUTILISABLES
# ══════════════════════════════════════════════════════════════

def gen_backgrounds():
    print("\n── Fonds ──")
    p = os.path.join(BASE, "backgrounds")

    img = icc_bg_main()
    img = draw_orange_bars(img)
    save(img, f"{p}/bg_verse_main.png", thumb=False)

    img = icc_bg_split()
    img = draw_orange_bars(img)
    save(img, f"{p}/bg_prayer_split.png", thumb=False)

    img = icc_bg_warm()
    img = draw_orange_bars(img)
    save(img, f"{p}/bg_warm_sun.png", thumb=False)

    # Fond sombre minimal (transparent-ready)
    img = new_opaque()
    img = add_radial(img, 0.5, 0.5, 900, 600, (255, 80, 0), 20)
    save(img, f"{p}/bg_dark_minimal.png", thumb=False)

# ══════════════════════════════════════════════════════════════
#  LOGO ICC PNG
# ══════════════════════════════════════════════════════════════

def gen_logo():
    print("\n── Logo ──")
    p = os.path.join(BASE, "logos")

    # Logo sur fond transparent
    for size in [40, 80, 160]:
        img  = Image.new("RGBA", (size*5, size), (0,0,0,0))
        draw = ImageDraw.Draw(img)
        cx, cy, r = size//2, size//2, size//2 - 2
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=WHITE+(180,), width=max(1, size//40))
        draw.text((size+10, size//4),    "IMPACT CENTRE CHRÉTIEN", fill=WHITE+(160,))
        draw.text((size+10, size//4+size//3), "BORDEAUX-VILLE",     fill=WHITE+(230,))
        save(img, f"{p}/icc_logo_{size}px.png", thumb=False)

    # Logo sur fond sombre (carte)
    img  = Image.new("RGBA", (480, 80), DARK + (255,))
    draw = ImageDraw.Draw(img)
    draw.ellipse([8, 8, 68, 72], outline=WHITE+(180,), width=1)
    draw.text((88, 12), "IMPACT CENTRE CHRÉTIEN", fill=WHITE+(140,))
    draw.text((88, 38), "BORDEAUX-VILLE",          fill=WHITE+(240,))
    save(img, f"{p}/icc_logo_banner.png", thumb=False)

# ══════════════════════════════════════════════════════════════
#  PREVIEWS — 12 overlays
# ══════════════════════════════════════════════════════════════

OVERLAY_INFO = [
    ("01", "Attente",           "Plein écran · Compte à rebours", "full",  icc_bg_warm),
    ("02", "Overlay Principal", "Transparent · Logo + Horloge + Verset", "trans", icc_bg_split),
    ("03", "Lower Third",       "Transparent · Bandeau thème", "trans", icc_bg_split),
    ("04", "Timer",             "Transparent · Minuteur haut-droit", "trans", icc_bg_split),
    ("05", "Outro",             "Plein écran · À bientôt !", "full",  icc_bg_warm),
    ("06", "WhatsApp CTA",      "Transparent · Bandeau abonnement", "trans", icc_bg_split),
    ("07", "Cadre Webcam",      "Transparent · Frame caméra bas-gauche", "trans", icc_bg_split),
    ("08", "Affichage Verset",  "Plein écran · Grand verset biblique", "full",  icc_bg_main),
    ("09", "Points de Prière",  "Plein écran · 5 points live", "full",  icc_bg_split),
    ("10", "Alertes",           "Transparent · Alertes animées haut-centre", "trans", icc_bg_split),
    ("11", "Chat Box",          "Transparent · Chat prière haut-droit", "trans", icc_bg_split),
    ("12", "Pause Musicale",    "Plein écran · Pause + compte à rebours", "full",  icc_bg_main),
]

def gen_previews():
    print("\n── Previews overlays ──")
    p = os.path.join(BASE, "previews")
    for num, name, desc, typ, bg_fn in OVERLAY_INFO:
        # Fond
        if typ == "full":
            img = bg_fn()
        else:
            img = bg_fn()
            # Hachures légères pour indiquer "transparent"
            overlay = new_transparent()
            draw    = ImageDraw.Draw(overlay)
            for x in range(0, W, 40):
                draw.line([(x, 0), (x, H)], fill=(255,255,255,6))
            for y in range(0, H, 40):
                draw.line([(0, y), (W, y)], fill=(255,255,255,6))
            img = Image.alpha_composite(img, overlay)

        img = draw_orange_bars(img)
        draw_icc_logo(img)
        draw_live_badge(img)

        # Carte info centrale
        draw = ImageDraw.Draw(img)
        cw, ch = 800, 200
        cx, cy = (W - cw)//2, (H - ch)//2
        draw.rounded_rectangle([cx, cy, cx+cw, cy+ch], radius=16,
                                fill=(0,0,0,160), outline=ORANGE+(80,), width=1)
        draw.text((cx+cw//2, cy+30),  f"{num} · {name.upper()}",
                  fill=ORANGE+(255,), anchor="mt")
        draw.line([(cx+40, cy+75), (cx+cw-40, cy+75)], fill=ORANGE+(60,), width=1)
        draw.text((cx+cw//2, cy+100), desc,
                  fill=WHITE+(160,), anchor="mt")
        badge_col = (40,120,40,180) if typ=="trans" else (120,60,20,180)
        badge_txt = "◻  TRANSPARENT" if typ=="trans" else "■  PLEIN ÉCRAN"
        draw.rounded_rectangle([cx+cw//2-80, cy+140, cx+cw//2+80, cy+168],
                                radius=8, fill=badge_col)
        draw.text((cx+cw//2, cy+154), badge_txt, fill=WHITE+(220,), anchor="mm")

        save(img, f"{p}/{num}_{name.lower().replace(' ','_').replace('é','e').replace('è','e')}.png")

# ══════════════════════════════════════════════════════════════
#  ÉLÉMENTS 08 — VERSET
# ══════════════════════════════════════════════════════════════

ELEM_08 = [
    ("01_fond",             "Fond brun-orange",         "Opaque",      True),
    ("02_barres_oranges",   "Barres oranges + ligne",   "Transparent", False),
    ("03_logo_icc",         "Logo ICC haut-gauche",     "Transparent", False),
    ("04_badge_reference",  "Badge référence haut-droit","Transparent",False),
    ("05_guillemets",       'Guillemets " "',           "Transparent", False),
    ("06_texte_verset",     "Texte du verset",          "Transparent", False),
    ("07_pill_reference",   "Pilule référence",         "Transparent", False),
    ("08_label_bas",        "Label bas de page",        "Transparent", False),
    ("09_bouton_abonnement","Bouton rouge abonnement",  "Transparent", False),
]

def gen_elements_08():
    print("\n── Éléments 08 · Verset ──")
    p = os.path.join(BASE, "elements_08_verset")
    for slug, label, typ, opaque in ELEM_08:
        img  = icc_bg_main() if opaque else new_transparent()
        draw = ImageDraw.Draw(img)

        if not opaque:
            # Grille transparence
            for x in range(0, W, 40): draw.line([(x,0),(x,H)], fill=(255,255,255,5))
            for y in range(0, H, 40): draw.line([(0,y),(W,y)], fill=(255,255,255,5))

        # Indicateur élément
        cw, ch = 600, 120
        cx, cy = (W-cw)//2, (H-ch)//2
        draw.rounded_rectangle([cx,cy,cx+cw,cy+ch], radius=12,
                                fill=(0,0,0,180), outline=ORANGE+(100,), width=1)
        draw.text((cx+cw//2, cy+20), "08 · VERSET",
                  fill=ORANGE+(200,), anchor="mt")
        draw.text((cx+cw//2, cy+50), label,
                  fill=WHITE+(200,), anchor="mt")
        col = (30,80,30,180) if typ=="Transparent" else (100,50,10,180)
        draw.rounded_rectangle([cx+cw//2-60,cy+80,cx+cw//2+60,cy+105],
                                radius=6, fill=col)
        draw.text((cx+cw//2, cy+92), typ, fill=WHITE+(220,), anchor="mm")

        draw_orange_bars(img)
        save(img, f"{p}/{slug}_preview.png")

# ══════════════════════════════════════════════════════════════
#  ÉLÉMENTS 09 — PRAYER POINTS
# ══════════════════════════════════════════════════════════════

ELEM_09 = [
    ("01_fond",              "Fond brun-orange",          "Opaque",      True),
    ("02_barres_oranges",    "Barres oranges haut/bas",   "Transparent", False),
    ("03_topbar",            "Logo ICC + EN DIRECT",      "Transparent", False),
    ("04_diviseur_vertical", "Ligne orange séparatrice",  "Transparent", False),
    ("05_panneau_titre",     "PRIÈRE du Midi + date",     "Transparent", False),
    ("06_points_priere",     "Les 5 points de prière",    "Transparent", False),
    ("07_bouton_abonnement", "Bouton rouge abonnement",   "Transparent", False),
]

def gen_elements_09():
    print("\n── Éléments 09 · Points de prière ──")
    p = os.path.join(BASE, "elements_09_prayer")
    for slug, label, typ, opaque in ELEM_09:
        img  = icc_bg_split() if opaque else new_transparent()
        draw = ImageDraw.Draw(img)

        if not opaque:
            for x in range(0, W, 40): draw.line([(x,0),(x,H)], fill=(255,255,255,5))
            for y in range(0, H, 40): draw.line([(0,y),(W,y)], fill=(255,255,255,5))

        cw, ch = 600, 120
        cx, cy = (W-cw)//2, (H-ch)//2
        draw.rounded_rectangle([cx,cy,cx+cw,cy+ch], radius=12,
                                fill=(0,0,0,180), outline=ORANGE+(100,), width=1)
        draw.text((cx+cw//2, cy+20), "09 · POINTS DE PRIÈRE",
                  fill=ORANGE+(200,), anchor="mt")
        draw.text((cx+cw//2, cy+50), label,
                  fill=WHITE+(200,), anchor="mt")
        col = (30,80,30,180) if typ=="Transparent" else (100,50,10,180)
        draw.rounded_rectangle([cx+cw//2-60,cy+80,cx+cw//2+60,cy+105],
                                radius=6, fill=col)
        draw.text((cx+cw//2, cy+92), typ, fill=WHITE+(220,), anchor="mm")

        draw_orange_bars(img)
        save(img, f"{p}/{slug}_preview.png")

# ══════════════════════════════════════════════════════════════
#  PALETTE DE COULEURS ICC
# ══════════════════════════════════════════════════════════════

def gen_palette():
    print("\n── Palette de couleurs ──")
    p = os.path.join(BASE, "logos")
    W2, H2 = 1200, 200
    img  = Image.new("RGBA", (W2, H2), DARK+(255,))
    draw = ImageDraw.Draw(img)

    colors = [
        ("#ff8c00", "ORANGE"),
        ("#ff6b00", "ORANGE2"),
        ("#ffb347", "GOLD"),
        ("#1a0800", "DARK3"),
        ("#100600", "DARK2"),
        ("#0d0400", "DARK"),
        ("#c0392b", "RED"),
        ("#ffffff", "WHITE"),
    ]
    sw = W2 // len(colors)
    for i, (hex_col, name) in enumerate(colors):
        r = int(hex_col[1:3], 16)
        g = int(hex_col[3:5], 16)
        b = int(hex_col[5:7], 16)
        x = i * sw
        draw.rectangle([x, 0, x+sw-2, H2-40], fill=(r,g,b,255))
        draw.text((x + sw//2, H2-20), name, fill=WHITE+(200,), anchor="mm")
        draw.text((x + sw//2, H2-36), hex_col, fill=WHITE+(150,), anchor="mm")

    save(img, f"{p}/palette_icc.png", thumb=False)

# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("🎨 ICC Prayer Kit — Génération des assets PNG")
    gen_backgrounds()
    gen_logo()
    gen_previews()
    gen_elements_08()
    gen_elements_09()
    gen_palette()
    print("\n✅ Tous les assets générés dans assets/")
