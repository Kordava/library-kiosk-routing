"""Library Kiosk Routing."""
import argparse
import json
import sys
from pathlib import Path


class Kiosk:
    """Accept local reading requests and acknowledge receipt."""

    def __init__(self, name):
        """Create an available kiosk with no received requests."""
        self.name = name
        self.available = True
        self.handled = 0

    def serve(self):
        """Count and acknowledge one request at this healthy kiosk."""
        self.handled += 1
        return self.name

def run(scenario):
    """Route synthetic requests through the configured kiosks in round-robin order."""
    group = scenario["group"]
    if not group or len(set(group)) != len(group):
        raise ValueError("expected a nonempty group of distinct kiosks")
    kiosks = {name: Kiosk(name) for name in group}
    cursor = 0
    routes, availability = [], []
    for action, *args in scenario["actions"]:
        if action == "dispatch" and not args:
            selected = None
            for _ in group:
                kiosk = kiosks[group[cursor]]
                cursor = (cursor + 1) % len(group)
                if kiosk.available:
                    selected = kiosk.serve()
                    break
            routes.append(selected)
        elif action in {"offline", "online"} and len(args) == 1 and args[0] in group:
            kiosks[args[0]].available = action == "online"
            availability.append({"excluded": sorted(name for name, kiosk in kiosks.items()
                                                   if not kiosk.available)})
        else:
            raise ValueError("invalid kiosk action")
    return {"routes": routes, "availability": availability,
            "handled": {name: kiosk.handled for name, kiosk in kiosks.items()}}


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
