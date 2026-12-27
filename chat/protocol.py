"""Shared by server and client. One message = one line of UTF-8 ending in '\\n'.

WHY: TCP is a byte stream with no message borders. One send() can arrive in two
pieces, or two sends can arrive glued together. So we buffer bytes and cut at '\\n'.
"""

PORT = 5087
MAX_LINE = 4096  # bytes; stops someone filling our memory with one endless line


def send_line(sock, text):
    """Send one message. sendall() keeps going until every byte is handed to TCP."""
    sock.sendall((text.replace("\n", " ") + "\n").encode("utf-8"))


def read_lines(sock):
    """Yield complete messages until the other side closes the connection."""
    buffer = b""
    while True:
        chunk = sock.recv(1024)
        if not chunk:  # empty bytes = the other side closed (TCP FIN)
            return
        buffer += chunk
        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            if len(line) > MAX_LINE:
                raise ValueError("line too long")
            yield line.decode("utf-8", errors="replace").rstrip("\r")
        if len(buffer) > MAX_LINE:
            raise ValueError("line too long")
