import socket
import threading
import sqlite3
import time
from datetime import datetime

HOST = '127.0.0.1'
PORT = 5555
DB_FILE = 'chat_history.db'

class HistoryManager:
    def __init__(self, db_file):
        self.db_file = db_file
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        # Message history table with explicit timestamp column
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                nickname TEXT NOT NULL,
                message TEXT NOT NULL
            )
        ''')
        # User join log table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_joins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nickname TEXT NOT NULL,
                join_time TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def record_join(self, nickname):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        join_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('INSERT INTO user_joins (nickname, join_time) VALUES (?, ?)', (nickname, join_time))
        conn.commit()
        conn.close()
        return join_time

    def save_message(self, nickname, message):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('INSERT INTO messages (nickname, message, timestamp) VALUES (?, ?, ?)', (nickname, message, timestamp))
        conn.commit()
        conn.close()
        return timestamp

    def get_full_history(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('SELECT timestamp, nickname, message FROM messages ORDER BY id ASC')
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_catch_up_summary(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        # 1. Total messages in history
        cursor.execute('SELECT COUNT(*) FROM messages')
        total_missed = cursor.fetchone()[0]
        
        if total_missed == 0:
            conn.close()
            return {
                "total_missed": 0,
                "first_time": None,
                "last_time": None,
                "top_participants": [],
                "trending_words": [],
                "last_message": None
            }
        
        # 2. First and last message timestamps
        cursor.execute('SELECT timestamp FROM messages ORDER BY id ASC LIMIT 1')
        first_time = cursor.fetchone()[0]
        
        cursor.execute('SELECT timestamp FROM messages ORDER BY id DESC LIMIT 1')
        last_time = cursor.fetchone()[0]
        
        # 3. Top active participants (up to 3)
        cursor.execute('''
            SELECT nickname, COUNT(*) as msg_count 
            FROM messages 
            GROUP BY nickname 
            ORDER BY msg_count DESC 
            LIMIT 3
        ''')
        top_participants = cursor.fetchall()
        
        # 4. Trending words (excluding common stop words / noise)
        cursor.execute('SELECT message FROM messages')
        all_messages = cursor.fetchall()
        
        stop_words = {
            'the', 'a', 'an', 'and', 'but', 'or', 'on', 'in', 'at', 'to', 'for', 'of', 'with', 
            'is', 'am', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them',
            'my', 'your', 'his', 'its', 'our', 'their', 'this', 'that', 'these', 'those',
            'hey', 'hello', 'hii', 'hi', 'yep', 'yepp', 'yo', 'whatsappp', 'whatsapp', 'whats', 'whatsapp',
            'up', 'down', 'out', 'in', 'get', 'gud', 'mrngg', 'mrng'
        }
        
        word_counts = {}
        # Simple heuristic classification sets
        greetings = {'hi', 'hii', 'hello', 'hey', 'whatsapp', 'whatsappp', 'whats', 'sup', 'morning', 'mrng', 'gud', 'mrngg'}
        laughter = {'lol', 'loll', 'haha', 'hahhh', 'hahaha', 'joke', 'jokes', 'funny'}
        tech = {'python', 'taskkill', 'exe', 'run', 'cmd', 'terminal', 'command', 'error', 'bug', 'code', 'server', 'client'}
        questions = {'why', 'how', 'what', 'where', 'help', 'can', 'question', 'questions'}

        scores = {'greeting': 0, 'laughter': 0, 'tech': 0, 'question': 0}

        for (msg,) in all_messages:
            words = msg.lower().split()
            cleaned_words = set()
            for word in words:
                cleaned = ''.join(c for c in word if c.isalnum())
                if cleaned:
                    cleaned_words.add(cleaned)
                    if cleaned not in stop_words and len(cleaned) > 2:
                        word_counts[cleaned] = word_counts.get(cleaned, 0) + 1
            
            # Score this message's tone
            if cleaned_words & greetings:
                scores['greeting'] += 1
            if cleaned_words & laughter:
                scores['laughter'] += 1
            if cleaned_words & tech:
                scores['tech'] += 1
            if cleaned_words & questions:
                scores['question'] += 1

        trending_words = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:5]

        # Determine dominant tone/description
        dominant = max(scores, key=scores.get)
        if scores[dominant] == 0:
            description = "Participants are engaged in casual chat and everyday conversation."
        elif dominant == 'greeting':
            description = "Participants are greeting each other, wishing good morning, and catching up."
        elif dominant == 'laughter':
            description = "The conversation is lighthearted and cheerful, with laughter and jokes being shared."
        elif dominant == 'tech':
            description = "Participants are actively discussing technical topics, coding, or running system commands."
        elif dominant == 'question':
            description = "Participants are asking questions and exchanging information or seeking help."
        else:
            description = "Participants are engaged in casual chat and everyday conversation."

        # 5. Last active message
        cursor.execute('SELECT nickname, message FROM messages ORDER BY id DESC LIMIT 1')
        last_message = cursor.fetchone()
        
        conn.close()
        
        return {
            "total_missed": total_missed,
            "first_time": first_time,
            "last_time": last_time,
            "top_participants": top_participants,
            "trending_words": trending_words,
            "last_message": last_message,
            "description": description
        }

# Instantiate the HistoryManager
history_manager = HistoryManager(DB_FILE)

clients = []
nicknames = []


def broadcast_to_others(message, sender):
    """Sends a message to all connected clients except the sender."""
    for client in clients:
        if client != sender:
            try:
                client.send(message)
            except:
                pass


def handle_client(client):
    nickname = None
    try:
        # Step 1: Ask for nickname
        client.send("NICK".encode('utf-8'))
        nickname = client.recv(1024).decode('utf-8')
        if not nickname:
            raise ConnectionError("Empty nickname")
        
        # Step 2: Present the Smart Conversation Entry menu
        menu_text = (
            f"\n=== Welcome to the Chat, {nickname}! ===\n"
            "Please choose how you would like to join:\n"
            "  [1] Read Full History\n"
            "  [2] Catch Up Summary\n"
            "  [3] Join Live Only\n"
            "Choice: "
        )
        client.send(menu_text.encode('utf-8'))

        # Step 3: Wait for a valid choice
        while True:
            choice = client.recv(1024).decode('utf-8').strip()
            if not choice:
                raise ConnectionError("Disconnected during option selection")
            
            if choice == '1':
                # --- Read Full History ---
                history = history_manager.get_full_history()
                if history:
                    history_msgs = [f"[{ts}] {nick}: {msg}" for ts, nick, msg in history]
                    payload = "\n--- CHAT HISTORY START ---\n" + "\n".join(history_msgs) + "\n--- CHAT HISTORY END ---\n\n"
                    client.send(payload.encode('utf-8'))
                else:
                    client.send("\n--- No message history available ---\n\n".encode('utf-8'))
                
                join_time = history_manager.record_join(nickname)
                break
                
            elif choice == '2':
                # --- Catch Up Summary ---
                summary = history_manager.get_catch_up_summary()
                
                summary_lines = []
                summary_lines.append("\n=== CATCH UP SUMMARY ===")
                
                if summary['total_missed'] == 0:
                    summary_lines.append("No messages have been sent yet. You are first in the chat!")
                else:
                    summary_lines.append(f"Total messages missed: {summary['total_missed']}")
                    summary_lines.append(f"Conversation Note: {summary['description']}")
                    summary_lines.append(f"Active from: {summary['first_time']} to {summary['last_time']}")
                    
                    summary_lines.append("\nTop Active Participants:")
                    for p_nick, count in summary['top_participants']:
                        summary_lines.append(f" - {p_nick}: {count} messages")
                    
                    if summary['trending_words']:
                        summary_lines.append("\nTrending Topics / Common Words:")
                        for word, count in summary['trending_words']:
                            summary_lines.append(f" - {word} (used {count} times)")
                    
                    if summary['last_message']:
                        last_nick, last_msg = summary['last_message']
                        summary_lines.append(f"\nWhere you left off:")
                        summary_lines.append(f" Last message was from {last_nick}: \"{last_msg}\"")
                
                summary_lines.append("========================\n")
                
                payload = "\n".join(summary_lines) + "\n"
                client.send(payload.encode('utf-8'))
                
                join_time = history_manager.record_join(nickname)
                break
                
            elif choice == '3':
                # --- Join Live Only ---
                join_time = history_manager.record_join(nickname)
                live_msg = (
                    f"\nYou joined at {join_time}\n"
                    "Live conversation starts now.\n"
                    "-----------------------------\n\n"
                )
                client.send(live_msg.encode('utf-8'))
                break
            else:
                client.send("Invalid choice. Please select [1], [2], or [3]: ".encode('utf-8'))

        # Step 4: Add client to the live broadcast lists
        # We only do this AFTER they select an option to avoid showing them live messages during the menu
        nicknames.append(nickname)
        clients.append(client)
        print(f"{nickname} successfully joined")
        
        # Broadcast the join message to other participants
        broadcast_to_others(f"{nickname} joined the chat".encode('utf-8'), client)
        
    except Exception as e:
        print(f"Handshake or menu selection failed: {e}")
        client.close()
        return

    # Step 5: Continuous live message loop
    while True:
        try:
            message = client.recv(1024).decode('utf-8')
            if not message:
                raise ConnectionError()
            
            # Save the message with current timestamp
            timestamp = history_manager.save_message(nickname, message)
            
            # Format and broadcast to other clients
            formatted_msg = f"[{timestamp}] {nickname}: {message}"
            broadcast_to_others(formatted_msg.encode('utf-8'), client)
            
            # Echo the timestamped message back to the sender
            client.send(formatted_msg.encode('utf-8'))
        except Exception:
            # Clean up client on disconnect
            if client in clients:
                clients.remove(client)
            client.close()

            if nickname in nicknames:
                nicknames.remove(nickname)
                broadcast_to_others(f"{nickname} left the chat".encode('utf-8'), None)
                print(f"{nickname} disconnected")
            break


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

print("Server is running...")


while True:
    client, address = server.accept()
    print(f"Connected with {address}")
    
    # Spawn thread to do handshake and client communication
    thread = threading.Thread(
        target=handle_client,
        args=(client,)
    )
    thread.start()