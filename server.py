# For the server we do not need GUI
# Server only accepts the connection
# It just broadcasts messages

import socket
import sys
import threading

# Only this computer can connect to 127.0.0.1
# Start with "python3 server.py 0.0.0.0" to let others in your network connect
HOST = '127.0.0.1'
PORT = 9090

clients = {}  # the socket of every person and the nickname
lock = threading.Lock()  # several threads use the list of clients at the same time

# we need to run three different functions in parallel(multithreading)

# The first one broadcasts the messages to all the connected users


def broadcast(message):
    with lock:
        everybody = list(clients)
    for client in everybody:
        try:
            client.sendall(f'{message}\n'.encode('utf-8'))
        except OSError:
            pass  # this person has just left, their own thread cleans up

# Another function will define how to handle the client once connected


def handle(client):
    nickname = None
    try:
        # Every message is one line. Reading line by line keeps two quick messages apart.
        with client, client.makefile('r', encoding='utf-8', errors='replace') as lines:
            client.sendall('NICK\n'.encode('utf-8'))
            nickname = lines.readline(100).strip()
            if not nickname:
                return
            with lock:
                clients[client] = nickname
            print(f'{nickname} has joined the chat')
            broadcast(f'{nickname} has joined the chat')
            for line in lines:
                if line.strip():
                    broadcast(f'{nickname}: {line.strip()}')
    except OSError:
        pass  # the connection was lost
    finally:
        with lock:
            joined = clients.pop(client, None)
        if joined:
            print(f'{nickname} has left the chat')
            broadcast(f'{nickname} has left the chat')


# Another function would continuously listen for new connections
# It has to run on the main thread as once receiving connections is stopped, other threads should also be stopped
def receive(server):
    while True:
        try:
            client, address = server.accept()
        except OSError:
            break  # the server was closed
        # The nickname is asked in the new thread, so that one slow person does not block the others
        threading.Thread(target=handle, args=(client,), daemon=True).start()


def start(host=HOST, port=PORT):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))  # we need a tuple here
    server.listen()
    return server


if __name__ == '__main__':
    server = start(*sys.argv[1:2])
    print('Server running.....')
    try:
        receive(server)
    except KeyboardInterrupt:
        print('Server stopped')
