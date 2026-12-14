C PRACTICE - local web app for the Beej's Guide to C exercises
==============================================================

What you need
  - Python 3 (any recent version)
  - gcc (Linux: sudo apt install gcc | Mac: xcode-select --install | Windows: use WSL)

Run it
  1. Open a terminal in this folder.
  2. python3 server.py
  3. Open http://127.0.0.1:8000 in your browser.
  4. Stop it with Ctrl+C.

How to use it
  - Pick an exercise from the left list, or use Previous / Next.
  - Write your program in the editor (Tab inserts 4 spaces).
  - Click "Run tests" or press Ctrl+Enter. You see every test: passed or failed.
  - Exercises marked with a tick are solved.
  - Your code is saved in your browser automatically.
  - "Show solution" reveals the reference answer when you are stuck.

Notes
  - The server only listens on your own computer (127.0.0.1). Code runs
    on your machine with gcc, with a time limit of 5 seconds per test.
  - Exercises with several files (17, 35) have the given main.c already
    filled in. Write the other files in the tabs above the editor.
