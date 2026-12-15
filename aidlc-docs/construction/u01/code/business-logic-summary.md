# Scheduling
See src/backend/domain/schedule.py and validation.py. The day search enumerates ordered sets up to pace capacity. Across dates a dynamic program retains the highest count, shortest travel and stable order per required set and tag set. New plans exclude a venue already scheduled on another date. After maximizing required visits and total visits, the planner favors a more even distribution of stops across days before applying the selected interest or travel ranking. Older saved plans with repeated venues can be opened and replanned; they are not silently rewritten. An excessive state space requests fewer must-sees. Regular hours expire after one year. A dated user confirmation cannot reopen a known closure. Past dates without applicable evidence can yield empty days.

tests/backend/domain/test_windows.py checks the 13:00–15:30 intersection. test_schedule.py compares generated durations against oracle.py. test_transfers.py exercises 14/15 minutes and the ten-minute tolerance. See docs/data-sources.md for feed limits. Direct schedules cannot certify terminal access. Device validation remains pending.

## Online place implementation

New destination records accept a user-selected IANA zone and bounded OpenStreetMap place snapshots. Existing NYC/DC trips remain valid. Online place hours and admission are unknown, visit length is an estimate, and a date-specific traveler-confirmed window is needed to schedule the stop. Selected places are persisted with the trip. Planner travel gaps remain estimates and are not validated by the optional transit display.
