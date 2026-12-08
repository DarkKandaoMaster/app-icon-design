"""用 Edge headless 把各方案的 SVG 渲染成 PNG，并生成对比图与对比度统计。

用法：
    python -I render_sheet.py <icons_dir> [方案名 ...] [--ref <参照目录或PNG前缀>]
                              [--ref-label 名称] [--sizes 16,20,24,32,48,64,256]

约定：
    <icons_dir>/<方案>/master.svg      主稿（48 网格），用于 48 px 及以上
    <icons_dir>/<方案>/s16.svg ...     按整像素手绘的小尺寸稿，s<n>.svg 用于 n px；
                                       缺哪个就回退到 master.svg
    不给方案名时，取 icons_dir 下所有含 master.svg 的子目录（跳过 _ 开头的）。

输出：
    <方案>/png/<n>.png   每个尺寸的透明底渲染
    <方案>/sheet.png     上行 #f9f9f9、下行 #202020：各尺寸实际大小、16/24 ×8 放大、256
    <icons_dir>/all.png  所有方案（及参照图）并排，浅底 / 深底各一行
    并打印每个方案 16/32/256 px 的包围盒，以及不透明区域中与浅底 / 深底对比度 ≥ 3:1 的面积占比。

--ref 可以是：
    含 <n>.png 的目录（如另一个方案的 png 目录），或含 png/ 子目录的方案目录；
    含 *-<n>.png 的目录（如 NotepadAppList.targetsize-16.png），有多组前缀时取排序第一组；
    PNG 前缀，如 .../NotepadAppList.targetsize-  （拼上 "<n>.png" 即文件名）。

Edge 用独立配置目录（--user-data-dir）<icons_dir>/_edgeprof，临时网页 _render.html 与截图 _render.png 也放在那里。
"""
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")   # 经管道读取输出时（如被 agent 调用）不乱码
    sys.stderr.reconfigure(encoding="utf-8")

LIGHT = (249, 249, 249, 255)   # Win11 浅色背景 #f9f9f9
DARK = (32, 32, 32, 255)       # Win11 深色背景 #202020
GAP = 10                       # 截图里各图之间的间距
SLACK = 260                    # headless 视口比窗口矮约 90 px：窗口开大，再按坐标裁切


def find_edge():
    roots = [os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"),
             r"C:\Program Files (x86)", r"C:\Program Files", os.environ.get("LOCALAPPDATA")]
    for root in roots:
        if not root:
            continue
        p = Path(root) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
        if p.exists():
            return p
    sys.exit("找不到 msedge.exe（已查 Program Files (x86) / Program Files / LOCALAPPDATA）")


def source(icons, scheme, n):
    """n px 用 s<n>.svg，缺失则用 master.svg；48 及以上一律用 master.svg。"""
    if n < 48:
        small = icons / scheme / f"s{n}.svg"
        if small.exists():
            return small
    return icons / scheme / "master.svg"


def render(icons, scheme, sizes, edge):
    """一个方案一次截图：所有尺寸排成一行，渲染后逐个裁切保存。"""
    work = icons / "_edgeprof"
    work.mkdir(parents=True, exist_ok=True)
    items, x = [], 0
    html = ['<!doctype html><html><body style="margin:0;background:transparent">']
    for n in sizes:
        uri = source(icons, scheme, n).as_uri()
        html.append(f'<img src="{uri}" style="position:absolute;left:{x}px;top:0;width:{n}px;height:{n}px">')
        items.append((n, x))
        x += n + GAP
    html.append("</body></html>")
    page = work / "_render.html"
    page.write_text("".join(html), encoding="utf-8")
    shot = work / "_render.png"
    t0 = time.time()
    W, H = max(x + GAP, 400), max(sizes) + SLACK
    subprocess.run([str(edge), "--headless=new", "--disable-gpu", f"--user-data-dir={work}",
                    "--no-first-run", "--force-device-scale-factor=1",
                    "--default-background-color=00000000", "--hide-scrollbars",
                    f"--window-size={W},{H}", f"--screenshot={shot}", page.as_uri()],
                   check=True, capture_output=True)
    if not shot.exists() or shot.stat().st_mtime < t0 - 2:   # 不要误读上一次的截图
        sys.exit(f"Edge 没有生成新的截图：{shot}")
    im = Image.open(shot).convert("RGBA")
    if im.height < max(sizes):
        sys.exit(f"截图高度 {im.height} 小于 {max(sizes)}，请调大 SLACK")
    out = icons / scheme / "png"
    out.mkdir(parents=True, exist_ok=True)
    for n, x in items:
        im.crop((x, 0, x + n, n)).save(out / f"{n}.png")


def on(bg, icon):
    base = Image.new("RGBA", icon.size, bg)
    base.alpha_composite(icon)
    return base


def zoom(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def font(size=14):
    for f in ("segoeui.ttf", "msyh.ttc", "arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def load(d, n):
    p = d / f"{n}.png"
    return Image.open(p).convert("RGBA") if p.exists() else None


def sheet(icons, scheme, sizes):
    """两行（浅 / 深）：实际尺寸（底对齐）、16 与 24 的 ×8 最近邻放大、最大一张（通常 256）。"""
    d = icons / scheme / "png"
    big = max(sizes)
    actual = [n for n in sizes if n != big]
    zooms = [n for n in (16, 24) if n in sizes]
    tiles = [("img", n) for n in actual] + [("zoom", n) for n in zooms] + [("img", big)]
    pad = 24
    tall = max([big] + [n * 8 for n in zooms])
    W = pad + sum((n * 8 if kind == "zoom" else n) + pad for kind, n in tiles)
    rowh = tall + 2 * pad
    sh = Image.new("RGBA", (W, rowh * 2), LIGHT)
    for r, bg in enumerate((LIGHT, DARK)):
        band = Image.new("RGBA", (W, rowh), bg)
        x = pad
        for kind, n in tiles:
            im = load(d, n)
            if kind == "zoom":
                im = zoom(on(bg, im), 8)
                y = pad + (tall - im.height) // 2
            elif n == big:
                y = pad
            else:
                y = pad + tall - im.height
            band.alpha_composite(im, (x, y))
            x += im.width + pad
        sh.paste(band, (0, r * rowh))
    sh.convert("RGB").save(icons / scheme / "sheet.png")


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def flat(im):
    f = getattr(im, "get_flattened_data", None)   # Pillow 12+；旧版用 getdata
    return f() if f else im.getdata()


def contrast_share(icon, bg):
    """不透明（alpha ≥ 128）像素中，叠到 bg 上后与 bg 对比度 ≥ 3:1 的占比。"""
    lb = lum(bg)
    comp = on(bg, icon)
    tot = ok = 0
    for (_, _, _, a), (cr, cg, cb, _) in zip(flat(icon), flat(comp)):
        if a < 128:
            continue
        tot += 1
        l = lum((cr, cg, cb))
        hi, lo = max(l, lb), min(l, lb)
        if (hi + 0.05) / (lo + 0.05) >= 3:
            ok += 1
    return ok / max(tot, 1)


def report(icons, scheme, sizes):
    out = []
    for n in (16, 32, 256):
        if n not in sizes:
            continue
        im = load(icons / scheme / "png", n)
        out.append(f"{n}px bbox={im.getbbox()} 浅底={contrast_share(im, LIGHT):.0%} 深底={contrast_share(im, DARK):.0%}")
    print(f"{scheme}: " + " | ".join(out))


def resolve_ref(ref):
    """返回 (标签, {尺寸: 路径})。"""
    p = Path(ref)
    if p.is_dir():
        if (p / "png").is_dir():
            p = p / "png"
        plain = {int(f.stem): f for f in p.glob("*.png") if f.stem.isdigit()}
        if plain:
            return (p.parent.name if p.name == "png" else p.name), plain
        groups = {}
        for f in p.glob("*.png"):
            m = re.match(r"(.*?)(\d+)\.png$", f.name)
            if m and m.group(1)[-1:] in "-_.":
                groups.setdefault(m.group(1), {})[int(m.group(2))] = f
        if not groups:
            sys.exit(f"参照目录里没有 <n>.png 或 *-<n>.png：{p}")
        prefix = sorted(groups)[0]
        if len(groups) > 1:
            print(f"参照目录有多组前缀 {sorted(groups)}，使用 {prefix!r}；可改用 --ref <目录>/<前缀>")
        return re.split(r"[-_.]", prefix)[0] or p.name, groups[prefix]
    parent, prefix = p.parent, p.name
    files = {}
    for f in parent.glob(f"{glob_escape(prefix)}*.png"):
        rest = f.name[len(prefix):-4]
        if rest.isdigit():
            files[int(rest)] = f
    if not files:
        sys.exit(f"找不到参照图：{ref}<n>.png")
    return re.split(r"[-_.]", prefix)[0] or parent.name, files


def glob_escape(s):
    return re.sub(r"([\[\]*?])", r"[\1]", s)


def overview(icons, schemes, sizes, ref=None, ref_label=None):
    """每个方案一列：上排 16/24/32/48（有则画，底对齐），下面 256（或最大尺寸）；浅 / 深两行。"""
    big = max(sizes)
    smalls = [n for n in (16, 24, 32, 48) if n in sizes and n != big]
    cols = [(sc, {n: icons / sc / "png" / f"{n}.png" for n in smalls + [big]}) for sc in schemes]
    if ref:
        label, files = resolve_ref(ref)
        cols.append((ref_label or label, files))
    pad = 20
    top = max(smalls, default=0)
    colw = max(big, sum(n + 16 for n in smalls)) + 2 * pad
    bandh = 40 + top + pad + big + pad
    f = font(16)
    im = Image.new("RGBA", (colw * len(cols), bandh * 2), LIGHT)
    for r, bg in enumerate((LIGHT, DARK)):
        band = Image.new("RGBA", (im.width, bandh), bg)
        d = ImageDraw.Draw(band)
        fg = (60, 60, 60) if r == 0 else (220, 220, 220)
        for c, (name, files) in enumerate(cols):
            x0 = c * colw + pad
            d.text((x0, 10), name, fill=fg, font=f)
            x = x0
            for n in smalls:
                if n in files and Path(files[n]).exists():
                    img = Image.open(files[n]).convert("RGBA")
                    band.alpha_composite(img, (x, 40 + top - img.height))
                x += n + 16
            if big in files and Path(files[big]).exists():
                img = Image.open(files[big]).convert("RGBA")
                band.alpha_composite(img, (x0, 40 + top + pad))
        im.paste(band, (0, r * bandh))
    im.convert("RGB").save(icons / "all.png")


def main():
    ap = argparse.ArgumentParser(description="渲染图标方案并生成对比图")
    ap.add_argument("icons_dir")
    ap.add_argument("schemes", nargs="*", help="方案子目录名；省略则取所有含 master.svg 的子目录")
    ap.add_argument("--ref", help="参照图目录或 PNG 前缀（拼上 <n>.png 为文件名）")
    ap.add_argument("--ref-label", help="all.png 中参照列的标题")
    ap.add_argument("--sizes", default="16,20,24,32,48,64,256")
    a = ap.parse_args()
    icons = Path(a.icons_dir).resolve()
    sizes = sorted({int(s) for s in a.sizes.split(",") if s.strip()})
    schemes = a.schemes or sorted(p.name for p in icons.iterdir()
                                  if p.is_dir() and not p.name.startswith("_") and (p / "master.svg").exists())
    if not schemes:
        sys.exit(f"{icons} 下没有含 master.svg 的方案目录")
    for sc in schemes:
        if not (icons / sc / "master.svg").exists():
            sys.exit(f"缺少 {icons / sc / 'master.svg'}")
    edge = find_edge()
    for sc in schemes:
        render(icons, sc, sizes, edge)
        sheet(icons, sc, sizes)
        report(icons, sc, sizes)
    overview(icons, schemes, sizes, a.ref, a.ref_label)
    print(f"已写出 {icons / 'all.png'}")


if __name__ == "__main__":
    main()
