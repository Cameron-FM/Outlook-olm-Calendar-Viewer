#!/usr/bin/env python3
"""Parse OLM-exported Calendar.xml files into a single events.json for the calendar UI."""
import json
import re
import glob
import os
from xml.etree.ElementTree import iterparse

RAW_DIR = os.path.join(os.path.dirname(__file__), "raw")
OUT = os.path.join(os.path.dirname(__file__), "events.json")

# Strip the noisy "(Outlook Calendar Export ...)" suffix from folder names.
SUFFIX_RE = re.compile(r"\s*\(Outlook Calendar Export.*?\)\s*$")

# Tag -> short key in our event dict.
FIELDS = {
    "OPFCalendarEventCopySummary": "title",
    "OPFCalendarEventCopyStartTime": "start",
    "OPFCalendarEventCopyEndTime": "end",
    "OPFCalendarEventCopyLocation": "location",
    "OPFCalendarEventCopyOrganizer": "organizer",
    "OPFCalendarEventCopyStartTimeZone": "tz",
    "OPFCalendarEventCopyDescriptionPlain": "desc",
    "OPFCalendarEventCopyUUID": "uuid",
    "OPFCalendarEventGetIsAllDayEvent": "allDay",
    "OPFCalendarEventIsRecurring": "recurring",
    "OPFCalendarEventCopyFreeBusyStatus": "busy",
    "OPFCalendarEventCopyPrimaryCategory": "category",
    "OPFCalendarEventGetAcceptStatus": "accept",
}


def friendly_name(path):
    folder = os.path.basename(os.path.dirname(path))
    return SUFFIX_RE.sub("", folder).strip()


def clean(s):
    if not s:
        return s
    return s.strip()


def parse_file(path, calendar):
    """Yield event dicts from one Calendar.xml using streaming iterparse."""
    cur = None
    attendees = []
    for ev, el in iterparse(path, events=("start", "end")):
        tag = el.tag
        if ev == "start" and tag == "appointment":
            cur = {}
            attendees = []
        elif ev == "end":
            if cur is None:
                el.clear()
                continue
            if tag == "appointmentAttendee":
                nm = el.get("OPFCalendarAttendeeName") or el.get("OPFCalendarAttendeeAddress")
                if nm:
                    attendees.append(nm.strip())
            elif tag in FIELDS:
                cur[FIELDS[tag]] = clean(el.text)
            elif tag == "appointment":
                if cur.get("start") and cur.get("title"):
                    cur["calendar"] = calendar
                    cur["attendees"] = attendees
                    cur["allDay"] = cur.get("allDay") == "1"
                    cur["recurring"] = cur.get("recurring") == "1"
                    # Trim long descriptions to keep payload reasonable.
                    if cur.get("desc"):
                        cur["desc"] = cur["desc"][:800]
                    yield cur
                cur = None
                el.clear()


def main():
    files = sorted(glob.glob(os.path.join(RAW_DIR, "**", "Calendar.xml"), recursive=True))
    # Process Accounts/* before Local/* so primary-account copies win on dedupe.
    files.sort(key=lambda p: (0 if "/Accounts/" in p else 1, p))

    seen = set()
    events = []
    cal_counts = {}
    for path in files:
        cal = friendly_name(path)
        for e in parse_file(path, cal):
            uid = e.get("uuid")
            key = uid or (e["title"] + "|" + e["start"] + "|" + cal)
            if key in seen:
                continue
            seen.add(key)
            e.pop("uuid", None)
            events.append(e)
            cal_counts[cal] = cal_counts.get(cal, 0) + 1

    events.sort(key=lambda e: e["start"])
    with open(OUT, "w") as f:
        json.dump({"events": events, "calendars": cal_counts}, f, ensure_ascii=False)

    print(f"{len(events)} unique events across {len(cal_counts)} calendars")
    for c, n in sorted(cal_counts.items(), key=lambda x: -x[1]):
        print(f"  {n:5d}  {c}")
    if events:
        print(f"range: {events[0]['start']} -> {events[-1]['start']}")
    print(f"wrote {OUT} ({os.path.getsize(OUT)//1024} KB)")


if __name__ == "__main__":
    main()
