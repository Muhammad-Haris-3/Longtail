"""Build the CSVs the Power BI dashboard reads. Run from the repo root:
    python powerbi/prepare.py
games.csv: the 3,889-game test set (2025 releases), same eligibility as backtest/model.py.
methods.csv: the one-time test result from results/test.json, as typical % error = e^MALE - 1.
"""
import csv
import json
import math

TEST = ("2025-01-01", "2025-09-29")
names = {}
for line in open("data/launches.tsv", encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 3:
        names[p[0]] = p[2]

BUCKETS = [(1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3), (3, 4), (4, 5), (5, 7), (7, 10), (10, 1e9)]


def bucket(x):
    for i, (a, b) in enumerate(BUCKETS):
        if x < b:
            return i, ("10x+" if b > 1e8 else f"{a:g}-{b:g}x")


def size(w):
    return "10-19" if w < 20 else "20-49" if w < 50 else "50-199" if w < 200 else "200+"


n = inside = 0
with open("powerbi/data/games.csv", "w", newline="", encoding="utf-8") as o:
    w = csv.writer(o)
    w.writerow(["appid", "name", "release", "week1_reviews", "year1_reviews", "multiple",
                "multiple_bucket", "bucket_order", "vs_rule", "launch_size"])
    for row in list(csv.reader(open("data/backtest/eligible.tsv", encoding="utf-8"), delimiter="\t"))[1:]:
        appid, release, w1, pre, y = row[0], row[1], int(row[2]), int(row[3]), int(row[4])
        if w1 < 10 or pre >= 0.1 * w1 or not TEST[0] <= release <= TEST[1]:
            continue
        y = max(y, w1)
        m = y / w1
        i, label = bucket(m)
        vs = "Below 2x" if m < 2 else "Inside 2-5x rule" if m <= 5 else "Above 5x"
        w.writerow([appid, names.get(appid, appid), release, w1, y, round(m, 2), label, i, vs, size(w1)])
        n += 1
        inside += 2 <= m <= 5

t = json.load(open("results/test.json"))
LABEL = {"B1": "Industry rule (2-5x, 3.16x)", "B2": "Fixed ratio (2.65x)",
         "B3": "Best simple formula", "M": "Model reading week one"}
with open("powerbi/data/methods.csv", "w", newline="") as o:
    w = csv.writer(o)
    w.writerow(["method", "method_order", "launch_size", "size_order", "typical_error"])
    for k, lab in LABEL.items():
        w.writerow([lab, list(LABEL).index(k), "All", 0, round(math.exp(t["male"][k]) - 1, 4)])
        for j, (band, v) in enumerate(t["male_by_w1_band"].items(), 1):
            w.writerow([lab, list(LABEL).index(k), band.replace("200-", "200+"), j, round(math.exp(v[k]) - 1, 4)])
print(f"games {n} inside_2_5 {inside/n:.3f}  rule {math.exp(t['male']['B1'])-1:.3f}  model {math.exp(t['male']['M'])-1:.3f}")
