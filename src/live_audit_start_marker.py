"""Live Audit Start Marker."""
import argparse
import json
import sys
from pathlib import Path
from datetime import time


def run(connection):
    """Build the panel from the connection and the recorder's ordered observations."""
    connected = time.fromisoformat(connection["connected"])
    previous, started = connected, None
    snapshots = []
    for update in connection["updates"]:
        instant = time.fromisoformat(update["at"])
        active = update["recording"]
        if instant < previous or type(active) is not bool:
            raise ValueError("use ordered recorder updates with boolean recording state")
        previous = instant
        panel = {"at": update["at"], "status": "not-observed", "started": None}
        if active:
            if started is None:
                started = instant
            panel.update(status="partial" if started > connected else "covered",
                         started=started.isoformat(timespec="seconds"))
            if started > connected:
                panel["uncovered"] = [connected.isoformat(timespec="seconds"), panel["started"]]
        elif started is not None:
            raise ValueError("this panel supports one continuous recording")
        snapshots.append(panel)
    return snapshots


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
