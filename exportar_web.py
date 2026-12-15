"""Convierte un clip de pitch-replay (frames.parquet + match.json) en clip.json para el visor web.

Uso (desde la raíz del repositorio):
    uv run python exportar_web.py build/metrica web/clip.json
"""
import json
import sys
from pathlib import Path

import pandas as pd

src = Path(sys.argv[1] if len(sys.argv) > 1 else "build/metrica")
dst = Path(sys.argv[2] if len(sys.argv) > 2 else "web/clip.json")

meta = json.loads((src / "match.json").read_text())
df = pd.read_parquet(src / "frames.parquet")
n = int(meta["n_frames"])


def matriz(role):
    """Lista por frame con [x, y] de cada jugador (None si no observado)."""
    d = df[df["role"] == role]
    ids = sorted(int(i) for i in d["track_id"].unique())
    pos = {i: [None] * n for i in ids}
    for r in d.itertuples(index=False):
        if r.observed:
            pos[int(r.track_id)][int(r.frame)] = [round(float(r.x), 2), round(float(r.y), 2)]
    return ids, [[pos[i][f] for i in ids] for f in range(n)]


home_ids, home = matriz("home")
away_ids, away = matriz("away")
ball = [None] * n
for r in df[df["role"] == "ball"].itertuples(index=False):
    if r.observed:
        ball[int(r.frame)] = [round(float(r.x), 2), round(float(r.y), 2)]

out = {
    "fps": meta["fps"],
    "name": f"{meta.get('source', 'pitch-replay')} · {n / meta['fps']:.0f} s",
    "home_ids": home_ids, "away_ids": away_ids,
    "home": home, "away": away, "ball": ball,
}
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(json.dumps(out, separators=(",", ":")))
print(f"{dst}: {n} frames, {len(home_ids)}+{len(away_ids)} jugadores, "
      f"{dst.stat().st_size / 1e6:.2f} MB")
