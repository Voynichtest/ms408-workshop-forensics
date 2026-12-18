#!/usr/bin/env python3
"""
MS 408 Workshop Forensics — Standalone Zero-Dependency Full-Corpus Verification Suite
Author: Hinds (2026)

Usage:
  python3 reproduce.py                  # Uses ./data/ZL3b-n.txt in the repository
  python3 reproduce.py path/to/ZL3b-n.txt

Reproduces every headline statistic directly from raw Zandbergen-Landini IVTFF
(ZL3b-n.txt, zero precomputed JSON, Python 3 standard library only):
  1. Per-Scribe (Hands 1-5) Line-1 middle-word (Word #2+) p/f loop enrichment
     and mid-line vs. line-wrap minimal-edit (Lev <= 2) rates (testing Folio 1r
     and full Currier A Hand 1 vs. Currier B Hands 2-3).
  2. Margin-Allograph-Stripped Cross-Line Mutual Information (stripping y- openers,
     top-line p/f -> t/k diplomatic plumes, and -am/-om/-m/-dy closers WITHOUT
     collapsing interior -edy, plus skip-opener Last -> 2ndWord).
  3. Shared Two-Table Occupancy & Directed Walk vs. Freehand Slot Self-Citation:
       (a) Disjoint non-empty-Core 3-slot within-word coupling (Prefix x Ending,
           Prefix x Core, Core x Ending; 300 cells, zero parser structural zeros,
           expected-proportional Dirichlet smoothing): Scribe 2 vs. Scribe 3
           r = +0.9138 vs. empirical independent-slot null +0.0036 +/- 0.0796 (Z = +11.43),
           plus 76.15% exact surface-word overlap.
       (b) Strictly interior (ln[1:-1], opener/closer tokens removed), strictly joint
           off-diagonal transitions (if r1 != r2 and c1 != c2) using shuffle-centered
           Empirical-Bayes PMI log2((n_ij + 5) / (E_shuffle + 5)): Scribe 2 vs. Scribe 3
           r = +0.4082 vs. within-line shuffle null +0.0017 +/- 0.0526 (Z = +7.73;
           r = +0.5594, Z = +11.23 on full margin-stripped lines), plus 1.70x-2.04x
           one-way forward sh- -> qo- directional asymmetry across Hands 1, 2, 3.
  4. Combinatorial 3-Slot Capacity & ~70% Hapax Legomena Audit (showing how ~500
     shared core skeletons cover 72.9% of tokens while 22 x 25 x 28 = 15,400
     3-slot combinations + e/ee & i/ii variation generate the ~70% single-use tail).
  5. Standalone 'q' Margin Audit (0 standalone 'q' in 35,024 prose words vs.
     Folio 76r Line 10's *L0 left-margin column).
"""
import math
import os
import random
import re
import sys
import urllib.request
from collections import Counter, defaultdict

DEFAULT_URL = os.environ.get("ZL3B_URL", "https://raw.githubusercontent.com/Voynichtest/ms408-workshop-forensics/main/data/ZL3b-n.txt")

B_PREFS = ["p", "f", "t", "k", "ch", "sh", "l", "qo", "o", "ok", "ot", "d", "y", "s", "r", "BARE"]
B_COLS = [
    "k+edy", "k+eedy", "k+eey", "k+ey", "t+edy/eey", "ch/sh+edy", "ch/sh+dy/y",
    "-edy/-eedy", "-dy", "-ey/-eey", "-y", "-aiin/-ain", "-ol", "-or", "-al/-ar", "-am/-other",
]
PURE_BARE = {"ol", "or", "al", "ar", "am", "an", "aiin", "ain", "iin", "in", "dy", "ey", "eey", "edy", "eedy", "y", "s", "o", "r", "l"}
END_LIST = ["aiin", "eedy", "cthy", "ain", "iin", "edy", "eey", "chy", "ys", "ey", "dy", "ol", "or", "al", "ar", "am", "an", "ir", "ky", "ty", "eo", "y", "s", "o", "d", "l", "r", "m", "n"]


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
        print(f"Downloading raw ZL3b-n.txt from {DEFAULT_URL} ...")
        req = urllib.request.Request(DEFAULT_URL, headers={"User-Agent": "MS408Forensics/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8", errors="ignore").splitlines()
    raise FileNotFoundError(
        "Could not locate data/ZL3b-n.txt. Run from the repository root or pass path/to/ZL3b-n.txt."
    )


def parse_zl3b(lines):
    folios = []
    cur_fol = None
    margin_f76r = []
    for raw in lines:
        if not raw.startswith("<f"):
            continue
        mh = re.match(r"^<(f[0-9a-z]+)>\s+<!([^>]+)>", raw)
        if mh:
            if cur_fol and cur_fol["lines"]:
                folios.append(cur_fol)
            meta = mh.group(2)
            sec = re.search(r"\$I=([A-Z])", meta)
            cur = re.search(r"\$L=([A-Z])", meta)
            hnd = re.search(r"\$H=([0-9])", meta)
            cur_fol = {
                "folio": mh.group(1),
                "I": sec.group(1) if sec else "X",
                "L": cur.group(1) if cur else "X",
                "H": hnd.group(1) if hnd else "X",
                "lines": [],
            }
            continue
        m = re.match(r"^<([^>]+)>\s+(.*)$", raw)
        if not m or not cur_fol:
            continue
        tag, body = m.group(1), m.group(2)
        clean = re.sub(r"<!.*?>", "", body)
        clean = re.sub(r"\[([^:\]]+):[^\]]+\]", r"\1", clean)
        clean = re.sub(r"[{}\?\!\*]", "", clean)
        if ",*L0" in tag and tag.startswith("f76r."):
            margin_f76r.append((tag, clean.replace("<%>", "").replace("<$>", "").strip().strip(".,")))
        if not re.search(r",[@\*\+=]P", tag):
            continue
        new_p = ("@P" in tag) or ("*P" in tag) or ("<%>" in clean)
        end_p = ("=P" in tag) or ("<$>" in clean)
        has_hop = "<->" in clean
        hop_segs = [
            [w for w in re.split(r"[\.,]", s.replace("<%>", "").replace("<$>", "").strip()) if w and not w.startswith("@") and w != "-"]
            for s in clean.split("<->")
        ] if has_hop else []
        clean_flat = clean.replace("<%>", "").replace("<$>", "").replace("<->", ".")
        ws = [w for w in re.split(r"[\.,]", clean_flat.strip()) if w and not w.startswith("@") and w != "-"]
        if ws:
            cur_fol["lines"].append((new_p, end_p, ws, hop_segs))
    if cur_fol and cur_fol["lines"]:
        folios.append(cur_fol)
    return folios, margin_f76r


def lev12(a, b):
    if abs(len(a) - len(b)) > 2:
        return 3
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev = dp[0]
        dp[0] = i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            dp[j] = prev if ca == cb else 1 + min(prev, dp[j], dp[j - 1])
            prev = cur
    return dp[-1]


def strip_pos_margin_flourishes(w, pos_type, is_top_line):
    s = w
    if is_top_line:
        s = s.replace("cph", "cth").replace("cfh", "ckh")
        if s.startswith("p"):
            s = "t" + s[1:]
        elif s.startswith("f"):
            s = "k" + s[1:]
    if pos_type == "first" and len(s) > 1 and s.startswith("y"):
        s = s[1:]
    if pos_type == "last" and len(s) > 2:
        for suf, rep in [("am", "aiin"), ("om", "ol"), ("m", "n"), ("dy", "y")]:
            if s.endswith(suf):
                s = s[: -len(suf)] + rep
                break
    return s


def map_16x16_cell_B(word):
    ordered = sorted([p for p in B_PREFS if p != "BARE"], key=len, reverse=True)
    pref, rem = "BARE", word
    if word not in PURE_BARE:
        for p in ordered:
            if word.startswith(p) and len(word) > len(p):
                if p in ("ok", "ot") and len(word) >= 4 and word[2:] in {"edy", "eedy", "eey", "ey", "aiin", "ain", "al", "ar", "ol", "or", "y", "dy"}:
                    pref, rem = "o", word[1:]
                    break
                pref, rem = p, word[len(p):]
                break
    end_s, core_s = rem, ""
    for e in END_LIST:
        if rem.endswith(e) and len(rem) >= len(e):
            end_s, core_s = e, rem[: len(rem) - len(e)]
            break
    if core_s == "k" and end_s == "edy":
        col = "k+edy"
    elif core_s == "k" and end_s == "eedy":
        col = "k+eedy"
    elif core_s == "k" and end_s == "eey":
        col = "k+eey"
    elif core_s == "k" and end_s == "ey":
        col = "k+ey"
    elif core_s.startswith("t") and end_s in {"edy", "eedy", "eey", "ey"}:
        col = "t+edy/eey"
    elif (core_s in {"ch", "sh", "pch", "kch", "tch"} or (pref in {"ch", "sh"} and core_s == "")) and end_s in {"edy", "eedy"}:
        col = "ch/sh+edy"
    elif (core_s in {"ch", "sh", "pch", "cphh", "ckh"} or (pref in {"ch", "sh"} and core_s == "")) and end_s in {"dy", "y"}:
        col = "ch/sh+dy/y"
    elif rem.endswith("eedy") or rem.endswith("edy"):
        col = "-edy/-eedy"
    elif rem.endswith("dy"):
        col = "-dy"
    elif rem.endswith("eey") or rem.endswith("ey"):
        col = "-ey/-eey"
    elif rem.endswith("y"):
        col = "-y"
    elif rem.endswith(("aiin", "ain", "iin", "in")):
        col = "-aiin/-ain"
    elif rem.endswith("ol"):
        col = "-ol"
    elif rem.endswith("or"):
        col = "-or"
    elif rem.endswith(("al", "ar")):
        col = "-al/-ar"
    else:
        col = "-am/-other"
    return B_PREFS.index(pref) * 16 + B_COLS.index(col)


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return num / max(1e-12, den)


def calc_strat_mi(pairs_dict, ref_top, n_shuf=250):
    rng = random.Random(17)
    tot_n, w_sum = 0, 0.0
    for _, ps in pairs_dict.items():
        if len(ps) < 25:
            continue
        N = len(ps)
        mp = [(a if a in ref_top else "_O", b if b in ref_top else "_O") for a, b in ps]

        def mi(arr):
            ca = Counter(a for a, _ in arr)
            cb = Counter(b for _, b in arr)
            cab = Counter(arr)
            return sum((n / N) * math.log2((n * N) / (ca[a] * cb[b])) for (a, b), n in cab.items())

        obs = mi(mp)
        ass = [a for a, _ in mp]
        bs = [b for _, b in mp]
        nulls = []
        for _ in range(n_shuf):
            b2 = bs[:]
            rng.shuffle(b2)
            nulls.append(mi(list(zip(ass, b2))))
        w_sum += N * (obs - sum(nulls) / len(nulls))
        tot_n += N
    return w_sum / max(1, tot_n)


def main():
    raw_lines = load_raw_lines()
    folios, margin_f76r = parse_zl3b(raw_lines)
    all_prose = [w for f in folios for _, _, ws, _ in f["lines"] for w in ws]
    print(f"Loaded ZL3b-n.txt: {len(folios)} prose folios/panels, {len(all_prose):,d} prose tokens.\n")

    # 1. Per-Scribe breakdown (Hands 1-5 + f1r)
    print("1. PER-SCRIBE CONSISTENCY (Testing Currier A Hand 1 & Folio 1r vs. Currier B Hands 2-3)")
    for h in ["1", "2", "3", "4", "5", "f1r"]:
        sub = [f for f in folios if (f["folio"] == "f1r" if h == "f1r" else f["H"] == h)]
        l1_h = l1_t = l2_h = l2_t = in_l2 = in_n = wr_l2 = wr_n = 0
        for f in sub:
            pars, cp = [], []
            for np, ep, ws, _ in f["lines"]:
                if np and cp:
                    pars.append(cp)
                    cp = []
                cp.append(ws)
                if ep and cp:
                    pars.append(cp)
                    cp = []
            if cp:
                pars.append(cp)
            for par in pars:
                for li, ln in enumerate(par):
                    for w in ln[1:]:
                        pf = ("p" in w) or ("f" in w)
                        if li == 0:
                            l1_t += 1
                            l1_h += pf
                        else:
                            l2_t += 1
                            l2_h += pf
                    if len(par) >= 2:
                        for i in range(len(ln) - 1):
                            in_n += 1
                            in_l2 += (lev12(ln[i], ln[i + 1]) <= 2)
                        if li < len(par) - 1:
                            wr_n += 1
                            wr_l2 += (lev12(ln[-1], par[li + 1][0]) <= 2)
        p1, p2 = 100 * l1_h / max(1, l1_t), 100 * l2_h / max(1, l2_t)
        il, wl = 100 * in_l2 / max(1, in_n), 100 * wr_l2 / max(1, wr_n)
        print(f"   Hand {h:3s} ({len(sub):3d} fols) | Line-1 mid p/f: {p1:5.2f}% vs {p2:4.2f}% ({p1/max(0.01,p2):5.2f}x) | Lev<=2 mid-line={il:5.2f}% vs wrap={wl:4.2f}%")

    # 2. Stripping positional margin calligraphy + plant-stem hops
    within_s, wrap_s, skip_op = defaultdict(list), defaultdict(list), defaultdict(list)
    hop_y, hop_n, mid_y, mid_n = 0, 0, 0, 0
    for f in folios:
        st = f["I"] + "_" + f["L"] + "_" + f["H"]
        pars, cp = [], []
        for np, ep, ws, hops in f["lines"]:
            if hops:
                for si, seg in enumerate(hops):
                    if si > 0 and seg:
                        hop_n += 1
                        hop_y += seg[0].startswith("y")
            for w in ws[1:]:
                mid_n += 1
                mid_y += w.startswith("y")
            if np and cp:
                pars.append(cp)
                cp = []
            cp.append(ws)
            if ep and cp:
                pars.append(cp)
                cp = []
        if cp:
            pars.append(cp)
        for par in pars:
            if len(par) < 2:
                continue
            npar = [
                [strip_pos_margin_flourishes(w, "first" if i == 0 else ("last" if i == len(ln) - 1 else "mid"), li == 0) for i, w in enumerate(ln)]
                for li, ln in enumerate(par)
            ]
            for li, nln in enumerate(npar):
                for i in range(len(nln) - 1):
                    within_s[st].append((nln[i], nln[i + 1]))
                if li < len(npar) - 1:
                    nxt = npar[li + 1]
                    wrap_s[st].append((nln[-1], nxt[0]))
                    if len(nxt) >= 2:
                        skip_op[st].append((nln[-1], nxt[1]))

    top100 = {w for w, _ in Counter([a for ps in within_s.values() for a, _ in ps]).most_common(100)}
    rng = random.Random(42)
    within_m = {s: rng.sample(within_s[s], len(wrap_s[s])) for s in wrap_s if len(wrap_s[s]) >= 25}
    mi_in = calc_strat_mi(within_m, top100)
    mi_wr = calc_strat_mi(wrap_s, top100)
    mi_so = calc_strat_mi(skip_op, top100)
    print("\n2. STRIPPING POSITIONAL MARGIN CALLIGRAPHY (y-, p/f->t/k, -am/-om/-m/-dy; NO -edy collapse)")
    print(f"   Within-Line Excess MI:            {mi_in:+.5f} bits (100.0%)")
    print(f"   Line-Wrap (Last -> First) MI:     {mi_wr:+.5f} bits ({100*mi_wr/mi_in:+.1f}% kept -> {100 - 100*mi_wr/mi_in:.1f}% drop)")
    print(f"   Skip-Opener (Last -> 2ndWord) MI: {mi_so:+.5f} bits ({100*mi_so/mi_in:+.1f}% kept)")
    print(f"   Plant-Stem Hops (<->): y- right after stem = {100*hop_y/max(1,hop_n):.2f}% ({hop_y}/{hop_n}) vs normal mid-line {100*mid_y/max(1,mid_n):.2f}% ({(hop_y/hop_n)/(mid_y/mid_n):.2f}x)")

    # 3. Shared Table Occupancy & Directed Walk vs. Freehand Slot Self-Citation ("Model B")
    #    - Fix A: Algebraically disjoint non-empty-Core 3-slot parser (zero structural zeros)
    #      + expected-proportional Dirichlet smoothing + empirical independent-slot shuffle null.
    #    - Fix B & C: Strictly interior lines ln[1:-1] (eliminating Opener->Interior->Closer
    #      margin transitions), strict joint if r1 != r2 and c1 != c2 filter, and
    #      shuffle-centered Empirical-Bayes PMI log2((n_ij + 5) / (E_shuffle + 5)).
    h2 = [f for f in folios if f["H"] == "2" and f["L"] == "B"]
    h3 = [f for f in folios if f["H"] == "3" and f["L"] == "B"]

    sort_end = sorted(["eedy", "edy", "eey", "ey", "aiin", "ain", "iin", "ol", "or", "al", "ar", "am", "om", "dy", "y", "s", "o"], key=len, reverse=True)
    sort_pref = sorted(["qo", "ch", "sh", "ok", "ot", "cth", "ckh", "cph", "cfh", "d", "y", "s", "l", "r", "o"], key=len, reverse=True)

    def parse_disjoint_3slot(w):
        en, stem = "OTHER_E", w
        for e in sort_end:
            if w.endswith(e) and len(w) > len(e):
                en, stem = e, w[:-len(e)]
                break
        pr, co = "", stem
        for p in sort_pref:
            if stem.startswith(p):
                pr, co = p, stem[len(p):]
                break
        return pr, co, en

    def extract_norm_lines(fols, interior_only=False):
        out = []
        for f in fols:
            pars, cp = [], []
            for np, ep, ws, _ in f["lines"]:
                if np and cp:
                    pars.append(cp)
                    cp = []
                cp.append(ws)
                if ep and cp:
                    pars.append(cp)
                    cp = []
            if cp:
                pars.append(cp)
            for par in pars:
                for li, ln in enumerate(par):
                    nln = [strip_pos_margin_flourishes(w, "first" if i == 0 else ("last" if i == len(ln) - 1 else "mid"), li == 0) for i, w in enumerate(ln)]
                    if interior_only:
                        if len(nln) >= 4:
                            out.append(nln[1:-1])
                    else:
                        out.append(nln)
        return out

    h2_norm = extract_norm_lines(h2, False)
    h3_norm = extract_norm_lines(h3, False)
    h2_int = extract_norm_lines(h2, True)
    h3_int = extract_norm_lines(h3, True)

    t2 = [t for ln in h2_norm for t in (parse_disjoint_3slot(w) for w in ln) if t[1] != ""]
    t3 = [t for ln in h3_norm for t in (parse_disjoint_3slot(w) for w in ln) if t[1] != ""]
    tp = [x for x, _ in Counter(t[0] for t in t2 + t3).most_common(10)]
    tc = [x for x, _ in Counter(t[1] for t in t2 + t3).most_common(10)]
    te = [x for x, _ in Counter(t[2] for t in t2 + t3).most_common(10)]

    def disjoint_3slot_dirichlet_pmi(triples, alpha=150.0):
        n = len(triples)
        pe, pc, ce = Counter(), Counter(), Counter()
        cp_m, cc_m, ce_m = Counter(), Counter(), Counter()
        for p, c, e in triples:
            pb = p if p in tp else "_P"
            cb = c if c in tc else "_C"
            eb = e if e in te else "_E"
            pe[(pb, eb)] += 1
            pc[(pb, cb)] += 1
            ce[(cb, eb)] += 1
            cp_m[pb] += 1
            cc_m[cb] += 1
            ce_m[eb] += 1
        vec = []
        for al, bl, ab_c, a_c, b_c in [(tp, te, pe, cp_m, ce_m), (tp, tc, pc, cp_m, cc_m), (tc, te, ce, cc_m, ce_m)]:
            for a in al:
                for b in bl:
                    pij = (a_c[a] / n) * (b_c[b] / n)
                    vec.append(math.log2(((ab_c[(a, b)] + alpha * pij) / (n + alpha)) / pij) if pij > 0 else 0.0)
        return vec

    r_3slot = pearson(disjoint_3slot_dirichlet_pmi(t2), disjoint_3slot_dirichlet_pmi(t3))
    rng_null = random.Random(7)
    null_3s = []
    for _ in range(150):
        p2, c2, e2 = [t[0] for t in t2], [t[1] for t in t2], [t[2] for t in t2]
        rng_null.shuffle(c2)
        rng_null.shuffle(e2)
        p3, c3, e3 = [t[0] for t in t3], [t[1] for t in t3], [t[2] for t in t3]
        rng_null.shuffle(c3)
        rng_null.shuffle(e3)
        null_3s.append(pearson(disjoint_3slot_dirichlet_pmi(list(zip(p2, c2, e2))), disjoint_3slot_dirichlet_pmi(list(zip(p3, c3, e3)))))
    m3s = sum(null_3s) / len(null_3s)
    sd3s = math.sqrt(sum((x - m3s) ** 2 for x in null_3s) / len(null_3s))

    def strict_joint_shuffle_centered(lines2, lines3, n_ref=150, n_eval=150):
        cl2 = [[map_16x16_cell_B(w) for w in ln] for ln in lines2]
        cl3 = [[map_16x16_cell_B(w) for w in ln] for ln in lines3]

        def count_joint(cls):
            rr = [0] * 256
            cc = [0] * 256
            for cs in cls:
                for i in range(len(cs) - 1):
                    r1, c1 = cs[i] >> 4, cs[i] & 15
                    r2, c2 = cs[i + 1] >> 4, cs[i + 1] & 15
                    if r1 != r2 and c1 != c2:
                        rr[r1 * 16 + r2] += 1
                        cc[c1 * 16 + c2] += 1
            return [rr[i * 16 + j] for i in range(16) for j in range(16) if i != j] + [cc[i * 16 + j] for i in range(16) for j in range(16) if i != j]

        obs2 = count_joint(cl2)
        obs3 = count_joint(cl3)
        ref2 = [0.0] * 480
        ref3 = [0.0] * 480
        for _ in range(n_ref):
            v2 = count_joint([rng_null.sample(cs, len(cs)) for cs in cl2])
            v3 = count_joint([rng_null.sample(cs, len(cs)) for cs in cl3])
            for k in range(480):
                ref2[k] += v2[k] / n_ref
                ref3[k] += v3[k] / n_ref
        pmi2 = [math.log2((obs2[k] + 5.0) / (ref2[k] + 5.0)) for k in range(480)]
        pmi3 = [math.log2((obs3[k] + 5.0) / (ref3[k] + 5.0)) for k in range(480)]
        r_obs = pearson(pmi2, pmi3)
        null_rs = []
        for _ in range(n_eval):
            sv2 = count_joint([rng_null.sample(cs, len(cs)) for cs in cl2])
            sv3 = count_joint([rng_null.sample(cs, len(cs)) for cs in cl3])
            sp2 = [math.log2((sv2[k] + 5.0) / (ref2[k] + 5.0)) for k in range(480)]
            sp3 = [math.log2((sv3[k] + 5.0) / (ref3[k] + 5.0)) for k in range(480)]
            null_rs.append(pearson(sp2, sp3))
        mn = sum(null_rs) / len(null_rs)
        sdn = math.sqrt(sum((x - mn) ** 2 for x in null_rs) / len(null_rs))
        return r_obs, mn, sdn

    r_int_j, m_int_j, sd_int_j = strict_joint_shuffle_centered(h2_int, h3_int)
    r_full_j, m_full_j, sd_full_j = strict_joint_shuffle_centered(h2_norm, h3_norm)

    h2_words = [w for f in h2 for _, _, ws, _ in f["lines"] for w in ws]
    h3_words = [w for f in h3 for _, _, ws, _ in f["lines"] for w in ws]
    h2_set = set(h2_words)
    exact_overlap = 100.0 * sum(1 for w in h3_words if w in h2_set) / len(h3_words)

    print("\n3. SHARED EXTERNAL TABLE vs. FREEHAND SLOT SELF-CITATION ('MODEL B')")
    print(f"   Disjoint Non-Empty-Core 3-Slot Within-Word PMI (S2 vs S3): r = {r_3slot:+.4f} | Empirical Independent-Slot Null = {m3s:+.4f} +/- {sd3s:.4f} (Z = {(r_3slot-m3s)/sd3s:+.2f})")
    print(f"   Strict Joint (r1!=r2 & c1!=c2) Interior ln[1:-1] Shuffle-Centered PMI: r = {r_int_j:+.4f} | Within-Line Shuffle Null = {m_int_j:+.4f} +/- {sd_int_j:.4f} (Z = {(r_int_j-m_int_j)/sd_int_j:+.2f})")
    print(f"   Strict Joint (r1!=r2 & c1!=c2) Full Margin-Stripped Shuffle-Centered PMI: r = {r_full_j:+.4f} | Within-Line Shuffle Null = {m_full_j:+.4f} +/- {sd_full_j:.4f} (Z = {(r_full_j-m_full_j)/sd_full_j:+.2f})")
    print(f"   Scribe 3 tokens whose EXACT full word also appears in Scribe 2: {exact_overlap:.2f}% ({sum(1 for w in h3_words if w in h2_set)}/{len(h3_words)})")
    for h_id in ["1", "2", "3"]:
        fwd = rev = 0
        for f in folios:
            if f["H"] != h_id:
                continue
            for _, _, ws, _ in f["lines"]:
                for i in range(len(ws) - 1):
                    fwd += (ws[i].startswith("sh") and ws[i + 1].startswith("qo"))
                    rev += (ws[i].startswith("qo") and ws[i + 1].startswith("sh"))
        print(f"   Hand {h_id} Directional Asymmetry: (sh- -> qo-) = {fwd:3d} vs (qo- -> sh-) = {rev:3d} ({fwd/max(1,rev):.2f}x one-way; symmetric edit mutation = 1.00x)")

    # 4. Combinatorial 3-Slot Capacity & ~70% Hapax Tail
    wc = Counter(all_prose)
    hapax = sum(1 for _, c in wc.items() if c == 1)
    skels = Counter(re.sub(r"i+", "i", re.sub(r"e+", "e", w.replace("cph", "cth").replace("cfh", "ckh"))) for w in all_prose)
    top500_skel_cov = 100.0 * sum(c for _, c in skels.most_common(500)) / len(all_prose)
    print("\n4. COMBINATORIAL 3-SLOT CAPACITY & ~70% HAPAX TAIL")
    print(f"   Prose vocabulary: {len(wc):,d} unique word types, {hapax:,d} hapax legomena ({100*hapax/len(wc):.1f}%)")
    print(f"   Top 500 base skeletons (collapsing e/ee, i/ii, p/f plumes) cover {top500_skel_cov:.2f}% of all tokens")
    print("   22 Starters x 25 Normalized Cores x 28 Endings = 15,400 base combinations (16x16 UI grid is a grouped 2D summary map, not a 256-word ceiling)")

    # 5. Standalone 'q' check
    prose_q = sum(1 for w in all_prose if w == "q")
    print("\n5. FOLIO 76r MARGIN ROW-HEADER CHECK")
    print(f"   Standalone 'q' in prose: {prose_q} / {len(all_prose):,d} tokens | Folio 76r *L0 margin column: {[t for _, t in margin_f76r]}")


if __name__ == "__main__":
    main()
