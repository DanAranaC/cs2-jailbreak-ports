"""The HUD of the whole map, only the look: order line, list of the guards, angel map of the warden, hand and secrets of the prisoners. Example texts come from hub.js.
Everything is drawn with panels and css, no pictures. Feathers = turned panels with round corners."""
import math
T = lambda i, c: f'<Label id="{i}" class="{c}" text="{{s:{i}}}" />'
W = lambda t, c: f'<Label class="{c}" text="{t}" />'
CX, CY = 450, 262           # middle of the yard in the angel map
PLACES = [("colors", "COLORS", 1, -1), ("wipeout", "WIPEOUT", 1, 1), ("slither", "SLITHER", 2, -1), ("climb", "SKY CLIMB", 2, 1), ("arenas", "ARENAS", -1, -1), ("hall", "GAME HALL", -1, 1), ("guest", "GUEST", -2, -1), ("race", "DEATHRACE", -2, 1)]      # 1, 2 = west (left), near and far. -1, 1 = north, south
QUICK = [("cells", "OPEN CELLS", "Gold"), ("free", "FREE TIME", ""), ("horn", "HORN", ""), ("stopall", "STOP ALL GAMES", "Red")]
RULES = []
def feather(cls, x, y, long, wide, a):
    n = f"f{len(RULES)}"; RULES.append(f".{n} {{ margin-left: {x - long / 2:.0f}px; margin-top: {y - wide / 2:.0f}px; width: {long}px; height: {wide}px; transform: rotateZ({a:.0f}deg); }}"); return f'<Panel class="{cls} {n}" hittest="false" />'
def at(x, y, w, h): n = f"f{len(RULES)}"; RULES.append(f".{n} {{ margin-left: {x:.0f}px; margin-top: {y:.0f}px; width: {w}px; height: {h}px; }}"); return n
def fan(cx, cy, rx, ry, angles, long, wide): return "".join(feather("Feather", cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)), long, wide, a) for a in angles)
def angel():
    out = fan(CX, 122, 84, 58, range(196, 345, 16), 90, 24)                                                       # the two standing wings
    out += fan(CX, CY, 372, 190, [204, 193, 182, 171, 160, 149, 138, 127, 116], 150, 30) + fan(CX, CY, 372, 190, [-24, -13, -2, 9, 20, 31, 42, 53, 64], 150, 30)
    out += "".join(feather("Feather", CX + s * 92, 392 + 30 * i, 84, 22, 90 - s * 52) for i in range(4) for s in (-1, 1))                       # the robe
    out += f'<Panel class="Arm {at(CX - 340, CY - 4, 680, 8)}" hittest="false" /><Panel class="Arm {at(CX - 4, 150, 8, 230)}" hittest="false" />'
    out += f'<Panel class="Halo {at(CX - 34, 54, 68, 28)}" hittest="false" /><Panel class="Disc {at(CX - 36, 92, 72, 72)}" hittest="false">{W("YOU", "DiscText")}</Panel><Panel class="Disc {at(CX - 66, CY - 66, 132, 132)}" hittest="false">{W("YARD", "DiscText")}</Panel>'
    for i, name, far, s in PLACES: w = 124; x = CX - (1 if far > 0 else -1) * (80 + w / 2 + (abs(far) - 1) * (w + 8)); out += f'<Button id="go_{i}" class="Place {at(x - w / 2, CY + (10 if s > 0 else -94), w, 84)}">{W(name, "PlaceText")}</Button>'
    return out + f'<Button id="go_hide" class="Place {at(CX - 62, 376, 124, 128)}">{W("HIDE AND RUN", "PlaceText")}</Button>'
def layout():
    del RULES[:]
    wing = lambda s: "".join(feather(f"Plume", 70 + s * (22 - 7 * i), 16 + 13 * i, 66 - 9 * i, 12, s * (14 - 9 * i)) for i in range(4))
    line = lambda i, t, c="": f'<Panel class="Line">{W(t, "LineName")}{T(i, "LineValue " + c)}</Panel>'
    return f"""<root>
	<styles><include src="file://{{resources}}/styles/custom_game/hub_jail.css" /></styles>
	<Panel class="Root">
		<Panel id="order" class="Order Off" hittest="false"><Panel class="WingL">{wing(-1)}</Panel><Panel class="Plate"><Panel class="Says">{W("THE WARDEN SAYS", "SaysText")}</Panel><Panel class="Row Mid">{T("ordertext", "OrderText")}{T("orderclock", "Clock")}</Panel>{T("orderinfo", "OrderInfo")}</Panel><Panel class="WingR">{wing(1)}</Panel></Panel>
		<Panel id="guard" class="Guard Off" hittest="false"><Panel class="Row"><Panel class="MiniHalo" />{T("warden", "Warden")}</Panel>{line("alive", "Prisoners")}{line("group", "In the group")}{line("missing", "Missing", "Bad")}{line("running", "Game")}{W("Hold F: angel map", "Key")}</Panel>
		<Panel id="secret" class="Secret Off" hittest="false"><Panel class="Dot" /><Panel class="Down">{W("ONLY YOU SEE THIS", "SecretTop")}{T("secrettext", "SecretText")}</Panel></Panel>
		<Panel id="hand" class="Hand Off" hittest="false"><Panel class="Seed"><Panel class="SeedIn" /></Panel><Panel class="Down">{T("handname", "HandName")}{T("handinfo", "HandInfo")}</Panel></Panel>
		<Panel id="menu" class="Menu Off"><Panel class="Row"><Panel class="MiniHalo" />{W("ANGEL MAP", "Title")}{W("Where does everybody go?", "Sub")}</Panel>
			<Panel class="Row"><Panel class="Angel">{angel()}</Panel><Panel class="Quick">{"".join(f'<Button id="q_{i}" class="QuickBtn {c}">{W(t, "QuickText")}</Button>' for i, t, c in QUICK)}<Button id="close" class="QuickBtn Close">{W("CLOSE", "QuickText")}</Button></Panel></Panel>
		</Panel>
	</Panel>
</root>
"""
SOFT = "transition-property: opacity, transform; transition-duration: 0.25s; transition-timing-function: ease-out;"
BOX = "background-color: gradient(linear, 0% 0%, 0% 100%, from(#1a2140f2), to(#0c0f1df2)); border: 2px solid #d9a441; border-radius: 10px;"
CSS = """.Root { width: 100%; height: 100%; }
Label { font-family: Stratum2, 'Arial Unicode MS'; color: white; }
.Row { flow-children: right; }
.Down { flow-children: down; vertical-align: center; }
.Order { horizontal-align: center; margin-top: 104px; flow-children: right; opacity: 1; transform: translateY(0px); SOFT }
.Order.Off { opacity: 0; transform: translateY(-40px); }
.Plate { flow-children: down; padding: 6px 26px 8px 26px; min-width: 380px; BOX }
.Says { horizontal-align: center; }
.SaysText { font-size: 15px; letter-spacing: 3px; color: #ffd98a; }
.Mid { horizontal-align: center; }
.OrderText { font-size: 38px; font-weight: bold; }
.Clock { font-size: 38px; font-weight: bold; color: #ffd15c; margin-left: 20px; }
.Hurry .Clock { color: #ff5a5a; }
.OrderInfo { horizontal-align: center; font-size: 19px; color: #c9d2ec; }
.WingL, .WingR { width: 140px; height: 84px; vertical-align: center; }
.WingL { margin-right: -34px; }
.WingR { margin-left: -34px; }
.Plume { border-radius: 8px; background-color: gradient(linear, 0% 0%, 100% 0%, from(#fffaf0), to(#f0dcae)); border: 1px solid #d9a441; }
.Guard { margin-left: 26px; margin-top: 400px; width: 286px; padding: 12px 18px; flow-children: down; BOX opacity: 1; transform: translateX(0px); SOFT }
.Guard.Off { opacity: 0; transform: translateX(-80px); }
.MiniHalo { width: 34px; height: 16px; border: 4px solid #ffd15c; border-radius: 50%; vertical-align: center; margin-right: 12px; }
.Warden { font-size: 22px; font-weight: bold; color: #ffd98a; }
.Line { width: 100%; margin-top: 5px; }
.LineName { font-size: 20px; color: #c9d2ec; }
.LineValue { font-size: 21px; font-weight: bold; horizontal-align: right; }
.LineValue.Bad { color: #ff7b7b; }
.Key { font-size: 17px; color: #ffd98a; margin-top: 9px; }
.Secret { horizontal-align: center; vertical-align: bottom; margin-bottom: 218px; padding: 10px 24px 10px 18px; flow-children: right; background-color: #0b1f1af0; border: 2px solid #4fd6a0; border-radius: 10px; opacity: 1; transform: translateY(0px); SOFT }
.Secret.Off { opacity: 0; transform: translateY(24px); }
.Dot { width: 14px; height: 14px; border-radius: 50%; background-color: #4fd6a0; vertical-align: center; margin-right: 14px; }
.SecretTop { font-size: 14px; letter-spacing: 2px; color: #8fe9c6; }
.SecretText { font-size: 23px; }
.Hand { horizontal-align: center; vertical-align: bottom; margin-bottom: 118px; padding: 8px 24px 8px 14px; flow-children: right; BOX opacity: 1; transform: translateY(0px); SOFT }
.Hand.Off { opacity: 0; transform: translateY(24px); }
.Seed { width: 50px; height: 50px; border-radius: 50%; border: 3px solid #ffd15c; background-color: #14352a; margin-right: 14px; vertical-align: center; }
.SeedIn { width: 18px; height: 28px; border-radius: 50%; background-color: #7df0a8; horizontal-align: center; vertical-align: center; transform: rotateZ(28deg); }
.HandName { font-size: 24px; font-weight: bold; }
.HandInfo { font-size: 17px; color: #c9d2ec; }
.Menu { horizontal-align: center; vertical-align: center; padding: 20px 26px; flow-children: down; BOX opacity: 1; transform: scale3d(1, 1, 1); SOFT }
.Menu.Off { visibility: collapse; opacity: 0; transform: scale3d(0.9, 0.9, 1); }
.Title { font-size: 32px; font-weight: bold; color: #ffd98a; }
.Sub { font-size: 21px; color: #c9d2ec; margin-left: 20px; vertical-align: center; }
.Angel { width: 900px; height: 530px; margin-top: 14px; }
.Feather { border-radius: 14px; background-color: gradient(linear, 0% 0%, 100% 0%, from(#8d93ab), to(#fff4dc)); border: 1px solid #d9a441; opacity: 0.85; }
.Arm { background-color: #d9a441; }
.Halo { border: 5px solid #ffd15c; border-radius: 50%; }
.Disc { border: 3px solid #d9a441; border-radius: 50%; background-color: #232b4d; }
.DiscText { horizontal-align: center; vertical-align: center; font-size: 19px; font-weight: bold; color: #ffd98a; }
.Place { border-radius: 8px; background-color: #f4efe4; border: 3px solid #d9a441; transition-property: background-color, transform; transition-duration: 0.12s; }
.Place:hover { background-color: #ffe3a0; transform: scale3d(1.06, 1.06, 1); }
.Place.On { background-color: #ffc53d; border: 3px solid white; }
.PlaceText { width: 100%; padding: 0px 14px; horizontal-align: center; vertical-align: center; text-align: center; font-size: 18px; font-weight: bold; color: #2b2412; }
.Quick { width: 230px; margin-left: 24px; flow-children: down; vertical-align: center; }
.QuickBtn { width: 100%; height: 64px; margin-bottom: 14px; border-radius: 8px; background-color: #2b3560; border: 2px solid #5d6a9e; }
.QuickBtn:hover { background-color: #45528c; border: 2px solid white; }
.QuickBtn.Gold { background-color: #a8741c; border: 2px solid #ffd15c; }
.QuickBtn.Gold:hover { background-color: #c98d29; }
.QuickBtn.Red { background-color: #7d2230; border: 2px solid #d65266; }
.QuickBtn.Red:hover { background-color: #a42c40; }
.QuickBtn.Close { margin-top: 30px; height: 50px; background-color: #171c33; }
.QuickText { horizontal-align: center; vertical-align: center; font-size: 21px; font-weight: bold; }
"""
def style(): return CSS.replace("SOFT", SOFT).replace("BOX", BOX) + "\n".join(RULES) + "\n"
