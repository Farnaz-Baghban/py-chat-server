# Py-Chat-Server
A multi-threaded TCP chat server implemented in Python.

## How to run
1. Start the server: `python server/main.py`
2. Run client in another terminal: `python client/client.py`

## Features
- Length-prefixed messaging (TCP framing)
- Thread-safe broadcasting using Locks
- Dynamic nickname assignment
