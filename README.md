# A chat with a window

A server and a small desktop window for any number of people. From December 2023, made with Samman Pathak, with Python's own `socket`, `threading` and `tkinter`.

```sh
git clone https://github.com/Sushan-Adhikari/GUI-Chat-App
cd GUI-Chat-App
python3 server.py    # once
python3 client.py    # once for every person
python3 test_server.py
```

The window needs `tkinter`. Most Python versions have it; with Homebrew use `brew install python-tk`, on Ubuntu `sudo apt install python3-tk`.

Every person chooses a nickname. The server sends each message to everybody.

```mermaid
sequenceDiagram
  participant A as Window of Asha
  participant S as Server, one thread per person
  participant B as Window of Bikash
  A->>S: connect
  S->>A: NICK
  A->>S: Asha
  A->>S: Hello
  S->>A: Asha: Hello
  S->>B: Asha: Hello
```

Each message is one line of text, so two quick messages can no longer arrive as one.

It listens on one computer only (`127.0.0.1`). To use it in your own network, start the server with `python3 server.py 0.0.0.0` and the client with the address of the server. There are no passwords and no encryption, so do not open it to the internet.

A bigger chat with sign-up and matching is in [YourInternetCompanion](https://github.com/Sushan-Adhikari/yourinternetcompanion_frontend).
