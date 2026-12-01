# Net Tracking Calendar — time-zone-aware edition

Static calendar for GitHub Pages at https://nathanielbutts.github.io/netcalendar/.

## Schedule file format (v2)

Each entry defines the **first date**, **wall-clock start time**, and **IANA time zone** in which its recurrence is scheduled. UTC calendar positions are calculated separately for every occurrence, so `America/Chicago` follows daylight saving time while `UTC` stays on UTC.

```json
{
  "version": 2,
  "nets": [
    {
      "id": "demo-net", "name": "Example Sunday Net", "frequency": "147.330 MHz",
      "mode": "FM", "notes": "PL 107.2",
      "startDate": "2026-11-29", "startTime": "20:00", "timeZone": "America/Chicago",
      "durationMinutes": 60,
      "recurrence": {"type":"weekdays", "days":[0]}, "enabled": true
    }
  ]
}
```

`recurrence.type` can be `once`, `daily`, `weekdays` (with `days`, Sunday=0 to Saturday=6), or `monthly` (with `ordinal` 1–5 or -1 for last, plus `weekday` 0–6). First date defines the earliest scheduled local date. For `once`, that exact local date is used. The time zone applies to the date, weekday, and time; it is not the browser viewer's zone.

On an autumn clock rollback, an ambiguous wall-clock time runs at its **first** occurrence. Nonexistent times during a spring clock jump are **skipped**. Each net lasts `durationMinutes` elapsed minutes. The UTC Gantt axis remains unchanged.

## Legacy migration

The provided `nets.json` was migrated from v1 (`startUtc` only). Because old records have no original time-zone information, all **30 records are preserved as UTC**, with start date `2000-01-01` to keep their existing repeating days active. For nets that really follow Central/Eastern/etc. local times, **edit each affected net** and set the actual schedule date, wall-clock time, and IANA time zone. The old file is also included in the ZIP as `nets-v1-backup.json`. The new site can still import legacy records: they are interpreted as UTC, never guessed into another zone.

## Add/edit and publish

Open the calendar and choose **Add net** or **Manage nets**; choose the first date, time, zone and recurrence. **Download nets.json** and commit it to the repository. Browser edits stay in browser storage until published. The new edition uses a `v2` browser storage key, so it does not silently override the new JSON with previously saved `v1` browser edits. To reload the published schedule, click **Discard browser edits**.

Alternatively, run `python3 add_net.py` in the repository directory (Python 3.9+ with IANA zone database). Commit and push updated `nets.json`.

## Deploy

Upload/replace `index.html`, `nets.json`, `add_net.py`, and optionally `README.md` in the `netcalendar` repository and push to main. Keep `nets-v1-backup.json` for reference only. GitHub Pages should serve the site from repository root. Hard refresh after deployment.
