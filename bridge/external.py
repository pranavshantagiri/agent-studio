"""Serial, resumable queue for an existing trusted Git checkout."""

import argparse
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager

import providers
from relay_runtime import Worker


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


@contextmanager
def writer(path):
    # OS releases the lock even if Studio is interrupted.
    with path.open("a+b") as stream:
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("Studio already has a writer in this checkout") from exc
        yield


def queue(directory):
    db = sqlite3.connect(directory / "jobs.sqlite", isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY, task TEXT, provider TEXT, review INTEGER,
        branch TEXT, state TEXT DEFAULT 'queued', head TEXT, changes TEXT)""")
    db.execute("CREATE TABLE IF NOT EXISTS pairs (id INTEGER PRIMARY KEY)")
    return db


def relay(root, provider, task, review, report, cancel):
    with tempfile.TemporaryDirectory(prefix="studio-") as folder:
        events, stop = Path(folder) / "events", Path(folder) / "stop"
        events.touch()
        env = dict(
            os.environ, STUDIO_RELAY_EVENTS=str(events), STUDIO_RELAY_STOP=str(stop)
        )
        cmd = ["node", "scripts/relay.mjs", provider]
        if review:
            cmd.append("--review")
        cmd.append(task)
        status = "failed"
        with (
            events.open(encoding="utf-8") as stream,
            subprocess.Popen(cmd, cwd=root, env=env) as proc,
        ):
            try:
                while True:
                    done = proc.poll() is not None
                    while True:
                        pos = stream.tell()
                        line = stream.readline()
                        if not line.endswith("\n"):
                            stream.seek(pos)
                            break
                        event = json.loads(line)
                        status = event["status"]
                        report(event["provider"], status)
                    if done:
                        break
                    if cancel():
                        stop.touch()
                    time.sleep(0.2)
            finally:
                if proc.poll() is None:
                    stop.touch()
                    proc.wait()
        if status in ("quota", "stopped"):
            return status
        return (
            "completed" if status == "completed" and proc.returncode == 0 else "failed"
        )


def execute(db, root, job, backend):
    project = re.sub("[^a-z0-9-]", "-", root.name.lower())[:63].strip("-") or "repo"
    provider, task = job["provider"], job["task"]
    worker = None
    mode = "running"
    interrupted = False

    def record(state):
        db.execute(
            "UPDATE jobs SET state=?,provider=?,task=?,head=?,changes=? WHERE id=?",
            (
                state,
                provider,
                task,
                git(root, "rev-parse", "HEAD"),
                git(root, "status", "--short"),
                job["id"],
            ),
        )

    def report(name, state):
        nonlocal worker, provider
        if worker is None or name != provider:
            provider = name
            worker = Worker(project, task, provider, str(job["id"]))
        if state == "stopped" and interrupted:
            return
        if state != "completed":
            record(state)
        worker.update(state, f"Task {job['id']} / {name} / {state}")

    def cancel():
        nonlocal mode, task, interrupted
        for action, message in worker.orders():
            if mode == "stopped":
                break
            if action == "redirect":
                task = message.strip()
                mode = "paused"
                record(mode)
                worker.ack_redirects()
                print("Replacement task saved. Resume to apply.", flush=True)
            elif action in ("pause", "resume", "stop"):
                mode = {"pause": "paused", "resume": "running", "stop": "stopped"}[
                    action
                ]
            if mode != "running":
                interrupted = True
        return interrupted

    try:
        while True:
            interrupted = False
            report(provider, "running")
            if not cancel():
                prompt = (
                    "Inspect partial edits and verify progress before continuing. "
                    if job["state"] != "queued"
                    else ""
                ) + task
                result = backend(
                    root, provider, prompt, bool(job["review"]), report, cancel
                )
                if not interrupted:
                    if result == "completed":
                        paired = (
                            not job["review"]
                            and db.execute(
                                "SELECT 1 FROM pairs WHERE id=?", (job["id"],)
                            ).fetchone()
                        )
                        if paired:
                            reviewer = "claude" if provider == "codex" else "codex"
                            audit = (
                                "Independently review the resulting files for defects and missing tests. Report findings only. Original scope: "
                                + task
                            )
                            db.execute(
                                "UPDATE jobs SET provider=?,task=?,review=1,state='queued' WHERE id=?",
                                (reviewer, audit, job["id"]),
                            )
                        else:
                            record("completed")
                    report(provider, result)
                    return result
            if mode == "paused":
                report(provider, mode)
                while mode == "paused":
                    time.sleep(0.3)
                    cancel()
            if mode == "stopped":
                interrupted = False
                report(provider, mode)
                return mode
            job = db.execute("SELECT * FROM jobs WHERE id=?", (job["id"],)).fetchone()
    except (Exception, KeyboardInterrupt):
        if worker:
            report(provider, "failed")
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["add", "run", "pair", "next", "resume", "status", "skip"]
    )
    parser.add_argument("task", nargs="?")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--provider", choices=["codex", "claude"])
    parser.add_argument("--review", action="store_true")
    parser.add_argument(
        "--sherpa-relay",
        action="store_true",
        help="Use the trusted checkout's scripts/relay.mjs",
    )
    args = parser.parse_args(argv)
    if args.action != "status" and (
        os.getenv("STUDIO_RELAY") or os.getenv("SHERPA_RELAY")
    ):
        parser.error("Agents cannot launch nested Studio tasks")
    root = Path(git(args.repo, "rev-parse", "--show-toplevel"))
    directory = Path(git(root, "rev-parse", "--absolute-git-dir")) / "agent-studio"
    directory.mkdir(exist_ok=True)
    branch = git(root, "branch", "--show-current")
    db = queue(directory)
    try:
        if args.action == "status":
            for row in db.execute("SELECT * FROM jobs ORDER BY id DESC LIMIT 30"):
                print(
                    row["id"],
                    row["state"],
                    row["provider"],
                    row["branch"],
                    "review" if row["review"] else "edit",
                    row["task"][:140],
                )
            return 0
        if not branch:
            parser.error("Check out a branch first.")
        if args.action in ("add", "run", "pair"):
            if args.action == "pair" and args.review:
                parser.error("pair starts with an implementation")
            if not args.task or not args.task.strip() or len(args.task) > 7500:
                parser.error("Provide a task of 1 to 7500 characters")
            with db:
                db.execute("BEGIN IMMEDIATE")
                ident = db.execute(
                    "INSERT INTO jobs(task,provider,review,branch) VALUES(?,?,?,?)",
                    (args.task, args.provider or "codex", args.review, branch),
                ).lastrowid
                if args.action == "pair":
                    db.execute("INSERT INTO pairs VALUES(?)", (ident,))
            print("Queued", ident, flush=True)
            if args.action == "add":
                return 0
        elif args.task or args.review:
            parser.error("Only add and run accept a new task or review flag")
        with writer(directory / "writer.lock"):
            job = db.execute(
                "SELECT * FROM jobs WHERE state NOT IN ('completed','skipped') ORDER BY id LIMIT 1"
            ).fetchone()
            if not job:
                print("No pending tasks")
                return 0
            if args.action in ("run", "pair") and ident != job["id"]:
                raise RuntimeError(
                    "Task queued behind earlier work. Check status first."
                )
            if args.action == "skip":
                db.execute("UPDATE jobs SET state='skipped' WHERE id=?", (job["id"],))
                print("Skipped", job["id"])
                return 0
            if job["branch"] != branch:
                raise RuntimeError("Switch back to branch " + job["branch"])
            if args.action != "resume" and job["state"] != "queued":
                raise RuntimeError(
                    "Unfinished task. Check the diff and use resume or skip."
                )
            job = dict(job)
            if args.provider:
                job["provider"] = args.provider
            backend = relay if args.sherpa_relay else providers.run
            result = execute(db, root, job, backend)
            if (
                result == "completed"
                and not job["review"]
                and db.execute(
                    "SELECT 1 FROM pairs WHERE id=?", (job["id"],)
                ).fetchone()
            ):
                pending = db.execute(
                    "SELECT * FROM jobs WHERE id=?", (job["id"],)
                ).fetchone()
                if git(root, "branch", "--show-current") != branch:
                    raise RuntimeError("Branch changed before review")
                result = execute(db, root, pending, backend)
            print("Studio task", job["id"], result)
            return 0 if result == "completed" else 1
    finally:
        db.close()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, subprocess.CalledProcessError, sqlite3.Error) as exc:
        sys.exit(str(exc))
