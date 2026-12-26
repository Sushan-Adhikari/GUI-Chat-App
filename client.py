import queue
import socket
import sys
import threading
import tkinter  # it is the GUI of the python, it's part of core python stack
import tkinter.scrolledtext
from tkinter import messagebox, simpledialog

# "python3 client.py 192.168.1.20" connects to a server on another computer
HOST = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
PORT = 9090


class Client:
    def __init__(self, host, port):
        # tkinter may only be used by the main thread. The other thread puts what it receives in this queue.
        self.received = queue.Queue()

        self.win = tkinter.Tk()
        self.win.withdraw()
        self.nickname = (simpledialog.askstring('Nickname', 'Please choose a nickname', parent=self.win) or '').strip()
        if not self.nickname:
            self.win.destroy()
            return
        try:
            self.sock = socket.create_connection((host, port), timeout=5)
            self.sock.settimeout(None)
        except OSError:
            messagebox.showerror('Chat', f'There is no server at {host}. Start server.py first.', parent=self.win)
            self.win.destroy()
            return

        self.build()
        threading.Thread(target=self.receive, daemon=True).start()
        self.show()
        self.win.mainloop()

    # this is going to create the frontend
    def build(self):
        self.win.title(f'Chat: {self.nickname}')
        self.win.deiconify()

        # the chat history, nobody can edit it
        self.text_area = tkinter.scrolledtext.ScrolledText(self.win, font=('Arial', 14), state='disabled', wrap='word', width=48, height=18)
        self.text_area.pack(padx=16, pady=(16, 8), fill='both', expand=True)

        row = tkinter.Frame(self.win)
        row.pack(padx=16, pady=(0, 16), fill='x')
        self.input_area = tkinter.Entry(row, font=('Arial', 14))
        self.input_area.pack(side='left', fill='x', expand=True, padx=(0, 8))
        self.input_area.bind('<Return>', self.write)
        self.input_area.focus()
        self.send_button = tkinter.Button(row, text='Send', command=self.write, font=('Arial', 14))
        self.send_button.pack(side='right')

        # To define what to do after we close the window
        self.win.protocol('WM_DELETE_WINDOW', self.stop)

    def write(self, event=None):
        message = self.input_area.get().strip()
        if not message:
            return
        try:
            self.sock.sendall(f'{message}\n'.encode('utf-8'))
            self.input_area.delete(0, 'end')
        except OSError:
            self.received.put(None)

    # function for stopping(what to do when widget is closed)
    def stop(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass  # the connection is already gone
        self.sock.close()
        self.win.destroy()

    # Function for dealing with the server, runs in its own thread
    def receive(self):
        try:
            with self.sock.makefile('r', encoding='utf-8', errors='replace') as lines:
                for line in lines:
                    # if the server is asking for nickname
                    if line == 'NICK\n':
                        self.sock.sendall(f'{self.nickname}\n'.encode('utf-8'))
                    else:
                        self.received.put(line)
        except (OSError, ValueError):
            pass
        self.received.put(None)  # no more messages

    # Ten times a second the main thread shows what has arrived
    def show(self):
        while not self.received.empty():
            message = self.received.get()
            if message is None:
                message = 'The connection to the server is closed.\n'
                self.send_button.config(state='disabled')
            self.text_area.config(state='normal')
            self.text_area.insert('end', message)
            self.text_area.yview('end')
            self.text_area.config(state='disabled')
        self.win.after(100, self.show)


if __name__ == '__main__':
    Client(HOST, PORT)
