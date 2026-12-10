"""Phone push alerts through ntfy.sh (free, no account): the owner installs the ntfy app and subscribes to the
topic in config/pipeline.json `ntfy_topic` (docs/17-scheduler.md, 'Alerts'). Used by the clock loop (a slot
over 15 min late), instagram.yml (a failed post) and the watchdog (problems appear or clear).

  python -m reelmaker.notify "title" "message" [high|default|low]
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def topic() -> str | None:
    if os.environ.get("NTFY_TOPIC"):
        return os.environ["NTFY_TOPIC"]
    try:
        return json.loads((ROOT / "config" / "pipeline.json").read_text()).get("ntfy_topic") or None
    except (OSError, ValueError):
        return None


def push(title: str, message: str, priority: str = "high", tags: str = "warning") -> bool:
    t = topic()
    if not t:
        print("(no ntfy_topic: alert not sent)", title)
        return False
    req = urllib.request.Request(f"https://ntfy.sh/{t}", data=message[:3000].encode(), method="POST",
                                 headers={"Title": title[:200], "Priority": priority, "Tags": tags})
    try:
        urllib.request.urlopen(req, timeout=15).read()
        print("alert sent:", title)
        return True
    except Exception as e:  # an alert must never break the job that sends it
        print("alert FAILED:", title, str(e)[:150])
        return False


if __name__ == "__main__":
    a = sys.argv[1:]
    push(a[0], a[1] if len(a) > 1 else a[0], a[2] if len(a) > 2 else "high")
