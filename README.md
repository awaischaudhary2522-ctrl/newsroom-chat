# Newspaper Office Network and Newsroom Chat

A two-site newspaper network built in Cisco Packet Tracer, plus a multi-client TCP chat written with the Python standard library.
Project for CSC-203L Computer Networks Lab, UET Lahore.

![Logical topology](docs/images/d_topo.png)

## Features

**Network (simulated)**
- VLSM addressing from 10.87.0.0/16
- Four VLANs with router-on-a-stick
- Two-area OSPF, static default routes, eBGP (AS 65087 to AS 100)
- DNS, HTTP and DHCP
- SSH v2 and sticky port security

**Chat (real devices)**
- One server, many clients, TCP port 5087
- Group and private messages, user list, join and leave notices
- Unique names, round-trip timing with `/ping`
- Survives dropped connections and oversized input

## Quick start

Needs Python 3. No packages to install.

```bash
# server
python3 chat/server.py

# each client, in another terminal or on another device on the same network
python3 chat/client.py <server-ip>
```

For clients on other devices, open the port on the server first (Fedora):

```bash
sudo firewall-cmd --add-port=5087/tcp   # lasts until reboot
ip -4 -br addr                          # shows the server IP
```

| Command | Action |
|---|---|
| plain text | message everyone |
| `/pm <name> <text>` | private message |
| `/list` | who is online |
| `/ping` | round-trip time |
| `/quit` | leave |

## Protocol

One UTF-8 line per message, ending in `\n`. TCP is a byte stream, so the receiver buffers until it sees the newline.

| Message | Direction | Meaning |
|---|---|---|
| `NAME name` | client to server | request a name |
| `OK name` / `ERR reason` | server to client | accepted or refused |
| `MSG text` / `MSG from text` | both | group message |
| `PM to text` / `PM from text` | both | private message |
| `LIST` / `USERS a,b` | both | online users |
| `PING stamp` / `PONG stamp` | both | round-trip time |
| `JOIN name` / `LEAVE name` | server to client | notices |
| `QUIT` | client to server | disconnect |

## Network

Open [`network/Project_Group01_Newspaper.pkt`](network/Project_Group01_Newspaper.pkt) in Cisco Packet Tracer 9.0 or newer and wait for the links to turn green. Device configurations are in [`network/configs`](network/configs). The passwords in them are lab-only examples.

![Packet Tracer workspace](docs/images/topo.png)

## Tests

```bash
python3 -m unittest discover tests -v
```

## Limitations

Traffic is not encrypted and there is no login, so use it only on a trusted network. NAT is not configured in the simulation.

## Author

Muhammad Awais Chaudhry, BSc Data Science, UET Lahore.

An AI assistant (Claude, by Anthropic) wrote the chat code and device configurations. I built the Packet Tracer network and ran the tests on my own devices.
