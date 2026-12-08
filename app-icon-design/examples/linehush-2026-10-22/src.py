"""LineHush 图标（2026-10-22 设计会话）四个方案的 SVG 源，作为用 iconlib 写图标源的示例。

用途：演示“48 网格主稿 + 16/20/24/32 逐像素手绘小尺寸稿”的写法——主稿用平滑形状、渐变与
投影滤镜，小尺寸稿用 crispEdges 矩形、box() 像素圆角和 pixels() ASCII 像素画逐像素控制。
本目录只保留了 A（夜色日记本，A-book/）与 B（夹着照片的一页，B-photo/）的产物；
C（光标）、D（图文行）的源码仍在下面，可生成出来对照。

用法：
    python -I src.py <out_dir> [A B C D]
        -> <out_dir>/<A-book|B-photo|C-caret|D-rows>/{master,s16,s20,s24,s32}.svg（不给方案名则全部生成）
    python -I ../../scripts/render_sheet.py <out_dir>        # 渲染 PNG、sheet.png、all.png
    python -I ../../scripts/make_ico.py <out_dir>/A-book/png <out_dir>/A-book.ico
不要把 <out_dir> 设成本目录，以免覆盖这里保存的示例产物。
"""
import sys
from pathlib import Path

# iconlib.py 位于技能的 scripts/ 目录：examples/linehush-2026-10-22/src.py -> ../../scripts
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from iconlib import svg, lg, R, P, box, hline, pixels, crescent  # noqa: E402

SHADOW = ('<filter id="sh" x="-20%" y="-20%" width="140%" height="140%">'
          '<feDropShadow dx="0" dy="0.5" stdDeviation="0.6" flood-color="{c}" flood-opacity="{o}"/></filter>')
OUTER = ('<filter id="all" x="-20%" y="-20%" width="140%" height="140%">'
         '<feDropShadow dx="0" dy="0.5" stdDeviation="0.5" flood-color="#000" flood-opacity="0.16"/></filter>')


# ----------------------------------------------------------------------------
# Shared paper page (B, C, D): coloured page, white sheet band, dark board band
# ----------------------------------------------------------------------------

def page_master(x, w, page, board, shadow="#000"):
    defs = (lg("pg", [(0, page[0]), (1, page[1])], x, 2, x + w, 39)
            + lg("bd", [(0, board[0]), (1, board[1])], x, 42, x + w, 46)
            + lg("st", [(0, "#E9E9E9"), (0.35, "#FAFAFA"), (1, "#E2E2E2")], 0, 39, 0, 42)
            + SHADOW.format(c=shadow, o=0.32) + OUTER)
    body = (R(x, 30, w, 16, "url(#bd)", rx=2, crisp=False)
            + R(x, 30, w, 12, "url(#st)", rx=2, crisp=False, extra=' filter="url(#sh)"')
            + R(x, 2, w, 37, "url(#pg)", rx=2, crisp=False, extra=' filter="url(#sh)"'))
    return defs, body


# per-size page layout: x, width, first page row, sheet rows, board rows
T = {16: dict(x=2, w=12, top=0, sheet=[14], board=[15]),
     20: dict(x=3, w=14, top=1, sheet=[17], board=[18]),
     24: dict(x=3, w=18, top=1, sheet=[20, 21], board=[22, 23]),
     32: dict(x=4, w=24, top=1, sheet=[28, 29], board=[30, 31])}


def page_small(n, page, board, x=None, w=None):
    t = T[n]
    x = t["x"] if x is None else x
    w = t["w"] if w is None else w
    top, sheet, brd = t["top"], t["sheet"], t["board"]
    h = sheet[0] - top
    defs = lg("pg", [(0, page[0]), (1, page[1])], x, top, x + w, sheet[0])
    body = []
    # page with rounded top corners (bottom corners hidden by the sheet)
    body.append(box(x, top, w, h + 1, "url(#pg)", top=0.55, bottom=1))
    if n <= 20:  # darker 1px side edges like Notepad's small sizes
        body.append(R(x, top + 1, 1, h - 1, "#000", 0.07) + R(x + w - 1, top + 1, 1, h - 1, "#000", 0.10))
    # sheet band(s)
    for i, y in enumerate(sheet):
        col = "#D3D3D3" if (len(sheet) == 2 and i == 0) else "#EDEDED"
        body.append(R(x, y, w, 1, col))
        if i == len(sheet) - 1:  # rounded sheet ends reveal the board
            body.append(P(x, y, board[0], 0.6) + P(x + w - 1, y, board[0], 0.6))
    # board band(s)
    for i, y in enumerate(brd):
        col = board[1] if (len(brd) == 2 and i == 0) else board[0]
        last = i == len(brd) - 1
        if last:
            body.append(R(x + 1, y, w - 2, 1, col) + P(x, y, col, 0.6) + P(x + w - 1, y, col, 0.6))
        else:
            body.append(R(x, y, w, 1, col))
    return defs, "".join(body)


# ----------------------------------------------------------------------------
# A  夜色日记本
# ----------------------------------------------------------------------------
A_COVER = ("#6A70E8", "#3337A3")
A_PAGES = ("#FFF8E8", "#E9D5AE")
A_BACK = ("#2B2E86", "#1D1F63")
A_MOON = ("#FFF4D2", "#F6C462")
A_RIB = ("#FF8C72", "#E2463A")


def a_master():
    defs = (lg("cv", [(0, A_COVER[0]), (1, A_COVER[1])], 6, 2, 38, 41)
            + lg("pp", [(0, A_PAGES[0]), (1, A_PAGES[1])], 8, 4, 40, 43)
            + lg("bk", [(0, A_BACK[0]), (1, A_BACK[1])], 9, 5, 42, 45)
            + lg("mn", [(0, A_MOON[0]), (1, A_MOON[1])], 15, 11, 27, 26)
            + lg("rb", [(0, A_RIB[0]), (1, A_RIB[1])], 27, 40, 32, 47.5)
            + SHADOW.format(c="#10123F", o=0.38) + OUTER)
    body = ('<g filter="url(#all)">'
            + R(9, 5, 33, 40, "url(#bk)", rx=2, crisp=False)
            + R(8, 4, 32, 39, "url(#pp)", rx=1.5, crisp=False, extra=' filter="url(#sh)"')
            # page-edge hairlines on the visible bands
            + '<path d="M39.2 7 V41.4 M10 42.2 H39.2" stroke="#D6BF92" stroke-width="0.4" fill="none"/>'
            + '<path d="M27 38 H32 V47.5 L29.5 45.3 L27 47.5 Z" fill="url(#rb)" filter="url(#sh)"/>'
            + R(6, 2, 32, 39, "url(#cv)", rx=2, crisp=False, extra=' filter="url(#sh)"')
            # spine: slightly darker strip + hinge highlight
            + '<path d="M8 2 H10 V41 H8 A2 2 0 0 1 6 39 V4 A2 2 0 0 1 8 2 Z" fill="#000" opacity="0.13"/>'
            + R(10, 2, 0.6, 39, "#FFFFFF", 0.16, crisp=False)
            + crescent("m", 21.5, 18.5, 8, 25.6, 14.6, 6.6, "url(#mn)")
            + '<path d="M30.5 9 L31.1 10.9 L33 11.5 L31.1 12.1 L30.5 14 L29.9 12.1 L28 11.5 L29.9 10.9 Z" fill="#FFEDBD"/>'
            + '</g>')
    return svg(48, body, defs)


def a_small(n):
    # cover box, page offset, back offset, ribbon (x, width, rows), moon geometry
    cfg = {
        16: dict(c=(2, 0, 10, 12), cream=1, back=2, rib=(7, 3, 12, 15), moon=(4, 2, [
            ".hM...",
            "hMh...",
            "MM....",
            "MM....",
            "MMh..h",
            "hMMMMM",
            ".hMMh."])),
        20: dict(c=(3, 1, 12, 14), cream=1, back=2, rib=(9, 3, 15, 19), moon=(5, 3, [
            "..hM....",
            ".hMh....",
            "hMM.....",
            "MMM.....",
            "MMM.....",
            "MMMh...h",
            "hMMMMMMM",
            ".hMMMMMh",
            "..hMMh.."])),
        24: dict(c=(3, 1, 16, 17), cream=1, back=2, rib=(12, 4, 18, 23), moon=(5, 3, [
            "..hM......",
            ".hMh......",
            "hMM.......",
            "MMM.......",
            "MMM.......",
            "MMMh......",
            "MMMMh...hM",
            "hMMMMMMMMh",
            ".hMMMMMMh.",
            "...hMMh..."])),
        32: dict(c=(4, 1, 21, 22), cream=2, back=3, rib=(16, 4, 23, 30), moon=(7, 4, [
            "...hM........",
            "..hMh........",
            ".hMM.........",
            "hMMM.........",
            "MMMM.........",
            "MMMM.........",
            "MMMMh........",
            "MMMMMh.......",
            "MMMMMMMh...hM",
            "hMMMMMMMMMMMh",
            ".MMMMMMMMMMh.",
            "..hMMMMMMMh..",
            "....hMMMh...."])),
    }[n]
    cx, cy, cw, ch = cfg["c"]
    defs = (lg("cv", [(0, A_COVER[0]), (1, A_COVER[1])], cx, cy, cx + cw, cy + ch)
            + lg("mn", [(0, A_MOON[0]), (1, A_MOON[1])], 0, cy, 0, cy + ch * 0.6))
    o1, o2 = cfg["cream"], cfg["back"]
    body = [box(cx + o2, cy + o2, cw, ch, A_BACK[1], top=0.6, bottom=0.6),
            box(cx + o1, cy + o1, cw, ch, "#F3E4C4", top=1, bottom=1)]
    if o1 == 2:  # 2px cream band: inner row/col a touch darker (page edge)
        body.append(R(cx + cw, cy + 3, 1, ch - 2, "#E2CDA2") + R(cx + 3, cy + ch, cw - 2, 1, "#E2CDA2"))
    rx, rw, r0, r1 = cfg["rib"]
    body.append(R(rx, r0, rw, r1 - r0, A_RIB[1]))
    body.append(P(rx, r1, A_RIB[1]) + P(rx + rw - 1, r1, A_RIB[1]))
    body.append(box(cx, cy, cw, ch, "url(#cv)", top=0.55, bottom=0.55))
    m = cfg["moon"]
    if len(m) == 6:
        body.append(crescent("m", *m, "url(#mn)"))
    else:  # hand-drawn pixel moon: (x0, y0, rows)
        x0, y0, rows = m
        body.append(pixels(x0, y0, rows, {"M": "url(#mn)", "h": ("url(#mn)", 0.5), "q": ("url(#mn)", 0.25)}))
    if n == 32:  # tiny four-point star inside the crescent's opening
        body.append(pixels(19, 4, [".s.", "sSs", ".s."], {"S": "#FFEDBD", "s": ("#FFEDBD", 0.55)}))
    return svg(n, "".join(body), defs)


# ----------------------------------------------------------------------------
# B  夹着照片的一页
# ----------------------------------------------------------------------------
B_PAGE = ("#3EBE94", "#106F54")
B_BOARD = ("#17684F", "#0E4B3A")
B_INK = "#063A2D"
SKY = ("#8DD3FA", "#4BA7EE")
SUN = "#FFCF3F"
MTN = ("#2F6CC4", "#5C95E3")


def b_master():
    d0, b0 = page_master(5, 30, B_PAGE, B_BOARD, "#0B3B2E")
    defs = (d0 + lg("sky", [(0, SKY[0]), (1, SKY[1])], 0, 24, 0, 38)
            + '<filter id="ph" x="-30%" y="-30%" width="160%" height="160%">'
              '<feDropShadow dx="-0.3" dy="0.9" stdDeviation="0.9" flood-color="#06382B" flood-opacity="0.45"/></filter>'
            + '<clipPath id="win"><rect x="24.5" y="24" width="15" height="14" rx="0.6"/></clipPath>')
    photo = ('<g transform="rotate(-8 32 33)">'
             + R(22.5, 22, 19, 22, "#FFFFFF", rx=1.2, crisp=False, extra=' filter="url(#ph)"')
             + '<g clip-path="url(#win)">'
             + R(24.5, 24, 15, 14, "url(#sky)", crisp=False)
             + f'<circle cx="35.4" cy="28.2" r="2.3" fill="{SUN}"/>'
             + f'<path d="M23 38 L29.6 30.6 L36.5 38 Z" fill="{MTN[0]}"/>'
             + f'<path d="M30 38 L35.4 32.6 L41 38 Z" fill="{MTN[1]}"/>'
             + '</g></g>')
    body = ('<g filter="url(#all)">' + b0
            + R(10, 9, 20, 3, B_INK, rx=1.5, crisp=False)
            + R(10, 16, 13, 3, B_INK, rx=1.5, crisp=False)
            + photo + '</g>')
    return svg(48, body, defs)


def b_small(n):
    cfg = {
        16: dict(px=2, pw=10, lines=[(4, 2, 6), (4, 5, 4)], ph=(7, 8, 7, 7), win=(1, 1, 5, 4)),
        20: dict(px=3, pw=12, lines=[(5, 4, 8), (5, 7, 5)], ph=(9, 10, 8, 8), win=(1, 1, 6, 5)),
        24: dict(px=3, pw=15, lines=[(6, 4, 10), (6, 8, 6)], ph=(11, 11, 10, 10), win=(1, 1, 8, 6)),
        32: dict(px=4, pw=20, lines=[(8, 6, 13), (8, 11, 8)], ph=(15, 14, 13, 13), win=(1, 1, 11, 8)),
    }[n]
    defs, body = page_small(n, B_PAGE, B_BOARD, cfg["px"], cfg["pw"])
    lh = 1 if n <= 20 else 2
    out = [body]
    for x, y, w in cfg["lines"]:
        out.append(R(x, y, w, lh, B_INK))
    fx, fy, fw, fh = cfg["ph"]
    wx, wy, ww, wh = cfg["win"]
    # shadow on the page left of / under the photo
    out.append(R(fx - 1, fy + 1, 1, fh - 1, "#063A2C", 0.16))
    out.append(box(fx, fy, fw, fh, "#FFFFFF", top=1, bottom=1))
    # outer edge shading so the white frame holds on light backgrounds
    out.append(R(fx + fw - 1, fy, 1, fh, "#BFC8C5") + R(fx, fy + fh - 1, fw, 1, "#BFC8C5"))
    sx, sy = fx + wx, fy + wy
    defs += lg("sky", [(0, SKY[0]), (1, SKY[1])], 0, sy, 0, sy + wh)
    out.append(R(sx, sy, ww, wh, "url(#sky)"))
    # mountains + sun as pixel art inside the window
    art = {
        16: ["...Y.", ".....", ".M...", "MMMmm"],
        20: ["....Y.", "......", ".M....", "MMM.m.", "MMMmmm"],
        24: ["........", ".....YY.", "..n..YY.", ".nMn....", "nMMMn.mm", "MMMMMMmm"],
        32: ["...........", ".......hYh.", "...n...YYY.", "..nMn..hYh.", ".nMMMn...m.", "nMMMMMn.mmm", "MMMMMMMnmmm", "MMMMMMMMmmm"],
    }[n]
    out.append(pixels(sx, sy, art, {"Y": SUN, "h": (SUN, 0.5), "M": MTN[0], "n": (MTN[0], 0.5), "m": MTN[1]}))
    return svg(n, "".join(out), defs)


# ----------------------------------------------------------------------------
# C  光标
# ----------------------------------------------------------------------------
C_PAGE = ("#FF8A5C", "#D23F1E")
C_BOARD = ("#A23A1E", "#7A2711")
C_CARET = "#26236B"


def c_master():
    d0, b0 = page_master(8, 32, C_PAGE, C_BOARD, "#5A1A08")
    body = ('<g filter="url(#all)">' + b0
            + R(13, 9, 22, 3, "#FFFFFF", rx=1.5, crisp=False)
            + R(13, 16, 22, 3, "#FFFFFF", rx=1.5, crisp=False)
            + R(13, 24, 8, 3, "#FFFFFF", rx=1.5, crisp=False)
            + R(23, 21, 3, 9, C_CARET, rx=1, crisp=False)
            + '</g>')
    return svg(48, body, d0)


def c_small(n):
    cfg = {
        16: dict(lines=[(4, 2, 8), (4, 5, 8), (4, 9, 3)], caret=(8, 7, 2, 5), lh=1),
        20: dict(lines=[(5, 4, 10), (5, 7, 10), (5, 11, 3)], caret=(9, 9, 2, 5), lh=1),
        24: dict(lines=[(6, 4, 12), (6, 8, 12), (6, 13, 4)], caret=(11, 11, 2, 6), lh=2),
        32: dict(lines=[(8, 7, 16), (8, 12, 16), (8, 18, 6)], caret=(16, 15, 2, 8), lh=2),
    }[n]
    defs, body = page_small(n, C_PAGE, C_BOARD)
    out = [body]
    for x, y, w in cfg["lines"]:
        out.append(R(x, y, w, cfg["lh"], "#FFFFFF"))
    x, y, w, h = cfg["caret"]
    out.append(R(x, y, w, h, C_CARET))
    return svg(n, "".join(out), defs)


# ----------------------------------------------------------------------------
# D  图文行
# ----------------------------------------------------------------------------
D_PAGE = ("#A98CFB", "#6542D4")
D_BOARD = ("#4A31A6", "#2F1F78")
TILE = "#F2EEFF"
D_MTN = ("#5434C2", "#A992FA")


def d_master():
    d0, b0 = page_master(8, 32, D_PAGE, D_BOARD, "#24135E")
    defs = (d0 + '<clipPath id="t1"><rect x="13" y="15" width="13" height="11" rx="1.5"/></clipPath>'
            + '<clipPath id="t2"><rect x="28" y="15" width="7" height="11" rx="1.5"/></clipPath>')
    t1 = (R(13, 15, 13, 11, TILE, rx=1.5, crisp=False) + '<g clip-path="url(#t1)">'
          + f'<circle cx="22.6" cy="18.6" r="1.8" fill="{SUN}"/>'
          + f'<path d="M18 26 L22.4 20.6 L27.5 26 Z" fill="{D_MTN[1]}"/>'
          + f'<path d="M11.5 26 L17 19.2 L22.5 26 Z" fill="{D_MTN[0]}"/></g>')
    t2 = (R(28, 15, 7, 11, TILE, rx=1.5, crisp=False) + '<g clip-path="url(#t2)">'
          + f'<path d="M26.5 26 L29.3 22.4 L32.3 26 Z" fill="{D_MTN[1]}"/>'
          + f'<path d="M28.6 26 L32.6 20.6 L36.6 26 Z" fill="{D_MTN[0]}"/></g>')
    body = ('<g filter="url(#all)">' + b0
            + R(13, 8, 22, 3, "#FFFFFF", rx=1.5, crisp=False)
            + '<g transform="translate(0 -1)">' + t1 + t2
            + R(13, 30, 16, 3, "#FFFFFF", rx=1.5, crisp=False)
            + '</g></g>')
    return svg(48, body, defs)


def d_small(n):
    cfg = {
        16: dict(l1=(3, 2, 9), l2=(3, 10, 7), lh=1, tiles=[(3, 4, 5, 5), (9, 4, 3, 5)]),
        20: dict(l1=(4, 4, 11), l2=(4, 12, 8), lh=1, tiles=[(4, 6, 6, 5), (11, 6, 4, 5)]),
        24: dict(l1=(5, 4, 13), l2=(5, 14, 9), lh=2, tiles=[(5, 7, 8, 6), (14, 7, 4, 6)]),
        32: dict(l1=(7, 6, 18), l2=(7, 20, 12), lh=2, tiles=[(7, 10, 11, 8), (19, 10, 6, 8)]),
    }[n]
    arts = {
        16: ([".....", "...Y.", ".M...", "MMM..", "MMMMm"],
             ["...", "...", "..M", ".MM", "MMM"]),
        20: (["......", "....Y.", ".M....", "MMM.m.", "MMMMmm"],
             ["....", "....", "..M.", ".MMM", "MMMM"]),
        24: (["........", ".....YY.", "..n..YY.", ".nMn....", "nMMMn.mm", "MMMMMMmm"],
             ["....", "....", "....", "..n.", "mnMn", "mMMM"]),
        32: (["...........", ".......hYh.", "...n...YYY.", "..nMn..hYh.", ".nMMMn...m.", "nMMMMMn.mmm", "MMMMMMMnmmm", "MMMMMMMMmmm"],
             ["......", "......", "......", "...n..", "..nMn.", "mnMMMn", "mMMMMM", "MMMMMM"]),
    }[n]
    defs, body = page_small(n, D_PAGE, D_BOARD)
    out = [body]
    for key in ("l1", "l2"):
        x, y, w = cfg[key]
        out.append(R(x, y, w, cfg["lh"], "#FFFFFF"))
    pal = {"Y": SUN, "h": (SUN, 0.5), "M": D_MTN[0], "n": (D_MTN[0], 0.5), "m": D_MTN[1]}
    for (tx, ty, tw, th), art in zip(cfg["tiles"], arts):
        if n == 32:
            out.append(box(tx, ty, tw, th, TILE, top=0.5, bottom=1))
        else:
            out.append(R(tx, ty, tw, th, TILE))
        out.append(pixels(tx, ty, art, pal))
    return svg(n, "".join(out), defs)


BUILD = {"A": (a_master, a_small), "B": (b_master, b_small), "C": (c_master, c_small), "D": (d_master, d_small)}
DIRS = {"A": "A-book", "B": "B-photo", "C": "C-caret", "D": "D-rows"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("用法：python -I src.py <out_dir> [A B C D]")
    out = Path(sys.argv[1]).resolve()
    if out == Path(__file__).resolve().parent:
        sys.exit("不要输出到示例目录本身，会覆盖保存的产物")
    for k in sys.argv[2:] or BUILD:
        m, s = BUILD[k]
        d = out / DIRS[k]
        d.mkdir(parents=True, exist_ok=True)
        (d / "master.svg").write_text(m(), encoding="utf-8")
        for n in (16, 20, 24, 32):
            (d / f"s{n}.svg").write_text(s(n), encoding="utf-8")
        print(f"{k} -> {d}")
