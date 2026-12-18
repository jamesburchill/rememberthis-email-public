"""Schedule and revise owner reminders."""

import re, json, io
from intelligence import TEXT, NUMBER, obj, many, mode
from datetime import datetime, timedelta, timezone
from flask import send_file, render_template, abort
from itsdangerous import URLSafeSerializer, BadSignature
from workspace import check, now, when, ZONE, queue, ref, record, meta, db, URL, suggest
from schedule import due_datetime, parse_command

WATCH = {".eml"}


def calendar(r):
    title = (
        r["title"]
        .replace("\\", "\\\\")
        .replace(",", "\\,")
        .replace(";", "\\;")
        .replace("\n", " ")
        .replace("\r", " ")
    )
    stamp = when(r["due"]).astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return (
        "\r\n".join(
            [
                "BEGIN:VCALENDAR",
                "VERSION:2.0",
                "PRODID:-//Local Reminder//EN",
                "BEGIN:VEVENT",
                "UID:" + r["id"] + "@local.invalid",
                "DTSTAMP:" + now().strftime("%Y%m%dT%H%M%SZ"),
                "DTSTART:" + stamp,
                "SUMMARY:" + title,
                "END:VEVENT",
                "END:VCALENDAR",
                "",
            ]
        )
    ).encode()


def cancel_link(c, i):
    return (
        URL + "/cancel/" + URLSafeSerializer(meta(c, "secret"), salt="cancel").dumps(i)
    )


def save(c, title, due, lead, b, i=None, *, context=""):
    leads = sorted(set(lead)) if isinstance(lead, list) else [lead]
    check(
        1 <= len(leads) <= 8 and all(type(x) is int and 0 <= x <= 8760 for x in leads),
        "Check reminder intervals.",
    )
    lead = leads[-1]
    title = " ".join(title.split())[:180]
    check(title, "Add a description.")
    try:
        when_due = due_datetime(due, str(ZONE))
    except (ValueError, OverflowError):
        when_due = None
    check(0 <= lead <= 8760, "Choose a lead between zero and 8760 hours.")
    ok = when_due and when_due > now()
    if i:
        check(ok, "Supply a future, unambiguous date.")
        check(
            record(c, i)["state"] in ("Scheduled", "Clarify"),
            "This reminder is closed.",
        )
        c.execute(
            "delete from mail where instr(id,?)>0 and state in ('waiting','preview','inspect')",
            (i,),
        )
    i = i or ref()
    c.execute(
        "insert or replace into items values(?,?,?,?,?,?,?,?)",
        (
            i,
            title,
            "Scheduled" if ok else "Clarify",
            when_due.isoformat() if ok else "",
            b.decode(),
            b,
            "txt",
            json.dumps(dict(lead=lead, leads=leads, context=context[:240])),
        ),
    )
    r = record(c, i)
    queue(
        c,
        "summary-" + i + "-" + ref(),
        "Scheduled" if ok else "Date needed",
        f"{title} #{i}\n"
        + (
            str(when(r["due"])) + f" · {lead}h lead\n" + cancel_link(c, i)
            if ok
            else "Set #" + i + " YYYY-MM-DD HH:MM"
        ),
        calendar(r) if ok else None,
        "event.ics" if ok else None,
    )


def change(c, cmd, i, val):
    r = record(c, i)
    check(r["state"] in ("Scheduled", "Clarify"), "Already closed.")
    if cmd == "cancel":
        c.execute("update items set state='Cancelled' where id=?", (i,))
        c.execute(
            "delete from mail where instr(id,?)>0 and state in ('waiting','preview','inspect')",
            (i,),
        )
        return
    if cmd == "text" and r["state"] == "Clarify":
        c.execute("update items set title=? where id=?", (val, i))
        return
    save(
        c,
        val if cmd == "text" else r["title"],
        val if cmd == "due" else r["due"],
        val
        if cmd == "lead"
        else json.loads(r["extra"]).get("leads", [json.loads(r["extra"])["lead"]]),
        r["source"],
        i,
        context=json.loads(r["extra"]).get("context", ""),
    )


def cutoff_anchor(text):
    """An interval is applied exactly once to a single source time, never a computed guess."""
    times = []
    for match in re.finditer(
        r"\b(\d{4}-\d\d-\d\d|[a-zA-Z]+ \d{1,2},? \d{4})(?:(?:T| (?:at )?)(\d{1,2}:\d\d)(?:\s*(am|pm)\b|(Z|[+-]\d\d:\d\d))?)?",
        text,
        re.I,
    ):
        day, clock, meridiem, offset = match.groups()
        if not clock:
            return None
        for fmt in ("%Y-%m-%d", "%B %d %Y", "%b %d %Y"):
            try:
                day = datetime.strptime(day.replace(",", ""), fmt).date().isoformat()
                break
            except ValueError:
                continue
        else:
            return None
        if meridiem:
            clock = datetime.strptime(clock + meridiem, "%I:%M%p").strftime("%H:%M")
        times.append(
            due_datetime(day + "T" + clock.zfill(5) + (offset or ""), str(ZONE))
        )
    return times[0] if len(times) == 1 else None


def add(c, b, name):
    check(
        name.lower().endswith(".txt") and len(b) < 80000,
        "Use a short plain text message.",
    )
    text = b.decode().strip()
    cmd = parse_command(text)
    if cmd:
        change(c, *cmd)
        return
    check(
        not re.match(r"(?i)^(change text|cancel|set|remind me).*#", text),
        "Check the command and reference.",
    )
    if mode() != "off":
        schema = obj(
            items=many(
                obj(
                    description=TEXT,
                    context=TEXT,
                    due=TEXT,
                    cutoff_hours=NUMBER,
                    lead_hours=many(NUMBER),
                )
            )
        )
        prompt = f"""Read the message as a whole for a person in {ZONE}. Today is {now().astimezone(ZONE).date()}.
Identify distinct actions and deadlines, including implicit cancellation windows and relative dates.
For a relative cutoff (such as cancellation before check-in), put the UNADJUSTED event date
and local time in due and the interval to subtract in cutoff_hours. Do no arithmetic.
For an ordinary deadline put the deadline in due and use cutoff_hours=0.
Never convert local wall times to UTC. Do not add offsets or subtract daylight savings.
A cutoff is the due date itself, not a request for an extra alert. Use ISO dates or ISO local
date-times (24 hour). Keep explicit offsets only if the author supplied them. Use empty due for
conflicts, missing or uncertain dates. Combine competing dates for one event into one clarification.
Return one short natural description per event, up to 140 characters, and a brief context for review.
Include only requested advance notifications in lead_hours as integer hours. Default to [].
Do not drop an event just because the dates conflict: an uncertain deadline is actionable
and MUST appear once with due set to "". For example if two different submission deadlines are
being discussed, emit one submission item for clarification. Use [] only for non-actionable content.
Exclude personal identifiers, financial details, and booking codes."""
        items = suggest(prompt, text, schema=schema)["items"]
        check(
            0 < len(items) <= 20,
            "No actionable reminders or too many events. Check the message.",
        )
        grouped = {}
        for item in items:
            check(
                len(item["description"]) <= 140
                and len(item["context"]) <= 240
                and len(item["lead_hours"]) <= 8,
                "Check proposed reminder details.",
            )
            due = item["due"]
            # The model must not silently invent an offset for a wall-clock time.
            if not re.search(
                r"(?:[T ]\d\d:\d\d(?:Z|[+-]\d\d:\d\d)|\b(?:UTC|GMT)\b)", text, re.I
            ):
                due = re.sub(r"(?:Z|[+-]\d\d:\d\d)$", "", due)
            hours = item["cutoff_hours"]
            check(0 <= hours <= 8760, "Check the proposed cutoff.")
            try:
                anchor = (
                    cutoff_anchor(text)
                    if hours and due
                    else due_datetime(due, str(ZONE))
                )
                due = (anchor - timedelta(hours=hours)).isoformat() if anchor else ""
            except (ValueError, OverflowError):
                due = ""
            key = " ".join(item["description"].casefold().split())
            if key in grouped:
                current = grouped[key]
                if current["due"] != due:
                    current["due"] = ""
                current["lead_hours"] = sorted(
                    set(current["lead_hours"] + item["lead_hours"])
                )
                if len(current["lead_hours"]) > 8:
                    current.update(due="", lead_hours=[])
            else:
                grouped[key] = dict(item, due=due)
        for item in grouped.values():
            save(
                c,
                item["description"],
                item["due"],
                item["lead_hours"] or [24],
                b,
                context=item["context"],
            )
        return
    pattern = r"\b\d{4}-\d{2}-\d{2}(?:[ T]\d\d:\d\d(?:Z|[+-]\d\d:\d\d)?)?\b"
    lines = [
        l
        for l in text.splitlines()
        if re.search(pattern, l) or re.search(r"\b[A-Za-z]+ \d{1,2},? \d{4}\b", l)
    ]
    check(len(lines) <= 20, "Limit to 20 deadlines.")
    for line in lines or [text]:
        matches = re.findall(pattern, line)
        due = matches[0] if len(matches) == 1 else ""
        title = re.sub(pattern, "", line).strip(" |—:-") or "Reminder"
        if not matches:
            m = re.search(
                r"\b([A-Za-z]+ \d{1,2},? \d{4})(?: (?:at )?(\d\d?:\d\d))?\b", line
            )
            if m and len(re.findall(r"\b[A-Za-z]+ \d{1,2},? \d{4}\b", line)) == 1:
                for fmt in ("%B %d %Y", "%b %d %Y"):
                    try:
                        due = (
                            datetime.strptime(m[1].replace(",", ""), fmt)
                            .date()
                            .isoformat()
                            + " "
                            + (m[2] or "09:00").zfill(5)
                        )
                        break
                    except ValueError:
                        continue
        if due:
            remainder = line.replace(due, "") if matches else line.replace(m[0], "")
            if re.search(
                r"(?i)\b(?:a\.?m|p\.?m|EST|EDT|PST|PDT|UTC|GMT|noon|midnight)\b|\bat\s+\d",
                remainder,
            ):
                due = ""
        save(c, title, due, 24, line.encode())


def action(c, op, f):
    i = f["id"]
    r = record(c, i)
    if op == "cancel":
        change(c, "cancel", i, None)
        return "Cancelled."
    check(op == "update", "Unknown action.")
    extra = json.loads(r["extra"])
    lead = int(f["lead"])
    save(
        c,
        f["title"],
        f["due"],
        extra.get("leads", [lead]) if lead == extra["lead"] else lead,
        r["source"],
        i,
        context=extra.get("context", ""),
    )
    return "Schedule updated."


def demo(c):
    for i, t in enumerate(
        [
            "Renew studio insurance",
            "Return library books",
            "Confirm the ferry",
            "Book a roof inspection",
        ]
    ):
        save(
            c,
            t,
            (now() + timedelta(days=i + 2)).isoformat() if i != 3 else "",
            24,
            t.encode(),
        )


def metrics(rows):
    return [
        (s, sum(r["state"] == s for r in rows))
        for s in ("Scheduled", "Clarify", "Sent")
    ]


def tick(c):
    for r in c.execute("select * from items where state='Scheduled'"):
        extra = json.loads(r["extra"])
        leads = extra.get("leads", [extra["lead"]])
        current = now()
        ready = [x for x in leads if when(r["due"]) - timedelta(hours=x) <= current]
        if ready:
            sent = extra.get("fired", [])
            pending = [x for x in ready if x not in sent]
            if pending:
                # A late start collapses elapsed alerts into one notification.
                last = len(ready) == len(leads)
                queue(
                    c,
                    "due-" + r["id"] + ("" if last else "-" + str(min(pending))),
                    "Reminder",
                    r["title"] + "\n" + str(when(r["due"])),
                    calendar(r),
                    "event.ics",
                )
                extra["fired"] = ready
                c.execute(
                    "update items set extra=?,state=? where id=?",
                    (json.dumps(extra), "Queued" if last else "Scheduled", r["id"]),
                )
    c.execute(
        "update items set state='Sent' where state='Queued' and exists(select 1 from mail where mail.id='due-'||items.id and mail.state='sent')"
    )


def routes(app):
    @app.get("/cancel/<token>")
    def confirm(token):
        with db() as c:
            try:
                i = URLSafeSerializer(meta(c, "secret"), salt="cancel").loads(token)
                r = record(c, i)
            except (BadSignature, ValueError):
                abort(404)
            return render_template("base.html", item=r, details=json.loads(r["extra"]))

    @app.get("/calendar/<i>")
    def event(i):
        with db() as c:
            r = record(c, i)
            if not r["due"]:
                abort(404)
            return send_file(
                io.BytesIO(calendar(r)), as_attachment=True, download_name="event.ics"
            )
