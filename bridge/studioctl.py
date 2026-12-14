"""studioctl — watch and steer Agent Studio workers from a terminal.

  python bridge/studioctl.py watch                 live view (Ctrl+C to quit)
  python bridge/studioctl.py ps [--active]         list workers
  python bridge/studioctl.py log <worker> [-n 40]  a worker's activity
  python bridge/studioctl.py pause  <target>       hold at the next tool call (no tokens used)
  python bridge/studioctl.py resume <target>
  python bridge/studioctl.py stop   <target>       tell it to stop and report
  python bridge/studioctl.py say    <target> "new instructions"   redirect

target = a worker id (from ps), all, type:<agent>, dept:<name> or project:<slug>
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runtime as rt  # noqa: E402
from studio_bridge import worker_activity, workers_list  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="studioctl", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    ps = sub.add_parser("ps")
    ps.add_argument("--active", action="store_true")
    ps.add_argument("--project")
    log = sub.add_parser("log")
    log.add_argument("worker")
    log.add_argument("-n", type=int, default=40)
    for name in ("pause", "resume", "stop"):
        sub.add_parser(name).add_argument("target")
    say = sub.add_parser("say")
    say.add_argument("target")
    say.add_argument("message", nargs="+")
    watch = sub.add_parser("watch")
    watch.add_argument("--every", type=float, default=2.0)
    args = parser.parse_args(argv)

    if args.cmd == "ps":
        print(workers_list(args.project, args.active))
    elif args.cmd == "log":
        print(worker_activity(args.worker, args.n))
    elif args.cmd in ("pause", "resume", "stop", "say"):
        action = "redirect" if args.cmd == "say" else args.cmd
        message = " ".join(getattr(args, "message", []) or [])
        entry = rt.order(args.target, action, message, by="studioctl")
        print(f"{action} → {args.target} (order {entry['seq']}); takes effect at its next tool call.")
    elif args.cmd == "watch":
        try:
            while True:
                os.system("cls" if os.name == "nt" else "clear")
                print(f"Agent Studio workers · {time.strftime('%H:%M:%S')} · Ctrl+C to quit\n")
                print(workers_list(active_only=False))
                time.sleep(args.every)
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # friendly one-line errors
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)
