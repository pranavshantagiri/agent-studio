"""Optional read-only Twitch chat for audience polls (anonymous IRC, no token, no sending).

The only thing taken from chat is a vote: a message that is exactly `!vote N` (N = 1-9)
becomes polls.vote(username, N-1). Every other line is dropped on the floor; no chat text is
stored, logged or forwarded anywhere.
"""
from __future__ import annotations

import random
import re
import socket
import ssl
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import polls  # noqa: E402

HOST, PORT_TLS = "irc.chat.twitch.tv", 6697
VOTE = re.compile(r"^!vote\s+([1-9])\b")
CHANNEL = re.compile(r"^[A-Za-z0-9_]{1,25}$")
MAX_LINE = 2048


def parse_privmsg(line: str):
    """':nick!nick@nick.tmi.twitch.tv PRIVMSG #chan :text' -> (nick, text), else None. Tags allowed."""
    if len(line) > MAX_LINE:
        return None
    if line.startswith("@"):  # IRCv3 tags
        _, _, line = line.partition(" ")
    if not line.startswith(":"):
        return None
    prefix, _, rest = line[1:].partition(" ")
    command, _, rest = rest.partition(" ")
    if command != "PRIVMSG":
        return None
    _, sep, text = rest.partition(" :")
    nick = prefix.split("!", 1)[0]
    if not sep or not nick:
        return None
    return nick, text


def parse_vote(text: str):
    """'!vote 3' -> 2 (zero-based option index); anything else -> None."""
    match = VOTE.match(text or "")
    return int(match[1]) - 1 if match else None


def handle_line(line: str, vote=None) -> bool:
    """Process one IRC line; returns True if it was a vote that was accepted."""
    msg = parse_privmsg(line)
    if not msg:
        return False
    index = parse_vote(msg[1])
    if index is None:
        return False
    return bool((vote or polls.vote)(msg[0], index))


class TwitchReader(threading.Thread):
    def __init__(self, channel: str, vote=None, connect=None):
        super().__init__(daemon=True, name="twitch-chat")
        channel = channel.lstrip("#").lower()
        if not CHANNEL.match(channel):
            raise ValueError("invalid Twitch channel name")
        self.channel, self.vote = channel, vote
        self._connect = connect or self._tls_connect
        self._halt = threading.Event()
        self._sock = None
        self.status = "starting"

    @staticmethod
    def _tls_connect():
        raw = socket.create_connection((HOST, PORT_TLS), timeout=15)
        return ssl.create_default_context().wrap_socket(raw, server_hostname=HOST)

    def stop(self) -> None:
        self._halt.set()
        try:
            if self._sock:
                self._sock.close()
        except OSError:
            pass

    def run(self) -> None:
        delay = 2
        while not self._halt.is_set():
            try:
                self._session()
                delay = 2
            except (OSError, ValueError):
                pass
            self.status = "reconnecting"
            if self._halt.wait(delay):
                break
            delay = min(delay * 2, 60)
        self.status = "stopped"

    def _session(self) -> None:
        sock = self._sock = self._connect()
        sock.settimeout(30)
        sock.sendall(f"NICK justinfan{random.randint(10000, 99999)}\r\nJOIN #{self.channel}\r\n".encode())
        self.status = "connected"
        buf = b""
        while not self._halt.is_set():
            try:
                chunk = sock.recv(4096)
            except socket.timeout:
                continue
            if not chunk:
                return  # server closed: reconnect
            buf += chunk
            if len(buf) > 65536:
                buf = b""
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                line = raw.decode("utf-8", "replace").rstrip("\r")
                if line.startswith("PING"):
                    sock.sendall(b"PONG" + line[4:].encode() + b"\r\n")
                else:
                    handle_line(line, self.vote)
