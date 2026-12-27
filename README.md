# Newsroom chat (CSC-203L)
Multi-client TCP chat, Python 3 standard library only, port 5087.

## Run
Server (Fedora laptop):

    sudo firewall-cmd --add-port=5087/tcp     # open until reboot
    ip -4 -br addr                            # note the Wi-Fi address
    python3 server.py

Each client (needs client.py and protocol.py), on the same Wi-Fi or hotspot:

    python3 client.py <server-ip>

Commands: plain text = everyone, /pm <name> <text>, /list, /ping, /quit

## Protocol (one UTF-8 line per message, ends with \n)
| Message | Direction | Example | Receiver does |
|---|---|---|---|
| NAME name | C to S | NAME ali | checks it is valid and free |
| OK name | S to C | OK ali | starts chatting |
| ERR reason | S to C | ERR that name is taken | shows the reason |
| MSG text | C to S | MSG story filed | sends it to all others |
| MSG from text | S to C | MSG ali story filed | shows it |
| PM to text | C to S | PM sara check page 2 | forwards to that user only |
| PM from text | S to C | PM ali check page 2 | shows it as private |
| LIST | C to S | LIST | replies USERS |
| USERS names | S to C | USERS ali,sara | shows the list |
| PING stamp | C to S | PING 123.45 | echoes PONG |
| PONG stamp | S to C | PONG 123.45 | prints round-trip time |
| JOIN name / LEAVE name | S to C | JOIN sara | shows a notice |
| QUIT | C to S | QUIT | closes, tells others |

Why TCP: chat messages must arrive complete and in order. UDP guarantees neither.
