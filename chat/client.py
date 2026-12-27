"""Newsroom chat client. Run: python3 client.py <server-ip>"""
import os
import socket
import sys
import threading
import time

from protocol import PORT, read_lines, send_line

HELP = "Type to chat. /pm <name> <text>  /list  /ping  /quit"


def show(line):
    kind, _, rest = line.partition(" ")
    who, _, text = rest.partition(" ")
    if kind == "MSG":
        print(f"{who}: {text}")
    elif kind == "PM":
        print(f"(private) {who}: {text}")
    elif kind == "JOIN":
        print(f"* {who} joined")
    elif kind == "LEAVE":
        print(f"* {who} left")
    elif kind == "USERS":
        print(f"* online: {rest}")
    elif kind == "PONG":
        ms = (time.perf_counter() - float(rest)) * 1000
        print(f"* round trip: {ms:.2f} ms")
    else:
        print(f"* {rest}")


def receive(lines):
    """Background thread: print whatever arrives while the user is typing."""
    try:
        for line in lines:
            show(line)
    except (OSError, ValueError):
        pass
    print("\n* connection to server lost")
    os._exit(1)  # the main thread is stuck in input(), so end the whole program


def login(sock, lines):
    """Ask for a name until the server accepts it."""
    while True:
        send_line(sock, "NAME " + input("Your name: ").strip())
        reply = next(lines, None)
        if reply is None:
            raise ConnectionError("server closed the connection")
        if reply.startswith("OK "):
            return
        show(reply)


def to_message(typed):
    """Turn what the user typed into a protocol message (None = do nothing)."""
    if not typed.strip():
        return None
    if not typed.startswith("/"):
        return f"MSG {typed}"
    command, _, rest = typed.partition(" ")
    if command == "/pm" and " " in rest.strip():
        return f"PM {rest.strip()}"
    if command == "/list":
        return "LIST"
    if command == "/ping":
        return f"PING {time.perf_counter()}"
    if command == "/quit":
        return "QUIT"
    print(HELP)
    return None


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else input("Server IP: ").strip()
    try:
        sock = socket.create_connection((host, PORT), timeout=5)
        sock.settimeout(None)  # the timeout was only for connecting
    except OSError as error:
        raise SystemExit(f"Cannot reach {host}:{PORT} ({error}). Is the server on?")
    lines = read_lines(sock)
    try:
        login(sock, lines)
        print(HELP)
        threading.Thread(target=receive, args=(lines,), daemon=True).start()
        while True:
            message = to_message(input())
            if message is None:
                continue
            send_line(sock, message)
            if message == "QUIT":
                break
    except (KeyboardInterrupt, EOFError):
        print()
    except OSError as error:
        print(f"* connection problem: {error}")
    finally:
        sock.close()


if __name__ == "__main__":
    main()
