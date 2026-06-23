import socket
import threading

HOST = '127.0.0.1'
PORT = 5555

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

nickname = input("Choose username: ")


def receive():
    while True:
        try:
            message = client.recv(1024).decode('utf-8')
            if not message:
                raise ConnectionError("Disconnected from server.")

            if message == "NICK":
                client.send(nickname.encode('utf-8'))
            else:
                print(message)

        except Exception as e:
            print("\nError:", e)
            client.close()
            break


def write():
    while True:
        try:
            message = input("")
            if message:
                client.send(message.encode('utf-8'))
        except (socket.error, EOFError, KeyboardInterrupt):
            break


# Start background threads as daemon threads
receive_thread = threading.Thread(target=receive)
receive_thread.daemon = True
receive_thread.start()

write_thread = threading.Thread(target=write)
write_thread.daemon = True
write_thread.start()

# Keep the main thread alive and handle clean exit on Ctrl+C
try:
    while receive_thread.is_alive():
        receive_thread.join(timeout=1.0)
except KeyboardInterrupt:
    print("\nExiting chat...")
finally:
    client.close()