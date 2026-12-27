"""Newsroom chat server. Run: python3 server.py"""
import re
import socket
import threading

from protocol import PORT, read_lines, send_line

NAME_RULE = re.compile(r"[A-Za-z0-9_]{1,16}")

clients = {}                     # name -> Client
clients_lock = threading.Lock()  # many threads touch the dict, one at a time


class Client:
    def __init__(self, sock):
        self.sock = sock
        self.name = None
        self.send_lock = threading.Lock()  # stops two threads mixing their bytes

    def send(self, text):
        try:
            with self.send_lock:
                send_line(self.sock, text)
        except OSError:
            pass  # dead client; its own thread will clean it up


def broadcast(text, skip=None):
    with clients_lock:
        targets = [c for c in clients.values() if c is not skip]
    for client in targets:  # send OUTSIDE the lock so others are not held up
        client.send(text)


def register(client, line):
    """First message must be 'NAME <name>'. Returns True once the name is taken."""
    command, _, name = line.partition(" ")
    if command != "NAME" or not NAME_RULE.fullmatch(name):
        client.send("ERR name must be 1-16 letters, numbers or _")
        return False
    with clients_lock:  # check AND insert together, so two users cannot both win
        if name.lower() in (n.lower() for n in clients):
            client.send("ERR that name is taken")
            return False
        client.name = name
        clients[name] = client
    client.send(f"OK {name}")
    broadcast(f"JOIN {name}", skip=client)
    print(f"[+] {name} joined")
    return True


def handle_command(client, line):
    """Handle one message. Returns False when the client wants to leave."""
    command, _, rest = line.partition(" ")
    if command == "MSG" and rest.strip():
        broadcast(f"MSG {client.name} {rest}", skip=client)
    elif command == "PM":
        target_name, _, text = rest.partition(" ")
        with clients_lock:
            target = clients.get(target_name)
        if target is None:
            client.send(f"ERR no user called {target_name}")
        elif not text.strip():
            client.send("ERR empty private message")
        else:
            target.send(f"PM {client.name} {text}")
    elif command == "LIST":
        with clients_lock:
            names = ",".join(sorted(clients))
        client.send(f"USERS {names}")
    elif command == "PING":
        client.send(f"PONG {rest}")  # echo back, used to measure round-trip time
    elif command == "QUIT":
        return False
    else:
        client.send("ERR unknown or empty command")
    return True


def serve_client(sock, address):
    """Runs in its own thread, so one slow client does not freeze the rest."""
    client = Client(sock)
    print(f"[*] connection from {address[0]}:{address[1]}")
    try:
        for line in read_lines(sock):
            if client.name is None:
                register(client, line)
            elif not handle_command(client, line):
                break
    except (OSError, ValueError) as error:  # dropped link or garbage input
        print(f"[!] {address[0]}: {error}")
    finally:  # runs however the client left
        if client.name:
            with clients_lock:
                clients.pop(client.name, None)
            broadcast(f"LEAVE {client.name}")
            print(f"[-] {client.name} left")
        sock.close()


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:  # IPv4 + TCP
        # lets you restart at once instead of "Address already in use"
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            server.bind(("0.0.0.0", PORT))  # 0.0.0.0 = every network card
        except OSError as error:
            raise SystemExit(f"Cannot use port {PORT}: {error}")
        server.listen()
        print(f"Chat server listening on port {PORT}. Ctrl+C to stop.")
        try:
            while True:
                sock, address = server.accept()  # waits for the 3-way handshake
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                threading.Thread(target=serve_client, args=(sock, address),
                                 daemon=True).start()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()
