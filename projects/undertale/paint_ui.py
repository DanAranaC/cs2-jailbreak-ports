"""The screens of the paint game (custom_hud_layout, like Valve's example addon cs_script_demo) and the pieces that a drawing is made of."""
import math, os
# thorgot's nine colors first (the buttons on the wall use them), then nine more for the menu
PAINT = [(255, 1, 1), (1, 255, 1), (1, 1, 255), (1, 255, 255), (255, 1, 255), (255, 255, 1), (255, 255, 255), (192, 192, 192), (64, 64, 64),
         (8, 8, 8), (128, 64, 24), (255, 140, 20), (255, 190, 140), (255, 130, 180), (130, 40, 200), (20, 110, 50), (140, 210, 255), (130, 10, 30)]
STEPS = [0, .5, 1, 2, 4, 8, 16, 32, 64]     # lengths of the line pieces, in units of the brush radius
WORDS = 3; LINES = 6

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
	</Panel>
</root>
'''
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
''' + colors + dots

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
