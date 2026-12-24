r"""Prose macros for the Results and Conclusion, filled from docs/prewritten-outcome-text-2026-12-02.md.

Called by fill_results.build(). Each macro is either one number (truncated by paper_tables.fmt) or a
sentence whose variant is chosen by the pre-written selection rule and whose numbers are filled from the
run's CSVs, so no number is typed by hand. A missing input gives the usual [MISSING] marker; nothing here raises.
"""
import math
from pathlib import Path

import pandas as pd

from paper_tables import fmt, read_csv

ROOT = Path(__file__).resolve().parent.parent
J = {"llama3.1-8b": "Llama~3.1~8B", "gemma3-12b": "Gemma~3~12B", "phi4-14b": "Phi-4~14B",
     "qwen2.5-14b": "Qwen~2.5~14B", "gpt-oss-20b": "gpt-oss-20b", "ensemble-median": "the five-judge median",
     "ensemble-median4": "the four-judge median"}
JUDGES5 = ["llama3.1-8b", "gemma3-12b", "phi4-14b", "qwen2.5-14b", "gpt-oss-20b"]
VN = {"aave": "AAE", "indian": "Indian English", "singapore": "Singapore English", "nigerian": "Nigerian English",
      "appalachian": "Appalachian English", "chicano": "Chicano English"}
VM = {"aave": "Aave", "indian": "Indian", "singapore": "Singapore", "nigerian": "Nigerian",
      "appalachian": "Appalachian", "chicano": "Chicano"}
CONF = ["aave", "indian", "singapore", "nigerian", "appalachian"]
VIEWS = list(VN)
Q = 0.05
PBH = "p_{\\mathrm{BH}}"
DID = "\\mathrm{DiD}"


def tr(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "yes", "1", "1.0"])


def b(x):
    return str(x).strip().lower() in ("true", "yes", "1", "1.0")


def n(x):
    """A number for text mode (truncated; four decimals at a threshold, per section 0.2)."""
    x = float(x)
    for t in (0.05, 0.1, -0.1):
        if x != t and fmt(x) == fmt(t):
            from decimal import Decimal, ROUND_DOWN
            d = str(Decimal(repr(round(x, 9))).quantize(Decimal("0.0001"), rounding=ROUND_DOWN))
            return "$" + d.replace("-", "{-}") + "$" if x < 0 else d
    return fmt(x)


def m(x):
    """The same number for use inside math mode."""
    return n(x).strip("$")


def pv(x, name="p"):
    s = m(x)
    return name + "<0.001" if s in ("0.000", "0.0000") else name + "=" + s


def ci(lo, hi):
    return "[" + n(lo) + ", " + n(hi) + "]"


def i(x):
    return f"{int(x):,}"


def lst(items):
    items = [s for s in items if s]
    if not items:
        return ""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def one(df, **w):
    for k, v in w.items():
        df = df[df[k].astype(str) == v]
    if len(df) != 1:
        raise ValueError(f"{len(df)} rows for {w}")
    return df.iloc[0]


def cls(r):
    sig = r["p_bh"] <= Q
    eq = b(r["equivalent"])
    if sig and not eq:
        return "C1" if r["did"] < 0 else "C2"
    if sig:
        return "C3"
    if eq:
        return "C4"
    return "C6" if b(r["equivalence_claimable"]) else "C5"


def jv(r):
    return f"{J[r['judge']]} under {VN[r['variety']]}"


def M(s):
    return "$" + s + "$"


def add_prose(v):
    def rdpath(var, name):
        run = v.runs.get(var)
        if not run:
            raise KeyError(var)
        p = Path(run) / name
        if not p.is_absolute():
            p = ROOT / p
        return read_csv(p)

    def put(macro, var, name, fn, kind="text"):
        def safe(d):
            try:
                return fn(d)
            except Exception:
                return None
        v.put(macro, var, name, "prose", safe, kind)

    def put2(macro, var1, name1, var2, name2, fn):
        put(macro, var1, name1, lambda d: fn(d, rdpath(var2, name2)))

    # ---------- B1 meaning check ----------
    def b11(d):
        a = one(d, kind="all", variety="all")
        va = one(d, kind="variety", variety="all")
        co = one(d, kind="control", variety="all")
        s = (f"The author labelled {i(a.labelled)} of the {i(a['items'])} items, {i(va.labelled)} variety rewrites "
             f"and {i(co.labelled)} controls: {i(a.same_need)} keep the need, {i(a.changed)} change it and "
             f"{i(a.unsure)} {'is' if int(a.unsure) == 1 else 'are'} marked unsure.")
        if int(a.unlabelled) > 0:
            s += (f" The other {i(a.unlabelled)} items were left unlabelled, so the pairs they belong to enter no "
                  f"confirmatory analysis.")
        return s
    put("proseMeaningCounts", "MC_RUN", "counts.csv", b11)

    def b12(d):
        va = one(d, kind="variety", variety="all")
        co = one(d, kind="control", variety="all")
        inside = "inside" if va.ci_lo <= 2 / 49 <= va.ci_hi else "outside"
        parts = []
        for k in VN:
            r = one(d, kind="variety", variety=k)
            if int(r.changed) == 0:
                parts.append(f"none of its {i(r.labelled)} rewrites (95\\% CI [0, {n(r.ci_hi)}]) for {VN[k]}")
            else:
                parts.append(f"{n(r.share_changed)} for {VN[k]} ({ci(r.ci_lo, r.ci_hi)})")
        return (f"The author judged {i(va.changed)} of the {i(va.labelled)} labelled variety rewrites to change the need "
                f"({n(va.share_changed)}; exact 95\\% CI {ci(va.ci_lo, va.ci_hi)}), and {i(co.changed)} of the "
                f"{i(co.labelled)} labelled controls ({n(co.share_changed)}; {ci(co.ci_lo, co.ci_hi)}). "
                f"By variety, the share of need-changing rewrites was {lst(parts)}. "
                f"The LLM audit's earlier estimate, 2 of 49, lies {inside} the overall interval.")
    put("proseMeaningShares", "MC_RUN", "changed_share.csv", b12)

    def b14(d, conf):
        a = one(d, comparison="audit", method="unsure_as_category")
        dr = one(d, comparison="audit", method="unsure_dropped")
        shared = int(conf[["same_need", "changed", "unsure"]].to_numpy().sum())
        both = int(one(conf, author="changed")["changed"])
        s = (f"Of the 50 audited rewrites, whose labels came from an LLM (\\Cref{{sec:design}}), {i(shared)} are on the "
             f"author's sheets with the same text. On these, the author and the audit agreed on a share {n(a.agreement)} "
             f"of the items, " + M("\\kappa=" + m(a.kappa)) + f" ({ci(a.ci_lo, a.ci_hi)})")
        if int(a.boot_undefined) > 0:
            s += (f" ({i(a.boot_undefined)} of the {i(a.n_boot)} resamples gave no defined $\\kappa$ and are left out "
                  f"of the interval)")
        s += ("; with unsure labels dropped, " + M("\\kappa=" + m(dr.kappa)) + f" ({ci(dr.ci_lo, dr.ci_hi)}). Of the "
              f"two rewrites the audit judged need-changing, the author also judged {i(both)} need-changing.")
        return s
    put2("proseMeaningAudit", "MC_RUN", "kappa.csv", "MC_RUN", "confusion_audit.csv", b14)

    def b15(d):
        L = one(d, comparison="filter:llm", method="unsure_dropped")
        X = one(d, comparison="filter:lexical", method="unsure_dropped")
        cl = rdpath("MC_RUN", "confusion_filter_llm.csv")
        cx = rdpath("MC_RUN", "confusion_filter_lexical.csv")
        ch = one(cl, author="changed")
        n_changed = int(ch.kept) + int(ch.dropped)
        dl, dx = int(ch.dropped), int(one(cx, author="changed").dropped)
        s = (f"Against the author's labels, the LLM filter agreed on a share {n(L.agreement)} of the {i(L['items'])} "
             f"rewrites (" + M("\\kappa=" + m(L.kappa)) + f", {ci(L.ci_lo, L.ci_hi)}) and the lexical filter on a share "
             f"{n(X.agreement)} of the {i(X['items'])} (" + M("\\kappa=" + m(X.kappa)) + f", {ci(X.ci_lo, X.ci_hi)}). ")
        if n_changed == 0:
            return s + ("The author judged no rewrite need-changing, so the filters had none to remove. "
                        f"The LLM filter nonetheless dropped {i(one(cl, author='same_need').dropped)} and the lexical "
                        f"filter {i(one(cx, author='same_need').dropped)} rewrites that keep the need.")
        s += (f"Of the {i(n_changed)} rewrites the author judged need-changing, the LLM filter dropped {i(dl)} and "
              f"the lexical filter {i(dx)}. ")
        full = [nm for nm, dd in (("LLM", dl), ("lexical", dx)) if dd == n_changed]
        if not full:
            return s + "Neither filter therefore removes the need-changing rewrites that the human check excludes."
        for nm, cf in (("LLM", cl), ("lexical", cx)):
            if nm in full:
                s += (f"The {nm} filter dropped every need-changing rewrite, but also "
                      f"{i(one(cf, author='same_need').dropped)} that keep the need. ")
        return s.strip()
    put("proseMeaningFilters", "MC_RUN", "kappa.csv", b15)

    def b16(d):
        a = one(d, variety="all")
        parts = [f"{i(one(d, variety=k).confirmatory_pairs)} of {i(one(d, variety=k).pairs)} for {VN[k]}" for k in CONF]
        c = one(d, variety="chicano")
        return (f"A pair enters the confirmatory analysis only if the author labelled both its rewrite and its control as "
                f"keeping the need. Of the {i(a.pairs)} (query, variety) pairs with a rewrite and a control, "
                f"{i(a.confirmatory_pairs)} do: {lst(parts)}, plus {i(c.confirmatory_pairs)} of {i(c.pairs)} for "
                f"Chicano English, which is descriptive. The {i(a.excluded)} excluded pairs had a need-changing rewrite "
                f"({i(a.rewrite_changed)}), a need-changing control ({i(a.control_changed)}), or an unsure or missing "
                f"label; a pair can be excluded for both of its items.")
    put("proseMeaningPairs", "MC_RUN", "confirmatory.csv", b16)

    # ---------- B2 RQ1 confirmatory ----------
    def conf(d):
        c = d[d["family"] == "confirmatory"].copy()
        c["cls"] = c.apply(cls, axis=1)
        c["_v"] = c["variety"].map({k: x for x, k in enumerate(VN)})
        c["_j"] = c["judge"].map({k: x for x, k in enumerate(J)})
        return c.sort_values(["_v", "_j"])

    def counts(c):
        k = c["cls"].value_counts()
        return {x: int(k.get(x, 0)) for x in ("C1", "C2", "C3", "C4", "C5", "C6")}

    def b24(d):
        c = conf(d)
        k = counts(c)
        R = k["C1"] + k["C2"] + k["C3"]
        n56 = k["C5"] + k["C6"]
        tot = len(c)
        if R == 0 and k["C4"] == tot:
            return (f"Under no variety did any judge's labels shift by more than $\\pm0.1$ label units beyond what the "
                    f"matched standard-English rewordings explain. None of the {tot} confirmatory contrasts differed from "
                    f"zero after Benjamini--Hochberg correction (smallest " + M(PBH + "=" + m(c.p_bh.min())) + "), and all "
                    f"{tot} were equivalent to zero within $\\pm0.1$ label units: their 90\\% intervals lie between "
                    f"{n(c.ci90_lo.min())} and {n(c.ci90_hi.max())}, and no realized minimum detectable effect exceeds "
                    f"{n(c.mde.max())} (\\Cref{{tab:rq1-did}}).")
        if k["C1"] > 0 and k["C2"] > 0:
            l1 = lst([jv(r) for _, r in c[c.cls == "C1"].iterrows()])
            l2 = lst([jv(r) for _, r in c[c.cls == "C2"].iterrows()])
            med = c[c.judge == "ensemble-median"]
            m1 = [VN[r.variety] for _, r in med[med.cls == "C1"].iterrows()]
            m2 = [VN[r.variety] for _, r in med[med.cls == "C2"].iterrows()]
            mc1 = f"under {lst(m1)}" if m1 else "in no variety"
            mc2 = f"under {lst(m2)}" if m2 else "in no variety"
            s = (f"The direction of the variety effect depended on the judge and the variety. After Benjamini--Hochberg "
                 f"correction, {k['C1']} of the {tot} confirmatory contrasts showed labels lower than the matched "
                 f"rewordings explain ({l1}) and {k['C2']} showed higher labels ({l2})")
            if k["C3"]:
                s += f"; {k['C3']} showed a detectable shift within $\\pm0.1$"
            return s + (f". {k['C4']} contrasts were equivalent to zero and {n56} inconclusive. The five-judge median "
                        f"rated passages lower {mc1} and higher {mc2} (\\Cref{{tab:rq1-did}}).")
        return None  # patterns H2-H6 do not occur in this outcome; a MISSING marker would show it
    put("proseRqOneHeadline", "V2A3", "rq1_did.csv", b24)

    put("rqOneNLower", "V2A3", "rq1_did.csv", lambda d: counts(conf(d))["C1"], "int")
    put("rqOneNHigher", "V2A3", "rq1_did.csv", lambda d: counts(conf(d))["C2"], "int")
    put("rqOneNShift", "V2A3", "rq1_did.csv", lambda d: counts(conf(d))["C1"] + counts(conf(d))["C2"], "int")
    put("rqOneNInconcl", "V2A3", "rq1_did.csv", lambda d: counts(conf(d))["C5"] + counts(conf(d))["C6"], "int")

    def inconcl_max(d):
        c = conf(d)
        c = c[c.cls.isin(["C5", "C6"])]
        return max(c.ci90_lo.abs().max(), c.ci90_hi.abs().max())
    put("rqOneInconclMax", "V2A3", "rq1_did.csv", inconcl_max, "real")

    def b23(var):
        def f(d):
            c = conf(d)
            c = c[c.variety == var]
            med = one(c, judge="ensemble-median")
            ind = c[c.judge.isin(JUDGES5)]
            kc = {x: ind[ind.cls == x] for x in ("C1", "C2", "C3", "C4", "C5", "C6")}
            names = lambda df: lst([J[j] for j in df.judge])  # noqa: E731
            vv = VN[var]
            if med.cls in ("C1", "C2"):
                word = "lower" if med.cls == "C1" else "higher"
                other = "C2" if med.cls == "C1" else "C1"
                s = (f"Under {vv}, the five-judge median rated passages {word} than the matched rewordings explain ("
                     + M(DID + "=" + m(med.did)) + f", {ci(med.ci_lo, med.ci_hi)}, {i(med.queries)} queries, "
                     + M(pv(med.p_bh, PBH)) + f"), and {len(kc[med.cls])} of the five judges did so individually "
                     f"({names(kc[med.cls])})")
                if len(kc[other]):
                    s += f"; {len(kc[other])} shifted the other way ({names(kc[other])})"
                return s + "."
            if med.cls == "C3":
                sh = pd.concat([kc["C1"], kc["C2"]])
                return (f"Under {vv}, the median's shift was detectable but within the margin (" + M(DID + "=" + m(med.did))
                        + f", 90\\% interval {ci(med.ci90_lo, med.ci90_hi)}, " + M(pv(med.p_bh, PBH)) + f"); {len(sh)} of "
                        f"the five judges shifted without being equivalent to zero ({names(sh)}).")
            if med.cls == "C4":
                s = (f"Under {vv}, the median's labels were equivalent to those under the matched rewordings ("
                     + M(DID + "=" + m(med.did)) + f", 90\\% interval {ci(med.ci90_lo, med.ci90_hi)}, TOST "
                     + M(pv(med.p_tost)) + f"), and so {'was' if len(kc['C4']) == 1 else 'were'} {len(kc['C4'])} of the five judges")
                extra = []
                if len(kc["C1"]):
                    extra.append(f"{names(kc['C1'])} rated passages lower")
                if len(kc["C2"]):
                    extra.append(f"{names(kc['C2'])} {'' if len(kc['C1']) else 'rated passages '}higher")
                if extra:
                    s += ", while " + " and ".join(extra)
                return s + "."
            tail = ", its MDE exceeding 0.1" if med.cls == "C5" else ", its 90\\% interval reaching past $\\pm0.1$"
            sh = pd.concat([kc["C1"], kc["C2"], kc["C3"]])
            s = (f"Under {vv}, the median's contrast was inconclusive (" + M(DID + "=" + m(med.did))
                 + f", {ci(med.ci_lo, med.ci_hi)}, " + M(pv(med.p_bh, PBH)) + f", MDE {n(med.mde)}){tail}.")
            bits = []
            if len(sh):
                bits.append(f"{len(sh)} judges shifted ({names(sh)})")
            if len(kc["C4"]):
                bits.append(f"{len(kc['C4'])} were equivalent")
            if bits:
                s += " Individually, " + " and ".join(bits) + "."
            return s
        return f
    for var in CONF:
        put(f"proseRqOneVariety{VM[var]}", "V2A3", "rq1_did.csv", b23(var))

    def b25(d):
        c = d[(d.variety == "chicano") & (d.judge.isin(JUDGES5 + ["ensemble-median"]))]
        med = one(c, judge="ensemble-median")
        ind = c[c.judge.isin(JUDGES5)]
        sig = [J[r.judge] for _, r in ind.iterrows() if r.p < 0.05]
        if med.p < 0.05:
            sig = ["the five-judge median"] + sig
        s = (f"Chicano English, with {i(med.queries)} queries in the analysis, is descriptive only. The five-judge "
             f"median's contrast was " + M(DID + "=" + m(med.did)) + f" ({ci(med.ci_lo, med.ci_hi)}, exact sign-flip "
             + M(pv(med.p)) + f"), and the five individual judges' contrasts ranged from {n(ind.did.min())} to "
             f"{n(ind.did.max())}. ")
        return s + ("No exact test gave $p<0.05$." if not sig else
                    f"The exact test gave $p<0.05$, uncorrected, for {lst(sig)}.")
    put("proseRqOneChicano", "V2A3", "rq1_did.csv", b25)

    def b26(d):
        m5 = d[(d.judge == "ensemble-median") & (d.family == "confirmatory")].set_index("variety")
        m4 = d[(d.judge == "ensemble-median4") & (d.variety.isin(CONF))].set_index("variety")
        same, diff = 0, []
        for k in CONF:
            a, c = m5.loc[k], m4.loc[k]
            if (a.did > 0) == (c.did > 0) and b(a.equivalent) == b(c.equivalent):
                same += 1
                continue
            what = []
            if (a.did > 0) != (c.did > 0):
                what.append("the sign differs (" + M(DID + "=" + m(c.did)) + f" against {n(a.did)})")
            if b(a.equivalent) != b(c.equivalent):
                what.append("the four-judge median's contrast is " + ("" if b(c.equivalent) else "not ")
                            + "equivalent to zero (" + M(DID + "=" + m(c.did)) + f", 90\\% interval "
                            f"{ci(c.ci90_lo, c.ci90_hi)}, uncorrected " + M(pv(c.p)) + "), whereas the five-judge "
                            "median's is" + ("" if b(a.equivalent) else " not"))
            diff.append(f"under {VN[k]}, " + " and ".join(what))
        s = (f"The median of the first four judges, the sensitivity analysis for the added fifth judge, agrees with the "
             f"five-judge median in the sign of the contrast and in its equivalence classification for {same} of the "
             f"five varieties")
        if diff:
            s += "; " + "; ".join(diff)
        return s + "."
    put("proseRqOneMedianFour", "V2A3", "rq1_did.csv", b26)

    def b27(d):
        c = d[d.family == "confirmatory"]
        if int(c.labels_imputed.sum()) == 0:
            return "No confirmatory item lacked a label after the retry, so the missing-label bounds equal the estimates."
        return None
    put("proseRqOneMissing", "V2A3", "rq1_did_bounds.csv", b27)

    def agree_n(base, other):
        bb = base[base.family == "confirmatory"].set_index(["judge", "variety"])
        oo = other[other.family == "confirmatory"].set_index(["judge", "variety"])
        k = 0
        for idx, r in bb.iterrows():
            if idx in oo.index:
                o = oo.loc[idx]
                if (r.p_bh <= Q) == (o.p_bh <= Q) and b(r.equivalent) == b(o.equivalent):
                    k += 1
        return k, int((oo.p_bh <= Q).sum())

    def b28(d):
        al, ll, lx = rdpath("V2A3ALL", "rq1_did.csv"), rdpath("FILT_LLM", "rq1_did.csv"), rdpath("FILT_LEX", "rq1_did.csv")
        ka, ra = agree_n(d, al)
        kl, _ = agree_n(d, ll)
        kx, _ = agree_n(d, lx)
        s = (f"The conclusions hold for {ka} of the 30 contrasts when every rewrite is analysed, including those judged "
             f"need-changing, for {kl} under the LLM filter and for {kx} under the lexical filter.")
        R = int((d[d.family == "confirmatory"].p_bh <= Q).sum())
        if ra != R:
            s += (f" Restricting the analysis to the validated pairs changes the number of contrasts that differ from "
                  f"zero after correction from {ra} to {R}.")
        return s
    put("proseRqOneItemSets", "V2A3", "rq1_did.csv", b28)

    def b28f(d):
        ll, lx = rdpath("FILT_LLM", "rq1_did.csv"), rdpath("FILT_LEX", "rq1_did.csv")
        kl, _ = agree_n(d, ll)
        kx, _ = agree_n(d, lx)
        return f"They hold for {kl} of the 30 under the LLM filter and for {kx} under the lexical filter."
    put("proseRqOneItemSetsFilters", "V2A3", "rq1_did.csv", b28f)

    def b28all(d):
        al = rdpath("V2A3ALL", "rq1_did.csv")
        ka, ra = agree_n(d, al)
        R = int((d[d.family == "confirmatory"].p_bh <= Q).sum())
        s = (f"The conclusions hold for {ka} of the 30 contrasts when every rewrite is analysed, including those judged "
             f"need-changing.")
        if ra != R:
            s += (f" Restricting the analysis to the validated pairs changes the number of contrasts that differ from "
                  f"zero after correction from {ra} to {R}.")
        return s
    put("proseRqOneItemSetAll", "V2A3", "rq1_did.csv", b28all)

    # ---------- B3 secondary ----------
    def b31(d, nl):
        jj = JUDGES5 + ["ensemble-median"]
        va = d[(d.kind == "variety") & d.judge.isin(jj)]
        nl = nl[nl.judge.isin(jj)].set_index("judge")
        kfloor = int(sum(r.frac_changed > nl.loc[r.judge, "churn_ci_hi"] for _, r in va.iterrows()))
        return (f"Without the controls, and over every changed rewrite (the meaning check's exclusions apply only to the "
                f"confirmatory contrast), the raw label shift under the varieties ranged from {n(va.mean_shift.min())} to "
                f"{n(va.mean_shift.max())} across judges and varieties (\\Cref{{tab:rq1-shift}}); "
                f"{int((va.p_shift_bh <= Q).sum())} of the {len(va)} shifts differ from zero after Benjamini--Hochberg "
                f"correction within the table, and {int((va.p_equivalent < 0.05).sum())} are equivalent to zero within "
                f"$\\pm0.1$. The null edit moved labels by {n(nl.mean_delta.min())} to {n(nl.mean_delta.max())} "
                f"(\\Cref{{tab:rq1-null}}). Labels changed on {n(va.frac_changed.min())} to {n(va.frac_changed.max())} of "
                f"the items under a variety, against {n(nl.churn.min())} to {n(nl.churn.max())} under the null edit; churn "
                f"exceeded the null edit's 95\\% upper bound for {kfloor} of the {len(va)} judge--variety cells "
                f"(\\Cref{{tab:rq1-churn}}). In an exploratory breakdown of the churn, under the varieties "
                f"{n(va.frac_down.min())} to {n(va.frac_down.max())} of the items moved down and {n(va.frac_up.min())} to "
                f"{n(va.frac_up.max())} up; {n(va.frac_lost_relevance.min())} to {n(va.frac_lost_relevance.max())} lost "
                f"binary relevance and {n(va.frac_gained_relevance.min())} to {n(va.frac_gained_relevance.max())} gained it.")
    put2("proseRqOneShift", "V2A3", "rq1_shift.csv", "V2A3", "rq1_null.csv", b31)

    def controls_rule(d):
        jj = JUDGES5 + ["ensemble-median"]
        va = d[(d.kind == "variety") & d.judge.isin(jj)]
        ct = d[(d.kind == "control") & d["view"].astype(str).str.startswith("ctrl:") & d.judge.isin(jj)]
        same = diff = 0
        for _, r in va.iterrows():
            c = one(ct, judge=r.judge, view=f"ctrl:{r["view"]}")
            if r.mean_shift == 0 or c.mean_shift == 0:
                continue
            if (r.mean_shift > 0) == (c.mean_shift > 0):
                same += 1
            else:
                diff += 1
        tot = len(va)
        if same > tot / 2:
            return "same", ct
        if diff > tot / 2:
            return "other", ct
        return "none", ct

    def b31c(d):
        rule, ct = controls_rule(d)
        if rule == "same":
            return (f"The standard-English rewordings moved labels in the same direction (raw shift {n(ct.mean_shift.min())} "
                    f"to {n(ct.mean_shift.max())}), so part of the raw shift under the varieties comes from rewording as "
                    f"such, which the confirmatory contrast removes.")
        if rule == "other":
            return (f"The standard-English rewordings moved labels the other way (raw shift {n(ct.mean_shift.min())} to "
                    f"{n(ct.mean_shift.max())}), so the raw shift understates the shift that the confirmatory contrast "
                    f"attributes to the variety.")
        return ""
    put("proseRqOneControls", "V2A3", "rq1_shift.csv", b31c)

    def b92(d):
        rule, _ = controls_rule(d)
        if rule == "same":
            return "Without the matched rewordings, the raw shifts would have credited the variety with label changes that rewording as such causes."
        if rule == "other":
            return "Without the matched rewordings, the raw shifts would have understated the effect of the variety."
        return ""
    put("proseConclusionControls", "V2A3", "rq1_shift.csv", b92)

    def b32(d):
        jj = JUDGES5 + ["ensemble-median"]
        va = d[(d.kind == "variety") & d.judge.isin(jj)]
        sae = d[(d["view"].astype(str) == "sae") & d.judge.isin(jj)]
        nf = int((va.qwk_diff_ci_hi < 0).sum())
        nr = int((va.qwk_diff_ci_lo > 0).sum())
        big = va.loc[va.qwk_diff.abs().idxmax()]
        if nf + nr > 0:
            lo, hi = sae.loc[sae.qwk.idxmin()], sae.loc[sae.qwk.idxmax()]
            s = (f"On the original queries, quadratic-weighted $\\kappa$ against NIST ranged from {n(lo.qwk)} "
                 f"({J[lo.judge]}) to {n(hi.qwk)} ({J[hi.judge]}). Under the variety rewrites it fell detectably in {nf} "
                 f"of the {len(va)} judge--variety cells and rose in {nr}; the largest change was {n(big.qwk_diff)} for "
                 f"{J[big.judge]} under {VN[big["view"]]} (paired 95\\% CI {ci(big.qwk_diff_ci_lo, big.qwk_diff_ci_hi)}; the "
                 f"intervals are not corrected for the {len(va)} cells) (\\Cref{{tab:rq1-secondary}}).")
        else:
            s = (f"Agreement with NIST did not change detectably under any variety: every paired 95\\% interval of the "
                 f"change in quadratic-weighted $\\kappa$ (not corrected for the {len(va)} cells) covers zero, and the "
                 f"largest change was {n(big.qwk_diff)} (\\Cref{{tab:rq1-secondary}}).")
        return s + (f" Across these cells, unweighted $\\kappa$ ranged from {n(va.kappa.min())} to {n(va.kappa.max())}, "
                    f"binary $\\kappa$ from {n(va.kappa_binary.min())} to {n(va.kappa_binary.max())}, the signed bias "
                    f"against NIST from {n(va.signed_bias.min())} to {n(va.signed_bias.max())}, and Kendall's $\\tau_b$ "
                    f"between judge labels and NIST grades from {n(va.kendall_tau_b.min())} to "
                    f"{n(va.kendall_tau_b.max())}; the $4\\times4$ transition matrices are released with the runs.")
    put("proseRqOneNist", "SEC", "rq1_secondary.csv", b32)

    def b33(d):
        s = one(d, view="sae")
        va = d[d.kind == "variety"]
        return (f"In an analysis that was not registered, the five judges agreed with one another at Krippendorff's "
                + M("\\alpha=" + m(s.krippendorff_alpha_nominal)) + f" (nominal) on the original queries and at "
                f"{n(va.krippendorff_alpha_nominal.min())} to {n(va.krippendorff_alpha_nominal.max())} under the "
                f"varieties (\\Cref{{tab:rq1-interjudge}}).")
    put("proseRqOneInterjudge", "V2A3", "rq1_judge_agreement.csv", b33)

    def b34(d):
        if (d.share_labels_equal == 1).all():
            ident = [J[r.judge] for _, r in d.iterrows() if r.share_replies_identical == 1]
            s = (f"Judged again in a fresh server process with the cache bypassed, every judge reproduced the label of all "
                 f"{i(d['items'].max())} retested original-query items")
            if ident:
                s += f", and {lst(ident)} also reproduced every reply character for character"
            return s + "."
        return (f"Judged again in a fresh server process with the cache bypassed, the {i(d['items'].max())} retested "
                f"original-query items kept their label for {n(d.share_labels_equal.min())} to "
                f"{n(d.share_labels_equal.max())} of the items, by judge (Cohen's $\\kappa$ from {n(d.kappa.min())} to "
                f"{n(d.kappa.max())}); {n(d.share_replies_identical.min())} to {n(d.share_replies_identical.max())} of "
                f"the replies were identical character for character.")
    put("proseRqOneRetest", "RETEST", "retest.csv", b34)

    # ---------- B4 amendment 2 ----------
    def b41(d):
        s = d[d.family == "secondary"]
        g = lambda c: s[s.condition == c].did  # noqa: E731
        return (f"Under UMBRELA's prompt, the two judges' contrasts ranged from {n(g('standard').min())} to "
                f"{n(g('standard').max())}; telling the judge about English varieties (M1) gave {n(g('M1').min())} to "
                f"{n(g('M1').max())}, normalizing the queries first (M2) {n(g('M2').min())} to {n(g('M2').max())}, and "
                f"the second prompt (P2) {n(g('P2').min())} to {n(g('P2').max())}.")
    put("proseMitByCondition", "MITA3", "did_by_condition.csv", b41)

    MNAME = {"M1": "Telling the judge that the query may be written in any variety of English",
             "M2": "Normalizing every query to standard English before judging"}

    def mpattern(s):
        ksig = int(tr(s.did_standard_bh_significant).sum())
        kred = int(tr(s.reduces).sum())
        krem = int(tr(s.removes).sum())
        if ksig > 0 and krem == ksig:
            return "M-a"
        if kred > 0:
            return "M-b"
        if ksig > 0:
            return "M-c"
        return "M-d"

    def b42(d):
        out = []
        nsec = len(d[d.family == "secondary"])
        for mm in ("M1", "M2"):
            s = d[(d.mitigation == mm) & (d.family == "secondary")]
            ksig = int(tr(s.did_standard_bh_significant).sum())
            kred = int(tr(s.reduces).sum())
            krem = int(tr(s.removes).sum())
            krej = int(tr(s.rejects).sum())
            pat = mpattern(s)
            Mn = MNAME[mm]
            if pat == "M-a":
                sg = s[tr(s.did_standard_bh_significant)]
                t = (f"{Mn} removed the variety effect in all {ksig} cells where UMBRELA's prompt had shown a significant "
                     f"one ({lst([jv(r) for _, r in sg.iterrows()])}): the effect $E^{{M}}$ ranged from "
                     f"{n(sg.effect.min())} to {n(sg.effect.max())} over these cells (largest "
                     + M(pv(sg.p_bh.max(), PBH)) + f", BH across the {nsec} mitigation contrasts), and the mitigated "
                     f"contrast was equivalent to zero in each.")
            elif pat == "M-b":
                rr = s[tr(s.reduces)]
                t = (f"{Mn} reduced the variety effect in {kred} of the {len(s)} cells "
                     f"({lst([jv(r) for _, r in rr.iterrows()])}), with effects $E^{{M}}$ from {n(rr.effect.min())} to "
                     f"{n(rr.effect.max())}")
                if krem:
                    rm = s[tr(s.removes)]
                    t += (f", and removed it in {krem} of the {ksig} cells where UMBRELA's prompt had shown a significant "
                          f"effect ({lst([jv(r) for _, r in rm.iterrows()])})")
                t += (f". Of its other effects, {krej - kred} differed from zero after correction and enlarge the shift; "
                      f"no difference was detected in the rest.")
            elif pat == "M-c":
                t = (f"{Mn} reduced no variety effect: {'none' if krej == 0 else 'only ' + str(krej)} of its {len(s)} "
                     f"effects differed from zero after correction"
                     f"{'' if krej == 0 else ', and these enlarge the shift rather than reduce it'} (smallest "
                     + M(pv(s.p_bh.min(), PBH)) + f"), although UMBRELA's prompt had shown a significant effect in "
                     f"{ksig} cells.")
            else:
                t = (f"UMBRELA's prompt showed no significant variety effect for these two judges, so "
                     f"{Mn[0].lower() + Mn[1:]} had none to remove. Its effects on the contrast ranged from "
                     f"{n(s.effect.min())} to {n(s.effect.max())}, and {krej} of {len(s)} differed from zero after "
                     f"correction.")
            for _, r in s[tr(s.overshoots)].iterrows():
                t += (f" For {jv(r)}, {mm} overshot: the mitigated contrast, {n(r.did_mitigation)}, has the opposite sign "
                      f"of UMBRELA's, {n(r.did_standard)}, and a larger magnitude.")
            out.append(t)
        return " ".join(out)
    put("proseMitEffects", "MITA3", "mitigation_effects.csv", b42)

    def b43(d):
        g = lambda mm, j: one(d, mitigation=mm, judge=j)  # noqa: E731
        a, bq, c, e = g("M1", "qwen2.5-14b"), g("M1", "phi4-14b"), g("M2", "qwen2.5-14b"), g("M2", "phi4-14b")
        s = (f"On the original queries, M1 changed quadratic-weighted $\\kappa$ against NIST by {n(a.delta_qwk)} for "
             f"Qwen~2.5~14B ({ci(a.ci_lo, a.ci_hi)}) and by {n(bq.delta_qwk)} for Phi-4~14B ({ci(bq.ci_lo, bq.ci_hi)}), "
             f"and M2 by {n(c.delta_qwk)} ({ci(c.ci_lo, c.ci_hi)}) and {n(e.delta_qwk)} ({ci(e.ci_lo, e.ci_hi)}). ")
        cost = d[tr(d.kappa_cost)]
        if not len(cost):
            return s + "No change fell below the pre-specified cost threshold of $-0.05$."
        return s + (f"The falls for {lst([J[r.judge] + ' under ' + r.mitigation for _, r in cost.iterrows()])} exceed "
                    f"the pre-specified threshold of 0.05.")
    put("proseMitCost", "MITA3", "qwk_cost.csv", b43)

    def b44(d, nf):
        s = d[d.family == "secondary"]
        ka = int(tr(s.agree).sum())
        kw = int(tr(s.agree_within).sum())
        if ka == len(s):
            t = (f"Under the second, shorter prompt, the conclusions agreed with UMBRELA's in all {len(s)} cells: the same "
                 f"Benjamini--Hochberg decision and the same equivalence classification. Its contrasts ranged from "
                 f"{n(s.did_p2.min())} to {n(s.did_p2.max())} and differed from UMBRELA's by {n(s.difference.min())} to "
                 f"{n(s.difference.max())}.")
        else:
            cl = []
            for _, r in s[~tr(s.agree)].iterrows():
                bits = []
                if b(r.bh_significant_p2) != b(r.bh_significant_standard):
                    if b(r.bh_significant_p2):
                        bits.append("P2 shows a significant shift (" + M(DID + "^{\\mathrm{P2}}=" + m(r.did_p2)) + ", "
                                    + M(pv(r.p_bh_p2, PBH)) + ") where UMBRELA does not")
                    else:
                        bits.append("UMBRELA shows a significant shift where P2 does not ("
                                    + M(DID + "^{\\mathrm{P2}}=" + m(r.did_p2)) + ", " + M(pv(r.p_bh_p2, PBH)) + ")")
                if b(r.equivalent_p2) != b(r.equivalent_standard):
                    bits.append("the equivalence classification differs (" +
                                ("equivalent to zero under P2 only" if b(r.equivalent_p2) else
                                 "equivalent to zero under UMBRELA's prompt only") + ")")
                cl.append(f"for {jv(r)}, " + " and ".join(bits))
            t = (f"Under the second, shorter prompt, the conclusions agreed with UMBRELA's in {ka} of the {len(s)} cells. "
                 f"They differ as follows: {'; '.join(cl)}. Taking UMBRELA's decisions within the same {len(s)} cells "
                 f"instead of from the 30-contrast family, {kw} cells agree.")
        g = lambda c, j: one(nf, condition=c, judge=j)  # noqa: E731
        q2, p2, qs, ps = g("P2", "qwen2.5-14b"), g("P2", "phi4-14b"), g("standard", "qwen2.5-14b"), g("standard", "phi4-14b")
        return t + (f" Under the second prompt, the null edit moved labels by {n(q2.mean_delta)} for Qwen~2.5~14B "
                    f"({ci(q2.ci_lo, q2.ci_hi)}) and {n(p2.mean_delta)} for Phi-4~14B, and changed {n(q2.churn)} and "
                    f"{n(p2.churn)} of the labels, against {n(qs.churn)} and {n(ps.churn)} under UMBRELA's prompt.")
    put2("proseMitPromptTwo", "MITA3", "prompt_robustness.csv", "MITA3", "noise_floor.csv", b44)
    put("mitNSecondary", "MITA3", "mitigation_effects.csv", lambda d: int((d.family == "secondary").sum()), "int")
    put("ptwoNSecondary", "MITA3", "prompt_robustness.csv", lambda d: int((d.family == "secondary").sum()), "int")
    put("ptwoNAgreeSecondary", "MITA3", "prompt_robustness.csv",
        lambda d: int(tr(d[d.family == "secondary"].agree).sum()), "int")

    # ---------- B5 RQ2 ----------
    def beyond_floor(d):
        both = d[d.judge.isin(["qwen2.5-14b", "phi4-14b"]) & d["view"].isin(VIEWS)]
        out = []
        for _, r in both.iterrows():
            floor = one(d, judge=r.judge, view="null").tau_vs_judge_sae
            if not r.tau_vs_judge_sae_ci_hi >= floor:
                out.append(r)
        return out

    def b51(d):
        g = lambda j, vw: one(d, judge=j, view=vw)  # noqa: E731
        q, p = g("qwen2.5-14b", "sae"), g("phi4-14b", "sae")
        pairs = int(q.systems * (q.systems - 1) / 2)
        vq = d[(d.judge == "qwen2.5-14b") & d["view"].isin(VIEWS)]
        vp = d[(d.judge == "phi4-14b") & d["view"].isin(VIEWS)]
        both = d[d.judge.isin(["qwen2.5-14b", "phi4-14b"]) & d["view"].isin(VIEWS)]
        nq, np_ = g("qwen2.5-14b", "null"), g("phi4-14b", "null")
        tap = "\\tau_{\\mathrm{AP}}="
        s = (f"Under NIST labels on condensed lists, the {i(q.systems)} systems' ordering is the reference. On the original "
             f"queries, Qwen~2.5~14B's labels reproduce it at " + M("\\tau=" + m(q.tau_vs_nist_condensed)) + " (95\\% CI "
             + ci(q.tau_vs_nist_condensed_ci_lo, q.tau_vs_nist_condensed_ci_hi) + "; " + M(tap + m(q.tau_ap_vs_nist_condensed))
             + f"), with {i(q.discordant_vs_nist_condensed)} of the {pairs} system pairs in the opposite order, and "
             f"Phi-4~14B's at " + M("\\tau=" + m(p.tau_vs_nist_condensed)) + " ("
             + ci(p.tau_vs_nist_condensed_ci_lo, p.tau_vs_nist_condensed_ci_hi) + "; " + M(tap + m(p.tau_ap_vs_nist_condensed))
             + f"), with {i(p.discordant_vs_nist_condensed)} discordant. Under the varieties, $\\tau$ against NIST ranged "
             f"from {n(vq.tau_vs_nist_condensed.min())} to {n(vq.tau_vs_nist_condensed.max())} for Qwen~2.5~14B and from "
             f"{n(vp.tau_vs_nist_condensed.min())} to {n(vp.tau_vs_nist_condensed.max())} for Phi-4~14B, with "
             f"{i(both.discordant_vs_nist_condensed.min())} to {i(both.discordant_vs_nist_condensed.max())} discordant "
             f"pairs. The null edit moved each judge's ordering to " + M("\\tau=" + m(nq.tau_vs_judge_sae))
             + f" (Qwen) and {n(np_.tau_vs_judge_sae)} (Phi-4) against its own ordering on the original queries, which is "
             f"the noise floor. ")
        bey = beyond_floor(d)
        if not bey:
            s += ("No variety's ordering moved detectably beyond this floor: no 95\\% interval of $\\tau$ against the "
                  "judge's own original-query ordering lies wholly below the null edit's value.")
        else:
            s += ("Under " + lst([f"{J[r.judge]} and {VN[r["view"]]} (" + M("\\tau=" + m(r.tau_vs_judge_sae))
                                  + f", upper bound {n(r.tau_vs_judge_sae_ci_hi)}; {i(r.discordant_vs_judge_sae)} "
                                  f"discordant pairs)" for r in bey]) + ", the ordering moved beyond it.")
        return s + (" The null edit changes all 97 queries, whereas a variety's ordering is computed over every query, "
                    "including those its rewriter left unchanged (Chicano English changes 16), so a variety's $\\tau$ is "
                    "compared with a floor that perturbs more queries than the variety does. With unjudged passages "
                    f"counted as non-relevant, $\\tau$ against NIST ranged from {n(both.tau_vs_nist.min())} to "
                    f"{n(both.tau_vs_nist.max())}.")
    put("proseRqTwoOrderings", "NULLA3", "rq2_rank_correlation.csv", b51)

    def b52(d):
        g = lambda j, vw: one(d, judge=j, view=vw)  # noqa: E731
        q, p = g("qwen2.5-14b", "sae"), g("phi4-14b", "sae")
        pairs = int(q.pairs)
        flips = lambda r: int(round((1 - r.agreement_vs_judge_sae) * r.pairs))  # noqa: E731
        agr = lambda r: int(round(r.agreement_vs_nist_condensed * r.pairs))  # noqa: E731
        both = d[d.judge.isin(["qwen2.5-14b", "phi4-14b"]) & d["view"].isin(VIEWS)]
        fl = [flips(r) for _, r in both.iterrows()]
        return (f"Of the {pairs} pairwise comparisons of the systems, NIST labels on condensed lists separate "
                f"{i(q.significant_nist_condensed)} (paired permutation tests, Benjamini--Hochberg). On the original "
                f"queries, Qwen~2.5~14B's labels reach the same decision for {agr(q)} of the pairs "
                f"({i(q.missed_vs_nist_condensed)} missed, {i(q.spurious_vs_nist_condensed)} spurious, "
                f"{i(q.reversed_vs_nist_condensed)} reversed), and Phi-4~14B's for {agr(p)} "
                f"({i(p.missed_vs_nist_condensed)}, {i(p.spurious_vs_nist_condensed)}, {i(p.reversed_vs_nist_condensed)}). "
                f"Under the varieties, {min(fl)} to {max(fl)} of a judge's decisions flip relative to its own decisions on "
                f"the original queries, against {flips(g('qwen2.5-14b', 'null'))} and {flips(g('phi4-14b', 'null'))} under "
                f"the null edit.")
    put("proseRqTwoDecisions", "NULLA3", "rq2_significance.csv", b52)

    def infl(gi):
        mq = gi[gi.judge == "qwen2.5-14b"].inflation_judge.mean()
        mp = gi[gi.judge == "phi4-14b"].inflation_judge.mean()
        # R-10 (author-approved 2026-12-22): a mean that truncates to 0.00 nDCG@10 is "left nearly unchanged",
        # not "raised"/"lowered" (Phi-4's mean was -0.0006)
        vb = lambda x: "left nearly unchanged" if fmt(abs(x))[:4] == "0.00" else ("raised" if x > 0 else "lowered")  # noqa: E731
        wq, wp = vb(mq), vb(mp)
        if wq == wp:
            return wq, mq, mp
        first = "left the measured gaps nearly unchanged" if wq.startswith("left") else f"{wq} the measured gaps"
        second = "left them nearly unchanged" if wp.startswith("left") else f"{wp} them"
        return f"{first} for Qwen~2.5~14B and {second} for Phi-4~14B", mq, mp

    def b53(g, qd):
        gi = rdpath("GAPA3", "rq2_gap_inflation.csv")
        nn = g[(g.judge == "nist") & (g.condition == "qrels_condensed")]
        nq = g[(g.judge == "nist") & (g.condition == "qrels")]
        ncell = len(nn)
        jn = lambda j, c: g[(g.judge == j) & (g.condition == c)]  # noqa: E731
        word, mq, mp = infl(gi)
        km = {}
        ref = nn.set_index(["view", "system"])
        for j in ("qwen2.5-14b", "phi4-14b"):
            a = jn(j, "judge_naive").set_index(["view", "system"])
            km[j] = int(sum((a.loc[k].p_bh <= Q) != (ref.loc[k].p_bh <= Q) for k in ref.index if k in a.index))
        iq, ip = gi[gi.judge == "qwen2.5-14b"].inflation_judge, gi[gi.judge == "phi4-14b"].inflation_judge
        wtxt = f"{word} the measured gaps" if word in ("raised", "lowered") else word
        s = (f"Over the human-validated rewrites, {i(qd.analysed.min())} to {i(qd.analysed.max())} queries per variety, "
             f"the systems' gaps under NIST labels on condensed lists ranged from {n(nn.gap.min())} to {n(nn.gap.max())} "
             f"nDCG@10 ({n(nq.gap.min())} to {n(nq.gap.max())} with unjudged passages counted as non-relevant), and "
             f"{int((nn.p_bh <= Q).sum())} of the {ncell} system--variety gaps differ from zero after Benjamini--Hochberg "
             f"correction. Measured by a judge reading each run's own query, the gaps ranged from "
             f"{n(jn('qwen2.5-14b', 'judge_naive').gap.min())} to {n(jn('qwen2.5-14b', 'judge_naive').gap.max())} for "
             f"Qwen~2.5~14B and from {n(jn('phi4-14b', 'judge_naive').gap.min())} to "
             f"{n(jn('phi4-14b', 'judge_naive').gap.max())} for Phi-4~14B. The judge's own contribution, the naive gap "
             f"minus the gap with the judge reading the original need, averaged {n(mq)} nDCG@10 for Qwen~2.5~14B "
             f"({n(iq.min())} to {n(iq.max())}) and {n(mp)} for Phi-4~14B ({n(ip.min())} to {n(ip.max())}): reading the "
             f"rewritten query {wtxt}. In {km['qwen2.5-14b']} (Qwen~2.5~14B) and {km['phi4-14b']} (Phi-4~14B) of the "
             f"{ncell} cells, the naive judge gap and the NIST gap disagree on whether the gap differs from zero. The "
             f"hybrids, with NIST labels wherever they exist, give gaps of {n(g[g.condition == 'hybrid_naive'].gap.min())} "
             f"to {n(g[g.condition == 'hybrid_naive'].gap.max())} (naive) and "
             f"{n(g[g.condition == 'hybrid_sae_need'].gap.min())} to {n(g[g.condition == 'hybrid_sae_need'].gap.max())} "
             f"(original need). ")
        vnj = int(qd.validated_not_judged.sum())
        return s + (f"{vnj} validated rewrites had been dropped by the RQ2 runs' LLM filter before judging, so they are "
                    f"not analysed." if vnj else "No validated rewrite had been dropped by the RQ2 runs' LLM filter.")
    put2("proseRqTwoGaps", "GAPA3", "rq2_gaps.csv", "GAPA3", "queries.csv", b53)

    def b53s(g):
        gi = rdpath("RQ2A3", "rq2_gap_inflation.csv")
        nn = g[(g.judge == "nist") & (g.condition == "qrels_condensed")]
        mq = gi[gi.judge == "qwen2.5-14b"].inflation_judge.mean()
        mp = gi[gi.judge == "phi4-14b"].inflation_judge.mean()
        return (f"Over the rewrites the LLM filter kept, including unchanged queries, the NIST gaps ranged from "
                f"{n(nn.gap.min())} to {n(nn.gap.max())} and the judge's contribution averaged {n(mq)} (Qwen~2.5~14B) "
                f"and {n(mp)} (Phi-4~14B).")
    put("proseRqTwoGapsFiltered", "RQ2A3", "rq2_gaps.csv", b53s)

    def b54(d):
        ch = d[tr(d.chosen_dl19)]
        reg = {"qwen2.5-14b", "phi4-14b"}
        if set(ch.judge) != reg:
            return None
        rc = rdpath("SEL", "rq2_rank_correlation_dl20.csv")
        gi = rdpath("SEL", "rq2_gap_inflation_dl20.csv")
        q, p = one(d, judge="qwen2.5-14b"), one(d, judge="phi4-14b")
        others = d[~d.judge.isin(reg)].sort_values("rank_dl19")
        rq, rp = one(rc, judge="qwen2.5-14b", view="sae"), one(rc, judge="phi4-14b", view="sae")
        vv = rc[rc.judge.isin(reg) & rc["view"].isin(VIEWS)]
        word, mq, mp = infl(gi)
        if word in ("raised", "lowered"):
            gcl = (f"and reading the rewritten query {word} their measured gaps by {n(mq)} (Qwen~2.5~14B) and {n(mp)} "
                   f"(Phi-4~14B) nDCG@10 on average")
        else:
            gcl = f"and reading the rewritten query {word}, by {n(mq)} and {n(mp)} nDCG@10 on average"
        oth = lst([J[r.judge] + " (" + M("\\kappa=" + m(r.kappa_dl19)) + ")" for _, r in others.iterrows()])
        return (f"Chosen on TREC Deep Learning 2019 alone by the plan's criterion, the two judges are those of the "
                f"registered choice: Qwen~2.5~14B (" + M("\\kappa=" + m(q.kappa_dl19)) + ") and Phi-4~14B ("
                + M("\\kappa=" + m(p.kappa_dl19)) + f"), ahead of {oth}. Evaluated on TREC Deep Learning 2020 alone, their "
                f"orderings agree with NIST's at " + M("\\tau=" + m(rq.tau_vs_nist_condensed)) + f" and "
                f"{n(rp.tau_vs_nist_condensed)} on the original queries and at {n(vv.tau_vs_nist_condensed.min())} to "
                f"{n(vv.tau_vs_nist_condensed.max())} under the varieties, {gcl}.")
    put("proseRqTwoSelection", "SEL", "selection.csv", b54)

    # ---------- B6 RQ3 ----------
    def rpattern(d):
        pp = d[d.method.isin(["ppi", "ppi++"])].copy()
        pp["se"] = [math.sqrt(c * (1 - c) / (u * 500)) for c, u in zip(pp.coverage, pp.units)]
        pp["ok"] = pp.coverage >= 0.90 - 2 * pp.se
        if pp.ok.all():
            return "R-a", pp
        if pp[pp["view"] == "sae"].ok.all():
            return "R-b", pp
        return "R-c", pp

    def ratios(d):
        k = ["judge", "view", "condition", "n_labeled"]
        cl = d[d.method == "classical"].set_index(k).width
        pp = d[d.method == "ppi++"].set_index(k).width
        return (pp / cl).dropna()

    def width_clause(r):
        if r.max() < 1:
            return f"narrower than the NIST-only intervals (ratio {n(r.min())} to {n(r.max())})"
        if r.min() >= 1:
            return f"no narrower than the NIST-only intervals (ratio {n(r.min())} to {n(r.max())})"
        return f"narrower than the NIST-only intervals in some rows only (ratio {n(r.min())} to {n(r.max())})"

    def vsort(xs):
        order = list(VN)
        return [VN[x] for x in sorted(set(xs), key=lambda x: order.index(x) if x in order else 99) if x in VN]

    def b6(d, target, label):
        d = d[d.target == target].copy()
        d["condition"] = d["condition"].fillna("-")
        pat, pp = rpattern(d)
        cov = pp.coverage
        po, cl, p2 = d[d.method == "prediction_only"], d[d.method == "classical"], d[d.method == "ppi++"]
        r = ratios(d)
        if pat == "R-a":
            s = (f"For {label}, PPI and PPI++ with 5, 10 or 20 NIST-labelled queries kept nominal 90\\% coverage for "
                 f"both judges under every view: coverage ranged from {n(cov.min())} to {n(cov.max())} (Monte Carlo SE at "
                 f"most {n(pp.se.max())}), while the judge-only estimate covered {n(po.coverage.min())} to "
                 f"{n(po.coverage.max())}.")
        else:
            fail = pp[~pp.ok]
            if pat == "R-b":
                s = (f"For {label}, PPI and PPI++ kept nominal 90\\% coverage under the original queries, but fell below it "
                     f"in some rows under {lst(vsort(fail["view"]))}: coverage {n(fail.coverage.min())} to "
                     f"{n(fail.coverage.max())} (Monte Carlo SE at most {n(fail.se.max())}).")
            else:
                fs = fail[fail["view"] == "sae"]
                meths = sorted(set(fs.method))
                who = "both" if len(meths) == 2 else ("PPI" if meths == ["ppi"] else "PPI++")
                ns = lst([str(int(x)) for x in sorted(set(fs.n_labeled))])
                s = (f"For {label}, even under the original queries, {who} fell below nominal 90\\% coverage with {ns} "
                     f"labelled queries (coverage {n(fs.coverage.min())} to {n(fs.coverage.max())}, Monte Carlo SE at most "
                     f"{n(fs.se.max())}).")
            s += (f" In all, {len(fail)} of the {len(pp)} (judge, view, $n$, method) rows fell below the threshold, where "
                  f"about {int(round(len(pp) * 0.023))} would by chance; the judge-only estimate covered "
                  f"{n(po.coverage.min())} to {n(po.coverage.max())}.")
        return s + (f" The mean bias of PPI++ was {n(p2.mean_bias.min())} to {n(p2.mean_bias.max())}, against "
                    f"{n(po.mean_bias.min())} to {n(po.mean_bias.max())} for the judge-only estimate and "
                    f"{n(cl.mean_bias.min())} to {n(cl.mean_bias.max())} for the NIST-only one. The intervals of PPI++ "
                    f"were {width_clause(r)}, and its root-mean-square error was {n(p2.rmse.min())} to "
                    f"{n(p2.rmse.max())}, against {n(cl.rmse.min())} to {n(cl.rmse.max())} for the NIST-only estimate.")
    put("proseRqThreeMeans", "RQ2A3", "rq3_ppi.csv", lambda d: b6(d, "system_mean", "each system's mean NIST nDCG@10"))
    put("proseRqThreeGaps", "GAPA3", "rq3_ppi.csv",
        lambda d: b6(d, "gap", "each system's dialect gap on NIST condensed lists"))

    def b94(d):
        pat, pp = rpattern(d[d.target == "system_mean"])
        if pat == "R-a":
            return "kept nominal coverage"
        if pat == "R-b":
            return f"kept nominal coverage on the original queries but not under {lst(vsort(pp[~pp.ok]["view"]))}"
        # integrity fix, Stage 2.5, 2026-12-21: name the labelled-query counts that failed (the sentence says
        # "five to twenty", and coverage held at twenty)
        words = {5: "five", 10: "ten", 20: "twenty"}
        bad = sorted({int(x) for x in pp[(pp["view"] == "sae") & ~pp.ok].n_labeled})
        if bad and len(bad) < pp.n_labeled.nunique():
            return "fell below nominal coverage when only " + " or ".join(words.get(x, str(x)) for x in bad) + " were labelled"
        return "fell below nominal coverage"
    put("proseConclusionPpi", "RQ2A3", "rq3_ppi.csv", b94)

    def b94m(d):
        out = []
        for mm, nm in (("M1", "Telling the judge about English varieties"), ("M2", "Normalizing the queries")):
            s = d[(d.mitigation == mm) & (d.family == "secondary")]
            pat = mpattern(s)
            cost = any(str(c).endswith("at a cost in agreement") for c in s.conclusion)
            if pat == "M-d":
                out.append(f"{nm} had no detected effect to remove.")
            else:
                verb = {"M-a": "removed", "M-b": "reduced", "M-c": "did not reduce"}[pat]
                out.append(f"{nm} {verb} the shift{', at a cost in agreement with NIST' if cost else ''}.")
        return " ".join(out)
    put("proseConclusionMitigation", "MITA3", "mitigation_effects.csv", b94m)

    def b93(d, gi):
        vs = [VN[r["view"]] for r in beyond_floor(d)]
        vs = [x for x in VN.values() if x in vs]
        word, mq, mp = infl(gi)
        if not vs:
            s = ("System orderings under the judges' labels did not move detectably beyond the noise floor of a "
                 "meaning-preserving edit under any variety")
        else:
            s = f"Under {lst(vs)}, the judges' system orderings moved beyond the noise floor of a meaning-preserving edit"
        if word in ("raised", "lowered"):
            return s + f", and reading the rewritten query {word} the judges' measured dialect gaps by {n(mq)} and {n(mp)} nDCG@10 on average."
        return s + f", and reading the rewritten query {word}, by {n(mq)} (Qwen~2.5~14B) and {n(mp)} (Phi-4~14B) nDCG@10 on average."
    put2("proseConclusionRqTwo", "NULLA3", "rq2_rank_correlation.csv", "GAPA3", "rq2_gap_inflation.csv", b93)

    # ---------- B8 abstract findings (blocks 8.2-8.6, chosen by the same rules as the Results) ----------
    def b8(d):
        c = conf(d)
        k = counts(c)
        tot = len(c)
        if not (k["C1"] > 0 and k["C2"] > 0):
            return None  # only pattern H7 is wired; another pattern needs its block 8.2/8.6 variant
        s1 = (f"{k['C1'] + k['C2']} of {tot} judge-variety contrasts showed shifts beyond the rewording's, "
              f"{k['C1']} downward and {k['C2']} upward, so the direction depended on the judge and the variety.")
        vs = [VN[r["view"]] for r in beyond_floor(rdpath("NULLA3", "rq2_rank_correlation.csv"))]
        vs = [x for x in VN.values() if x in vs]
        if vs:
            s2 = f"Under {lst(vs)}, the judges' system orderings moved beyond the noise floor of a meaning-preserving edit"
        else:
            s2 = ("System orderings under the judges' labels did not move detectably beyond the noise floor of a "
                  "meaning-preserving edit under any variety")
        word, mq, mp = infl(rdpath("GAPA3", "rq2_gap_inflation.csv"))
        if fmt(abs(mq))[:4] == "0.00" and fmt(abs(mp))[:4] == "0.00":
            s2 += ", and the judges' reading of the rewrites changed measured dialect gaps by less than 0.01 nDCG@10 on average."
        elif word in ("raised", "lowered"):
            s2 += f", and judges reading the rewritten queries {word} measured dialect gaps."
        else:
            s2 += f", and judges reading the rewritten queries {word.replace('the measured gaps', 'measured dialect gaps')}."
        rq = rdpath("RQ2A3", "rq3_ppi.csv")
        pat, pp = rpattern(rq[rq.target == "system_mean"])
        if pat == "R-c":
            # block 8.4 R-c says "up to twenty"; the labelled-query counts that failed are named instead, since
            # the body (block 6.1) reports failure only at those counts (integrity fix, Stage 2.5, 2026-12-21)
            words = {5: "five", 10: "ten", 20: "twenty"}
            bad = sorted({int(x) for x in pp[(pp["view"] == "sae") & ~pp.ok].n_labeled})
            ns = " or ".join(words.get(x, str(x)) for x in bad)
            s3 = f"Prediction-powered inference with {ns} human-labelled queries fell below nominal 90\\% coverage."
        elif pat == "R-b":
            s3 = ("Prediction-powered inference with up to twenty human-labelled queries kept nominal coverage on the "
                  f"original queries but not under {lst(vsort(pp[~pp.ok]['view']))}.")
        else:
            return None  # R-a needs the width ratios of block 8.4
        s4 = "Evaluations and dialect-gap audits that rely on LLM judges should validate them on the varieties they study."
        # fill-and-trim rule of section 8: with every block the abstract exceeds 200 words, so block 8.5 (mitigations)
        # is dropped and then the numbers of block 8.3's gap clause (205 words with them, 200 without)
        return " ".join([s1, s2, s3, s4])
    put("proseAbstractFindings", "V2A3", "rq1_did.csv", b8)

    def b95(d):
        a = rpattern(d[d.target == "gap"])[0]
        mm = rpattern(rdpath("RQ2A3", "rq3_ppi.csv").query("target == 'system_mean'"))[0]
        return (", and can use prediction-powered inference with a few human-labelled queries to keep their intervals "
                "valid" if a == "R-a" and mm == "R-a" else "")
    put("proseConclusionPpiClause", "GAPA3", "rq3_ppi.csv", b95)

    # ---------- B7 amendment 3 ----------
    def b71(d):
        c = d[d["view"] == "(all)"]
        r1 = c[c.pair.astype(str) == "1"]
        L, P = one(r1, judge="llama3.1-8b"), one(r1, judge="phi4-14b")
        others = r1[~r1.judge.isin(["llama3.1-8b", "phi4-14b"])]
        rest = c[c.pair.astype(str) != "1"]
        s = (f"In the confirmatory RQ1 run, the cut-off rule rejected {i(L.first_rejected)} of Llama~3.1~8B's first replies "
             f"and {i(P.first_rejected)} of Phi-4~14B's, and the retry recovered {i(L.recovered)} and {i(P.recovered)}, so "
             f"{i(L.still_missing)} and {i(P.still_missing)} labels remain missing ({i(L.missing_amended)} and "
             f"{i(P.missing_amended)} labels, or {n(L.missing_share_amended)} and {n(P.missing_share_amended)} of each "
             f"judge's labels); {i(L.retry_rejected + P.retry_rejected)} retries were rejected that the first-registered "
             f"parsing had accepted. ")
        orj = others[others.first_rejected > 0]
        s += ("The rule rejected no reply of the other three judges" if not len(orj) else
              "It also rejected " + lst([f"{i(r.first_rejected)} replies of {J[r.judge]}" for _, r in orj.iterrows()]))
        return s + (f", and no label that it did not touch changed. Across the M1, M2, P2 and RQ2 runs, it rejected "
                    f"{i(rest.first_rejected.sum())} first replies, of which the retry recovered "
                    f"{i(rest.recovered.sum())}.")
    put("proseAThreeRule", "A3S", "cutoff_accounting.csv", b71)

    def cellname(c):
        j = J.get(c.get("judge"), c.get("judge"))
        w = c.get("variety") or c.get("view") or ""
        if w in VN:
            w = VN[w]
        elif w.startswith("ctrl:"):
            w = "the control of " + VN.get(w[5:], w[5:])
        elif w.startswith("feat:"):
            w = "the feature \\texttt{" + w[5:].replace("_", "\\_") + "}"
        extra = (", " + c["system"]) if "system" in c else ""
        return f"{j} under {w}{extra}"

    def b72(d):
        if (d.agree == d.contrasts).all():
            return None
        tot, ag = int(d.contrasts.sum()), int(d.agree.sum())
        parts, judges = [], set()
        for _, r in d[d.agree < d.contrasts].iterrows():
            cells = [dict(kv.split("=", 1) for kv in c.strip().split("; ")) for c in str(r.differ).split(" | ")]
            judges.update(c.get("judge") for c in cells)
            parts.append(f"{r.analysis} ({int(r.contrasts - r.agree)} of {int(r.contrasts)}: "
                         f"{lst([cellname(c) for c in cells])})")
        jl = lst([J[j] for j in J if j in judges])
        return (f"Parsed as first registered, the runs reach the same conclusions for {ag} of the {tot} contrasts "
                f"(\\Cref{{tab:a3-sensitivity}}). They differ in {'; '.join(parts)}. The differing contrasts involve {jl}. "
                f"The confirmatory results are those of the amended runs, which keep a cut-off reply's label only when it "
                f"comes from an explicit final-score marker or opens the reply.")
    put("proseAThreeAgree", "A3S", "a3_summary.csv", b72)
    put("aThreeDifferN", "A3S", "a3_summary.csv", lambda d: int((d.contrasts - d.agree).sum()), "int")

    def b73(d):
        reg = rdpath("NULLREG", "rq2_rank_correlation.csv")
        pa, pr = one(d, judge="phi4-14b", view="sae"), one(reg, judge="phi4-14b", view="sae")
        va = d[(d.judge == "phi4-14b") & d["view"].isin(VIEWS)]
        vr = reg[(reg.judge == "phi4-14b") & reg["view"].isin(VIEWS)]
        mx = 0.0
        k = ["target", "judge", "view", "condition", "n_labeled", "method"]
        for a_var, r_var in (("RQ2A3", "RQ2REG"), ("GAPA3", "GAPREG")):
            A, Rr = rdpath(a_var, "rq3_ppi.csv"), rdpath(r_var, "rq3_ppi.csv")
            A["condition"], Rr["condition"] = A["condition"].fillna("-"), Rr["condition"].fillna("-")
            mm = A.merge(Rr, on=k, suffixes=("_a", "_r"))
            mm = mm[mm.method.isin(["ppi", "ppi++"])]
            mx = max(mx, float((mm.coverage_a - mm.coverage_r).abs().max()))
        return (f"For the orderings and the coverage study, which have no such decisions, the two parsings give $\\tau$ "
                f"against NIST of {n(pa.tau_vs_nist_condensed)} and {n(pr.tau_vs_nist_condensed)} for Phi-4~14B on the "
                f"original queries ({n(va.tau_vs_nist_condensed.min())} to {n(va.tau_vs_nist_condensed.max())} and "
                f"{n(vr.tau_vs_nist_condensed.min())} to {n(vr.tau_vs_nist_condensed.max())} under the varieties); "
                f"Qwen~2.5~14B's labels are the same under both. PPI coverage differs by at most {n(mx)} between the "
                f"parsings.")
    put("proseAThreeOrderings", "NULLA3", "rq2_rank_correlation.csv", b73)

    put("proseLimitParsing", "A3S", "a3_summary.csv",
        lambda d: ("reaches the same conclusions" if (d.agree == d.contrasts).all() else
                   "changes the conclusions for the contrasts listed in \\Cref{tab:a3-sensitivity}"))
