"""Board games: night, crystal and gold. The shapes are those of chess pieces, no wings. The map is built in an own addon, build_chess.py copies what it uses."""
from kit import *
C, S = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))

def pawn(k, at, q, stone, trim="gold"):
    """a small pawn, 20 high at q = 1"""
    x, y, z = at; k.lathe([(r * q, h * q) for r, h in ((6, 0), (6, 1.6), (4.6, 3), (3, 6), (2.2, 11), (3.4, 12.4), (3.4, 13.2), (0, 13.2))], stone, 16, at=at); k.ball((x, y, z + 16.2 * q), 3.7 * q, stone, 14, 8); k.ring((x, y, z + 2.4 * q), 5.3 * q, .55 * q, trim, 16, 5); k.ring((x, y, z + 12.8 * q), 3.4 * q, .5 * q, trim, 16, 5)

@model("king_crystal", "chess", note="showpiece: a giant king grown from crystal, gold climbs around it. The ring of pawns (king_ring) turns around it at z 120", budget=20000)
def king_crystal(k):
    k.lathe([(62, 0), (62, 7), (56, 11), (51, 18), (57, 24), (57, 30), (45, 37), (0, 37)], "marble", 48); [k.ring((0, 0, z), r, w, "gold", 48, 8) for z, r, w in ((9, 59.5, 1.8), (19, 52.4, 1.5), (32.4, 54, 1.7))]
    for i in range(12): a = 30 * i; k.ball((61.5 * C(a), 61.5 * S(a), 3.6), 2.7, "gem:violet" if i % 2 else "gem:ice", 12, 8)
    body = [(39, 36), (31, 56), (24, 88), (20, 124), (19, 150), (22, 172), (30, 186)]; k.lathe(body, "gem:sky", 8, a0=22.5)
    def at(z):
        for (r0, z0), (r1, z1) in zip(body, body[1:]):
            if z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return body[-1][0]
    for s in range(3):        # three vines of gold wind up, with buds of crystal
        P = [(1.03 * at(z) * C(120 * s + 1.9 * (z - 40)), 1.03 * at(z) * S(120 * s + 1.9 * (z - 40)), z) for z in [40 + 142 * i / 48 for i in range(49)]]; k.tube(P, [2.3 - 1.1 * i / 48 for i in range(49)], "gold", 8)
        for i in (8, 18, 28, 38): x, y, z = P[i]; q = math.hypot(x, y); k.crystal((x, y, z), 2.6, 12, "gem:lilac" if i % 4 else "gem:aqua", turn=(0, 52, math.degrees(math.atan2(y, x))))
    k.lathe([(30, 0), (36, 3), (36, 6), (27, 9), (27, 12), (32, 14), (32, 16), (0, 16)], "gold", 40, at=(0, 0, 184)); [k.ball((36.4 * C(22.5 * i), 36.4 * S(22.5 * i), 188.5), 2.2, "gem:violet", 10, 6) for i in range(16)]
    k.lathe([(20, 0), (25, 14), (37, 48), (35, 54), (20, 60), (0, 66)], "gem:ice", 8, at=(0, 0, 199), a0=22.5); k.ring((0, 0, 247), 36.6, 2.2, "gold", 48, 8)
    for i in range(8):
        a = 45 * i; k.tube([(1.02 * r * C(a + 22.5), 1.02 * r * S(a + 22.5), z) for r, z in ((21, 201), (25.4, 213), (37, 246))], [1.6, 1.4, 1.2], "gold", 6); k.crystal((36 * C(a), 36 * S(a), 247), 4.4, 25, "gem:sun" if i % 2 else "gem:lilac", turn=(0, 14, a)); k.ball((36.6 * C(a + 22.5), 36.6 * S(a + 22.5), 252), 3.1, "gold", 12, 8)
    k.lathe([(6, 0), (9, 3), (9, 6), (5, 9), (0, 9)], "gold", 24, at=(0, 0, 262))        # the cross: four arms that get wider, a stone in the middle
    arm = [(-3, 0), (3, 0), (7, 17), (0, 14.5), (-7, 17)]
    for i in range(4): k.plate(arm, 6, "gold", .8, at=(-3, 0, 288), turn=(90, 0, 90)).move(0, 0, -288).turn(90 * i, 0, 0).move(0, 0, 288)
    k.ball((0, 0, 288), 6, "gem:violet", 16, 10); k.hull_cyl((0, 0, 0), 62, 37, 12); k.hull_cyl((0, 0, 37), 40, 160, 8, 34)
@model("king_ring", "part", note="ring of the crystal king: twelve pawns, white and black, walk around it. Turns around z", budget=16000)
def king_ring(k):
    k.ring((0, 0, 0), 104, 2.6, "gold", 96, 8); k.ring((0, 0, 0), 112, 1.2, "gold", 96, 6)
    for i in range(12): a = 30 * i; x, y = 108 * C(a), 108 * S(a); k.cyl((x, y, -1.6), 9, 3.6, "gold", 20, .8); pawn(k, (x, y, 1.8), 1.25, "marble" if i % 2 else "ink"); k.crystal((108 * C(a + 15), 108 * S(a + 15), -8), 2.2, 16, "gem:lilac" if i % 2 else "gem:aqua")

def throne(k, stone, cloth, gem, trim2):
    """looks to +x, 190 wide, on the place of the old blocks: x -60 to 50. Its back is flat at x -52, the letters of the map hang there"""
    k.box((-5, 0, 7), (110, 180, 14), stone, 1.6); k.box((-7, 0, 21), (90, 140, 14.4), stone, 1.4)
    for z, x, w, d in ((12.4, -5, 110, 180), (26.6, -7, 90, 140)): k.tube([(x + a * w / 2, b * d / 2, z - 1) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))], 1.3, "gold", 6, True)
    for i in range(7): k.ball((50.2, -72 + 24 * i, 6.2), 2.8, gem if i % 2 else "gold", 12, 8, size=(.6, 1, 1))
    k.pillow((-4, 0, 33), (70, 92, 14), cloth); [k.ball((29, s * 43, 33), 3, "gold", 10, 6) for s in (-1, 1)]
    out = [(-48, 0), (48, 0), (50, 80), (46, 112), (34, 126), (22, 132), (12, 146), (0, 166), (-12, 146), (-22, 132), (-34, 126), (-46, 112), (-50, 80)]
    k.plate(out, 14, stone, 1.2, at=(-52, 0, 28), turn=(90, 0, 90)); k.tube([(-37.4, y, 28 + z) for y, z in out[1:] + out[:1]], 2.2, "gold", 8)
    k.plate([(y * .74, 16 + z * .74) for y, z in out], 3, cloth, 1, at=(-39, 0, 28), turn=(90, 0, 90)); k.tube([(-36, y * .74, 44 + z * .74) for y, z in out], 1, "gold", 6, True)
    for y, z in [(b * 12, 62 + 15 * a) for a in range(4) for b in ((-2, 0, 2) if a % 2 == 0 else (-1, 1))]: k.ball((-35.9, y, z), 1.9, "gold", 10, 6, size=(.7, 1, 1))        # buttons
    k.lathe([(5, 0), (7, 2), (5, 5), (8, 13), (6, 16), (0, 18)], "gold", 20, at=(-45, 0, 193)); k.box((-45, 0, 217), (3, 3.4, 15), "gold", .6); k.box((-45, 0, 218), (4.2, 11, 3.4), "gold", .6); k.ball((-37, 0, 180), 4.6, gem, 16, 10, size=(.6, 1, 1.3))
    for s in (-1, 1):
        k.lathe([(9, 0), (9, 4), (6.4, 8), (5.4, 60), (5, 104), (8, 109), (8, 113), (0, 113)], stone, 24, at=(-45, s * 61, 28)); [k.ring((-45, s * 61, z), r, 1, "gold", 24, 6) for z, r in ((33, 8.6), (88, 5.8), (138.6, 7.6))]
        k.lathe([(6, 0), (4, 3), (7, 10), (5.6, 17), (1.6, 23), (0, 23)], trim2, 20, at=(-45, s * 61, 141)); k.ball((-45, s * 61, 165.6), 2.4, "gold", 12, 8); k.ring((-45, s * 61, 144), 4.6, .8, "gold", 20, 6)        # bishops on the posts
        k.box((-10, s * 60, 45), (54, 12, 34), stone, 1.4); k.tube(curve([(-37, s * 60, 66), (-16, s * 60, 65), (8, s * 60, 67), (19, s * 60, 64)], 12), [3.6 + .16 * i for i in range(13)], "gold", 10); k.ball((21, s * 60, 64), 6.6, "gold", 18, 10); k.ball((26, s * 60, 64), 3, gem, 12, 8); k.pillow((-10, s * 60, 69.2), (36, 9, 5), cloth, n=16, rows=6)
        k.scroll((17.8, s * 60, 38), 14, "gold", turn=(0, 0, 90), side=s, n=18); k.crystal((36, s * 78, 14), 4, 19, gem); k.ring((36, s * 78, 15), 4.6, 1, "gold", 16, 6)
@model("throne_white", "chess", note="seat of white: marble and wine red, bishops on the posts, the cross of the king", budget=14000)
def throne_white(k): throne(k, "marble", "wine", "gem:sun", "marble")
@model("throne_black", "chess", note="seat of black: night blue and violet", budget=14000)
def throne_black(k): throne(k, "ink", "violet", "gem:ice", "ink")

@model("chess_clock", "chess", note="as high as a player: two dials, one button is down", budget=9000)
def chess_clock(k):
    k.lathe([(20, 0), (20, 4), (14, 8), (9, 14), (8, 30), (13, 36), (16, 38), (16, 41), (0, 41)], "marble", 32); [k.ring((0, 0, z), r, 1, "gold", 32, 6) for z, r in ((6, 17.4), (14, 9.4), (39.5, 16.2))]
    k.box((0, 0, 61), (20, 66, 34), "night", 3, 3); k.box((0, 0, 43), (23, 70, 3.4), "gold", 1); k.box((0, 0, 79), (22, 68, 3), "gold", 1)
    for s, (h, m) in ((-1, (300, 10)), (1, (40, 200))):
        k.lathe([(13.4, 0), (13.4, 1.6), (0, 1.6)], "cream", 36, at=(9.6, s * 16.4, 61), turn=(0, 90, 0)); k.ring((11, s * 16.4, 61), 13.6, 1.5, "gold", 36, 8, turn=(0, 90, 0))
        for i in range(12): a = 30 * i; k.box((11.5, s * 16.4 + 11 * S(a), 61 + 11 * C(a)), (.8, .8 if i % 3 else 1.3, 2.4 if i % 3 else 3.4), "ink", turn=(-a, 0, 0))
        for a, l, w, x in ((h, 6.2, 1.5, 11.9), (m, 9.4, 1, 12.6)): k.box((x, s * 16.4 + l / 2 * S(a), 61 + l / 2 * C(a)), (.7, w, l), "wine", turn=(-a, 0, 0))
        k.ball((12.6, s * 16.4, 61), 1.4, "gold", 10, 6); k.cyl((0, s * 17, 80), 3, 8 if s > 0 else 3.4, "gold", 16); k.cyl((0, s * 17, 87 if s > 0 else 82.6), 6, 3, "gem:red" if s < 0 else "gem:aqua", 20, .8)
    pawn(k, (0, 0, 80.4), 1.1, "marble"); k.crystal((11, 0, 71), 2, 6, "gem:sun", turn=(180, 0, 0)); k.hull_cyl((0, 0, 0), 17, 42); k.hull_box((0, 0, 61), (22, 68, 38))

@model("book_table", "chess", note="round table: books about openings, a globe, a candle, a lost pawn", budget=14000)
def book_table(k):
    k.lathe([(5, 0), (6, 6), (3.6, 12), (5.6, 22), (3.4, 32), (8, 36), (0, 36)], "gold", 20, at=(0, 0, 4))
    for i in range(3): a = 120 * i; k.tube(curve([(3 * C(a), 3 * S(a), 14), (12 * C(a), 12 * S(a), 13), (18 * C(a), 18 * S(a), 5), (23 * C(a), 23 * S(a), 2.4)], 10), [2.6 - .08 * j for j in range(11)], "gold", 8); k.ball((23 * C(a), 23 * S(a), 2.8), 2.8, "gold", 12, 8)
    k.lathe([(27, 0), (30, 1.2), (30, 3), (28.6, 4), (0, 4)], "ink", 48, at=(0, 0, 39.4)); k.ring((0, 0, 41.6), 30, 1.1, "gold", 48, 6)
    def book(x, y, z, w, d, h, turn, color): P = k.group(lambda: (k.box((0, 0, h / 2), (w - 1.4, d - 1, h - 1.2), "paper"), k.box((0, 0, .4), (w, d, .8), color, .2), k.box((0, 0, h - .4), (w, d, .8), color, .2), k.box((-w / 2 + .1, 0, h / 2), (1.3, d - .8, h + .3), color, .3), [k.box((-w / 2 - .1, s * d * .3, h / 2), (.5, 1, h - .6), "gold") for s in (-1, 1)])); [p.turn(0, 0, turn).move(x, y, z) for p in P]
    book(-9, 12, 43.5, 15, 20, 3.6, 12, "wine"); book(-9.6, 11.4, 47.2, 14, 18, 3, 34, "teal"); book(-8.6, 12, 50.3, 12, 16, 3.4, -6, "honey")
    k.box((13, 9, 44), (12, 17, .9), "wine", .3, turn=(0, 0, -24)); [k.pillow((13 + s * 4 * S(24), 9 + s * 4 * C(24), 45.1), (10.6, 7.8, 2), "paper", turn=(0, 0, -24), n=16, rows=6, square=.3) for s in (-1, 1)]        # an open book
    k.lathe([(6, 0), (6, 1), (2, 2.4), (1.4, 6), (0, 6)], "gold", 20, at=(-6, -13, 43.4)); k.ball((-6, -13, 58), 8, "gem:blue", 24, 14); k.ring((-6, -13, 58), 9.6, .7, "gold", 32, 6, turn=(66, 0, 20)); k.ring((-6, -13, 58), 8.1, .35, "gold", 28, 5, turn=(0, 23, 0)); k.ring((-6, -13, 58), 8.1, .35, "gold", 28, 5, turn=(90, 23, 0))
    for a, b, q in ((20, 10, 3.4), (80, 35, 2.8), (-40, -20, 3.2), (150, 5, 3), (210, 40, 2.6)): k.ball((-6 + 7.3 * C(a) * C(b), -13 + 7.3 * S(a) * C(b), 58 + 7.3 * S(b)), q, "leaf", 10, 6, size=(.5, 1, 1), turn=(0, -b, a))
    k.lathe([(5, 0), (5, .8), (2, 1.6), (2, 4), (3, 4.6), (0, 4.6)], "gold", 16, at=(16, -11, 43.4)); k.cyl((16, -11, 47.6), 1.7, 11, "cream", 12); k.lathe([(.7, 0), (1.3, 1.8), (.7, 4), (0, 6.4)], "glow:warm", 8, at=(16, -11, 58.5)); pawn(k, (3, -2, 43.4), .55, "marble")
    k.hull_cyl((0, 0, 0), 24, 39); k.hull_cyl((0, 0, 39), 30, 5, 12)
