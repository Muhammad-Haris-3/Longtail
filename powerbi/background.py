"""Draw the page background (sidebar, KPI frames, tile titles) for the Power BI dashboard.
Visuals sit on top with transparent backgrounds. Run: python powerbi/background.py
Layout in 1280x720 canvas units, drawn at 2x. Use the @2x file in an Image visual (Fit).
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
BG, SIDE, CARD, LINE = "#F5F4FB", "#1B1838", "#FFFFFF", "#E6E3F3"
TEXT, MUTED, VIOLET, LIME = "#1B1838", "#6B6889", "#7C3AED", "#A3E635"
FONT, BOLD, EMOJI = "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/seguiemj.ttf"
f = lambda path, size: ImageFont.truetype(path, size * S)

KPI_X = [216, 428, 640, 852, 1064]            # 5 cards, 200 wide, y 80-168; value at (x+60, 110, 132, 48)
KPIS = [("🎮", "#7C3AED", "Steam games, 2025"), ("📊", "#0EA5E9", "Median year one ÷ week one"),
        ("🎯", "#65A30D", "Inside the 2-5x rule"), ("📏", "#F43F5E", "Rule's typical error"),
        ("🤖", "#F59E0B", "Model's typical error")]
TILES = {"A": (216, 180, 628, 264), "B": (856, 180, 408, 524),
         "C": (216, 456, 300, 248), "D": (528, 456, 316, 248)}
TITLES = {"A": "Year-one reviews ÷ week-one reviews · 3,889 games",
          "B": "Biggest launches of 2025 · week one vs year one",
          "C": "Typical forecast error · 4 methods",
          "D": "Rule vs model · by launch size"}


def box(d, x, y, w, h, fill=CARD, r=12, outline=LINE):
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=fill, outline=outline, width=S)


def tint(color, k=0.15):
    c = Image.new("RGB", (1, 1), color).getpixel((0, 0))
    return "#%02x%02x%02x" % tuple(int(a * k + 255 * (1 - k)) for a in c)


im = Image.new("RGB", (1280 * S, 720 * S), BG)
glow = Image.new("RGB", im.size, BG)
ImageDraw.Draw(glow).ellipse([860 * S, -300 * S, 1460 * S, 220 * S], fill="#E4DAFB")
im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120 * S)), 0.9)
d = ImageDraw.Draw(im)

# Sidebar: brand, nav, finding card, footer.
d.rectangle([0, 0, 196 * S, 720 * S], fill=SIDE)
box(d, 20, 22, 36, 36, fill=VIOLET, r=10, outline=None)
d.text((38 * S, 40 * S), "🎮", font=f(EMOJI, 17), embedded_color=True, anchor="mm")
d.text((66 * S, 24 * S), "Longtail", font=f(BOLD, 17), fill="#FFFFFF")
d.text((66 * S, 45 * S), "Steam launch forecasts", font=f(FONT, 10), fill="#A5A1C8")
d.text((20 * S, 96 * S), "DASHBOARD", font=f(BOLD, 9), fill="#A5A1C8")
box(d, 12, 116, 172, 36, fill="#2C2858", r=10, outline=None)
d.rectangle([12 * S, 124 * S, 15 * S, 144 * S], fill=LIME)
d.text((36 * S, 134 * S), "📈", font=f(EMOJI, 13), embedded_color=True, anchor="mm")
d.text((54 * S, 134 * S), "Rule of Thumb Test", font=f(BOLD, 12), fill="#FFFFFF", anchor="lm")
box(d, 12, 480, 172, 224, fill="#26224D", r=12, outline="#3A3570")
d.text((24 * S, 494 * S), "THE FINDING", font=f(BOLD, 9), fill=LIME)
d.text((24 * S, 512 * S), "The industry says year one\nis 2-5x week one. The centre\nis right: about 2.7x. But\nonly 59% of games land in\nthat band, and a model that\nreads week one cuts the\ntypical error from 59% to 46%.",
       font=f(FONT, 10), fill="#FFFFFF", spacing=4 * S)
d.text((24 * S, 630 * S), "Demand = Steam reviews\nTest set: 2025 releases\nData: public Steam reviews\nBuilt by Muhammad Haris",
       font=f(FONT, 9), fill="#A5A1C8", spacing=3 * S)

# Header.
d.text((216 * S, 16 * S), "Is Year One Really 2-5x Week One?", font=f(BOLD, 20), fill=TEXT)
d.text((216 * S, 44 * S), "Scoring Steam's favourite rule of thumb on 3,889 games released in 2025",
       font=f(FONT, 11), fill=MUTED)

for x, (icon, color, label) in zip(KPI_X, KPIS):
    box(d, x, 80, 200, 88)
    box(d, x + 12, 104, 38, 38, fill=tint(color), r=10, outline=color)
    d.rounded_rectangle([(x + 12) * S, 162 * S, (x + 188) * S, 164 * S], S, fill=color)
    d.text(((x + 31) * S, 123 * S), icon, font=f(EMOJI, 17), embedded_color=True, anchor="mm")
    d.text(((x + 60) * S, 92 * S), label, font=f(FONT, 10), fill=MUTED)

for key, (x, y, w, h) in TILES.items():
    box(d, x, y, w, h)
    d.text(((x + 16) * S, (y + 12) * S), TITLES[key], font=f(BOLD, 13), fill=TEXT)

im.save("powerbi/bg_longtail@2x.png", dpi=(192, 192))
im.resize((1280, 720), Image.LANCZOS).save("powerbi/bg_longtail.png", dpi=(96, 96))
print("ok")
