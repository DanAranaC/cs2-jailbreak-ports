"""The screens of the paint game (custom_hud_layout, like Valve's example addon cs_script_demo) and the pieces that a drawing is made of."""
import math, os
# thorgot's nine colors first (the buttons on the wall use them), then nine more for the menu
PAINT = [(255, 1, 1), (1, 255, 1), (1, 1, 255), (1, 255, 255), (255, 1, 255), (255, 255, 1), (255, 255, 255), (192, 192, 192), (64, 64, 64),
         (8, 8, 8), (128, 64, 24), (255, 140, 20), (255, 190, 140), (255, 130, 180), (130, 40, 200), (20, 110, 50), (140, 210, 255), (130, 10, 30)]
STEPS = [0, .5, 1, 2, 4, 8, 16, 32, 64]     # lengths of the line pieces, in units of the brush radius
WORDS = 3; LINES = 6

HEART = '<Panel class="Heart" hittest="false">' + "".join(f'<Panel class="H{j}" />' for j in range(8)) + "</Panel>"      # the soul, made of small boxes: marks what is chosen
HEAD = lambda text: f'<Panel class="Head"><Label class="HeadText" text="{text}" /><Panel class="HeadLine" /></Panel>'
KEY = lambda key: f'<Panel class="Key"><Label class="KeyText" text="{key}" /></Panel>'

def kit():
    """the screens of extras/kit.js: tutorial card, state of the game, list of points, big text, the menu of a game, a question, the text under a camera tour"""
    T = lambda i, c, v=None: f'<Label id="k_{i}" class="{c}" text="{{s:{v or i}}}" />'; P = lambda i, c, x, hit=False: f'<Panel id="k_{i}" class="{c} Off"' + ("" if hit else ' hittest="false"') + f">{x}</Panel>"
    B = lambda i, c, x: f'<Button id="kit_{i}" class="{c}">{x}</Button>'; W = lambda t: f'<Label class="BtnText" text="{t}" />'; many = lambda n, k, c: "".join(T(f"{k}{j}", c) for j in range(n)); two = lambda x: "".join(f'<Panel class="Row">{x[j]}{x[j + 1]}</Panel>' for j in range(0, len(x), 2)); title = lambda i: f'<Panel class="TitleRow">{HEART}{T(i, "KTitle")}</Panel>'
    left = '<Panel class="Pages">' + B("prev", "Turn", W("&lt;")) + T("mpage", "PageName") + B("next", "Turn", W("&gt;")) + f'</Panel><Panel class="Lines">{many(8, "l", "KLine")}</Panel>' + P("rhead", "", HEAD("RECORDS")) + many(4, "r", "KRecord")
    right = P("mhead", "", HEAD("MODE")) + two([B(f"m{j}", "Pick", HEART + T(f"m{j}", "PickText")) for j in range(8)]) + T("mabout", "KAbout") + P("ohead", "", HEAD("OPTIONS")) + two([B(f"o{j}", "Option", T(f"o{j}", "OptName") + T(f"v{j}", "OptValue")) for j in range(6)]) + '<Panel class="Gap" />' + two([B(f"a{j}", "Act", T(f"a{j}", "ActText")) for j in range(4)])
    return (P("card", "KCard", title("ctitle") + T("cgoal", "KGoal") + many(5, "c", "KLine") + f'<Panel class="Foot">{KEY("F")}{T("cfoot", "KFoot")}</Panel>') + P("status", "KStatus", T("sbig", "KState") + T("ssmall", "Info") + P("sbar", "KBar", '<Panel id="k_sfill" class="KFill" />')) + P("board", "KBoard", T("btitle", "BoardTitle") + many(8, "b", "Line"))
        + P("big", "KBig", T("gbig", "KHuge") + T("gsmall", "KSmall")) + P("caption", "KCaption", HEART + T("ctext", "CapText"))
        + P("menu", "KMenu", f'{title("mtitle")}{T("mgoal", "KGoal")}<Panel class="Cols"><Panel class="KLeft">{left}</Panel><Panel class="KRight">{right}</Panel></Panel>' + '<Panel class="Battle">' + B("tour", "Act Wide", W("SHOW ME")) + B("other", "Act Wide", W("OTHER GAMES")) + B("close", "Act Wide", W("CLOSE")) + T("mfoot", "KFoot") + "</Panel>", True)
        + P("ask", "KAsk", title("atitle") + "".join(B(f"q{j}", "Pick Long", HEART + T(f"q{j}", "PickText")) for j in range(8)) + '<Panel class="Battle">' + B("leave", "Act Wide", W("CLOSE")) + "</Panel>", True))

def layout(extras=True):
    T = lambda i, c, v: f'<Label id="{i}" class="{c}" text="{{s:{v}}}" />'; B = lambda i, t, c="Act": f'<Button id="{i}" class="{c}"><Label class="BtnText" text="{t}" /></Button>'
    rows = "".join('<Panel class="Row">' + "".join(f'<Button id="col{j}" class="Color"><Panel class="Fill c{j}" hittest="false" /></Button>' for j in range(k, k + 6)) + "</Panel>" for k in range(0, 18, 6)); sizes = "".join(f'<Button id="size{j}" class="Size"><Panel class="Dot s{j}" hittest="false" /></Button>' for j in range(4))
    return f"""<root>
	<styles><include src="file://{{resources}}/styles/custom_game/draw.css" /></styles>
	<Panel class="Root">
		<Panel id="bar" class="KStatus Off" hittest="false">{T("time", "Time", "time")}{T("clue", "KState", "clue")}{T("info", "Info", "info")}</Panel>
		<Panel id="scores" class="KBoard Off" hittest="false"><Label class="BoardTitle" text="DRAW AND GUESS" />{"".join(T(f"line{j}", "Line", f"line{j}") for j in range(LINES))}</Panel>
		<Panel id="pop" class="Pop Off" hittest="false">{T("poptext", "CapText", "pop")}</Panel>
		<Panel id="help" class="Help Off" hittest="false"><Panel id="now" class="Now" />{T("helptext", "HelpText", "help")}</Panel>
		<Panel id="menu" class="KAsk Off">
			<Panel class="TitleRow">{HEART}<Label class="KTitle" text="PAINT" /></Panel>
			{HEAD("COLOR")}{rows}
			{HEAD("BRUSH")}<Panel class="Row">{sizes}{B("eraser", "Eraser", "Act Rubber")}</Panel>
			{HEAD("PAPER")}<Panel class="Row">{B("fill", "Fill all")}{B("undo", "Undo")}{B("clear", "Clear")}</Panel>
			{HEAD("GAME")}<Panel class="Row">{B("play", "Draw and guess", "Act Wide")}{B("stop", "Stop game", "Act Wide")}</Panel>
			<Panel class="Battle">{B("close", "CLOSE", "Act Wide")}</Panel>
		</Panel>
		<Panel id="words" class="KAsk Off"><Panel class="TitleRow">{HEART}<Label class="KTitle" text="PICK A WORD TO DRAW" /></Panel>{"".join(f'<Button id="word{j}" class="Pick Long">{HEART}{T(f"wordtext{j}", "PickText", f"word{j}")}</Button>' for j in range(WORDS))}</Panel>
		{kit() if extras else ''}
	</Panel>
</root>
"""

def style():
    """Undertale's own boxes: black with a white frame, yellow = important, orange = a button, the red heart = your choice, yellow on red = the bar"""
    px = 3; heart = [(1, 0, 2, 1), (5, 0, 2, 1), (0, 1, 8, 3), (1, 4, 6, 1), (2, 5, 4, 1), (3, 6, 2, 1), (1, 1, 1, 1), (6, 1, 1, 1)]
    hearts = f".Heart {{ width: {8 * px}px; height: {7 * px}px; vertical-align: center; margin-right: 12px; }}\n" + "".join(f".H{j} {{ margin-left: {x * px}px; margin-top: {y * px}px; width: {w * px}px; height: {h * px}px; background-color: #ff1f1f; }}\n" for j, (x, y, w, h) in enumerate(heart))
    colors = "".join(".c%d { background-color: #%02x%02x%02x; }\n" % (j, *c) for j, c in enumerate(PAINT)); dots = "".join(f".s{j} {{ width: {w}px; height: {w}px; }}\n" for j, w in enumerate((8, 16, 28, 44))); fill = "".join(f".KFill.w{j} {{ width: {j * 15}px; }}\n" for j in range(21))
    box = "background-color: #000000f0; border: 5px solid white;"; soft = "transition-property: opacity, transform; transition-duration: 0.22s; transition-timing-function: ease-out;"
    return f""".Root {{ width: 100%; height: 100%; }}
Label {{ font-family: Stratum2, 'Arial Unicode MS'; }}
.Off {{ visibility: collapse; }}
.Row {{ flow-children: right; }}
.TitleRow {{ flow-children: right; margin-bottom: 4px; }}
.KTitle {{ font-size: 34px; font-weight: bold; color: white; letter-spacing: 2px; vertical-align: center; }}
.KGoal {{ font-size: 21px; color: #fff23a; margin-bottom: 10px; width: 100%; }}
.KLine {{ font-size: 20px; color: white; margin-bottom: 5px; width: 100%; }}
.KRecord {{ font-size: 19px; color: #fff23a; margin-bottom: 2px; width: 100%; }}
.KFoot {{ font-size: 18px; color: #b8b8b8; vertical-align: center; margin-left: 10px; width: fill-parent-flow(1.0); }}
.Head {{ flow-children: right; width: 100%; margin-top: 12px; margin-bottom: 8px; }}
.HeadText {{ font-size: 17px; font-weight: bold; color: #9a9a9a; letter-spacing: 3px; margin-right: 12px; }}
.HeadLine {{ width: fill-parent-flow(1.0); height: 2px; vertical-align: center; background-color: #4a4a4a; }}
.Key {{ width: 32px; height: 32px; vertical-align: center; background-color: white; border-radius: 4px; }}
.KeyText {{ horizontal-align: center; vertical-align: center; font-size: 22px; font-weight: bold; color: black; }}
.Foot {{ flow-children: right; margin-top: 10px; width: 100%; }}

.KCard {{ horizontal-align: left; vertical-align: center; margin-left: 28px; width: 510px; flow-children: down; padding: 18px 22px; {box} {soft} }}
.KCard.Off {{ visibility: visible; opacity: 0; transform: translateX(-80px); }}
.KStatus {{ horizontal-align: center; margin-top: 124px; min-width: 340px; flow-children: down; padding: 8px 30px 12px 30px; {box} {soft} }}
.KStatus.Off {{ visibility: visible; opacity: 0; transform: translateY(-30px); }}
.KState {{ horizontal-align: center; font-size: 40px; font-weight: bold; color: white; }}
.Time {{ horizontal-align: center; font-size: 24px; font-weight: bold; color: #fff23a; }}
.Info {{ horizontal-align: center; font-size: 20px; color: #c8c8c8; }}
.KBar {{ horizontal-align: center; width: 300px; height: 14px; margin-top: 8px; background-color: #b80000; }}
.KFill {{ height: 100%; width: 0px; background-color: #fff23a; transition-property: width; transition-duration: 0.1s; transition-timing-function: linear; }}
.KBoard {{ horizontal-align: right; vertical-align: center; margin-right: 28px; width: 300px; flow-children: down; padding: 14px 18px; {box} {soft} }}
.KBoard.Off {{ visibility: visible; opacity: 0; transform: translateX(80px); }}
.BoardTitle {{ font-size: 21px; font-weight: bold; color: #fff23a; letter-spacing: 1px; margin-bottom: 8px; }}
.Line {{ font-size: 20px; color: white; margin-bottom: 3px; width: 100%; }}
.KBig {{ horizontal-align: center; margin-top: 280px; flow-children: down; {soft} }}
.KBig.Off {{ visibility: visible; opacity: 0; transform: translateY(24px); }}
.KHuge {{ horizontal-align: center; font-size: 84px; font-weight: bold; color: #fff23a; text-shadow: 0px 0px 8px 5.0 #000000; }}
.KHuge.White {{ color: white; }}
.KHuge.Good {{ color: #4dff5e; }}
.KHuge.Bad {{ color: #ff3b3b; }}
.KSmall {{ horizontal-align: center; font-size: 28px; color: white; text-shadow: 0px 0px 6px 5.0 #000000; }}
.KCaption {{ horizontal-align: center; vertical-align: bottom; margin-bottom: 130px; max-width: 1100px; flow-children: right; padding: 16px 30px; {box} }}
.CapText {{ font-size: 27px; color: white; vertical-align: center; }}
.Pop {{ horizontal-align: center; margin-top: 440px; padding: 10px 26px; background-color: #000000f0; border: 4px solid #fff23a; {soft} }}
.Pop.Off {{ visibility: visible; opacity: 0; transform: translateY(16px); }}
.Help {{ horizontal-align: center; vertical-align: bottom; margin-bottom: 150px; flow-children: right; padding: 8px 18px; background-color: #000000e0; border: 3px solid white; }}
.Now {{ width: 30px; height: 30px; margin-right: 14px; border: 2px solid white; vertical-align: center; }}
.HelpText {{ font-size: 20px; color: white; vertical-align: center; }}

.KMenu {{ horizontal-align: center; vertical-align: center; width: 1240px; flow-children: down; padding: 24px 30px; {box} }}
.KAsk {{ horizontal-align: center; vertical-align: center; width: 560px; flow-children: down; padding: 24px 30px; {box} }}
.Cols {{ flow-children: right; width: 100%; }}
.KLeft {{ width: 560px; flow-children: down; padding-right: 26px; }}
.KRight {{ width: fill-parent-flow(1.0); flow-children: down; }}
.Pages {{ flow-children: right; width: 100%; margin-top: 8px; margin-bottom: 10px; }}
.Turn {{ width: 40px; height: 36px; border: 3px solid #ff8a1f; }}
.Turn Label {{ horizontal-align: center; vertical-align: center; }}
.PageName {{ width: fill-parent-flow(1.0); text-align: center; vertical-align: center; font-size: 22px; font-weight: bold; color: white; }}
.Lines {{ flow-children: down; width: 100%; min-height: 240px; }}
.Pick {{ flow-children: right; width: 300px; height: 40px; padding-left: 8px; }}
.Pick.Long {{ width: 100%; height: 48px; }}
.Pick .Heart {{ opacity: 0; }}
.Pick:hover .Heart {{ opacity: 0.55; }}
.Pick.Chosen .Heart {{ opacity: 1; }}
.PickText {{ font-size: 23px; color: white; vertical-align: center; }}
.Pick:hover .PickText {{ color: #fff23a; }}
.Pick.Chosen .PickText {{ color: #fff23a; }}
.KAbout {{ font-size: 19px; color: #b8b8b8; margin-top: 4px; margin-left: 8px; width: 100%; height: 50px; }}
.Option {{ flow-children: right; width: 292px; min-height: 40px; margin-right: 10px; margin-bottom: 6px; padding: 0px 12px; background-color: #1c1c1c; }}
.Option:hover {{ background-color: #3a3a3a; }}
.OptName {{ font-size: 19px; color: white; vertical-align: center; width: fill-parent-flow(1.0); }}
.OptValue {{ font-size: 19px; font-weight: bold; color: #fff23a; vertical-align: center; text-align: right; max-width: 150px; }}
.Gap {{ height: 8px; width: 100%; }}
.Act {{ min-width: 130px; height: 44px; margin-right: 10px; margin-bottom: 8px; padding: 0px 16px; border: 3px solid #ff8a1f; }}
.KRight .Act {{ width: 292px; }}
.Act.Wide {{ min-width: 190px; }}
.BtnText, .ActText {{ horizontal-align: center; vertical-align: center; font-size: 20px; font-weight: bold; color: #ff8a1f; }}
.Act:hover, .Turn:hover, .Act.Chosen {{ border: 3px solid #fff23a; }}
.Act:hover Label, .Turn:hover Label, .Act.Chosen Label {{ color: #fff23a; }}
.Battle {{ flow-children: right; width: 100%; margin-top: 16px; padding-top: 16px; border-top: 2px solid #4a4a4a; }}
.Color {{ width: 74px; height: 46px; margin: 3px; padding: 3px; border: 3px solid #3a3a3a; }}
.Fill {{ width: 100%; height: 100%; }}
.Color:hover {{ border: 3px solid white; }}
.Color.Chosen {{ border: 3px solid #fff23a; }}
.Size {{ width: 74px; height: 60px; margin: 3px; border: 3px solid #3a3a3a; }}
.Size:hover {{ border: 3px solid white; }}
.Size.Chosen {{ border: 3px solid #fff23a; }}
.Rubber {{ height: 60px; margin: 3px; }}
.Dot {{ horizontal-align: center; vertical-align: center; border-radius: 50%; background-color: white; }}
""" + hearts + dots + fill + colors

def write(out, material, fx):
    """out: addon folder, material(name, color): writes an unlit material, fx: folder of those materials"""
    a, c, md = (os.path.join(out, *p) for p in (("panorama", "layout", "custom_game"), ("panorama", "styles", "custom_game"), ("models", "undertale")))
    for d in (a, c, md): os.makedirs(d, exist_ok=True)
    def put(p, t):     # unchanged files keep their time, so they are not compiled again
        if not os.path.exists(p) or open(p, encoding="utf8", newline="").read() != t: open(p, "w", encoding="utf8", newline="").write(t)
    put(os.path.join(a, "draw.xml"), layout(os.environ.get("EXTRAS") == "1")); put(os.path.join(c, "draw.css"), style())
    for j, q in enumerate(PAINT): material(f"dot{j}", q)
    # A piece lies in the plane that faces x: a line from 0 to its length along y with round ends of radius 1. The last one is the sheet of paper, 256 x 256.
    shapes = []
    for j, L in enumerate(STEPS):
        r = [(L + math.cos(t), math.sin(t)) for t in (-math.pi / 2 + math.pi * q / 10 for q in range(11))] + [(math.cos(t), math.sin(t)) for t in (math.pi / 2 + math.pi * q / 10 for q in range(11))]
        shapes.append([p for q, p in enumerate(r) if math.dist(p, r[q - 1]) > 1e-4])
    shapes.append([(-128, -128), (128, -128), (128, 128), (-128, 128)])
    groups = '{ _class = "DefaultMaterialGroup" remaps = [ { from = "dot.vmat" to = "%sdot0.vmat" } ] use_global_default = false global_default_material = "" },\n' % fx + "".join('{ _class = "MaterialGroup" name = "skin%d" remaps = [ { from = "%sdot0.vmat" to = "%sdot%d.vmat" } ] },\n' % (j, fx, fx, j) for j in range(1, len(PAINT)))
    for j, P in enumerate(shapes):     # obj files are read as y z x
        put(os.path.join(md, f"ink{j}.obj"), "\n".join(["o piece"] + [f"v {y:.4f} {z:.4f} 0.0000" for y, z in P] + [f"vt {y:.4f} {z:.4f}" for y, z in P] + ["usemtl dot"] + [f"f 1/1 {k}/{k} {k + 1}/{k + 1}" for k in range(2, len(P))]) + "\n")
        put(os.path.join(md, f"ink{j}.vmdl"), '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n{\n rootNode =\n {\n  _class = "RootNode"\n  children =\n  [\n   { _class = "MaterialGroupList" children = [\n' + groups + f' ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/undertale/ink{j}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
    return len(shapes)
