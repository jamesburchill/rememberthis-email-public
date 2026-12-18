"""Schedule and revise owner reminders."""

import re, json, io, os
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


def save(c, title, due, lead, b, i=None):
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
            json.dumps(dict(lead=lead)),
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
        val if cmd == "lead" else json.loads(r["extra"])["lead"],
        r["source"],
        i,
    )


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
        if os.getenv("OLLAMA_MODEL"):
            a = suggest(
                "Locate a deadline in this note. Return title and due (YYYY-MM-DD HH:MM) only for an explicit year, date and time. Otherwise return empty strings.",
                line,
            )

            if isinstance(a.get("title"), str) and a["title"] and a["title"] in line:
                title = a["title"]
        save(c, title, due, 24, line.encode())


def action(c, op, f):
    i = f["id"]
    r = record(c, i)
    if op == "cancel":
        change(c, "cancel", i, None)
        return "Cancelled."
    check(op == "update", "Unknown action.")
    save(c, f["title"], f["due"], int(f["lead"]), r["source"], i)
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
        if when(r["due"]) - timedelta(hours=json.loads(r["extra"])["lead"]) <= now():
            queue(
                c,
                "due-" + r["id"],
                "Reminder",
                r["title"] + "\n" + str(when(r["due"])),
                calendar(r),
                "event.ics",
            )
            c.execute("update items set state='Queued' where id=?", (r["id"],))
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
