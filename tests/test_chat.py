"""End-to-end tests: start a real server, talk to it over TCP.

Run from the repo root: python3 -m unittest discover tests -v
(Port 5087 must be free.)
"""
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path

CHAT = Path(__file__).resolve().parent.parent / "chat"
sys.path.insert(0, str(CHAT))

from protocol import PORT, read_lines, send_line  # noqa: E402


class ChatTest(unittest.TestCase):
    def setUp(self):
        self.server = subprocess.Popen([sys.executable, str(CHAT / "server.py")],
                                       stdout=subprocess.DEVNULL)
        self.addCleanup(self.server.wait)
        self.addCleanup(self.server.terminate)
        for _ in range(50):  # wait until the server accepts connections
            try:
                socket.create_connection(("127.0.0.1", PORT), timeout=1).close()
                return
            except OSError:
                time.sleep(0.1)
        self.fail("server did not start")

    def connect(self, name=None):
        sock = socket.create_connection(("127.0.0.1", PORT), timeout=3)
        self.addCleanup(sock.close)
        lines = read_lines(sock)
        if name:
            send_line(sock, f"NAME {name}")
            self.assertEqual(next(lines), f"OK {name}")
        return sock, lines

    def test_duplicate_name_rejected(self):
        self.connect("ali")
        sock, lines = self.connect()
        send_line(sock, "NAME ALI")
        self.assertTrue(next(lines).startswith("ERR"))

    def test_group_private_and_list(self):
        a, a_in = self.connect("ali")
        _, b_in = self.connect("sara")
        self.assertEqual(next(a_in), "JOIN sara")
        send_line(a, "MSG hi all")
        self.assertEqual(next(b_in), "MSG ali hi all")
        send_line(a, "PM sara secret")
        self.assertEqual(next(b_in), "PM ali secret")
        send_line(a, "LIST")
        self.assertEqual(next(a_in), "USERS ali,sara")

    def test_split_and_glued_messages(self):
        sock, lines = self.connect("ali")
        sock.sendall(b"PI")
        time.sleep(0.1)
        sock.sendall(b"NG 1\nPING 2\n")
        self.assertEqual([next(lines), next(lines)], ["PONG 1", "PONG 2"])

    def test_dropped_and_abusive_clients_are_removed(self):
        a, a_in = self.connect("ali")
        b, _ = self.connect("bo")
        self.assertEqual(next(a_in), "JOIN bo")
        b.close()
        self.assertEqual(next(a_in), "LEAVE bo")
        c, _ = self.connect("cy")
        self.assertEqual(next(a_in), "JOIN cy")
        send_line(c, "x" * 9000)  # longer than the limit
        self.assertEqual(next(a_in), "LEAVE cy")


if __name__ == "__main__":
    unittest.main()
