"""
DAT278 Workshop 5, Part 3: the code to optimise. Edge detection on a 96 x 96 camera image.

Make a copy of this file for each version you try, e.g. edges_v2_perforated.py, and run
    python3 approx_lab.py
which runs every edges_*.py file and compares them with this baseline. Keep this file unchanged.

What edges() does
    1. turn each pixel (0..255) into a brightness between 0 and 1
    2. blur the image with a 3x3 Gaussian filter (removes sensor noise)
    3. Sobel filter: horizontal and vertical change gx, gy; edge strength = sqrt(gx^2 + gy^2)
    4. scale the edge strengths so that the strongest edge is 1.0
    It returns a list of 96 rows of 96 values. The harness divides every value by OUT_SCALE,
    so if your version works in integers (say 0..255) set OUT_SCALE = 255.

Rules (the harness counts every operation on the image data)
    - Pixels arrive as I values (counted integers). F(1.5) makes a counted float constant.
    - Helpers: to_float(i), to_int(f) (truncates like a C cast), fsqrt(f), isqrt(i), and
      table([...]) for a lookup table computed in advance (each read costs one 'load').
    - Plain Python numbers (constants, loop counters, indices) are free. Do not turn image data
      into plain Python numbers (no float(x), int(x), x._v): that hides work from the counter.
    - The output must keep the same size (96 x 96). Pixels you skip must still get a value.
"""
from approx_lab import F, I, fsqrt, isqrt, to_float, to_int, table

OUT_SCALE = 1.0

BLUR = [[1 / 16, 2 / 16, 1 / 16],
        [2 / 16, 4 / 16, 2 / 16],
        [1 / 16, 2 / 16, 1 / 16]]
SOBEL_X = [[-1, 0, 1],
           [-2, 0, 2],
           [-1, 0, 1]]
SOBEL_Y = [[-1, -2, -1],
           [0, 0, 0],
           [1, 2, 1]]


def edges(img, W, H):
    # 1. brightness between 0 and 1
    g = [[to_float(img[y][x]) / 255.0 for x in range(W)] for y in range(H)]

    # 2. 3x3 Gaussian blur
    b = [[F(0.0)] * W for _ in range(H)]
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            s = F(0.0)
            for dy in range(3):
                for dx in range(3):
                    s = s + g[y + dy - 1][x + dx - 1] * BLUR[dy][dx]
            b[y][x] = s

    # 3. Sobel gradients and edge strength
    mag = [[F(0.0)] * W for _ in range(H)]
    biggest = F(0.0)
    for y in range(2, H - 2):
        for x in range(2, W - 2):
            gx = F(0.0)
            gy = F(0.0)
            for dy in range(3):
                for dx in range(3):
                    p = b[y + dy - 1][x + dx - 1]
                    gx = gx + p * SOBEL_X[dy][dx]
                    gy = gy + p * SOBEL_Y[dy][dx]
            m = fsqrt(gx * gx + gy * gy)
            mag[y][x] = m
            if m > biggest:
                biggest = m

    # 4. scale so that the strongest edge is 1.0
    out = [[F(0.0)] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            out[y][x] = mag[y][x] / biggest
    return out
