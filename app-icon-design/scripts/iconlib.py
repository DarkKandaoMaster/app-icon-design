"""图标 SVG 拼装与像素画辅助函数。

坐标都是 SVG 用户单位；小尺寸稿（16/20/24/32）里 1 单位 = 1 像素，
配合 crispEdges 可以逐像素控制，主稿（通常 48 网格）用 crisp=False 画平滑形状。

用法示例：
    from iconlib import svg, lg, R, box, pixels
    defs = lg("g", [(0, "#6A70E8"), (1, "#3337A3")], 0, 0, 16, 16)
    body = box(2, 1, 12, 14, "url(#g)", top=0.55, bottom=0.55)
    open("s16.svg", "w", encoding="utf-8").write(svg(16, body, defs))
"""


def svg(n, body, defs=""):
    """包成 n×n 的完整 SVG 文档（viewBox 0 0 n n）。defs 放渐变、滤镜、clipPath 等。"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" '
            f'viewBox="0 0 {n} {n}"><defs>{defs}</defs>{body}</svg>\n')


def lg(id, stops, x1, y1, x2, y2, user=True):
    """线性渐变 <linearGradient>。stops 为 [(offset, color), ...]；
    user=True 时用 userSpaceOnUse，端点是画布坐标（小尺寸稿按像素对齐渐变更可控）。"""
    units = ' gradientUnits="userSpaceOnUse"' if user else ""
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{units}>{s}</linearGradient>'


def R(x, y, w, h, fill, op=None, rx=None, crisp=True, extra=""):
    """矩形。op 为不透明度，rx 为圆角半径，crisp=True 加 shape-rendering="crispEdges"
    （整像素对齐、不抗锯齿），extra 原样拼进标签（如 ' filter="url(#sh)"'）。"""
    a = f' opacity="{op}"' if op is not None else ""
    r = f' rx="{rx}"' if rx is not None else ""
    c = ' shape-rendering="crispEdges"' if crisp else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{a}{r}{c}{extra}/>'


def P(x, y, fill, op=None):
    """单个像素（1×1 crisp 矩形），op 为不透明度。"""
    return R(x, y, 1, 1, fill, op)


def box(x, y, w, h, fill, top=0.0, bottom=0.0):
    """像素级“圆角”矩形：四个角的像素单独画，top / bottom 分别是上、下两角像素的
    不透明度（0 = 去掉该角，1 = 直角，0.5 左右 ≈ 1 px 圆角的抗锯齿效果）。"""
    out = [R(x, y + 1, w, h - 2, fill), R(x + 1, y, w - 2, 1, fill), R(x + 1, y + h - 1, w - 2, 1, fill)]
    for cx in (x, x + w - 1):
        if top:
            out.append(R(cx, y, 1, 1, fill, top if top < 1 else None))
        if bottom:
            out.append(R(cx, y + h - 1, 1, 1, fill, bottom if bottom < 1 else None))
    return "".join(out)


def hline(x, y, w, fill, h=1, op=None):
    """水平线（默认 1 px 高），常用于“文字行”、纸页边缘。"""
    return R(x, y, w, h, fill, op)


def vline(x, y, h, fill, w=1, op=None):
    """竖直线（默认 1 px 宽），常用于书脊、光标、侧边暗边。"""
    return R(x, y, w, h, fill, op)


def pixels(x0, y0, rows, palette):
    """ASCII 像素画：rows 为字符串列表，左上角落在 (x0, y0)。
    '.' 与空格为透明，其余字符经 palette 映射为颜色，或 (颜色, 不透明度) 元组。
    颜色可以是 "url(#渐变id)"，渐变按画布坐标铺开。"""
    out = []
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "." or ch == " ":
                continue
            v = palette[ch]
            if isinstance(v, tuple):
                out.append(P(x0 + i, y0 + j, v[0], v[1]))
            else:
                out.append(P(x0 + i, y0 + j, v))
    return "".join(out)


def crescent(id, cx, cy, r, ix, iy, ir, fill, n=48):
    """遮罩月牙：圆 (cx, cy, r) 挖掉圆 (ix, iy, ir)。id 为 mask 的 id（同一文件内唯一），
    n 为画布边长（mask 区域）。适合主稿；16–24 px 的月牙建议改用 pixels 手绘。"""
    return (f'<mask id="{id}" maskUnits="userSpaceOnUse" x="0" y="0" width="{n}" height="{n}">'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff"/><circle cx="{ix}" cy="{iy}" r="{ir}" fill="#000"/></mask>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" mask="url(#{id})"/>')


def shadow(id, dy=0.5, blur=0.6, color="#000", opacity=0.32, dx=0):
    """投影滤镜 <filter>（feDropShadow），放进 defs，用 extra=' filter="url(#id)"' 引用。
    小尺寸稿一般不用滤镜，改用 1 px 半透明暗边。"""
    return (f'<filter id="{id}" x="-20%" y="-20%" width="140%" height="140%">'
            f'<feDropShadow dx="{dx}" dy="{dy}" stdDeviation="{blur}" flood-color="{color}" '
            f'flood-opacity="{opacity}"/></filter>')
