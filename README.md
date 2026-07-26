
# Terminal Sudoku

A complete Sudoku game that runs in the terminal, built in Python.
Every puzzle is randomly generated from scratch using recursive backtracking — no hardcoded boards.

## Features

- 5 difficulty levels: Very Easy, Easy, Mid, Hard, Very Very Hard
- Random puzzle generation every time you play
- Fixed starting clues that can't be changed or deleted
- Full move validation (rows, columns, and 3x3 boxes)
- Timer that tracks how long you take to solve each puzzle
- Leaderboard with scores saved to MySQL, sorted by fastest time
- Solved boards saved to a database for history

## Requirements

- Python 3.8+
- MySQL Server running locally
- `mysql-connector-python`

## Setup

1. Clone the repository
   ```
   git clone https://github.com/antaripnandi/Sudoku.git
   cd Sudoku
   ```

2. Install the dependency
   ```
   pip install -r requirements.txt
   ```

3. Create the database in MySQL (the tables inside it are created automatically by the script)
   ```sql
   CREATE DATABASE `python-sudoku`;
   ```

4. Update the connection details in `sudoku.py` if your MySQL username/password are different:
   ```python
   conn = mysql.connector.connect(
       host="localhost",
       user="root",
       password="antarip1234",
       database="python-sudoku"
   )
   ```

5. Run the game
   ```
   python sudoku.py
   ```

## How to Play

- Enter moves in the format: `row col number` (example: `2 5 7`)
- Delete your own entry with: `del row col` (example: `del 4 6`)
- Type `exit` at any time to quit back to the main menu
- Numbers already on the board when the puzzle starts are fixed clues and cannot be changed

## Project Structure

```
terminal-sudoku/
├── sudoku.py          # main game file
├── requirements.txt   # dependencies
├── .gitignore
└── README.md
```

## Notes

This project was built as a Class 12 Computer Science project — plain functions and global
variables throughout, no classes, no external Sudoku libraries, and no GUI frameworks.
=======
# Sudoku
A terminal-based Sudoku game in Python with random puzzle generation, difficulty levels, and a MySQL-backed leaderboard.

