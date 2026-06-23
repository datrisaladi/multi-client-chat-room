# Multi-Client Chat Room

A real-time, multithreaded terminal chat program built in Python. This project allows multiple users to connect to a central server and chat concurrently in a shared room.

---

## 🛠️ Technologies & Concepts Used

To build this chat room, we used Python's built-in standard libraries without requiring any external dependencies:

* **TCP Sockets (`socket` module):** 
  * Establishes reliable, persistent TCP connections (`AF_INET`, `SOCK_STREAM`) between the server and multiple clients.
* **Multithreading (`threading` module):**
  * **On the Server:** Every incoming client connection is automatically handed off to a dedicated background thread so they can all communicate simultaneously without blocking each other.
  * **On the Client:** Split into a background receiver thread and a sender thread. This allows you to receive incoming chat messages instantly while you are typing.
* **SQLite Database (`sqlite3` module):**
  * Persistently saves every message, sender nickname, and timestamp to a local `chat_history.db` database.
* **Network Handshaking:**
  * Implemented an async protocol handshake during client connection to register nicknames asynchronously without blocking the main server accept loop.

---

## 🚀 Key Features

* **Real-Time Broadcasting:** Messages sent by any user are immediately broadcast to all other active chat room members.
* **Persistent History Logging:** All messages are stamped with the server time and saved locally.
* **Smart Conversation Entry:** When new users join, they are presented with a selection menu to decide how they want to catch up:
  * **`[1] Read Full History`:** Prints the complete chronological chat log from the database.
  * **`[2] Catch Up Summary`:** Displays a smart statistical note of missed items:
    * Total missed messages count.
    * Conversation active time span.
    * Most active participants.
    * **Conversation Note:** A rule-based keyword classifier that dynamically analyzes previous chat content and summarizes the tone of the chat in a single sentence (e.g. greeting each other, coding/running commands, jokes/laughter).
    * **Last Message Context:** The last message sent in the chat so you know where you left off.
  * **`[3] Join Live Only`:** Starts chatting immediately from the current time.
* **Graceful Exit Traps:** The client captures KeyboardInterrupts (`Ctrl + C`) and automatically closes active socket descriptors to clean up background processes.

---

## 💻 How to Run

### 1. Start the Server
Run the central chat server from your terminal:
```bash
python server.py
```

### 2. Connect Clients
Open one or more separate terminal windows and run the client script:
```bash
python client.py
```
Choose a username, select your entry mode, and start chatting!
