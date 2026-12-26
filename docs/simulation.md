# Compare dispatch rules at fixed staffing

Use the fictional `process-events/1` export from Weekly Close's [inbound example](https://github.com/ai-gtm-co/weekly-close/blob/main/docs/process-events.md). With Python 3.12, run from Lead Routing and choose new private output files outside Git.

~~~sh
python -I -B -S simulate.py --events ../events.json --staffing examples/stable.json --save ../run.json
python -I -B -S simulate.py --events ../events.json --staffing examples/unstable.json --save ../short-shift.json
python -I -B -S check_simulate.py
~~~

[The simulator](../simulate.py) exits 0 for a valid experiment, including overload, and 2 on invalid input or an occupied destination. It uses no network, solver package or system timezone database. All times in the run are elapsed UTC minutes relative to `origin`. The two [full](../examples/stable.json) and [short](../examples/unstable.json) shifts are separate experiments. Compare policies within each scenario only.

## Capacity and access

The staffing file specifies one scope, a UTC horizon of up to seven days and an explicit table of UTC offset changes starting at the horizon origin. Supply the offset in minutes east of UTC. All workers share the same local calendar. Each shift is a local date, start and exclusive end. Split overnight shifts at 24:00. Local holidays remove whole dates. Absolute UTC absences remove individual minutes. Overlapping shifts count once. During a spring gap no UTC minute maps to the skipped hour. During a fall fold both occurrences count. Check the supplied offsets independently before interpreting capacity.

The example crosses a change from UTC−5 to UTC−4 at 07:00 UTC. The four wall hours from 01:30 to 05:30 contain 180 elapsed minutes. W1 loses 15 minutes to absence, W2 supplies 180, and W3 supplies 150. Both policies receive the same 495 minutes. Windows are half-open. A job must fit a continuous window in full.

Arrival starts the SLA and escalation clocks. The final observed transfer or approval fixes the earliest release to the final queue. Earlier routing steps are fixed prerequisites. The experiment changes dispatch after those steps. Service duration comes from the roster. Low-confidence cases stay unfinished. Escalation adds at most one alternate queue after the configured threshold. The worker still needs the requested territory and permission for the serving queue. L6 waits ten minutes for Q3 to spill into Q2. No ownership, access or execution rights change.

## How the dispatch decision works

The event loop wakes at releases, shift or availability openings, escalation thresholds and completions. At each instant it constructs a graph of waiting jobs and idle, eligible workers with enough continuous time.

* **edf** processes jobs by completion deadline, original arrival and lead ID. It takes the first eligible worker in worker ID order.
* **matching** maximizes the number of simultaneous starts. Among ties it selects the earliest deadline-ordered sequence of jobs, then the lexicographically first assignment. Dynamic programming keeps one best partial assignment per occupied worker set. The check enumerates all 512 three-job, three-worker eligibility graphs against exhaustive search.

Matching is exact for one dispatch instant. It has no lookahead, preemption or guarantee of minimum total wait, fairness or fewest breaches across the horizon. With at most eight workers the table has at most 256 subsets. Each job explores up to eight worker choices per subset. The experiment accepts up to 40 original jobs. A burst duplicates every arrival, prerequisite and service requirement. Specialist loss removes the named worker for the whole horizon. Two more runs shift every service duration by one minute in either direction with a floor of one minute.

## Inspect a replay

Each scenario in `staffing-replay/1` stores the common windows and a demand digest, plus outcomes for both policies. A breach occurs when completion exceeds the deadline. An unfinished job counts as breached only once the horizon exceeds its known deadline. Its wait is a lower bound through the horizon. An unknown arrival has no measured wait. Follow the lead, queue, evidence IDs, reason codes and worker windows to inspect the delay. Copies in the burst retain source event IDs. Multiple reasons may apply.

Use trusted fictional exports. A digest detects accidental changes and cannot authenticate input. Revenue Skills reproduces the full export and run before assessing the change. Re-run after any evidence, calendar or policy revision. No output dispatches work.
