"""把逐尺寸手绘的 PNG 打成一个多尺寸 .ico（每个尺寸用自己的图，不从大图缩小）。

用法：
    python -I make_ico.py <png_dir> <out.ico> [--sizes 16,20,24,32,40,48,64,256] [--writer auto|pillow|raw]

<png_dir> 里放 <n>.png（render_sheet.py 输出的 <方案>/png/ 即可）。
某个尺寸缺图时（如 40），从最近的更大一张用 LANCZOS 缩小；没有更大的就跳过并提示。
每一帧都以 PNG 数据写入（Windows Vista 起支持）。写完自动读回，检查每个尺寸都在，
且与源 PNG 逐像素一致。

写法：
    pillow  Image.save(format="ICO", sizes=..., append_images=...)，需要 Pillow ≥ 10.1
           （同尺寸的 append_images 原样使用，不重新缩放）；
    raw     按 ICO 格式自己写：ICONDIR(6 字节) + ICONDIRENTRY(16 字节 × n) + 各帧 PNG 数据；
    auto    Pillow 版本够就用 pillow，否则 raw。
"""
import argparse
import io
import struct
import sys
from pathlib import Path

import PIL
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")   # 经管道读取输出时（如被 agent 调用）不乱码
    sys.stderr.reconfigure(encoding="utf-8")


def pillow_ok():
    major, minor = (int(x) for x in PIL.__version__.split(".")[:2])
    return (major, minor) >= (10, 1)


def collect(png_dir, sizes):
    """返回 {尺寸: RGBA 图}；缺图的尺寸从最近的更大一张缩小。"""
    have = {}
    for n in sizes:
        p = png_dir / f"{n}.png"
        if p.exists():
            im = Image.open(p).convert("RGBA")
            if im.size != (n, n):
                sys.exit(f"{p} 的尺寸是 {im.size}，应为 {n}×{n}")
            have[n] = im
    if not have:
        sys.exit(f"{png_dir} 里没有任何 <n>.png（n ∈ {sizes}）")
    extra = {int(p.stem): p for p in png_dir.glob("*.png") if p.stem.isdigit()}
    frames = {}
    for n in sizes:
        if n in have:
            frames[n] = have[n]
            continue
        larger = sorted(m for m in extra if m > n)
        if not larger:
            print(f"跳过 {n} px：没有 {n}.png，也没有更大的图可以缩小")
            continue
        m = larger[0]
        src = Image.open(extra[m]).convert("RGBA")
        frames[n] = src.resize((n, n), Image.LANCZOS)
        print(f"{n} px：没有 {n}.png，由 {m}.png 缩小")
    return frames


def write_pillow(frames, out):
    order = sorted(frames)
    base = frames[order[-1]]          # Pillow 会跳过比第一张图大的尺寸，第一张必须是最大的
    base.save(out, format="ICO", sizes=[(n, n) for n in order],
              append_images=[frames[n] for n in order[:-1]])


def write_raw(frames, out):
    order = sorted(frames)
    blobs = []
    for n in order:
        b = io.BytesIO()
        frames[n].save(b, format="PNG")
        blobs.append(b.getvalue())
    head = struct.pack("<HHH", 0, 1, len(order))          # ICONDIR：保留 0、类型 1（图标）、张数
    offset = 6 + 16 * len(order)
    entries = b""
    for n, data in zip(order, blobs):
        wh = n if n < 256 else 0                            # 0 表示 256
        # ICONDIRENTRY：宽、高、调色板数、保留、色平面 1、位深 32、数据长度、数据偏移
        entries += struct.pack("<BBBBHHII", wh, wh, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    out.write_bytes(head + entries + b"".join(blobs))


def verify(out, frames):
    ico = Image.open(out)
    got = sorted(w for w, h in ico.ico.sizes())
    want = sorted(frames)
    ok = got == want
    print(f"读回尺寸：{got}" + ("" if ok else f"（应为 {want}）"))
    for n in want:
        if n not in got:
            continue
        im = ico.ico.getimage((n, n)).convert("RGBA")
        same = im.tobytes() == frames[n].tobytes()
        ok &= same
        if not same:
            print(f"  {n} px 与源图不一致")
    print("校验通过：每个尺寸都在，且与源 PNG 逐像素一致" if ok else "校验失败")
    return ok


def main():
    ap = argparse.ArgumentParser(description="逐尺寸 PNG → 多尺寸 ICO")
    ap.add_argument("png_dir")
    ap.add_argument("out")
    ap.add_argument("--sizes", default="16,20,24,32,40,48,64,256")
    ap.add_argument("--writer", choices=("auto", "pillow", "raw"), default="auto")
    a = ap.parse_args()
    sizes = sorted({int(s) for s in a.sizes.split(",") if s.strip()})
    if any(n < 1 or n > 256 for n in sizes):
        sys.exit("ICO 的尺寸范围是 1–256")
    frames = collect(Path(a.png_dir), sizes)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = a.writer
    if writer == "auto":
        writer = "pillow" if pillow_ok() else "raw"
    if writer == "pillow" and not pillow_ok():
        sys.exit(f"Pillow {PIL.__version__} 低于 10.1，请用 --writer raw")
    (write_pillow if writer == "pillow" else write_raw)(frames, out)
    print(f"已写出 {out}（{writer}，Pillow {PIL.__version__}，{out.stat().st_size} 字节）")
    sys.exit(0 if verify(out, frames) else 1)


if __name__ == "__main__":
    main()
