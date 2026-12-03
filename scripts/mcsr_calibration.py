"""Build src/data/mcsr-calibration.json, the data behind the mcsr project's chart.

Run:    python3 scripts/mcsr_calibration.py <path to a checkout of github.com/4mnestic/mcsr-analysis>

Needs duckdb (pip install duckdb). Uses that repo's committed data snapshot (data/*.parquet) and
its own SQL, so the chart shows the same numbers as the analysis: for Season 11, the running
day-by-day totals of rated matches with a winner in each 5-point band of predicted win chance.
"""
import json
import os
import sys
from pathlib import Path

import duckdb

SEASON = 11
OUT = Path(__file__).resolve().parent.parent / "src" / "data" / "mcsr-calibration.json"

os.chdir(sys.argv[1])
con = duckdb.connect()
for name in ["macros", "load", "elo_calibration"]:
    con.execute(Path(f"sql/{name}.sql").read_text())

start = con.sql(f"select epoch(min(played_at)::date)::bigint from matches where season = {SEASON}").fetchall()[0][0]
rows = con.sql(f"""
    select date_diff('day', to_timestamp({start})::date, m.played_at::date) as day,
           floor(f.predicted * 20) / 20 as bin, f.won, f.predicted
    from favorites f join matches m using (season, match_id)
    where f.season = {SEASON} and f.outcome <> 'no result'""").fetchall()

bins = sorted({r[1] for r in rows})
days = [[[0, 0, 0.0] for _ in bins] for _ in range(max(r[0] for r in rows) + 1)]
for day, b, won, predicted in rows:
    cell = days[day][bins.index(b)]
    cell[0] += 1
    cell[1] += won
    cell[2] += predicted
for prev, cur in zip(days, days[1:]):  # daily counts -> running totals
    for a, b in zip(prev, cur):
        b[0] += a[0]; b[1] += a[1]; b[2] += a[2]

# Same numbers as the analysis's calibration view?
final = {b: (n, w, s) for b, (n, w, s) in zip(bins, days[-1])}
for b, n, actual, predicted in con.sql(f"select bin, matches, actual, predicted from calibration where season = {SEASON}").fetchall():
    assert final[b][0] == n and abs(final[b][1] / n - actual) < 1e-9 and abs(final[b][2] / n - predicted) < 1e-9, b
total = sum(n for n, _, _ in final.values())
miss = sum(abs(w / n - s / n) * n for n, w, s in final.values()) / total
print(f"{len(days)} days, {total:,} matches, average miss {miss * 100:.2f} pts")

with open(OUT, "w") as f:
    f.write('{"start": %d, "bins": %s,\n"days": [\n' % (start, json.dumps([float(b) for b in bins])))
    f.write(",\n".join(json.dumps([[n, w, round(s, 2)] for n, w, s in d], separators=(",", ":")) for d in days))
    f.write("\n]}\n")
