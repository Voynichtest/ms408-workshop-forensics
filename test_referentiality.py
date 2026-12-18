#!/usr/bin/env python3
"""
MS 408 Workshop Forensics — Visual Twin & Label-to-Prose Referentiality Suite
Author: Hinds (2026)

Tests whether rare stems track ILLUSTRATED SUBJECTS (semantic reference)
vs. PHYSICAL BIFOLIO SESSIONS (workshop word-chart / recency drift) on raw ZL3b-n.txt.

Runs three zero-parameter permutation tests (Python 3 standard library only):
  Test A: Within-Quire Label-to-Prose Coupling (Do @Lf/@Lp/@L0 labels on a
          pharma/astro page recur in THAT page's prose more than in prose on
          same-quire, same-hand sibling pages?)
  Test B: Cross-Quire Visual Twin Coupling (Do Petersen/Stolfi Herbal <-> Pharma
          "same plant" pairs share more TF-IDF / rare-skeleton vocabulary than
          same-hand, same-language non-twin pairs across those exact quires?)
  Test C: Positive Control — Same Unfolded Bifolio Mates (Different plants drawn
          on the same physical calfskin sheet by the same hand/language).
"""
import math
import os
import random
import re
import sys
import urllib.request
from collections import Counter, defaultdict

DEFAULT_URL = os.environ.get("ZL3B_URL", "https://raw.githubusercontent.com/Voynichtest/ms408-workshop-forensics/main/data/ZL3b-n.txt")

# Canonical Petersen / Stolfi / Zandbergen Visual Twin pairs (Herbal <-> Pharma)
# Both confirmed in ZL3b-n.txt header comments and voynich.nu Quire 15 & 19 catalogs.
CANONICAL_VISUAL_TWINS = [
    ("f1v", "f102r1"),   # Belladonna / Fragment 204 ("appears to be the same plant")
    ("f37v", "f102r1"),  # Fragment 203 ("appears to be the same plant")
    ("f3v", "f100v"),    # Petersen [1,1] ("Same root as f100v")
    ("f13v", "f100v"),   # Fragment 133
    ("f90v2", "f100v"),  # Fragment 136
    ("f47v", "f102r2"),  # Fragment 205 ("appears to be the same plant")
    ("f32v", "f102r2"),  # Fragment 206 ("appears to be the same plant")
    ("f53r", "f102r2"),  # Fragment 209
    ("f18v", "f102r2"),  # Fragment 212 ("appears to be the same plant" - Quire 3 bifolio mate!)
    ("f23r", "f102r2"),  # Fragment 213 ("appears to be the same plant" - Quire 3 bifolio mate!)
    ("f51r", "f99r"),    # Fragment 80
    ("f96v", "f99r"),    # Fragment 94
    ("f44r", "f99v"),    # Fragment 95
    ("f34v", "f99v"),    # Fragment 110
    ("f96v", "f100r"),   # Fragment 116
    ("f30v", "f101r1"),  # Fragment 150 (f101r in ZL)
    ("f55v", "f101r1"),  # Fragment 150 alt
    ("f49r", "f101r1"),  # Fragment 155
    ("f4v", "f101r1"),   # Fragment 168
    ("f37r", "f101v2"),  # Fragment 188 (f101v in ZL)
    ("f24r", "f88v"),    # Quire 15 Fragment 56
    ("f48r", "f88v"),    # Quire 15 Fragment 61 ("appears to be the same plant")
]


def load_raw_lines():
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        with open(sys.argv[1], encoding="utf-8", errors="ignore") as f:
            return f.read().splitlines()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(script_dir, "data", "ZL3b-n.txt"),
        os.path.join(script_dir, "ZL3b-n.txt"),
        os.path.join("data", "ZL3b-n.txt"),
        "ZL3b-n.txt",
    ]
    for path in candidates:
        if os.path.exists(path):
            with open(path, encoding="utf-8", errors="ignore") as f:
                return f.read().splitlines()
    if DEFAULT_URL:
        print(f"Fetching {DEFAULT_URL} ...")
        req = urllib.request.Request(DEFAULT_URL, headers={"User-Agent": "MS408Forensics/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8", errors="ignore").splitlines()
    raise FileNotFoundError(
        "Could not locate data/ZL3b-n.txt. Run from the repository root or pass path/to/ZL3b-n.txt."
    )


def to_skeleton(w):
    """Normalize positional calligraphy & minim repetition to test underlying stem."""
    s = w.replace("cph", "cth").replace("cfh", "ckh")
    if len(s) > 1 and s[0] == "p":
        s = "t" + s[1:]
    elif len(s) > 1 and s[0] == "f":
        s = "k" + s[1:]
    if len(s) > 2 and s.startswith("y"):
        s = s[1:]
    for suf, rep in [("am", "aiin"), ("om", "ol"), ("dy", "y")]:
        if len(s) > len(suf) + 1 and s.endswith(suf):
            s = s[: -len(suf)] + rep
            break
    s = re.sub(r"e+", "e", s)
    s = re.sub(r"i+", "i", s)
    return s


def parse_corpus(lines):
    folios = {}
    cur = None
    comment_twins = set()
    pending_comments = []

    for raw in lines:
        if raw.startswith("#"):
            pending_comments.append(raw)
            continue
        mh = re.match(r"^<(f[0-9a-z]+)>\s+<!([^>]+)>", raw)
        if mh:
            fname, meta = mh.group(1), mh.group(2)
            get_m = lambda k: (re.search(rf"\${k}=([A-Za-z0-9]+)", meta).group(1)
                               if re.search(rf"\${k}=([A-Za-z0-9]+)", meta) else "X")
            cur = {
                "folio": fname,
                "Q": get_m("Q"),   # Quire letter
                "B": get_m("B"),   # Bifolio number within quire
                "I": get_m("I"),   # Illustration section (H, P, S, Z, B, T...)
                "L": get_m("L"),   # Currier language (A/B)
                "H": get_m("H"),   # LFD Scribe Hand (1-5)
                "prose": [],
                "labels": [],
            }
            folios[fname] = cur
            pending_comments = []
            continue

        # Also harvest any "# Same plant/root as f..." comments inside folio header
        if cur and raw.startswith("#"):
            pass
        m = re.match(r"^<([^>]+)>\s+(.*)$", raw)
        if not m or not cur:
            continue
        if pending_comments:
            for c in pending_comments:
                if re.search(r"same\s+(plant|root|flower|leaf)", c, re.I):
                    for target in re.findall(r"\b(f[0-9]+[rv][0-9]?)\b", c):
                        if target != cur["folio"]:
                            comment_twins.add(tuple(sorted((cur["folio"], target))))
            pending_comments = []

        tag, body = m.group(1), m.group(2)
        clean = re.sub(r"<!.*?>", "", body)
        clean = re.sub(r"\[([^:\]]+):[^\]]+\]", r"\1", clean)
        clean = re.sub(r"[{}\?\!\*]", "", clean)
        clean = clean.replace("<%>", "").replace("<$>", "").replace("<->", ".")
        ws = [w for w in re.split(r"[\.,]", clean.strip())
              if w and not w.startswith("@") and w != "-" and len(w) >= 2]
        if not ws:
            continue

        # Prose paragraphs vs. Object/Plant/Jar Labels (exclude f76r/f49v/f66r margin keys *L0 if 1-char)
        if re.search(r",[@\*\+=]P", tag):
            cur["prose"].extend(ws)
        elif re.search(r",[@\*\+=]L[pfnc0]", tag):
            # Exclude vertical single-letter margin columns
            if not (len(ws) == 1 and len(ws[0]) == 1):
                cur["labels"].extend(ws)

    return folios, comment_twins


def build_tfidf(folios, stop_top_n=40):
    all_skels = Counter(to_skeleton(w) for f in folios.values() for w in f["prose"])
    stopwords = {w for w, _ in all_skels.most_common(stop_top_n)}
    doc_freq = Counter()
    prose_folios = [f for f in folios.values() if len(f["prose"]) >= 25]
    for f in prose_folios:
        for s in set(to_skeleton(w) for w in f["prose"]):
            if s not in stopwords:
                doc_freq[s] += 1
    N = len(prose_folios)
    idf = {s: math.log((N + 1) / (df + 1)) + 1.0 for s, df in doc_freq.items()}

    vecs = {}
    for f in prose_folios:
        cnt = Counter(to_skeleton(w) for w in f["prose"] if to_skeleton(w) not in stopwords)
        vec = {s: c * idf.get(s, 1.0) for s, c in cnt.items()}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm > 0:
            vecs[f["folio"]] = {s: v / norm for s, v in vec.items()}
    return vecs, idf, stopwords


def cosine(v1, v2):
    if len(v1) > len(v2):
        v1, v2 = v2, v1
    return sum(val * v2.get(k, 0.0) for k, val in v1.items())


def main():
    lines = load_raw_lines()
    folios, comment_twins = parse_corpus(lines)
    vecs, idf, stopwords = build_tfidf(folios, stop_top_n=40)
    rng = random.Random(2026)

    print(f"Parsed {len(folios)} folios/panels ({len(vecs)} with >=25 prose words).\n")

    # =========================================================================
    # TEST A: Quire- & Hand-Stratified Label-to-Prose Referential Coupling
    # =========================================================================
    # Group folios that have BOTH >=3 labels and >=25 prose words by (Quire, Hand, Language)
    strata = defaultdict(list)
    for f in folios.values():
        if len(f["labels"]) >= 3 and len(f["prose"]) >= 25:
            strata[(f["Q"], f["H"], f["L"])].append(f)

    active_strata = {k: fs for k, fs in strata.items() if len(fs) >= 2}
    prose_sets = {
        f["folio"]: set(to_skeleton(w) for w in f["prose"] if to_skeleton(w) not in stopwords)
        for f in folios.values()
    }
    label_lists = {
        f["folio"]: [to_skeleton(w) for w in f["labels"] if to_skeleton(w) not in stopwords]
        for f in folios.values()
    }

    def score_label_hit_rate(perm_map):
        hits = tot = 0
        for k, fs in active_strata.items():
            for f in fs:
                mapped_prose = prose_sets[perm_map[f["folio"]]]
                for lw in label_lists[f["folio"]]:
                    tot += 1
                    if lw in mapped_prose:
                        hits += 1
        return hits, tot, hits / max(1, tot)

    id_map = {f["folio"]: f["folio"] for fs in active_strata.values() for f in fs}
    obs_hits, tot_lbls, obs_rate = score_label_hit_rate(id_map)

    null_rates = []
    for _ in range(5000):
        pmap = {}
        for k, fs in active_strata.items():
            names = [f["folio"] for f in fs]
            shuf = names[:]
            rng.shuffle(shuf)
            for a, b in zip(names, shuf):
                pmap[a] = b
        null_rates.append(score_label_hit_rate(pmap)[2])

    mu_a = sum(null_rates) / len(null_rates)
    sd_a = math.sqrt(sum((x - mu_a) ** 2 for x in null_rates) / len(null_rates))
    z_a = (obs_rate - mu_a) / max(1e-12, sd_a)
    p_a = sum(1 for x in null_rates if x >= obs_rate) / len(null_rates)

    print("TEST A: WITHIN-QUIRE LABEL-TO-PROSE COUPLING (Same Quire + Same Hand Null)")
    print(f"   Strata tested (>=2 labeled prose pages in same Quire/Hand): {len(active_strata)} strata, {tot_lbls} content labels")
    print(f"   Same-Page Label -> Prose Skeleton Hit Rate:  {100*obs_rate:5.2f}% ({obs_hits}/{tot_lbls})")
    print(f"   Same-Quire Sibling Page Null Mean +/- SD:    {100*mu_a:5.2f}% +/- {100*sd_a:.2f}%")
    print(f"   Result: Z = {z_a:+.2f}, permutation p = {p_a:.4f}\n")

    # =========================================================================
    # TEST B: Cross-Quire Visual Twin Coupling (Herbal <-> Pharma Same Plant)
    # =========================================================================
    # Resolve folio aliases (e.g., f101r vs f101r1, f101v vs f101v2)
    def resolve(fn):
        if fn in vecs:
            return fn
        for cand in [fn + "1", fn + "2", fn[:-1]]:
            if cand in vecs:
                return cand
        return None

    twin_pairs = set(comment_twins)
    for a, b in CANONICAL_VISUAL_TWINS:
        ra, rb = resolve(a), resolve(b)
        if ra and rb and ra != rb:
            twin_pairs.add(tuple(sorted((ra, rb))))
    twin_pairs = sorted( (a, b) for a, b in twin_pairs if a in vecs and b in vecs )

    # Build exact matched control pool: non-twin pairs sharing the EXACT same
    # (Hand_A, Lang_A, Section_A) <-> (Hand_B, Lang_B, Section_B) across different quires
    twin_set = set(twin_pairs)
    obs_twin_sims = [cosine(vecs[a], vecs[b]) for a, b in twin_pairs]
    obs_twin_mean = sum(obs_twin_sims) / max(1, len(obs_twin_sims))

    matched_pools = []
    for a, b in twin_pairs:
        fa, fb = folios[a], folios[b]
        pool = []
        for x in vecs:
            fx = folios[x]
            if (fx["H"], fx["L"], fx["I"]) != (fa["H"], fa["L"], fa["I"]):
                continue
            for y in vecs:
                fy = folios[y]
                if (fy["H"], fy["L"], fy["I"]) != (fb["H"], fb["L"], fb["I"]):
                    continue
                if fx["Q"] == fy["Q"] or tuple(sorted((x, y))) in twin_set:
                    continue
                pool.append(cosine(vecs[x], vecs[y]))
        matched_pools.append(pool)

    null_twin_means = [
        sum(rng.choice(pool) for pool in matched_pools if pool) / len(matched_pools)
        for _ in range(10000)
    ]
    mu_b = sum(null_twin_means) / len(null_twin_means)
    sd_b = math.sqrt(sum((x - mu_b) ** 2 for x in null_twin_means) / len(null_twin_means))
    z_b = (obs_twin_mean - mu_b) / max(1e-12, sd_b)
    p_b = sum(1 for x in null_twin_means if x >= obs_twin_mean) / len(null_twin_means)

    print("TEST B: CROSS-QUIRE VISUAL TWIN COUPLING (Same Painted Plant, Distant Skins)")
    print(f"   Verified Herbal <-> Pharma Twin Pairs tested: {len(twin_pairs)} pairs")
    print(f"   Visual Twin Rare-Stem TF-IDF Cosine:          {obs_twin_mean:.4f}")
    print(f"   Hand/Dialect/Section-Matched Non-Twin Null:   {mu_b:.4f} +/- {sd_b:.4f}")
    print(f"   Result: Z = {z_b:+.2f}, permutation p = {p_b:.4f}")
    # Also inspect the spotlight Quire 3 -> f102r2 double match (f18v & f23r -> f102r2)
    r102 = resolve("f102r2")
    if r102 and "f18v" in vecs and "f23r" in vecs:
        print(f"   Spotlight (f18v & f23r -> {r102}): cos(f18v,{r102})={cosine(vecs['f18v'], vecs[r102]):.4f}, "
              f"cos(f23r,{r102})={cosine(vecs['f23r'], vecs[r102]):.4f} vs cos(f18v,f23r same skin)={cosine(vecs['f18v'], vecs['f23r']):.4f}\n")

    # =========================================================================
    # TEST C: Positive Control — Same Physical Bifolio Skin, Different Plants
    # =========================================================================
    by_skin = defaultdict(list)
    for fn in vecs:
        f = folios[fn]
        if f["Q"] != "X" and f["B"] != "X":
            by_skin[(f["Q"], f["B"], f["H"], f["L"], f["I"])].append(fn)

    same_skin_sims = []
    diff_skin_same_hl_sims = []
    herbal_a_h1 = [fn for fn in vecs if folios[fn]["H"] == "1" and folios[fn]["L"] == "A" and folios[fn]["I"] == "H"]

    for (q, b, h, l, sec), fns in by_skin.items():
        if sec == "H" and h == "1" and l == "A" and len(fns) >= 2:
            for i in range(len(fns)):
                for j in range(i + 1, len(fns)):
                    # Exclude front/back of exact same leaf if we want opposite halves, or include full flat skin
                    same_skin_sims.append(cosine(vecs[fns[i]], vecs[fns[j]]))

    for i in range(len(herbal_a_h1)):
        for j in range(i + 1, len(herbal_a_h1)):
            fa, fb = folios[herbal_a_h1[i]], folios[herbal_a_h1[j]]
            if fa["Q"] != fb["Q"]:
                diff_skin_same_hl_sims.append(cosine(vecs[herbal_a_h1[i]], vecs[herbal_a_h1[j]]))

    mu_skin = sum(same_skin_sims) / max(1, len(same_skin_sims))
    mu_diff = sum(diff_skin_same_hl_sims) / max(1, len(diff_skin_same_hl_sims))
    null_c = [
        sum(rng.sample(diff_skin_same_hl_sims, len(same_skin_sims))) / len(same_skin_sims)
        for _ in range(5000)
    ]
    sd_c = math.sqrt(sum((x - mu_diff) ** 2 for x in null_c) / len(null_c))
    z_c = (mu_skin - mu_diff) / max(1e-12, sd_c)

    print("TEST C: POSITIVE CONTROL — SAME UNFOLDED CALFSKIN, DIFFERENT PLANTS (Hand 1 Herbal A)")
    print(f"   Same-Bifolio Different-Plant Pairs ({len(same_skin_sims)} pairs):  TF-IDF Cosine = {mu_skin:.4f}")
    print(f"   Cross-Quire Different-Plant Baseline:         TF-IDF Cosine = {mu_diff:.4f} +/- {sd_c:.4f}")
    print(f"   Result: Z = {z_c:+.2f}")


if __name__ == "__main__":
    main()
