#!/usr/bin/env python3

import json
import sys
from pathlib import Path

from chfb_agent_swarm.seal_observation import hash_seal_observation_v0


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: hash_seal_observation.py <observed.json>", file=sys.stderr)
        sys.exit(1)

    path = Path(sys.argv[1])
    obs = json.loads(path.read_text(encoding="utf-8"))
    print(hash_seal_observation_v0(obs))


if __name__ == "__main__":
    main()
