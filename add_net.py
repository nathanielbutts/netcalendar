#!/usr/bin/env python3
"""Add a dated, time-zone-aware net to nets.json. Python 3.9+.

The stored schedule uses its specified IANA time zone and local calendar date.
UTC occurrences are calculated when displayed, accounting for DST.
"""
import json
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DAYS = ('Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday')
MODES = ('SSB', 'FM', 'Digital', 'CW')
ZONES = ('UTC', 'America/Chicago', 'America/New_York', 'America/Denver',
         'America/Los_Angeles', 'America/Phoenix', 'Pacific/Honolulu')


def ask(text, default=None, required=False):
    while True:
        answer = input(f'{text}' + (f' [{default}]' if default is not None else '') + ': ').strip()
        if answer:
            return answer
        if default is not None:
            return str(default)
        if not required:
            return ''
        print('  Required input.')


def menu(label, options):
    print('\n' + label)
    for i, opt in enumerate(options, 1):
        print(f' {i}. {opt}')
    while True:
        raw = ask('Number', required=True)
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return int(raw) - 1
        print('  Choose a listed number.')


def start_input():
    while True:
        raw_date = ask('First date (YYYY-MM-DD)', date.today().isoformat())
        try:
            date.fromisoformat(raw_date)
            break
        except ValueError:
            print('  Use a valid date (YYYY-MM-DD).')
    while True:
        time_str = ask('Start clock time (24-hour HH:MM)', '19:00')
        try:
            datetime.strptime(time_str, '%H:%M')
            if len(time_str) == 5:
                break
        except ValueError:
            pass
        print('  Use HH:MM, for example 19:30.')
    zone_idx = menu('Time zone:', ZONES + ('Other IANA zone',))
    while True:
        zone = ZONES[zone_idx] if zone_idx < len(ZONES) else ask('IANA time zone', required=True)
        try:
            tz = ZoneInfo(zone)
            break
        except ZoneInfoNotFoundError:
            print('  Unknown zone. Install Python tzdata if system time-zone data is missing.')
    naive = datetime.fromisoformat(f'{raw_date}T{time_str}')
    # Nonexistent spring-forward times do not round-trip; choose a valid time.
    while True:
        start = naive.replace(tzinfo=tz, fold=0)
        if start.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None) == naive:
            break
        time_str = ask('Time does not exist due to DST; enter another HH:MM', required=True)
        try:
            naive = datetime.fromisoformat(f'{raw_date}T{time_str}')
        except ValueError:
            print('  Invalid clock time.')
    print('  First occurrence in UTC:', start.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'))
    return raw_date, time_str, zone


def recurrence_input():
    i = menu('Recurrence:', ('Once (selected date only)', 'Daily', 'Selected weekdays', 'Nth weekday of month'))
    if i == 0:
        return {'type': 'once'}
    if i == 1:
        return {'type': 'daily'}
    if i == 2:
        print(' '.join(f'{i}={x[:3]}' for i, x in enumerate(DAYS)))
        while True:
            raw = ask('Days, comma separated (Sunday=0)', required=True)
            parts = [x.strip() for x in raw.split(',')]
            if parts and all(x in tuple(str(n) for n in range(7)) for x in parts):
                return {'type': 'weekdays', 'days': sorted(set(map(int, parts)))}
            print('  Enter comma-separated numbers from 0 through 6.')
    nth = (1, 2, 3, 4, 5, -1)[menu('Week of month:', ('First', 'Second', 'Third', 'Fourth', 'Fifth if present', 'Last'))]
    weekday = menu('Day of week:', DAYS)
    return {'type': 'monthly', 'ordinal': nth, 'weekday': weekday}


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('nets.json')
    payload = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(payload, dict) or not isinstance(payload.get('nets'), list):
        sys.exit('Invalid nets.json: expected an object containing a nets array.')
    print('\nAdd a net. Date and weekdays refer to the net’s selected time zone.')
    name = ask('Net name', required=True)
    frequency = ask('Frequency/channel')
    mode = MODES[menu('Mode:', MODES)]
    start_date, start_time, zone = start_input()
    while True:
        duration_raw = ask('Duration (minutes)', '60')
        if duration_raw.isdigit() and 1 <= int(duration_raw) <= 1440:
            break
        print('  Choose 1–1440 minutes.')
    recurrence = recurrence_input()
    notes = ask('Notes / tone / Winlink destination')
    record = {'id': 'net-'+uuid.uuid4().hex[:12], 'name': name,
              'frequency': frequency, 'mode': mode, 'notes': notes,
              'startDate': start_date, 'startTime': start_time, 'timeZone': zone,
              'durationMinutes': int(duration_raw), 'recurrence': recurrence, 'enabled': True}
    print('\n'+json.dumps(record, indent=2))
    if ask('Add this net? y/N', 'N').lower() not in ('y', 'yes'):
        print('Cancelled.')
        return
    payload['nets'].append(record)
    payload['version'] = 2
    temp = path.with_name(path.name+'.tmp')
    try:
        temp.write_text(json.dumps(payload, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    print(f'Saved {path} ({len(payload["nets"])} nets).')


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print('\nCancelled.')
        sys.exit(1)
