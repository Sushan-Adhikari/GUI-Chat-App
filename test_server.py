"""Starts a real server on a free port and lets several people chat."""
import socket
import threading
import unittest

import server


class Person:
    def __init__(self, port, name):
        self.sock = socket.create_connection(('127.0.0.1', port), timeout=5)
        self.lines = self.sock.makefile('r', encoding='utf-8')
        assert self.lines.readline() == 'NICK\n'
        self.say(name)

    def say(self, text):
        self.sock.sendall(f'{text}\n'.encode('utf-8'))

    def hears(self):
        return self.lines.readline().rstrip('\n')

    def leave(self):
        self.lines.close()
        self.sock.close()


class Chat(unittest.TestCase):
    def setUp(self):
        self.server = server.start(port=0)
        self.port = self.server.getsockname()[1]
        threading.Thread(target=server.receive, args=(self.server,), daemon=True).start()
        self.asha = Person(self.port, 'Asha')
        self.assertEqual(self.asha.hears(), 'Asha has joined the chat')

    def tearDown(self):
        self.asha.leave()
        self.server.close()

    def test_everybody_gets_every_message(self):
        bikash = Person(self.port, 'Bikash')
        for person in (self.asha, bikash):
            self.assertEqual(person.hears(), 'Bikash has joined the chat')
        self.asha.say('नमस्ते')
        for person in (self.asha, bikash):
            self.assertEqual(person.hears(), 'Asha: नमस्ते')
        bikash.leave()
        self.assertEqual(self.asha.hears(), 'Bikash has left the chat')

    def test_two_quick_messages_stay_apart(self):
        self.asha.sock.sendall(b'one\ntwo\n')
        self.assertEqual([self.asha.hears(), self.asha.hears()], ['Asha: one', 'Asha: two'])

    def test_a_long_message_arrives_whole(self):
        self.asha.say('x' * 5000)
        self.assertEqual(self.asha.hears(), 'Asha: ' + 'x' * 5000)

    def test_somebody_without_a_nickname_does_not_block_the_others(self):
        silent = socket.create_connection(('127.0.0.1', self.port), timeout=5)
        chandra = Person(self.port, 'Chandra')
        self.assertEqual(chandra.hears(), 'Chandra has joined the chat')
        silent.close()
        chandra.leave()


if __name__ == '__main__':
    unittest.main()
