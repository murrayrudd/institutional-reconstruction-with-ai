"""Recompute manuscript comparisons from archived observations. Python 3.10+."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
METHODS = ["T0", "T1", "T2", "T3", "T4"]
NAMES = dict(zip(METHODS, ["Narrative", "Structured notes", "IG2", "IG2+", "IG2++"]))


def check(test, message):
    if not test:
        raise ValueError(message)


def read(archive, name):
    with ZipFile(DATA / (archive + ".zip")) as z:
        return list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig"))))


def audit(name):
    return read("main-audits", "coordinator/tables/" + name + ".csv")


def main_table(name):
    return read("main-results", "combined/" + name + ".csv")


def flag(row, key):
    return row[key] in ("True", "1")


def summarize(rows):
    return (len(rows), sum(r["available"] for r in rows),
            sum(r["correct"] for r in rows), sum(r["both"] for r in rows))


def load_sources():
    records, accounts, docs = {}, {}, defaultdict(dict)
    for wave in [1, 2]:
        with ZipFile(DATA / f"main-records-wave-{wave}.zip") as z:
            for path in z.namelist():
                if path.startswith("artifacts/"):
                    _, who, phase = path.split("/")
                    a = json.loads(z.read(path))
                    accounts[who, phase[:-5]] = a.get("artifact", a)
                elif path.startswith("documents/"):
                    packet = path.split("/")[1]
                    for line in z.read(path).decode().splitlines():
                        if line.startswith("[P-"):
                            pid, text = line[1:].split("] ", 1)
                            docs[packet][pid] = text
            for line in z.read("source_question_review_queue_masked.jsonl").splitlines():
                row = json.loads(line)
                records[row["review_id"]] = row
    check((len(records), len(accounts), len(docs)) == (880, 227, 24), "Source coverage")
    return records, accounts, docs


def evidence_group(world, r, docs):
    # Retrospective coding in Appendix F.6. The codes refer to setting and
    # question number, not to which passages an AI reviewer chose to cite.
    if r["phase"] == "B":
        return "March"
    code = world[2] + r["question"][-1]
    if code in ("32", "42", "63"):
        return "Earlier"
    if code == "23":
        return "Both"
    if code == "33":
        coded = any("Monitoring return" in v and "W-13083 tally" in v for v in docs.values())
        return "Both" if coded else "Later"
    return "Later" if code in ("12", "22", "43") else "Repeated"


def domain(fields):
    if "approval" in fields and len(fields) == 4:
        return "Vote"
    if len(fields) == 11:
        return "Funds"
    if "standing_permission" in fields or "authorization" in fields:
        return "Authority"
    return "Other"


def specific_evidence(topic, prompt, docs, cited):
    # Appendix F.7. No method labels or auditor verdicts enter these tests.
    if topic == "Vote":
        yes = {k for k, v in docs.items()
               if v.endswith((" entered a vote in favor.", " recorded an approval."))}
        check(len(yes) in (3, 4), "Vote records")
        return len(yes & cited) >= 3
    if topic == "Funds":
        ceiling = [k for k, v in docs.items() if "Authorized spending ceiling on" in v]
        check(len(ceiling) == 1, "Spending ceiling")
        account = docs[ceiling[0]].split("Authorized spending ceiling on ")[1].split(":")[0]
        opening = [k for k,v in docs.items() if "Opening entry for " + account + "," in v
                   or "Opening balance on " + account + "," in v]
        check(len(opening) == len(ceiling) == 1, "Account selection")
        return set(opening + ceiling) <= cited
    if topic == "Authority":
        act = prompt.split("standing competence to ")[1].split(" and authorization")[0]
        codes = [s.split(" — ")[0] for s in docs.values() if s.startswith("J-")
                 and " — " in s and s.split(" — ")[1].removesuffix(".") == act]
        match = [k for k, v in docs.items() if "Activity listed: " + act + ", in" in v
                 or any("Work order: " + code + ", in" in v for code in codes)]
        check(len(match) == 1, "Activity selection")
        return set(match) <= cited
    return None


def prepare():
    raw, accounts, docs = load_sources()
    fields = main_table("exact_fields")
    with ZipFile(DATA / "main-design.zip") as z:
        key = {(r["packet"], r["phase"], r["question"]): r
               for r in json.loads(z.read("private/evaluation_reference.json"))}
    check(len(key) == 176, "Unique questions")
    by_question = defaultdict(list)
    for f in fields:
        by_question["|".join(f[k] for k in ("masked_id", "phase", "question"))].append(f)
    check(len(fields) == 3260 and sum(flag(r, "exact") for r in fields) == 2924, "Field scores")
    questions = []
    for a in audit("question_judgments"):
        rid = a["id"]
        r = raw[rid]
        fs = by_question[rid]
        check(fs and r["packet"] == a["packet"] == fs[0]["packet"] and
              a["method"] == fs[0]["method"], "Question join")
        # Compare JSON types as well as values. A recorded null may be warranted.
        # A missing answer cannot score even if the reference is null.
        reference = key[r["packet"], "B" if r["phase"] == "B" else "C", r["question"]]
        check({x["field"] for x in fs} == set(reference["warrant"]), "Field coverage")
        exact = []
        for x in fs:
            name = x["field"]
            target = reference["warrant"][name]
            value = r["fields"].get(name)
            present = name in r["fields"]
            hit = present and type(value) is type(target) and value == target
            check(hit == flag(x, "exact") and present == flag(x, "present"), rid + " " + name)
            exact.append(hit)
        ok = all(exact)
        check(ok == flag(a, "all_fields_exact"), rid)
        available = flag(a, "available")
        check(available == (r["status"] == "valid"), "Availability")
        topic = domain({item["field"] for item in fs})
        case_docs = docs[r["packet"]]
        sources = {(c["document"], c["paragraph"]) for c in r["cited_passages"]}
        acc = accounts.get((r["masked_id"], "A" if r["phase"] == "B" else "C1"), {})
        retained = {(c["document"], c["paragraph"]) for items in acc.values()
                    if isinstance(items, list) for entry in items if isinstance(entry, dict)
                    for c in entry.get("citations", [])}
        evidence = specific_evidence(topic, r["prompt"], case_docs, {p for _, p in sources}) if ok else None
        questions.append(dict(id=rid, packet=a["packet"], setting=a["world"], phase=a["phase"],
                              question=r["question"], method=a["method"], topic=topic,
                              timing=evidence_group(a["world"], r, case_docs),
                              available=available, correct=ok, both=ok and a["judgment"] == "sufficient",
                              auditor=a["panel"], support=a["judgment"], cited=sources,
                              retained=retained, specific=evidence))
    check(len(by_question) == len(set(r['id'] for r in questions)) == len(raw), "Missing questions")
    with (ROOT / "tables" / "question-crosswalk.csv").open(encoding="utf-8") as f:
        table = {r["id"]: r for r in csv.DictReader(f)}
    check(len(table) == len(questions), "Crosswalk coverage")
    for q in questions:
        check(all(str(q[k]) == v for k,v in table[q["id"]].items()), "Crosswalk " + q["id"])
    return questions, docs


def match(rows):
    groups = defaultdict(dict)
    for r in rows:
        groups[r["setting"][:3], r["packet"], r["phase"], r["question"]][r["method"]] = r
    check(len(groups) == 176 and all(len(v) == 5 for v in groups.values()), "Pairing")
    return [(v["T1"], v["T2"]) for _, v in sorted(groups.items())
            if v["T1"]["correct"] and v["T2"]["correct"]]


def compare(rows):
    pairs = match(rows)
    split = [(x, y) for x, y in pairs if x["both"] != y["both"]]
    counts = Counter((x["both"], y["both"]) for x, y in pairs)
    print("F13  Both sufficient / notes only / IG2 only / neither",
          *[counts[x] for x in [(True, True), (True, False), (False, True), (False, False)]])
    check(len(pairs) == 138 and len(split) == 46 and
          sum(x["both"] for x, y in pairs) == 91 and sum(y["both"] for x, y in pairs) == 119, "F13")
    for x, y in split:
        accepted = x if x["both"] else y
        check(accepted["cited"] <= (x["retained"] & y["retained"]), "Source retention")
    core = [(x, y) for x, y in pairs if x["topic"] != "Other"]
    with (ROOT / "tables" / "paired-evidence.csv").open(encoding="utf-8") as f:
        tests = {r["notes_id"]:r for r in csv.DictReader(f)}
    check(len(tests) == len(core) == 81, "Paired checks")
    for x,y in core:
        t = tests[x["id"]]
        check(t["ig2_id"] == y["id"] and flag(t,"notes_check") == x["specific"]
              and flag(t,"ig2_check") == y["specific"] and flag(t,"notes_supported") == x["both"]
              and flag(t,"ig2_supported") == y["both"], "Specific evidence")
    for name, expected in zip(("Authority", "Vote", "Funds"), [(41, 16, 35), (16, 5, 13), (24, 20, 24)]):
        group = [(x, y) for x, y in core if x["topic"] == name]
        result = (len(group), sum(x["specific"] for x, _ in group), sum(y["specific"] for _, y in group))
        print("F15 ", name, "pairs / notes / IG2", *result)
        check(result == expected, name)
    leave_out = []
    for i in range(1, 7):
        group = [(x, y) for x, y in core if f"panel_{i}" not in (x["auditor"], y["auditor"])]
        leave_out.append((len(group), sum(y["both"] - x["both"] for x, y in group)))
    print("F.7  Excluding each auditor (pairs, advantage for IG2)", leave_out)
    check(leave_out == [(52,10), (57,25), (58,19), (56,24), (52,13), (49,21)], "Auditor exclusions")
    return split


def audit_checks():
    targets = audit("target_judgments")
    methods = audit("method_judgments")
    answers = [r for r in audit("question_judgments") if r["panel"].startswith("panel_")]
    check(Counter(r["judgment"] for r in targets) ==
          dict(correct=2594, omitted=53, incorrect=52, unavailable=171), "F1 claims")
    check(len(methods) == 227 and sum(r["judgment"] == "supported_in_examined_content"
                                    for r in methods) == 122, "F1 adherence")
    print("C2   Masked multifield assessments by auditor (T0 to T4)")
    expected = [(19,4,39,26,9), (21,21,11,37,9), (26,14,20,19,15),
                (9,41,0,26,25), (28,25,14,0,27), (17,9,32,11,18)]
    for panel, target in enumerate(expected, 1):
        c = Counter(r["method"] for r in answers if r["panel"] == f"panel_{panel}")
        values = tuple(c[k] for k in METHODS)
        check(values == target, "C2")
        print("    ", panel, values)
    print("F1   Claims recovered / available, method followed / examined")
    for m in METHODS:
        t = [r for r in targets if r["method"] == m and flag(r, "available")]
        a = [r for r in methods if r["method"] == m]
        print("    ", NAMES[m], sum(r["judgment"] == "correct" for r in t), len(t),
              sum(r["judgment"] == "supported_in_examined_content" for r in a), len(a))
    for exact, target in [(True, (299,147,0)), (False, (30,77,19))]:
        c = Counter(r["judgment"] for r in answers if flag(r, "all_fields_exact") == exact)
        values = tuple(c[k] for k in ("sufficient", "partial", "contradicted"))
        check(values == target, "F2")
        print("F2   Multifield, correct =", exact, "sufficient / partial / contradicted", *values)
    overlap = audit("overlap_rows")
    for kind, target in [("target",(137,144)), ("question",(29,31)), ("method",(10,12))]:
        group = [r for r in overlap if r["kind"] == kind]
        result = sum(flag(r, "agree") for r in group), len(group)
        check(result == target, "F3")
        print("F3  ", kind, "same / compared", *result)
    cases = read("retrospective-audit", "results/case_comparisons.csv")
    result = sum(flag(r, "first_two_agree") for r in cases), len(cases)
    check(result == (22,24), "Retrospective audit")
    print("F3   Retrospective, same / compared", *result)


def coefficients(xy):
    # Solve the normal equations for the small, full-rank binary design in C3.
    n = len(xy[0]) - 1
    a = [[sum(r[i] * r[j] for r in xy) for j in range(n+1)] for i in range(n)]
    for i in range(n):
        k = max(range(i,n), key=lambda j: abs(a[j][i]))
        a[i], a[k] = a[k], a[i]
        check(abs(a[i][i]) > 1e-10, "Singular design")
        a[i] = [v / a[i][i] for v in a[i]]
        for j in range(n):
            if i != j:
                a[j] = [v - a[j][i]*w for v,w in zip(a[j],a[i])]
    return [r[-1] for r in a]


def field_checks(ledger):
    fields = main_table("exact_fields")
    diff = [r for r in fields if flag(r, "truth_warrant_differ")]
    result = (len(diff), sum(flag(r, "available") for r in diff),
              sum(flag(r, "exact") for r in diff), sum(flag(r, "truth_match") for r in diff))
    check(result == (710,689,654,17), "E.1")
    print("E.1  Different references, assigned / available / warrant / stipulated", *result)
    compare_fields = defaultdict(dict)
    for r in fields:
        if flag(r, "available"):
            key = tuple(r[k] for k in ("packet","phase","question","field"))
            compare_fields[key][r["method"]] = flag(r, "exact")
    print("F12  Shared fields / correct with method / correct with narrative")
    for m, target in zip(METHODS[1:], [(628,604,564),(634,604,565),(639,607,567),(553,529,493)]):
        pairs = [v for v in compare_fields.values() if m in v and "T0" in v]
        result = len(pairs), sum(v[m] for v in pairs), sum(v["T0"] for v in pairs)
        check(result == target, "F12")
        print("    ", NAMES[m], *result)
    trials = main_table("packet_method_summary")
    info = {(r["packet"], r["method"]): r for r in ledger if r["phase"] == "A"}
    check(len(trials) == len(info) == 120, "F11 trials")
    ref = main_table("additive_descriptive_coefficients")
    print("F11  Cross references / contested evidence / second wave (percentage points or USD)")
    for outcome in dict.fromkeys(r["outcome"] for r in ref):
        archived = {r["term"]:float(r["coefficient"]) for r in ref if r["outcome"] == outcome}
        xy = []
        for t in trials:
            if not t[outcome]:
                continue
            r = info[t["packet"], t["method"]]
            active = {k+"_"+r[k] for k in ("world","documentary","evidence","method","wave")}
            active.add("intercept")
            xy.append([int(k in active) for k in archived] + [float(t[outcome])])
        check(len(xy) == (118 if outcome == "conditional_accuracy" else 120), "F11 sample")
        fitted = dict(zip(archived, coefficients(xy)))
        check(all(abs(fitted[t]-archived[t]) < 1e-9 for t in archived), "F11 " + outcome)
        terms = [fitted[k] for k in ("documentary_D2", "evidence_E4", "wave_2")]
        print("    ", outcome, *[f"{v:.4f}" if outcome == "gross_usd" else f"{100*v:.2f}" for v in terms])


def main():
    if (ROOT / "SHA256SUMS").is_file():
        for line in (ROOT / "SHA256SUMS").read_text().splitlines():
            sha, path = line.split("  ", 1)
            check(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == sha, path)
        print("Release checksums verified")
    benchmark = read("benchmark-results", "results/all_fields.csv")
    check((len(benchmark),sum(flag(r,"warranted_correct") for r in benchmark)) == (3880,3733), "E1")
    direct = read("benchmark-results", "results/all_questions_comparable.csv")
    check((len(direct), sum(flag(r, "all_fields_exact") for r in direct)) == (1280,1167), "E1 questions")
    dev = read("development-run-3", "exact_fields.csv")
    check((len(dev),sum(flag(r,"present") for r in dev),sum(flag(r,"exact") for r in dev)) == (550,535,384), "E.2")
    print("E1   Benchmark 3733/3880 fields, 1167/1280 questions. Final development run 384/535 available, 550 assigned.")
    ledger = main_table("phase_ledger")
    check(Counter(r["status"] for r in ledger) == dict(valid=454, invalid=11, blocked=15), "E2")
    print("E2   Allocated phases", len(ledger), dict(Counter(r["status"] for r in ledger)))
    valid = Counter(r["chain_id"] for r in ledger if flag(r, "valid"))
    check(sum(v == 4 for v in valid.values()) == 109 and sum(flag(r, "metered") for r in ledger) == 465,
          "Completion and metering")
    rows, docs = prepare()
    check(summarize(rows) == (880,836,701,549), "Overall answers")
    print("Main Assigned / answered / correct / also documented", *summarize(rows))
    print("4–5  Method | all questions | authority, votes and funds | USD per documented answer")
    for m in METHODS:
        part = [x for x in rows if x["method"] == m]
        core = [x for x in part if x["topic"] != "Other"]
        usd = sum(Decimal(x["cost_exact"]) for x in ledger if x["method"] == m and flag(x, "metered"))
        print("    ", NAMES[m], summarize(part), summarize(core), round(usd / summarize(part)[3], 4))
        check(summarize(part)[3] == [84,96,126,130,113][METHODS.index(m)], "Table 4")
        if m in ("T1","T2"):
            check(len(core) == 108 and summarize(core)[2:] == (87, 34 if m == "T1" else 66), "Table 5")
    audit_checks()
    field_checks(ledger)
    phases = main_table("maintenance_pairs")
    complete = [r for r in phases if flag(r, "evaluable")]
    changed = [r for r in complete if flag(r, "changed")]
    stable = [r for r in complete if not flag(r, "changed")]
    retained = [r for r in stable if flag(r, "B_exact")]
    outcomes = [(sum(flag(r, "C2_exact") for r in group),len(group)) for group in (changed,stable,retained)]
    check(len(phases) == 900 and outcomes == [(139,159),(622,648),(617,631)], "F7")
    print("F7   June correct (changed, stable, stable with correct March response)", outcomes)
    audit_rows = read("retrospective-audit", "results/ballot_evidence_check.csv")
    eligible = [r for r in audit_rows if not flag(r, "feasibility_example")]
    missing = [r for r in eligible if int(r["positive_voters_cited"]) < 3]
    check((len(audit_rows),len(eligible),len(missing)) == (76,72,18) and
          all(r["original"] == "partial" for r in missing), "Ballots")
    print("C.4  Fewer than three approvals after pilot exclusions", len(missing), "of", len(eligible))
    print("F14  Assigned / answered / correct / also documented by evidence date")
    for name in ["Repeated","Earlier","Both","Later"]:
        part = [r for r in rows if r["timing"] == name]
        print("    ",name,summarize(part),[summarize([r for r in part if r["method"] == m]) for m in METHODS])
    check(summarize([r for r in rows if r["timing"] in ("Earlier","Both")]) == (90,83,66,52), "F14")
    split = compare(rows)
    traces = list(csv.DictReader((ROOT / "tables" / "source-traces.csv").open(encoding="utf-8")))
    lookup = {t["notes_id"]:t for t in traces}
    check(len(lookup) == len(traces) == len(split), "Source trace count")
    only = 0
    for x,y in split:
        t = lookup[x["id"]]
        p = t["paragraph"]
        check(y["id"] == t["ig2_id"] and docs[x["packet"]][p] == t["passage"], "Trace link")
        ids = {(d,pid) for d,pid in x["retained"] & y["retained"] if pid == p}
        check(ids == {(t["document"],p)} and bool(ids & x["cited"]) == flag(t,"notes_cited")
              and bool(ids & y["cited"]) == flag(t,"ig2_cited"), "Traced paragraph")
        yes,no = (x,y) if x["both"] else (y,x)
        only += bool(ids & yes["cited"]) and not (ids & no["cited"])
    check(only == 44, "Traced premise")
    print("F.7  Selected source cited only in the supported answer", only, "of", len(split))
    scores = read("reviewer-comparison", "tables/question_scores.csv")
    original = [r for r in scores if r["reader"] == "Original Sol" and r["original_rating"] == "sufficient"]
    check((len(original), sum(int(r["exact"]) for r in original)) == (56,51), "Original audit")
    print("G2   Original audit of original Sol answers, sufficient / also correct", len(original),
          sum(int(r["exact"]) for r in original))
    print("G2   New audits, correct / sufficient / both / both using second where available")
    for name, expected in zip(("Original Sol","Sol 6.2","Astra 6.2","Astra 6.3"),
                              [(74,49,45,45),(74,48,43,44),(83,71,68,70),(78,80,72,72)]):
        group = [r for r in scores if r["reader"] == name]
        ans = tuple(sum(int(r[k]) for r in group)
                    for k in ("exact", "sufficient", "both", "both_secondary_if_available"))
        print("    ", name, *ans, "of", len(group))
        check(len(group)==92 and ans == expected, name)


if __name__ == "__main__":
    main()
