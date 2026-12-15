<div align="center">

# Multi-Client Chat Room

**A real-time, multithreaded terminal chat room in pure Python, with persistent history and catch-up summaries.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://github.com/datrisaladi/multi-client-chat-room)
[![SQLite](https://img.shields.io/badge/SQLite-sqlite3-003B57?logo=sqlite&logoColor=white)](https://github.com/datrisaladi/multi-client-chat-room)
[![Dependencies](https://img.shields.io/badge/dependencies-standard%20library%20only-brightgreen)](https://github.com/datrisaladi/multi-client-chat-room)

</div>

---

## Overview

Multi-Client Chat Room is a terminal-based chat application. Several users connect to one central server and talk in a shared room at the same time.

It uses only Python's standard library:

- **TCP sockets** for networking
- **threading** for concurrency
- **sqlite3** for persistent chat history

New users don't have to land in the middle of a conversation with no context. When they join, they choose how to enter: read the full history, get a catch-up summary, or join live.

## Features

- **Real-time broadcasting.** The server relays each message to every other connected client and echoes a timestamped copy back to the sender.
- **Concurrent clients.** Each connection is handled in its own server thread, so clients never block each other.
- **Non-blocking client.** Separate receiver and sender threads let incoming messages appear while you type.
- **Persistent history.** Every message is stored in SQLite (`chat_history.db`) with a server-side timestamp and the sender's nickname. Join times are logged too.
- **Smart conversation entry.** After choosing a nickname, each user picks one of three options:
  - `[1] Read Full History` prints the complete chronological chat log.
  - `[2] Catch Up Summary` prints a statistical summary of the stored conversation:
    - total message count and the active time span
    - top three most active participants
    - top five trending words, with stop words filtered out
    - a one-line **conversation note** from a rule-based keyword classifier (greetings, laughter/jokes, technical talk, or questions)
    - the last message, so you know where the conversation left off
  - `[3] Join Live Only` starts from the current moment.
- **Join and leave notifications.** Other participants see `<nickname> joined the chat` and `<nickname> left the chat`.
- **Clean shutdown.** The client handles `Ctrl+C` and closes its socket. The server removes clients that disconnect.

## How It Works

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server (thread per client)
    participant DB as SQLite (chat_history.db)
    participant O as Other clients

    C->>S: TCP connect (127.0.0.1:5555)
    S->>C: "NICK"
    C->>S: nickname
    S->>C: Entry menu [1] / [2] / [3]
    C->>S: choice
    alt 1: Full history
        S->>DB: SELECT all messages
        DB-->>S: rows
        S->>C: full chat log
    else 2: Catch-up summary
        S->>DB: counts, top users, words, last message
        DB-->>S: stats
        S->>C: summary + conversation note
    else 3: Live only
        S->>C: "You joined at ..."
    end
    S->>DB: record join
    S->>O: "<nickname> joined the chat"
    loop Live chat
        C->>S: message
        S->>DB: save message + timestamp
        S->>O: [timestamp] nickname: message
        S->>C: echo [timestamp] nickname: message
    end
```

A client joins the broadcast list only **after** it picks an entry option, so live messages never interrupt the menu.

## Tech Stack

| Area | Tools |
| --- | --- |
| Language | Python 3 |
| Networking | `socket` (TCP, `AF_INET` / `SOCK_STREAM`) |
| Concurrency | `threading` |
| Persistence | `sqlite3` |
| External dependencies | None |

## Project Structure

```text
multi-client-chat-room/
├── server.py      # TCP server, per-client threads, broadcasting, SQLite history and catch-up summary
├── client.py      # Terminal client with separate receive / send threads
├── .gitignore     # Excludes the local chat_history.db, .vscode/ and __pycache__/
└── README.md
```

The SQLite database `chat_history.db` is created automatically in the working directory the first time the server starts. It contains a `messages` table and a `user_joins` table.

## Getting Started

### Prerequisites

- Python 3 (any recent version; no third-party packages needed)

### Installation

```bash
git clone https://github.com/datrisaladi/multi-client-chat-room.git
cd multi-client-chat-room
```

### Configuration

Both `server.py` and `client.py` define the connection settings at the top of the file:

```python
HOST = '127.0.0.1'
PORT = 5555
```

The defaults run everything on one machine. To chat across a network, change `HOST` in both files. On the server, use an address it can bind to, such as its LAN IP or `0.0.0.0`. On the client, use the server's IP.

### Usage

1. **Start the server:**

   ```bash
   python server.py
   ```

2. **Connect one or more clients**, each in its own terminal:

   ```bash
   python client.py
   ```

3. Enter a username, choose an entry mode (`1`, `2` or `3`), and start chatting. Press `Ctrl+C` to leave.

## Roadmap

These items are planned and not implemented yet:

- [ ] Per-user "missed since last visit" summaries based on the recorded join times
- [ ] Message framing for messages longer than the 1024-byte receive buffer
- [ ] Lock-protected client lists for thread-safe broadcasting
- [ ] Unique nickname enforcement and private messages
- [ ] Command-line options for host and port

## Contributing

Contributions, issues and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push the branch: `git push origin feature/your-feature`
5. Open a pull request.

## License

No license has been chosen yet.

## Author

**Datri Saranya Saladi**, B.Tech CSE (AI/ML), VIT-AP University

- GitHub: [@datrisaladi](https://github.com/datrisaladi)
- Portfolio: [datri.dev](https://datri.dev)
- LinkedIn: [datri-saranya-saladi](https://www.linkedin.com/in/datri-saranya-saladi/)
