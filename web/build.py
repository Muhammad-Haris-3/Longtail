"""Build the static site into _site/: index.html plus data.json from results/test.json and the live register.

  python web/build.py

Run by Vercel on every push (vercel.json), and the live job pushes after every run, so the live
numbers on the page are never older than the register.
"""
import csv, json, math, os, shutil

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "_site")


def miss(male):
    # Mean absolute log error -> "typical miss" as a percentage: exp(MALE) - 1.
    return round((math.exp(male) - 1) * 100, 1)


def tsv(path):
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    except FileNotFoundError:
        return []


t = json.load(open(f"{ROOT}/results/test.json", encoding="utf-8"))
names = {"B1": "Industry rule (3.16× week one)", "B2": "Calibrated ratio (2.65×)",
         "B3": "Best simple formula", "M": "Model"}
test = {
    "n": t["n"], "commit": t["commit"][:7], "opened_at": t["opened_at"][:10],
    "relative_reduction": round(t["m_vs_b3"]["relative_reduction"] * 100, 1),
    "share_in_band": round(t["share_in_2_5x_band"] * 100, 1),
    "pi80": round(t["m_pi80_coverage"] * 100, 1),
    "b2_ratio": round(t["params"]["b2_ratio"], 2),
    "methods": [{"key": k, "name": names[k], "miss": miss(t["male"][k]),
                 "lo": miss(t["male_ci95"][k][0]), "hi": miss(t["male_ci95"][k][1])} for k in ("B1", "B2", "B3", "M")],
    "bands": [{"band": b.replace("200-", "200+"), **{k: miss(v) for k, v in by.items()}}
              for b, by in t["male_by_w1_band"].items()],
}

# Exploratory, validation set, not pre-registered: FINDINGS.md F7 (analysis/importance.py).
signals = [
    {"signal": "Languages in week-one reviews", "groups": [["3 or fewer", 2.0], ["4–6", 2.81], ["more than 6", 3.64]]},
    {"signal": "Share of week-one reviews on days 4–7", "groups": [["30% or less", 2.11], ["30–45%", 2.98], ["more than 45%", 3.62]]},
]

f = tsv(f"{ROOT}/register/forecasts.tsv")
g = tsv(f"{ROOT}/register/grades.tsv")
elig = [r for r in f if r["eligible"] == "1"]
latest = max((r["observed_at"][:10] for r in elig), default=None)
recent = sorted((r for r in elig if r["observed_at"][:10] == latest), key=lambda r: -int(r["w1_observed"]))[:10]
live = {
    "launches_seen": len(f), "forecasts": len(elig),
    "graded": {k: sum(r["horizon_days"] == k for r in g) for k in ("30", "90", "365")},
    "publish_floor": 300, "latest_run": latest,
    "latest": [{"name": r["name"], "release": r["release"], "w1": int(r["w1_observed"]),
                "rule": round(float(r["b1"])), "model": round(float(r["m"]))} for r in recent],
}

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
shutil.copy(f"{ROOT}/web/index.html", OUT)
with open(f"{OUT}/data.json", "w", encoding="utf-8") as fh:
    json.dump({"test": test, "signals": signals, "live": live}, fh, ensure_ascii=False, indent=1)
print(json.dumps({"test_n": test["n"], "forecasts": live["forecasts"], "graded": live["graded"]}))
