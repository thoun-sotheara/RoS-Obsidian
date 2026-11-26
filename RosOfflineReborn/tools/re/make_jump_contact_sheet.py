from __future__ import print_function

"""Build a labeled contact sheet from capture_old_jump_frames.ps1 output."""

import argparse
from pathlib import Path
from PIL import Image, ImageDraw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_dir")
    parser.add_argument("output")
    parser.add_argument("--stride", type=int, default=2)
    parser.add_argument("--columns", type=int, default=5)
    parser.add_argument("--width", type=int, default=320)
    args = parser.parse_args()

    paths = sorted(Path(args.input_dir).glob("frame_*.png"))[::max(1, args.stride)]
    if not paths:
        raise RuntimeError("no frame_*.png files found")
    thumbs = []
    label_height = 24
    for path in paths:
        image = Image.open(path).convert("RGB")
        height = max(1, int(round(image.height * args.width / float(image.width))))
        image = image.resize((args.width, height), Image.Resampling.LANCZOS)
        thumbs.append((path.name, image))
    tile_height = thumbs[0][1].height + label_height
    rows = (len(thumbs) + args.columns - 1) // args.columns
    sheet = Image.new("RGB", (args.columns * args.width, rows * tile_height), "black")
    draw = ImageDraw.Draw(sheet)
    for index, (name, image) in enumerate(thumbs):
        x = (index % args.columns) * args.width
        y = (index // args.columns) * tile_height
        sheet.paste(image, (x, y + label_height))
        draw.text((x + 6, y + 5), name, fill="white")
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output)
    print("saved %s frames=%d" % (args.output, len(thumbs)))


if __name__ == "__main__":
    main()
