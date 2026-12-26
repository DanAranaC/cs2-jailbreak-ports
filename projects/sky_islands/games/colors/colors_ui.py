"""The screens of Advanced colors (custom_hud_layout). Movement on the screen is done by css transitions: the script only switches classes."""
COLORS = [("RED", (255, 34, 34)), ("YELLOW", (255, 226, 24)), ("BLUE", (30, 84, 255)), ("GREEN", (30, 215, 60)), ("WHITE", (245, 245, 245)), ("PURPLE", (140, 30, 235)), ("ORANGE", (255, 124, 10)), ("CYAN", (20, 225, 240)), ("PINK", (255, 90, 190))]
OPTIONS = ["level", "mode", "damage", "stop", "auto"]; TIMES = [t / 10 for t in range(20, 61)]
def layout():
    T = lambda i, c: f'<Label id="{i}" class="{c}" text="{{s:{i}}}" />'
    chip = lambda i: f'<Panel id="chip{i}" class="Chip Off">{T(f"word{i}", "Word")}</Panel>'
    opt = lambda i, name: f'<Panel class="Row"><Label class="OptName" text="{name}" /><Button id="{i}_less" class="Turn"><Label class="TurnText" text="-" /></Button>{T(i, "OptValue")}<Button id="{i}_more" class="Turn"><Label class="TurnText" text="+" /></Button></Panel>'
    return f"""<root>
	<styles><include src="file://{{resources}}/styles/custom_game/colors.css" /></styles>
	<Panel class="Root" hittest="false">
		<Panel id="order" class="Order Off" hittest="false"><Panel class="Chips">{chip(0)}{chip(1)}</Panel><Panel class="Track"><Panel id="bar" class="Bar" /></Panel></Panel>
		<Panel id="big" class="Big Off" hittest="false">{T("bigtext", "BigText")}{T("bigsmall", "BigSmall")}</Panel>
		<Panel id="result" class="Result Off" hittest="false">{T("resulttext", "ResultText")}{T("why", "Why")}</Panel>
		<Panel id="state" class="State Off" hittest="false">{T("alive", "Alive")}{T("info", "Info")}</Panel>
		<Panel id="hint" class="Hint Off" hittest="false">{T("hinttext", "HintText")}</Panel>
		<Panel id="edge" class="Edge Off" hittest="false" />
		<Panel id="card" class="Card Off" hittest="false"><Label class="Title" text="ADVANCED COLORS" />{"".join(T(f"help{i}", "Help") for i in range(6))}</Panel>
		<Panel id="menu" class="Menu Off"><Label class="Title" text="ADVANCED COLORS" />
			{opt("level", "Level")}{opt("mode", "Mode")}{opt("damage", "Damage")}{opt("stop", "Stop when left")}{opt("auto", "Gets harder")}
			{T("about", "About")}
			<Panel class="Row"><Button id="start" class="Go"><Label class="GoText" text="START" /></Button><Button id="end" class="Go Stop"><Label class="GoText" text="STOP" /></Button><Button id="close" class="Go Close"><Label class="GoText" text="CLOSE" /></Button></Panel>
		</Panel>
	</Panel>
</root>
"""
def style():
    hx = lambda c: "#%02x%02x%02x" % c; dark = {0, 2, 5}      # white letters on these, black on the others
    chips = "".join(f".Chip.c{i} {{ background-color: {hx(c)}; }}\n.Chip.c{i} Label {{ color: {'white' if i in dark else 'black'}; }}\n" for i, (_, c) in enumerate(COLORS))
    times = "".join(f".Bar.t{round(t * 10)} {{ width: 0px; transition-property: width; transition-duration: {t:.1f}s; transition-timing-function: linear; }}\n" for t in TIMES)
    soft = "transition-property: opacity, transform; transition-duration: 0.18s; transition-timing-function: ease-out;"; box = "background-color: #0b0d16ee; border-radius: 10px; border: 2px solid #ffffff30;"
    return f""".Root {{ width: 100%; height: 100%; }}
Label {{ font-family: Stratum2, 'Arial Unicode MS'; color: white; }}
.Row {{ flow-children: right; margin-top: 8px; }}
.Order {{ horizontal-align: center; margin-top: 120px; flow-children: down; opacity: 1; transform: translateY(0px); {soft} }}
.Order.Off {{ opacity: 0; transform: translateY(-50px); }}
.Chips {{ horizontal-align: center; flow-children: right; }}
.Chip {{ margin: 0px 8px; padding: 10px 34px; border-radius: 12px; background-color: #10131fee; border: 3px solid white; }}
.Chip.Off {{ visibility: collapse; }}
.Word {{ font-size: 58px; font-weight: bold; }}
{chips}.Track {{ horizontal-align: center; width: 620px; height: 14px; margin-top: 12px; border-radius: 7px; background-color: #000000b0; }}
.Bar {{ width: 620px; height: 14px; border-radius: 7px; background-color: gradient( linear, 0% 0%, 100% 0%, from( #ff3355 ), color-stop( 0.4, #ffd72e ), to( #38ff6b ) ); }}
{times}.Big {{ horizontal-align: center; margin-top: 300px; flow-children: down; opacity: 1; transform: scale3d(1, 1, 1); {soft} }}
.Big.Off {{ opacity: 0; transform: scale3d(1.8, 1.8, 1); }}
.BigText {{ horizontal-align: center; font-size: 120px; font-weight: bold; text-shadow: 0px 0px 14px 4.0 #000000; }}
.BigSmall {{ horizontal-align: center; font-size: 30px; text-shadow: 0px 0px 8px 4.0 #000000; }}
.Result {{ horizontal-align: center; vertical-align: center; margin-top: 260px; flow-children: down; opacity: 1; transform: translateY(0px); {soft} }}
.Result.Off {{ opacity: 0; transform: translateY(30px); }}
.ResultText {{ horizontal-align: center; font-size: 54px; font-weight: bold; color: #4dff76; text-shadow: 0px 0px 10px 4.0 #000000; }}
.Why {{ horizontal-align: center; font-size: 26px; text-shadow: 0px 0px 8px 4.0 #000000; }}
.Bad .ResultText {{ color: #ff4055; }}
.State {{ horizontal-align: right; vertical-align: center; margin-right: 30px; padding: 12px 22px; flow-children: down; {box} opacity: 1; transform: translateX(0px); {soft} }}
.State.Off {{ opacity: 0; transform: translateX(80px); }}
.Alive {{ font-size: 32px; font-weight: bold; horizontal-align: right; }}
.Info {{ font-size: 19px; color: #b9c0d8; horizontal-align: right; }}
.Hint {{ horizontal-align: center; vertical-align: bottom; margin-bottom: 170px; padding: 8px 20px; {box} opacity: 1; {soft} }}
.Hint.Off {{ opacity: 0; }}
.HintText {{ font-size: 23px; }}
.Edge {{ width: 100%; height: 100%; border: 16px solid #ff2040c0; opacity: 1; transition-property: opacity; transition-duration: 0.3s; }}
.Edge.Off {{ opacity: 0; }}
.Card {{ horizontal-align: left; vertical-align: center; margin-left: 30px; width: 500px; padding: 20px 24px; flow-children: down; {box} opacity: 1; transform: translateX(0px); {soft} }}
.Card.Off {{ opacity: 0; transform: translateX(-90px); }}
.Title {{ font-size: 32px; font-weight: bold; color: #ffd72e; margin-bottom: 8px; }}
.Help {{ font-size: 21px; width: 100%; margin-bottom: 6px; }}
.Menu {{ horizontal-align: center; vertical-align: center; width: 660px; padding: 26px 32px; flow-children: down; {box} opacity: 1; }}
.Menu.Off {{ visibility: collapse; }}
.OptName {{ width: 230px; font-size: 25px; vertical-align: center; }}
.OptValue {{ width: 230px; font-size: 25px; font-weight: bold; text-align: center; vertical-align: center; color: #ffd72e; }}
.Turn {{ width: 52px; height: 44px; border-radius: 8px; background-color: #2a3150; }}
.Turn:hover {{ background-color: #4a5690; }}
.TurnText {{ horizontal-align: center; vertical-align: center; font-size: 32px; font-weight: bold; }}
.About {{ font-size: 20px; color: #b9c0d8; margin-top: 14px; width: 100%; height: 54px; }}
.Go {{ width: 180px; height: 58px; margin-right: 14px; border-radius: 8px; background-color: #1f9d46; }}
.Go:hover {{ background-color: #2cc95b; }}
.Go.Stop {{ background-color: #a82436; }}
.Go.Stop:hover {{ background-color: #d9334a; }}
.Go.Close {{ background-color: #2a3150; }}
.Go.Close:hover {{ background-color: #4a5690; }}
.GoText {{ horizontal-align: center; vertical-align: center; font-size: 27px; font-weight: bold; }}
"""
