"""Project logged garrison intervals onto hypothetical snapshot grids.

No positions are interpolated. This tests timing coverage only, not tactic recall.
Run with the same six zip files and dependencies as one_second_audit.py.
"""
import json
from pathlib import Path
import sys
from one_second_audit import examine, source_games


def summarize(intervals, step):
    # A snapshot at entry counts, a snapshot exactly at exit does not.
    short = [(a, b-a) for a, b in intervals if b-a < step]
    misses = [sum((offset-a) % step >= duration for a, duration in short)
              for offset in range(step)]
    # Across all millisecond phases an interval shorter than one period
    # is observable for exactly its duration in milliseconds.
    assert sum(misses) == sum(step-d for _,d in short)
    return dict(period_ms=step, shorter_than_period=len(short),
                missed_at_zero_phase=misses[0], min_missed=min(misses),
                max_missed=max(misses),mean_missed=round(sum(misses)/step,2))


def main(folder):
    intervals = []
    by_game = {}

    def add(match, pairs):
        spans = [(a,b) for _,_,a,b in pairs]
        intervals.extend(spans)
        by_game[match] = dict(count=len(spans),
                              zero_phase_missed={step:sum((-a) % step >= b-a for a,b in spans)
                                                 for step in (100,500,1000,2000)})

    for path, match in source_games(folder):
        examine(path, match, on_pairs=add)
    original = json.loads(Path(__file__).with_name('one_second_audit_result.json').read_text())
    assert {g['match']:g['paired'] for g in original['matches']} == {
        k:v['count'] for k,v in by_game.items()}
    grids = [summarize(intervals,step) for step in (100,500,1000,2000)]
    for x in grids:
        assert x['missed_at_zero_phase'] == sum(
            v['zero_phase_missed'][x['period_ms']] for v in by_game.values())
    print(json.dumps(dict(unit='unit-garrison interval [enter,exit) in game ms',
                          count=len(intervals),actual_state_resampled=False,
                          simulation=grids,by_game=by_game),indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
