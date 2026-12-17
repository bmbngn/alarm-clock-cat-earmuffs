# Megaphone, bells, sweat — the cat brought earmuffs

[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/bmbngn/alarm-clock-cat-earmuffs/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/bmbngn/alarm-clock-cat-earmuffs/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

A single-file Python program (`main.py`, standard library only) that draws
one original, caption-free 1024×1024 picture to `/output/entry.png`: the
world's worst alarm clock failing to wake an impossibly sleepy orange
cat. The coral-red twin-bell clock throws everything it has at the job —
bells rattling with motion arcs, eyes squeezed shut, mouth wide open
mid-shout, sweat drops flying, one arm flailing and the other holding a
megaphone right up to the cat's ear, a tipped empty cup by its feet. The
enormous orange cat sleeps blissfully through all of it on a purple
cushion, because it is wearing fluffy teal earmuffs: the megaphone's
sound arcs bounce straight off the near earmuff in a star burst while the
cat dreams about a fish. There is no text of any kind in the picture —
no caption, no letters, no numerals on the dial, not even sleep Z's.

## Run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py /tmp/e.png # local test override
```

## How it is drawn

Everything is procedural: an RGB buffer at 2× supersampling, scanline
span fills, circle-stamped thick lines, a 2×2 box downsample, and a
hand-written PNG encoder (`zlib` + `struct`). Two large saturated
subjects (coral-red clock, orange cat) against a warm cream wall and
teal rug, ink outlines on every main shape, so the frantic-versus-
blissful contrast reads at thumbnail size. Output is deterministic and
well under the 1 MiB gate.
