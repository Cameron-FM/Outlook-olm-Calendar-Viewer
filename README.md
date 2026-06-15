# Outlook Calendar Archive Viewer

A custom calendar UI to browse the events from your old Mac Outlook export (`Outlook.olm`).

## Run it

**Double-click `Open Calendar.command`** — it starts a local server and opens the calendar in your browser.

Or from a terminal:

```bash
cd "/Users/karamnirwan/Documents/Claude Calendar Project"
python3 serve.py
# then open http://localhost:8765/index.html
```

A local server is required (the app fetches a 16 MB `events.json`, which browsers block over `file://`).

## What's inside

- **24,678 events** across **10 calendars**, spanning **2010–2027**.
- Calendars: Mandev Virdee, Mohan Elango, Steven Hamilton, Deepa Krishnan, Amjad Khan,
  Calendar (your main), Dan Downes, UK holidays, and your own calendar.

## Features

- **Month / Week / Agenda** views (toggle top-right).
- **Navigation**: ‹ › arrows, *Today*, and a date picker to jump anywhere.
- **Calendar filter** (left): color-coded toggles, with *All* / *None*. Each calendar has its own color.
- **Search** across title, location, organizer, and attendees (jumps to a searchable agenda).
- **Click any event** for full details: time, location (links clickable), organizer, attendees, category, recurrence.
- Double-click a month day → week view; "+N more" → agenda for that day.

## Files

| File | Purpose |
|------|---------|
| `index.html` | The calendar app (self-contained HTML/CSS/JS). |
| `events.json` | Parsed event data. |
| `parse_olm.py` | Re-parses `raw/**/Calendar.xml` → `events.json`. |
| `serve.py` | Static file server. |
| `raw/` | The `Calendar.xml` files extracted from `Outlook.olm`. |

## Re-generating the data

If you re-export from Outlook, drop the new `Calendar.xml` files under `raw/` and run:

```bash
python3 parse_olm.py
```
