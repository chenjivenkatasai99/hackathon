import math
import re
import pandas as pd

# (keyword, short label, detailed explanation, severity)
NOTE_RULES = [
    ("online", "No internet access", "People without reliable internet may be missing", "high"),
    ("app", "No smartphone", "People without smartphones may be missing", "high"),
    ("english", "Language barrier", "People who don't speak English may be missing", "high"),
    ("phone", "No phone access", "People without phones may be missing", "high"),
    ("exclud", "Explicit exclusion", "The notes state an exclusion", "critical"),
    ("not included", "Explicit exclusion", "The notes state an exclusion", "critical"),
    ("only", "Restricted sampling", "Sampling may be limited to certain groups", "medium"),
]

# Backward-compatible flat mapping used by scan_notes()
RULES = {key: msg for key, _, msg, _ in NOTE_RULES}

STATUS_ORDER = {
    "Missing": 0,
    "Underrepresented": 1,
    "No data": 2,
    "OK": 3,
}


def scan_notes(notes):
    """Return (note line, warning) pairs (backward-compatible)."""
    return [
        (line.strip(), msg)
        for line in notes.splitlines()
        if line.strip()
        for key, msg in RULES.items()
        if key in line.lower()
    ]


def scan_notes_grouped(notes):
    """Return structured warning cards grouped per non-empty note line.

    Each item: {
        'line': str,
        'matches': [{'key': str, 'label': str, 'message': str, 'severity': str}],
        'keywords': [str, ...],
        'severity': 'critical' | 'high' | 'medium',
    }
    """
    rank = {"critical": 0, "high": 1, "medium": 2}
    grouped = []
    for raw in notes.splitlines():
        line = raw.strip()
        if not line:
            continue
        low = line.lower()
        matches = []
        keywords = []
        for key, label, msg, sev in NOTE_RULES:
            if key in low:
                matches.append(
                    {"key": key, "label": label, "message": msg, "severity": sev}
                )
                keywords.append(key)
        if matches:
            top_sev = min((m["severity"] for m in matches), key=lambda s: rank[s])
            grouped.append(
                {
                    "line": line,
                    "matches": matches,
                    "keywords": keywords,
                    "severity": top_sev,
                }
            )
    grouped.sort(key=lambda item: rank[item["severity"]])
    return grouped


def find_gaps(data, population, ratio_threshold=0.5):
    """Compare sample demographic shares against target population shares.

    Returns a DataFrame sorted by severity and gap size with columns:
    column, group, label, target, sample, count, gap, status, priority
    """
    n = len(data)
    rows = []
    for r in population.itertuples():
        col = str(r.column).strip()
        grp = str(r.group).strip()
        target = float(r.percent)
        if col not in data.columns or n == 0:
            status, share, count, gap = "No data", None, 0, None
        else:
            count = int((data[col].astype(str).str.strip() == grp).sum())
            share = round(100.0 * count / n, 1)
            gap = round(share - target, 1)
            if share == 0:
                status = "Missing"
            elif share < target * ratio_threshold:
                status = "Underrepresented"
            else:
                status = "OK"
        rows.append(
            {
                "column": col,
                "group": grp,
                "label": f"{col.replace('_', ' ').title()}: {grp}",
                "target": target,
                "sample": share,
                "count": count,
                "gap": gap,
                "status": status,
                "priority": STATUS_ORDER[status],
            }
        )
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(
            by=["priority", "gap", "target"],
            ascending=[True, True, False],
            na_position="last",
        ).reset_index(drop=True)
    return df


def coverage_summary(gaps):
    """Compute concise executive KPI metrics from a gaps DataFrame."""
    total = len(gaps)
    ok_count = int((gaps["status"] == "OK").sum())
    missing_count = int((gaps["status"] == "Missing").sum())
    under_count = int((gaps["status"] == "Underrepresented").sum())
    no_data_count = int((gaps["status"] == "No data").sum())
    gap_count = total - ok_count
    score = round(100 * ok_count / total) if total else 0

    if missing_count > 0:
        risk_level = "Critical Risk"
        risk_tone = "critical"
    elif under_count > 0 or no_data_count > 0:
        risk_level = "Moderate Risk"
        risk_tone = "warning"
    else:
        risk_level = "Low Risk"
        risk_tone = "ok"

    return {
        "total": total,
        "ok": ok_count,
        "missing": missing_count,
        "underrepresented": under_count,
        "no_data": no_data_count,
        "gaps": gap_count,
        "score": score,
        "risk_level": risk_level,
        "risk_tone": risk_tone,
    }


def additional_needed(count, n, target_pct):
    """Estimate targeted responses needed from this group to reach target_pct.

    Solves (count + x) / (n + x) >= p  =>  x = ceil((p*n - count) / (1 - p)).
    """
    p = target_pct / 100.0
    if n <= 0 or p <= 0:
        return None
    if count / n >= p:
        return 0
    if p >= 1.0:
        return None
    return max(0, math.ceil((p * n - count) / (1.0 - p)))


def recommended_outreach(column, group, status):
    """Return tailored (channel, action) recommendation for a gap row."""
    col = str(column).lower()
    grp = str(group).lower()

    if status == "No data":
        return (
            "Instrument update",
            f"Add a dedicated '{column}' question to the survey form and backfill responses where possible.",
        )
    if "smartphone" in col and grp in {"no", "false", "0"}:
        return (
            "Offline & assisted channels",
            "Run paper forms, toll-free IVR/phone calls, or door-to-door tablet-assisted interviews via field volunteers.",
        )
    if "area" in col and "rural" in grp:
        return (
            "Local community outreach",
            "Partner with village/panchayat coordinators and local volunteers for in-person interviews at markets and community centers.",
        )
    if "age" in col and any(tok in grp for tok in ("60", "65", "senior", "elder")):
        return (
            "Accessible home visits",
            "Conduct unhurried verbal interviews in the local language via home visits or community halls; offer large-print materials.",
        )
    if "language" in col:
        return (
            "Multilingual facilitation",
            f"Translate survey materials into {group} and train native-speaking enumerators.",
        )
    return (
        "Targeted community sampling",
        f"Hold face-to-face interviews in the local language through trusted community volunteers reaching {column} = {group}.",
    )


def highlight_keywords_regex(keywords):
    """Return compiled regex matching any keyword case-insensitively."""
    if not keywords:
        return None
    escaped = sorted((re.escape(k) for k in set(keywords)), key=len, reverse=True)
    return re.compile("(" + "|".join(escaped) + ")", flags=re.IGNORECASE)


def report(finding, n, gaps, flags):
    """Generate clean plain-text audit report (backward-compatible)."""
    out = [
        f"Finding: {finding}",
        f"Sample: {n} responses (findings apply only to these respondents)",
        "",
        "Representation gaps:",
    ]
    bad = gaps[gaps.status != "OK"]
    out += [
        f"- {r.column}={r.group}: target {r.target:g}%, sample {'?' if pd.isna(r.sample) else r.sample}% ({r.status})"
        for r in bad.itertuples()
    ] or ["- No gaps found in the listed groups (others may exist)"]
    out += ["", "Sampling notes warnings:"]
    out += [f'- {msg}: "{line}"' for line, msg in flags] or [
        "- No keywords matched; read the notes manually"
    ]
    return "\n".join(out)


def markdown_report(finding, n, gaps, grouped_flags):
    """Generate structured Markdown audit brief suitable for docs and slides."""
    summary = coverage_summary(gaps)
    lines = [
        "# Hackathon Representation Audit",
        "",
        f"> **Claim audited:** {finding or '(No claim provided)'}",
        "",
        f"- **Risk level:** {summary['risk_level']}",
        f"- **Coverage score:** {summary['score']}% ({summary['ok']}/{summary['total']} groups OK)",
        f"- **Sample size:** {n} responses *(applies only to respondents surveyed)*",
        f"- **Gaps detected:** {summary['missing']} missing, {summary['underrepresented']} underrepresented, {summary['no_data']} no data",
        "",
        "## Representation Breakdown",
        "",
        "| Dimension | Group | Target % | Sample % | Gap (pp) | Status |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    for r in gaps.itertuples():
        sample_str = "N/A" if pd.isna(r.sample) else f"{r.sample:.1f}%"
        gap_str = "—" if pd.isna(r.gap) else f"{r.gap:+.1f}"
        lines.append(
            f"| `{r.column}` | {r.group} | {r.target:.1f}% | {sample_str} | {gap_str} | {r.status} |"
        )

    lines += ["", "## Sampling Notes Warnings", ""]
    if grouped_flags:
        for item in grouped_flags:
            labels = ", ".join(m["label"] for m in item["matches"])
            lines.append(f'- **"{item["line"]}"** — {labels}')
    else:
        lines.append("- No bias keywords matched. Manual review is still recommended.")

    bad = gaps[gaps.status != "OK"]
    if not bad.empty:
        lines += ["", "## Prioritized Outreach Plan", ""]
        for r in bad.itertuples():
            channel, action = recommended_outreach(r.column, r.group, r.status)
            need = (
                None
                if r.status == "No data"
                else additional_needed(int(r.count), n, float(r.target))
            )
            need_txt = f" (~{need} targeted responses)" if need else ""
            lines.append(
                f"- **{r.column} = {r.group}** ({r.status}{need_txt}) — *{channel}:* {action}"
            )

    return "\n".join(lines)
