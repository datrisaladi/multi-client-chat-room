# Smart Entry Chat Application

A real-time, multi-client terminal chat room built using Python's raw `socket` and `threading` modules. It features persistent storage powered by a local SQLite database and an interactive **Smart Conversation Entry** system.

## 🚀 Key Features

* **Real-Time Messaging:** Fully multithreaded architecture allowing concurrent communication between multiple clients.
* **Smart Conversation Entry:** When joining, users aren't flooded with logs. Instead, they choose how they want to enter:
  * **`[1] Read Full History`:** Loads and prints the complete chat history in chronological order.
  * **`[2] Catch Up Summary`:** Displays a concise stats report, including:
    * Total missed messages count.
    * Conversation active time span.
    * Most active participants.
    * **Conversation Note:** A rule-based classifier that dynamically summarizes the tone/topic of the chat (greetings, jokes/laughter, technical debate, Q&A) based on the database content.
    * **Last Message Context:** The exact last message sent so you know where you left off.
  * **`[3] Join Live Only`:** Starts fresh with a join timestamp greeting.
* **Persistent SQLite Logging:** Messages are automatically recorded locally with timestamps.
* **Non-Blocking Handshake:** Spawns client threads immediately so slow connections or typing during handshake doesn't block other users from connecting.
* **Self-Cleaning Broadcaster:** Automatically cleans up dead/disconnected socket descriptors without crashing active chat sessions.

---

## 🛠️ Tech Stack & Requirements

* **Language:** Python 3.x
* **Core Modules:** `socket`, `threading`, `sqlite3`, `time`, `datetime` (all built-in, no external dependencies required).

---

## 💻 How to Run

### 1. Start the Server
First, run the central routing server:
```bash
python server.py
```

### 2. Connect Clients
Open one or more new terminal sessions and run the client script:
```bash
python client.py
```
Enter your desired username and pick an entry option to start chatting!
