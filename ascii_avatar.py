"""Draws avatar.jpg as coloured ASCII art. Run by hand when the avatar changes:

    pip install pillow && python ascii_avatar.py

GitHub shows no colours in text, so the characters go into two SVG files, for its light and dark
themes. Jenkins does not run this.
"""
import colorsys
from html import escape
from itertools import groupby

from PIL import Image

COLUMNS = 92
CELL_WIDTH, CELL_HEIGHT = 6.0, 10.0
INK = 105  # anything darker than this belongs to an outline
RAMP = "@@%%##*o"  # from dark to light


def is_background(pixel):
    return min(pixel) > 232


def outline_character(pixels, size, x0, y0, x1, y1):
    """Picks the character that runs the same way as the outline around a cell."""
    reach = x1 - x0
    dark = [
        (x, y)
        for y in range(max(y0 - reach // 2, 0), min(y1 + reach // 2, size[1]))
        for x in range(max(x0 - reach, 0), min(x1 + reach, size[0]))
        if sum(pixels[x, y]) / 3 < INK
    ]
    mean_x = sum(x for x, _ in dark) / len(dark)
    mean_y = sum(y for _, y in dark) / len(dark)
    xx = sum((x - mean_x) ** 2 for x, _ in dark)
    yy = sum((y - mean_y) ** 2 for _, y in dark)
    xy = sum((x - mean_x) * (y - mean_y) for x, y in dark)
    if abs(xy) < 0.3 * max(xx, yy):
        return "|" if yy > 1.6 * xx else "=" if xx > 1.6 * yy else "+"
    return "\\" if xy > 0 else "/"


def draw(path):
    """Returns rows of (character, colour), with None where there is nothing."""
    image = Image.open(path).convert("RGB")
    pixels = image.load()
    inside = [(x, y) for y in range(image.height) for x in range(image.width) if not is_background(pixels[x, y])]
    left, right = min(x for x, _ in inside), max(x for x, _ in inside) + 1
    top, bottom = min(y for _, y in inside), max(y for _, y in inside) + 1
    cell_w = (right - left) / COLUMNS
    cell_h = cell_w * CELL_HEIGHT / CELL_WIDTH
    rows = []
    for row in range(int((bottom - top) / cell_h) + 1):
        cells = []
        for column in range(COLUMNS):
            x0, y0 = int(left + column * cell_w), int(top + row * cell_h)
            x1, y1 = int(left + (column + 1) * cell_w), min(int(top + (row + 1) * cell_h), image.height)
            every = [(x - x0, y - y0, pixels[x, y]) for y in range(y0, y1) for x in range(x0, x1)]
            shown = [p for p in every if not is_background(p[2])]
            if not every or len(shown) < 0.4 * len(every):
                cells.append((" ", None))
                continue
            dark = [p for _, _, p in shown if sum(p) / 3 < INK]
            if len(dark) >= 0.2 * len(every):
                colour = dark
                character = outline_character(pixels, image.size, x0, y0, x1, y1)
                outline = True
            else:
                colour = [p for _, _, p in shown]
                light = sum(sum(p) / 3 for p in colour) / len(colour) / 255
                character = RAMP[min(int(light * len(RAMP)), len(RAMP) - 1)]
                outline = False
            cells.append((character, (tuple(sum(c) / len(colour) for c in zip(*colour)), outline)))
        rows.append(cells)
    return rows


def themed(colour, dark_theme):
    """Outlines have to stand out against the page, and pale colours against white."""
    (r, g, b), outline = colour
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if dark_theme:
        l = 0.8 if outline else min(l, 0.68)
        s = 0.25 if outline else min(s, 0.6)
    else:
        l = min(l, 0.22) if outline else min(l * 0.82, 0.56)
        s = min(s, 0.62)
    # Few shades, so that neighbours share one and the file stays small.
    r, g, b = (round(c * 17) * 15 for c in colorsys.hls_to_rgb(h, l, s))
    return f"#{r:02x}{g:02x}{b:02x}"


def to_svg(rows, dark_theme):
    width, height = COLUMNS * CELL_WIDTH, len(rows) * CELL_HEIGHT + 4
    lines = []
    for index, row in enumerate(rows):
        column = 0
        for colour, group in groupby(row, key=lambda cell: cell[1] and themed(cell[1], dark_theme)):
            text = "".join(character for character, _ in group)
            if colour:
                # textLength keeps the columns in line, whatever font the reader has.
                lines.append(
                    f'<text x="{column * CELL_WIDTH:g}" y="{(index + 1) * CELL_HEIGHT - 2:g}" fill="{colour}" '
                    f'textLength="{len(text) * CELL_WIDTH:g}">{escape(text)}</text>'
                )
            column += len(text)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" '
        'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,\'Liberation Mono\',monospace" '
        'font-size="10" font-weight="700" xml:space="preserve">\n' + "\n".join(lines) + "\n</svg>\n"
    )


if __name__ == "__main__":
    art = draw("avatar.jpg")
    for name, dark_theme in (("light", False), ("dark", True)):
        with open(f"avatar-{name}.svg", "w", encoding="utf-8") as file:
            file.write(to_svg(art, dark_theme))
