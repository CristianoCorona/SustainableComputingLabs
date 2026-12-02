# DAT278 Workshop 5, Part 3: make an edge filter cheaper

A battery camera finds edges in a 96 × 96 image. The code in `edges_baseline.py` gets the exact answer, but it spends a lot of operations doing so. Your job is to make cheaper versions and find out what each one costs in accuracy.

## Run it (Python 3.8 or newer, nothing to install)

```
python3 approx_lab.py
```

On Windows, type `python` or `py` instead of `python3`. The command runs every `edges_*.py` file in this folder. It prints, for each version:

- the **operations it counted** on the image data (float adds, integer shifts, and so on);
- the **estimated time** on two processors:
  - a **Pi 5 core** (Cortex-A76, 2.4 GHz, with an FPU);
  - a **microcontroller without an FPU** (Cortex-M0+ class, 133 MHz), where every float operation is a software routine;
- the **error** against the exact result (mean absolute difference relative to the mean edge strength, in %), and **edges ok**, the share of pixels classified the same way (edge or not edge).

It also writes these files:

- `results.csv`, with one row per version;
- `chart.svg`, a chart of estimated time against error with one panel per processor (open it in a browser);
- `out_<version>.png`, the edge image each version produced. Compare it with `reference.png` and `input.png`.

## Make a version

1. Copy `edges_baseline.py` to a new file such as `edges_v2_perf.py`. The name must start with `edges_`. Leave the baseline unchanged.
2. Change **one thing**, then run `python3 approx_lab.py` again.
3. Keep the versions you want on your chart. Delete the ones you don't.

## Levers to try

| Lever | Example | Exact? |
|---|---|---|
| Remove wasted work | Multiplying by a zero weight; dividing by 255 when the end result is rescaled anyway | yes |
| Cheaper maths | Multiply by a reciprocal instead of dividing; use \|gx\| + \|gy\| instead of sqrt(gx² + gy²) | almost / no |
| Loop perforation | Run the Sobel stage on every second pixel (or row) and copy the result to the skipped one | no |
| Skip a stage | Drop the blur (the "task skipping" form of perforation) | no |
| Floats to integers | Keep pixels as integers 0..255, use integer weights and `>> 4` for "divide by 16", and set `OUT_SCALE = 255` | almost |

## Rules (the counter only works if you keep them)

- Pixels arrive as `I` values (counted integers). `F(0.5)` makes a counted float constant.
- The helpers are `to_float(x)`, `to_int(x)` (truncates like a C cast), `fsqrt(x)`, `isqrt(x)`, and `table([...])`. A `table` is a lookup table computed in advance, and each read from it costs one load.
- Plain Python numbers (constants, loop counters, indices) are free. **Do not turn image data into plain Python numbers** with `float(x)`, `int(x)` or `x._v`. Doing so hides the work from the counter.
- `edges()` must return 96 rows of 96 values. Pixels you skip must still get a value.
- The cost model is simple and illustrative: so many cycles per operation, with no overlap between operations. Use it to compare versions, not as a measurement.

## Asking the AI (what works)

Give it the baseline file and ask for **one change at a time**:

> Here is edges_baseline.py. Keep the rules in its docstring: only I and F values on image data, the helpers from approx_lab, a 96 × 96 output. Write edges_perf2.py: compute the Sobel stage only on every second pixel of each row and copy the result to the skipped pixel. Change nothing else.

> Here is edges_baseline.py. Write edges_int.py that keeps the pixels as integers all the way: integer blur weights 1-2-1 with a shift by 4 instead of dividing by 16, an integer Sobel, isqrt for the magnitude, and a fixed-point reciprocal for the final scaling to 0..255. Set OUT_SCALE = 255.

If a run fails with an `ApproxLabError`, paste the message back to the AI. It says which rule was broken.

Check with `python3 approx_lab.py --image 2` that your versions also work on another image.

## Your slide

Put `chart.svg` (or a screenshot of it) on one slide with two conclusions:

1. Your best trade-off, and the error you would accept for this camera.
2. One change that helped much more on one processor than on the other, and why.
