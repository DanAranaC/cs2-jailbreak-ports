"""The colors of all models: one small picture with fields (swatches), so hundreds of things share one material. Used by materials.py and inside Blender.
name: (number of the field, (r, g, b) as you see it on the screen). Never change a number, add new ones at the end."""
GRID = 8        # 8 x 8 fields
_ = dict(cream=(240, 232, 216), cloud=(246, 244, 242), snow=(226, 230, 238), stone=(176, 170, 164), ash=(112, 112, 122), ink=(34, 40, 66), night=(38, 54, 118), black=(24, 24, 30),
    red=(196, 44, 56), wine=(134, 26, 48), rose=(238, 142, 160), blush=(250, 206, 204), orange=(236, 128, 52), peach=(250, 186, 130), sun=(252, 204, 84), honey=(206, 140, 44),
    leaf=(84, 150, 74), moss=(52, 104, 62), mint=(150, 214, 178), teal=(38, 142, 146), sky=(140, 192, 236), blue=(62, 118, 208), violet=(122, 88, 190), lilac=(192, 172, 232),
    wood=(150, 98, 58), bark=(98, 64, 44), oak=(196, 146, 92), paper=(246, 232, 200), warm=(255, 216, 130), ice=(178, 226, 255), ember=(255, 132, 48), spring=(150, 255, 170),
    pink=(255, 110, 180), aqua=(80, 226, 232))
SWATCHES = {n: (i, c) for i, (n, c) in enumerate(_.items())}
