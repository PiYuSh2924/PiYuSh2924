"""Draws the header of this profile: a name used as a maze, and breadth-first search finding the way through.

  python header.py      # writes images/header-light.svg and images/header-dark.svg
"""
from collections import deque

FONT = {
    "P": "####. #...# #...# ####. #.... #.... #....", "I": "### .#. .#. .#. .#. .#. ###",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..", "U": "#...# #...# #...# #...# #...# #...# .###.",
    "S": ".#### #.... #.... .###. ....# ....# ####.", "H": "#...# #...# #...# ##### #...# #...# #...#",
    "A": ".###. #...# #...# ##### #...# #...# #...#", "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#",
}
TEXT, CELL, TOP, ROWS = "PIYUSH SHARMA", 12, 2, 11
THEMES = {
    "light": dict(letter="#14252e", block="#9fb0b5", near="#bfe3d6", far="#d9e6f7", route="#e0491b"),
    "dark": dict(letter="#f1f5f2", block="#51626b", near="#1c5a4c", far="#1d3656", route="#ff7a45"),
}


def build():
    letters, blocks, x = set(), set(), 3
    for i, ch in enumerate(TEXT):
        if ch == " ":
            x += 3
            continue
        rows = FONT[ch].split()
        width = len(rows[0])
        letters |= {(x + c, TOP + r) for r, row in enumerate(rows) for c, v in enumerate(row) if v == "#"}
        # close the way above or below in turn, so the route has to weave between the letters
        side = range(0, TOP) if i % 2 else range(TOP + 7, ROWS)
        blocks |= {(x + width // 2, y) for y in side}
        if i % 2 == 0:  # some letters are open at the bottom: run the block up to the letter
            y = TOP + 6
            while (x + width // 2, y) not in letters:
                blocks.add((x + width // 2, y))
                y -= 1
        else:
            y = TOP
            while (x + width // 2, y) not in letters:
                blocks.add((x + width // 2, y))
                y += 1
        x += width + 1
    return letters, blocks, x + 2


def search(walls, cols, start, goal):
    """Plain breadth-first search. Returns the distance to every cell reached and the route."""
    dist, came, queue = {start: 0}, {}, deque([start])
    while queue:
        x, y = cell = queue.popleft()
        for n in ((x + 1, y), (x, y + 1), (x, y - 1), (x - 1, y)):
            if n not in dist and n not in walls and 0 <= n[0] < cols and 0 <= n[1] < ROWS:
                dist[n], came[n] = dist[cell] + 1, cell
                queue.append(n)
    route = [goal]
    while route[-1] != start:
        route.append(came[route[-1]])
    return dist, route[::-1]


def mix(a, b, t):
    a, b = (tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b))
    return "#%02x%02x%02x" % tuple(round(p + (q - p) * t) for p, q in zip(a, b))


def squares(cells, gap=1):
    s = CELL - gap
    return "".join(f"M{x * CELL} {y * CELL}h{s}v{s}h-{s}z" for x, y in sorted(cells))


def draw(theme):
    letters, blocks, cols = build()
    start, goal = (0, ROWS // 2), (cols - 1, ROWS // 2)
    dist, route = search(letters | blocks, cols, start, goal)
    last = dist[goal]
    rings = {}
    for cell, d in dist.items():
        if d <= last:
            rings.setdefault(d, []).append(cell)
    mid = lambda c: f"{c[0] * CELL + (CELL - 1) / 2:g} {c[1] * CELL + (CELL - 1) / 2:g}"
    flood = last * 0.016
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cols * CELL - 1} {ROWS * CELL - 1}" role="img" aria-label="Piyush Sharma">',
           "<style>.f{animation:f .3s both}@keyframes f{from{opacity:0}}"
           f".r{{stroke-dasharray:{last};animation:r 1.6s {flood + 0.2:.2f}s ease-in-out both}}@keyframes r{{from{{stroke-dashoffset:{last}}}to{{stroke-dashoffset:0}}}}"
           f".g{{animation:f .2s {flood + 1.7:.2f}s both}}"
           "@media(prefers-reduced-motion:reduce){.f,.r,.g{animation:none}}</style>"]
    for d, cells in sorted(rings.items()):
        out.append(f'<path class="f" style="animation-delay:{d * 0.016:.2f}s" fill="{mix(theme["near"], theme["far"], d / last)}" d="{squares(cells)}"/>')
    out += [f'<path fill="{theme["block"]}" d="{squares(blocks)}"/>', f'<path fill="{theme["letter"]}" d="{squares(letters, 0)}"/>',
            f'<path class="r" pathLength="{last}" fill="none" stroke="{theme["route"]}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" d="M{"L".join(mid(c) for c in route)}"/>']
    for cell, name in ((start, ""), (goal, ' class="g"')):
        cx, cy = mid(cell).split()
        out.append(f'<circle{name} cx="{cx}" cy="{cy}" r="5.5" fill="{theme["route"]}"/>')
    return "\n".join(out + ["</svg>"]) + "\n"


if __name__ == "__main__":
    for name, theme in THEMES.items():
        with open(f"images/header-{name}.svg", "w", newline="\n") as f:
            f.write(draw(theme))
