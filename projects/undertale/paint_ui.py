"""The screens of the paint game (custom_hud_layout, like Valve's example addon cs_script_demo) and the pieces that a drawing is made of."""
import math, os
# thorgot's nine colors first (the buttons on the wall use them), then nine more for the menu
PAINT = [(255, 1, 1), (1, 255, 1), (1, 1, 255), (1, 255, 255), (255, 1, 255), (255, 255, 1), (255, 255, 255), (192, 192, 192), (64, 64, 64),
         (8, 8, 8), (128, 64, 24), (255, 140, 20), (255, 190, 140), (255, 130, 180), (130, 40, 200), (20, 110, 50), (140, 210, 255), (130, 10, 30)]
STEPS = [0, .5, 1, 2, 4, 8, 16, 32, 64]     # lengths of the line pieces, in units of the brush radius
WORDS = 3; LINES = 6

def kit():
    """the screens of extras/kit.js: tutorial card, state of the game, list of points, big text, the menu of a game, a question, the text under a camera tour"""
    T = lambda i, c, v=None: f'<Label id="k_{i}" class="{c}" text="{{s:{v or i}}}" />'; B = lambda i, c, v=None, t=None: f'<Button id="kit_{i}" class="{c}">' + (f'<Label text="{t}" />' if t else T(v or i, "BtnText")) + "</Button>"; P = lambda i, c, x, hit=False: f'<Panel id="k_{i}" class="{c} Off"' + ("" if hit else ' hittest="false"') + f">{x}</Panel>"
    many = lambda n, k, c: "".join(T(f"{k}{j}", c) for j in range(n))
    left = T("mgoal", "KGoal") + T("mpage", "Title") + many(8, "l", "KLine") + '<Panel class="Row">' + B("prev", "Tool", t="Back") + B("next", "Tool", t="Next page") + B("tour", "Tool Green", t="Show me (camera)") + "</Panel>" + P("rhead", "", '<Label class="Title" text="RECORDS" />') + many(4, "r", "KLine")
    right = P("mhead", "", '<Label class="Title" text="MODE" />') + "".join(f'<Panel class="Row">{B(f"m{j}", "Pick")}{B(f"m{j + 1}", "Pick")}</Panel>' for j in range(0, 8, 2)) + T("mabout", "KAbout") + P("ohead", "", '<Label class="Title" text="OPTIONS" />') + "".join(f'<Panel class="Row">{B(f"o{j}", "Pick")}{B(f"o{j + 1}", "Pick")}</Panel>' for j in range(0, 6, 2)) + '<Panel class="Row">' + B("a0", "Pick Green") + B("a1", "Pick Green") + '</Panel><Panel class="Row">' + B("a2", "Pick Green") + B("a3", "Pick Green") + "</Panel>"
    return (P("card", "KCard", T("ctitle", "KTitle") + T("cgoal", "KGoal") + many(5, "c", "KLine") + T("cfoot", "KFoot")) + P("status", "KStatus", T("sbig", "Clue") + T("ssmall", "Info") + P("sbar", "KBar", '<Panel id="k_sfill" class="KFill" />')) + P("board", "KBoard", T("btitle", "Title") + many(8, "b", "Line"))
        + P("big", "KBig", T("gbig", "KHuge") + T("gsmall", "KSmall")) + P("caption", "KCaption", T("ctext", "PopText"))
        + P("menu", "KMenu", f'<Panel class="Row"><Panel class="KLeft">{T("mtitle", "KTitle")}{left}</Panel><Panel class="KRight">{right}</Panel></Panel>' + '<Panel class="Row">' + B("other", "Tool", t="Another game") + B("close", "Tool Red", t="Close") + T("mfoot", "KFoot") + "</Panel>", True)
        + P("ask", "Box", T("atitle", "KTitle") + "".join(f'<Button id="kit_q{j}" class="Word">{T(f"q{j}", "WordText")}</Button>' for j in range(8)), True))

def layout():
    T = lambda i, c, v: f'<Label id="{i}" class="{c}" text="{{s:{v}}}" />'; B = lambda i, c, t: f'<Button id="{i}" class="{c}"><Label text="{t}" /></Button>'
    rows = "".join('<Panel class="Row">' + "".join(f'<Button id="col{j}" class="Color c{j}" />' for j in range(k, k + 6)) + "</Panel>" for k in range(0, 18, 6)); sizes = "".join(f'<Button id="size{j}" class="Size"><Panel class="Dot s{j}" /></Button>' for j in range(4))
    return f'''<root>
	<styles><include src="file://{{resources}}/styles/custom_game/draw.css" /></styles>
	<Panel class="Root">
		<Panel id="bar" class="Bar Off" hittest="false">{T("time", "Time", "time")}{T("clue", "Clue", "clue")}{T("info", "Info", "info")}</Panel>
		<Panel id="scores" class="Scores Off" hittest="false"><Label class="Title" text="DRAW AND GUESS" />{"".join(T(f"line{j}", "Line", f"line{j}") for j in range(LINES))}</Panel>
		<Panel id="pop" class="Pop Off" hittest="false">{T("poptext", "PopText", "pop")}</Panel>
		<Panel id="help" class="Help Off" hittest="false"><Panel id="now" class="Now" />{T("helptext", "HelpText", "help")}</Panel>
		<Panel id="menu" class="Box Off">
			<Label class="Title" text="COLOR" />{rows}
			<Label class="Title" text="BRUSH" /><Panel class="Row">{sizes}</Panel>
			<Panel class="Row">{B("eraser", "Tool", "Eraser")}{B("fill", "Tool", "Fill all")}{B("undo", "Tool", "Undo")}{B("clear", "Tool", "Clear")}</Panel>
			<Panel class="Row">{B("play", "Tool Green", "Draw and guess")}{B("stop", "Tool Red", "Stop game")}{B("close", "Tool", "Close")}</Panel>
		</Panel>
		<Panel id="words" class="Box Off"><Label class="Title" text="PICK A WORD TO DRAW" />{"".join(f'<Button id="word{j}" class="Word">{T(f"wordtext{j}", "WordText", f"word{j}")}</Button>' for j in range(WORDS))}</Panel>
		{kit()}
	</Panel>
</root>
'''
KIT_STYLE = '''.KTitle { font-size: 30px; font-weight: bold; color: white; }
.KGoal { font-size: 21px; color: #ffd83a; margin-bottom: 8px; width: 100%; }
.KLine { font-size: 19px; color: white; margin-top: 3px; width: 100%; }
.KFoot { font-size: 17px; color: #9adcff; margin-top: 10px; margin-left: 8px; }
.KAbout { font-size: 18px; color: #cccccc; margin-top: 4px; margin-left: 6px; width: 100%; height: 48px; }
.KCard { horizontal-align: left; vertical-align: center; margin-left: 24px; width: 400px; flow-children: down; padding: 16px 20px; background-color: #000000dd; border: 4px solid white; }
.KStatus { horizontal-align: center; margin-top: 130px; flow-children: down; padding: 8px 30px; background-color: #000000cc; border: 3px solid white; }
.KBar { horizontal-align: center; width: 304px; height: 14px; margin-top: 6px; border: 2px solid white; }
.KFill { height: 100%; width: 0px; background-color: #ffd83a; }
.KBoard { horizontal-align: right; vertical-align: center; margin-right: 24px; width: 290px; flow-children: down; padding: 14px; background-color: #000000cc; border: 3px solid white; }
.KBig { horizontal-align: center; margin-top: 270px; flow-children: down; }
.KHuge { horizontal-align: center; font-size: 76px; font-weight: bold; color: #ffd83a; text-shadow: 0px 0px 8px 4.0 #000000; }
.KHuge.White { color: white; }
.KHuge.Good { color: #5dff7a; }
.KHuge.Bad { color: #ff5050; }
.KSmall { horizontal-align: center; font-size: 28px; color: white; text-shadow: 0px 0px 6px 4.0 #000000; }
.KCaption { horizontal-align: center; vertical-align: bottom; margin-bottom: 140px; padding: 12px 28px; background-color: #000000dd; border: 4px solid white; }
.KMenu { horizontal-align: center; vertical-align: center; flow-children: down; padding: 20px 26px; background-color: #000000f2; border: 4px solid white; }
.KLeft { width: 560px; flow-children: down; margin-right: 26px; }
.KRight { width: 560px; flow-children: down; }
.Pick { width: 268px; padding: 8px 12px; margin: 4px; border: 3px solid #777777; }
.Pick:hover { border: 3px solid white; background-color: #444444; }
.Pick.Chosen { border: 3px solid #ffd83a; background-color: #5a4a00; }
.BtnText { font-size: 19px; color: white; }
''' + "".join(f".KFill.w{j} {{ width: {j * 15}px; }}\n" for j in range(21))

def style():
    colors = "".join(".c%d { background-color: #%02x%02x%02x; }\n" % (j, *c) for j, c in enumerate(PAINT)); dots = "".join(f".s{j} {{ width: {w}px; height: {w}px; }}\n" for j, w in enumerate((8, 16, 28, 44)))
    return '''.Root { width: 100%; height: 100%; }
.Off { visibility: collapse; }
.Bar { horizontal-align: center; margin-top: 130px; flow-children: down; padding: 10px 34px; background-color: #000000dd; border: 3px solid white; }
.Time { horizontal-align: center; font-size: 24px; color: #ffd83a; }
.Clue { horizontal-align: center; font-size: 40px; font-weight: bold; color: white; }
.Info { horizontal-align: center; font-size: 20px; color: #cccccc; }
.Scores { horizontal-align: right; vertical-align: center; margin-right: 24px; width: 290px; flow-children: down; padding: 14px; background-color: #000000cc; border: 3px solid white; }
.Title { font-size: 20px; font-weight: bold; color: #ffd83a; margin-top: 8px; margin-bottom: 6px; }
.Line { font-size: 20px; color: white; }
.Pop { horizontal-align: center; margin-top: 330px; padding: 10px 26px; background-color: #000000dd; border: 3px solid #ffd83a; }
.PopText { font-size: 30px; font-weight: bold; color: white; }
.Help { horizontal-align: center; vertical-align: bottom; margin-bottom: 150px; flow-children: right; padding: 8px 18px; background-color: #000000cc; border: 2px solid white; }
.Now { width: 30px; height: 30px; margin-right: 14px; border: 2px solid white; vertical-align: center; }
.HelpText { font-size: 20px; color: white; vertical-align: center; }
.Box { horizontal-align: center; vertical-align: center; flow-children: down; padding: 18px 24px; background-color: #000000ee; border: 4px solid white; }
.Row { flow-children: right; margin-top: 4px; }
.Color { width: 64px; height: 44px; margin: 4px; border: 3px solid #777777; }
.Color:hover { border: 3px solid white; }
.Size { width: 64px; height: 60px; margin: 4px; border: 3px solid #777777; }
.Size:hover { border: 3px solid white; background-color: #444444; }
.Dot { horizontal-align: center; vertical-align: center; border-radius: 50%; background-color: white; }
.Tool { padding: 8px 16px; margin: 4px; border: 3px solid #777777; }
.Tool Label { font-size: 20px; color: white; }
.Tool:hover { border: 3px solid white; background-color: #444444; }
.Green { background-color: #1d6b2c; }
.Red { background-color: #7a1f1f; }
.Word { width: 420px; padding: 12px 20px; margin-top: 8px; border: 3px solid #777777; }
.Word:hover { border: 3px solid #ffd83a; background-color: #444444; }
.WordText { horizontal-align: center; font-size: 28px; color: white; }
''' + KIT_STYLE + colors + dots

def write(out, material, fx):
    """out: addon folder, material(name, color): writes an unlit material, fx: folder of those materials"""
    a, c, md = (os.path.join(out, *p) for p in (("panorama", "layout", "custom_game"), ("panorama", "styles", "custom_game"), ("models", "undertale")))
    for d in (a, c, md): os.makedirs(d, exist_ok=True)
    def put(p, t):     # unchanged files keep their time, so they are not compiled again
        if not os.path.exists(p) or open(p, encoding="utf8", newline="").read() != t: open(p, "w", encoding="utf8", newline="").write(t)
    put(os.path.join(a, "draw.xml"), layout()); put(os.path.join(c, "draw.css"), style())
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
