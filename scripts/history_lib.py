"""Shared logic for the religions history generator.

Standard library only. Works with Python 3.8+ and Git 2.28+.
Generated history lives only in branches under refs/heads/history/.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "history.json"
PREVIEW_DATA = ROOT / "preview" / "history-data.js"
BRANCH_PREFIX = "history/"
REF_PREFIX = "refs/heads/" + BRANCH_PREFIX
MANIFEST_NAME = "religions-history-manifest.json"

# Fixed identity and timestamp so that regeneration produces identical commit hashes.
GEN_NAME = "Religions History Generator"
GEN_EMAIL = "generator@religions.invalid"
GEN_EPOCH = 946684800  # 2000-01-01T00:00:00 UTC

PRECISIONS = {"exact", "approximate", "range", "disputed", "speculative"}


class HistoryError(Exception):
    pass


def git(args, cwd=ROOT, input_bytes=None, env=None, check=True):
    full_env = os.environ.copy()
    if env:
        full_env.update(env)
    proc = subprocess.run(
        ["git"] + list(args),
        cwd=str(cwd),
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=full_env,
    )
    if check and proc.returncode != 0:
        raise HistoryError(
            "git %s failed:\n%s" % (" ".join(args), proc.stderr.decode("utf-8", "replace").strip())
        )
    return proc


def git_text(args, **kw):
    return git(args, **kw).stdout.decode("utf-8", "replace").strip()


def load_data(path=DATA_FILE):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def git_dir(cwd=ROOT):
    return Path(git_text(["rev-parse", "--absolute-git-dir"], cwd=cwd))


def manifest_path(cwd=ROOT):
    return git_dir(cwd) / MANIFEST_NAME


def read_manifest(cwd=ROOT):
    path = manifest_path(cwd)
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def list_history_refs(cwd=ROOT):
    out = git_text(["for-each-ref", "--format=%(refname) %(objectname)", REF_PREFIX], cwd=cwd)
    refs = {}
    for line in out.splitlines():
        if line.strip():
            name, sha = line.split()
            refs[name] = sha
    return refs


# ---------------------------------------------------------------- validation

def validate(data):
    """Return (errors, warnings)."""
    errors = []
    warnings = []

    traditions = data.get("traditions", [])
    events = data.get("events", [])
    influences = data.get("influences", [])

    t_by_id = {}
    branches = set()
    for t in traditions:
        tid = t.get("id")
        if not tid:
            errors.append("A tradition has no id.")
            continue
        if tid in t_by_id:
            errors.append("Duplicate tradition id: %s" % tid)
        t_by_id[tid] = t
        branch = t.get("branch", "")
        if not branch.startswith(BRANCH_PREFIX) or branch == BRANCH_PREFIX:
            errors.append("Tradition %s: branch must start with '%s'." % (tid, BRANCH_PREFIX))
        if branch in branches:
            errors.append("Duplicate branch name: %s" % branch)
        branches.add(branch)
        for field in ("name", "region", "summary"):
            if not t.get(field):
                errors.append("Tradition %s: missing %s." % (tid, field))

    root = data.get("rootTradition")
    if root not in t_by_id:
        errors.append("rootTradition '%s' is not a known tradition." % root)

    e_by_id = {}
    for e in events:
        eid = e.get("id")
        if not eid:
            errors.append("An event has no id.")
            continue
        if eid in e_by_id:
            errors.append("Duplicate event id: %s" % eid)
        e_by_id[eid] = e

    used_traditions = set()
    for e in events:
        eid = e.get("id")
        if e.get("tradition") not in t_by_id:
            errors.append("Event %s: unknown tradition '%s'." % (eid, e.get("tradition")))
        else:
            used_traditions.add(e["tradition"])
        for field in ("title", "description"):
            if not e.get(field):
                errors.append("Event %s: missing %s." % (eid, field))
        date = e.get("date") or {}
        if not date.get("display"):
            errors.append("Event %s: missing date.display." % eid)
        start, end = date.get("start"), date.get("end")
        if not isinstance(start, int) or not isinstance(end, int):
            errors.append("Event %s: date.start and date.end must be integers (BCE as negative years)." % eid)
        elif start == 0 or end == 0:
            errors.append("Event %s: there is no year 0; use -1 for 1 BCE and 1 for 1 CE." % eid)
        elif start > end:
            errors.append("Event %s: date.start is later than date.end." % eid)
        if date.get("precision") not in PRECISIONS:
            errors.append("Event %s: date.precision must be one of %s." % (eid, ", ".join(sorted(PRECISIONS))))
        srcs = e.get("sources") or []
        if not srcs:
            errors.append("Event %s: at least one source is required." % eid)
        for s in srcs:
            if not str(s.get("url", "")).startswith("http"):
                errors.append("Event %s: source without a URL." % eid)
        if e.get("disputed") and not e.get("disputeNote"):
            warnings.append("Event %s is marked disputed but has no disputeNote." % eid)
        parents = e.get("parents")
        if not isinstance(parents, list):
            errors.append("Event %s: parents must be a list." % eid)
            continue
        if len(set(parents)) != len(parents):
            errors.append("Event %s: duplicate parent." % eid)
        for p in parents:
            if p not in e_by_id:
                errors.append("Event %s: missing parent event '%s'." % (eid, p))
            if p == eid:
                errors.append("Event %s: is its own parent." % eid)

    for tid in t_by_id:
        if tid not in used_traditions:
            errors.append("Tradition %s has no events." % tid)

    # Roots: events without parents.
    roots = [e["id"] for e in events if isinstance(e.get("parents"), list) and not e["parents"]]
    if len(roots) != 1:
        errors.append("Expected exactly one root event without parents, found %d: %s" % (len(roots), ", ".join(roots)))
    elif e_by_id[roots[0]].get("tradition") != root:
        errors.append("The root event %s is not on the root tradition '%s'." % (roots[0], root))

    # Cycles among parent links (only if all references exist).
    if not any("missing parent" in m for m in errors):
        state = {}

        def visit(eid, stack):
            state[eid] = 1
            for p in e_by_id[eid].get("parents", []):
                if state.get(p) == 1:
                    errors.append("Cycle detected: %s -> %s" % (" -> ".join(stack + [eid]), p))
                elif not state.get(p):
                    visit(p, stack + [eid])
            state[eid] = 2

        for eid in e_by_id:
            if not state.get(eid):
                visit(eid, [])

        # Connectivity: every event must descend from the root.
        if len(roots) == 1:
            children = {eid: [] for eid in e_by_id}
            for e in events:
                for p in e.get("parents", []):
                    children[p].append(e["id"])
            seen = set()
            todo = [roots[0]]
            while todo:
                cur = todo.pop()
                if cur in seen:
                    continue
                seen.add(cur)
                todo.extend(children[cur])
            for eid in e_by_id:
                if eid not in seen:
                    errors.append("Event %s is not connected to the root." % eid)

    # Chronological consistency and branch structure.
    for e in events:
        eid = e.get("id")
        date = e.get("date") or {}
        if not isinstance(date.get("end"), int):
            continue
        parents = e.get("parents") or []
        for p in parents:
            pe = e_by_id.get(p)
            if not pe or not isinstance((pe.get("date") or {}).get("start"), int):
                continue
            pstart = pe["date"]["start"]
            if date["end"] < pstart:
                errors.append(
                    "Event %s (%s) ends before its parent %s (%s) begins."
                    % (eid, date.get("display"), p, pe["date"].get("display"))
                )
            elif date["start"] < pstart:
                warnings.append(
                    "Event %s (%s) may start before its parent %s (%s); ranges overlap."
                    % (eid, date.get("display"), p, pe["date"].get("display"))
                )
        if len(parents) == 1:
            pe = e_by_id.get(parents[0])
            if pe and pe.get("tradition") != e.get("tradition"):
                # A split: allowed only if this is the first event of its tradition,
                # or if the parent tradition differs. Checked below.
                pass
        if len(parents) > 1 and not e.get("merge"):
            warnings.append("Event %s has several parents but is not marked merge." % eid)

    # Each tradition: its events form a single line; the first event either is the root
    # or starts from another tradition (split) or several traditions (merge).
    first_events = {}
    for e in events:
        tid = e.get("tradition")
        same = [p for p in e.get("parents", []) if p in e_by_id and e_by_id[p].get("tradition") == tid]
        if not same and tid in t_by_id:
            first_events.setdefault(tid, []).append(e["id"])
        # continuation must have exactly one same-tradition parent
        if len(same) > 1:
            errors.append("Event %s has several parents on its own tradition." % e.get("id"))
    for tid in t_by_id:
        starts = first_events.get(tid, [])
        if tid in used_traditions and len(starts) != 1:
            errors.append("Tradition %s should have exactly one starting event, found %d." % (tid, len(starts)))
    for tid, starts in first_events.items():
        for sid in starts:
            e = e_by_id[sid]
            if tid == root:
                if e.get("parents"):
                    errors.append("Root tradition event %s must not have parents." % sid)
            elif not e.get("parents"):
                errors.append("Tradition %s starts with %s, which has no parent." % (tid, sid))

    # A non-first event on a tradition must continue from its own tradition.
    for e in events:
        tid = e.get("tradition")
        parents = e.get("parents") or []
        if not parents:
            continue
        same = [p for p in parents if p in e_by_id and e_by_id[p].get("tradition") == tid]
        if not same and e["id"] not in first_events.get(tid, []):
            errors.append("Event %s does not continue its tradition." % e["id"])
        if same and len(parents) > 1:
            # merge into an existing branch is allowed
            pass

    # Each event on a tradition should have at most one child on the same tradition,
    # otherwise the branch forks inside one tradition.
    same_children = {}
    for e in events:
        for p in e.get("parents", []):
            if p in e_by_id and e_by_id[p].get("tradition") == e.get("tradition"):
                same_children.setdefault(p, []).append(e["id"])
    for p, kids in same_children.items():
        if len(kids) > 1:
            errors.append("Event %s has several continuations on the same tradition: %s" % (p, ", ".join(kids)))

    known_external_ok = True
    for inf in influences:
        for side in ("from", "to"):
            ref = inf.get(side)
            if ref not in t_by_id and not (side == "from" and inf.get("external")):
                errors.append("Influence %s -> %s: unknown tradition '%s'." % (inf.get("from"), inf.get("to"), ref))
        if not inf.get("note"):
            warnings.append("Influence %s -> %s has no note." % (inf.get("from"), inf.get("to")))
        if not inf.get("sources"):
            errors.append("Influence %s -> %s has no sources." % (inf.get("from"), inf.get("to")))

    return errors, warnings


# ---------------------------------------------------------------- ordering

def chronological_order(data):
    """Topological order that is also chronological: earliest ready event first."""
    events = {e["id"]: e for e in data["events"]}
    remaining_parents = {eid: set(e.get("parents", [])) for eid, e in events.items()}
    children = {eid: [] for eid in events}
    for eid, e in events.items():
        for p in e.get("parents", []):
            children[p].append(eid)
    ready = [eid for eid, ps in remaining_parents.items() if not ps]
    order = []

    def key(eid):
        d = events[eid]["date"]
        return (d["start"], d["end"], eid)

    while ready:
        ready.sort(key=key)
        cur = ready.pop(0)
        order.append(cur)
        for c in children[cur]:
            remaining_parents[c].discard(cur)
            if not remaining_parents[c]:
                ready.append(c)
    if len(order) != len(events):
        raise HistoryError("Cannot order events: cycle or missing parent.")
    return order


# ---------------------------------------------------------------- generation

def commit_message(event, tradition):
    date = event["date"]
    lines = [
        "[%s] %s" % (date["display"], event["title"]),
        "",
        "Historical date: %s" % date["display"],
        "Date precision: %s" % date["precision"],
        "Event: %s" % event["id"],
        "Tradition: %s" % tradition["name"],
        "Branch: %s" % tradition["branch"],
        "Region: %s" % tradition["region"],
        "",
        event["description"],
    ]
    if event.get("disputed"):
        lines += ["", "Disputed: %s" % event.get("disputeNote", "yes")]
    if event.get("simplified"):
        lines += ["", "Simplified: %s" % event["simplified"]]
    if len(event.get("parents", [])) > 1:
        lines += ["", "Merge: formed from several traditions (parents: %s)." % ", ".join(event["parents"])]
    lines += ["", "Sources:"]
    for s in event.get("sources", []):
        lines.append("- %s: %s" % (s.get("title", ""), s.get("url", "")))
    lines.append("")
    lines.append("Note: Git commit timestamps are fixed generator dates. The historical date is the one above.")
    return "\n".join(lines) + "\n"


def _write_commit(event, tradition, parent_shas, index_file, cwd, sequence=0):
    payload = {
        "id": event["id"],
        "tradition": event["tradition"],
        "traditionName": tradition["name"],
        "title": event["title"],
        "date": event["date"],
        "description": event["description"],
        "disputed": bool(event.get("disputed")),
        "sources": event.get("sources", []),
    }
    if event.get("disputeNote"):
        payload["disputeNote"] = event["disputeNote"]
    if event.get("simplified"):
        payload["simplified"] = event["simplified"]
    blob = (json.dumps(payload, indent=2, ensure_ascii=True, sort_keys=True) + "\n").encode("utf-8")
    blob_sha = git(["hash-object", "-w", "--stdin"], cwd=cwd, input_bytes=blob).stdout.decode().strip()

    env = {"GIT_INDEX_FILE": str(index_file)}
    git(["read-tree", "--empty"], cwd=cwd, env=env)
    git(["update-index", "--add", "--cacheinfo", "100644,%s,event.json" % blob_sha], cwd=cwd, env=env)
    tree = git_text(["write-tree"], cwd=cwd, env=env)

    args = ["commit-tree", tree]
    for p in parent_shas:
        args += ["-p", p]
    # All commits share one fixed base date, plus the event position in the
    # chronological order, so that git log lists later events above earlier ones.
    stamp = "@%d +0000" % (GEN_EPOCH + sequence)
    ident = {
        "GIT_AUTHOR_NAME": GEN_NAME,
        "GIT_AUTHOR_EMAIL": GEN_EMAIL,
        "GIT_AUTHOR_DATE": stamp,
        "GIT_COMMITTER_NAME": GEN_NAME,
        "GIT_COMMITTER_EMAIL": GEN_EMAIL,
        "GIT_COMMITTER_DATE": stamp,
    }
    msg = commit_message(event, tradition).encode("utf-8")
    return git(args + ["-F", "-"], cwd=cwd, input_bytes=msg, env=ident).stdout.decode().strip()


def check_existing(cwd=ROOT, force=False):
    """Make sure we only replace refs that this generator created and that nobody moved."""
    existing = list_history_refs(cwd)
    manifest = read_manifest(cwd)
    recorded = (manifest or {}).get("refs", {})
    problems = []
    for ref, sha in existing.items():
        if ref not in recorded:
            problems.append("%s exists but was not created by the generator" % ref)
        elif recorded[ref] != sha:
            problems.append("%s was moved after generation (now %s)" % (ref, sha[:10]))
    if problems and not force:
        raise HistoryError(
            "Refusing to touch history branches:\n  "
            + "\n  ".join(problems)
            + "\nRe-run with --force to replace them anyway."
        )
    return existing


def delete_history_refs(cwd=ROOT, force=False):
    existing = check_existing(cwd, force=force)
    manifest = read_manifest(cwd)
    recorded = (manifest or {}).get("refs", {})
    removed = []
    skipped = []
    for ref, sha in sorted(existing.items()):
        if not force and (ref not in recorded or recorded[ref] != sha):
            skipped.append(ref)
            continue
        git(["update-ref", "-d", ref], cwd=cwd)
        removed.append(ref)
    path = manifest_path(cwd)
    if path.exists() and not skipped:
        path.unlink()
    return removed, skipped


def build_preview(data, commits, tips):
    traditions = {t["id"]: t for t in data["traditions"]}
    order = chronological_order(data)
    events_by_id = {e["id"]: e for e in data["events"]}
    out_events = []
    for eid in order:
        e = dict(events_by_id[eid])
        e["commit"] = commits.get(eid)
        e["branch"] = traditions[e["tradition"]]["branch"]
        out_events.append(e)
    payload = {
        "title": data.get("title"),
        "rootTradition": data.get("rootTradition"),
        "rootNote": data.get("rootNote"),
        "traditions": data["traditions"],
        "events": out_events,
        "influences": data.get("influences", []),
        "tips": tips,
    }
    text = "window.RELIGIONS_HISTORY = " + json.dumps(payload, indent=2, ensure_ascii=True, sort_keys=True) + ";\n"
    PREVIEW_DATA.write_text(text, encoding="utf-8", newline="\n")


def generate(cwd=ROOT, force=False, quiet=False):
    data = load_data()
    errors, warnings = validate(data)
    if errors:
        raise HistoryError("Data validation failed:\n  " + "\n  ".join(errors))
    delete_history_refs(cwd, force=force)

    traditions = {t["id"]: t for t in data["traditions"]}
    events = {e["id"]: e for e in data["events"]}
    order = chronological_order(data)
    commits = {}
    tips = {}

    tmpdir = tempfile.mkdtemp(prefix="religions-index-")
    index_file = Path(tmpdir) / "index"
    try:
        for sequence, eid in enumerate(order):
            e = events[eid]
            parents = [commits[p] for p in e.get("parents", [])]
            sha = _write_commit(e, traditions[e["tradition"]], parents, index_file, cwd, sequence)
            commits[eid] = sha
            tips[e["tradition"]] = sha
    finally:
        try:
            if index_file.exists():
                index_file.unlink()
            os.rmdir(tmpdir)
        except OSError:
            pass

    refs = {}
    for tid, sha in tips.items():
        ref = "refs/heads/" + traditions[tid]["branch"]
        git(["update-ref", ref, sha], cwd=cwd)
        refs[ref] = sha

    manifest = {
        "generator": "scripts/generate.py",
        "refs": refs,
        "commits": commits,
    }
    manifest_path(cwd).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    build_preview(data, commits, {traditions[t]["branch"]: sha for t, sha in tips.items()})

    if not quiet:
        for w in warnings:
            print("warning: " + w)
        print("Generated %d event commits on %d branches under %s" % (len(commits), len(refs), REF_PREFIX))
        print("Preview data written to %s" % PREVIEW_DATA.relative_to(ROOT).as_posix())
    return commits, refs
