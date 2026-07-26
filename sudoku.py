"""
Sudoku - Terminal Based Game
Made as a Class 12 Computer Science project.

This program lets you play Sudoku in the terminal.
It generates a fresh, random puzzle every time using backtracking,
lets you choose a difficulty level, checks your moves for mistakes,
and saves your solved board + leaderboard scores into a MySQL database.
"""

import random
import time
import datetime
import mysql.connector

# grid size is always 9x9 for classic sudoku, box size is 3x3
GRID_SIZE = 9
BOX_SIZE = 3

# how many cells to remove from the full board for each difficulty
# more removed cells = harder puzzle (fewer clues given to the player)
difficulty_levels = {
    "very easy": 30,
    "easy": 40,
    "mid": 48,
    "hard": 54,
    "very very hard": 60
}


# ---------------------------------------------------------
# database helper functions
# ---------------------------------------------------------

def get_connection():
    # connects to the local MySQL server
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="antarip1234",
        database="python-sudoku"
    )
    return conn


def setup_tables():
    # makes sure both tables exist before we try to use them
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sudoku_boards (
            id INT AUTO_INCREMENT PRIMARY KEY,
            board_text TEXT,
            saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leaderboard (
            id INT AUTO_INCREMENT PRIMARY KEY,
            player_name VARCHAR(50),
            difficulty VARCHAR(20),
            time_taken INT,
            date_played VARCHAR(20)
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


def save_board(board):
    # turns the 9x9 board into one long string of 81 digits and stores it
    flat = ""
    for row in board:
        for value in row:
            flat = flat + str(value)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sudoku_boards (board_text) VALUES (%s)",
        (flat,)
    )
    conn.commit()
    cursor.close()
    conn.close()


def save_score(player_name, difficulty, time_taken):
    today = datetime.date.today().strftime("%d-%m-%Y")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO leaderboard (player_name, difficulty, time_taken, date_played) VALUES (%s, %s, %s, %s)",
        (player_name, difficulty, time_taken, today)
    )
    conn.commit()
    cursor.close()
    conn.close()


def show_leaderboard():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT player_name, difficulty, time_taken, date_played FROM leaderboard ORDER BY time_taken ASC"
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    print("\n=========================")
    print("      LEADERBOARD")
    print("=========================")

    if len(rows) == 0:
        print("No scores yet. Go solve a puzzle first!")
    else:
        rank = 1
        for row in rows:
            name, diff, time_taken, date_played = row
            minutes = time_taken // 60
            seconds = time_taken % 60
            print(f"{rank}. {name} - {diff} - {minutes}m {seconds}s - {date_played}")
            rank = rank + 1
    print()


# ---------------------------------------------------------
# sudoku logic functions
# ---------------------------------------------------------

def issafe(board, row, col, num):
    # checks the row
    for c in range(GRID_SIZE):
        if board[row][c] == num:
            return False

    # checks the column
    for r in range(GRID_SIZE):
        if board[r][col] == num:
            return False

    # checks the 3x3 box that this cell belongs to
    box_row_start = (row // BOX_SIZE) * BOX_SIZE
    box_col_start = (col // BOX_SIZE) * BOX_SIZE

    for r in range(box_row_start, box_row_start + BOX_SIZE):
        for c in range(box_col_start, box_col_start + BOX_SIZE):
            if board[r][c] == num:
                return False

    return True


def fillboard(board):
    # recursive backtracking, fills the empty board with a valid full solution
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            if board[row][col] == 0:
                numbers = list(range(1, 10))
                random.shuffle(numbers)

                for num in numbers:
                    if issafe(board, row, col, num):
                        board[row][col] = num

                        if fillboard(board):
                            return True

                        board[row][col] = 0

                return False
    return True


def removenumber(board, count):
    # removes "count" cells from a fully solved board to create the puzzle
    removed = 0
    while removed < count:
        row = random.randint(0, GRID_SIZE - 1)
        col = random.randint(0, GRID_SIZE - 1)

        if board[row][col] != 0:
            board[row][col] = 0
            removed = removed + 1


def fixedpos(board):
    # any cell that already has a number is a "fixed" clue the player cannot touch
    fixed_cells = set()
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            if board[row][col] != 0:
                fixed_cells.add((row, col))
    return fixed_cells


def boards():
    # builds a brand new solved board and then a puzzle from it
    solved_board = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    fillboard(solved_board)

    puzzle_board = [row[:] for row in solved_board]
    return puzzle_board


def complete(board):
    # checks if the whole board is correctly and fully solved
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            value = board[row][col]

            # an empty cell means the board is not finished yet
            if value == 0:
                return False

            # temporarily take the value out, then check if it still fits there
            # this avoids the value blocking itself when we check for duplicates
            board[row][col] = 0
            if not issafe(board, row, col, value):
                board[row][col] = value
                return False
            board[row][col] = value

    return True


def print_board(board, fixed_cells):
    print()
    print("      1  2  3   4  5  6   7  8  9")
    print("   +-------------------------------+")

    for row in range(GRID_SIZE):
        line = f"{row + 1}  |"
        for col in range(GRID_SIZE):
            value = board[row][col]

            if value == 0:
                cell_text = " ."
            else:
                cell_text = " " + str(value)

            line = line + cell_text

            if (col + 1) % BOX_SIZE == 0:
                line = line + " |"

        print(line)

        if (row + 1) % BOX_SIZE == 0:
            print("   +-------------------------------+")

    print()


# ---------------------------------------------------------
# menu screens
# ---------------------------------------------------------

def show_instructions():
    print("\n=========================")
    print("      INSTRUCTIONS")
    print("=========================")
    print("- Sudoku is a 9x9 grid split into nine 3x3 boxes.")
    print("- Each row, column, and box must contain the numbers 1 to 9,")
    print("  with no number repeating in that row, column, or box.")
    print()
    print("- To place a number, type:  row column number")
    print("  Example: 2 5 7   (puts 7 in row 2, column 5)")
    print()
    print("- To remove a number you placed, type:  del row column")
    print("  Example: del 4 6")
    print()
    print("- Type 'exit' at any time to quit the puzzle and return to the menu.")
    print()
    print("- DIFFICULTY LEVELS:")
    print("  Very Easy, Easy, Mid, Hard, Very Very Hard")
    print("  Higher difficulty means fewer starting numbers are given to you.")
    print()
    print("- Numbers already shown on the board when you start are FIXED clues.")
    print("  You cannot change or delete them.")
    print()
    print("- You win once every cell is filled correctly with no repeats")
    print("  in any row, column, or 3x3 box.")
    print()


def choose_difficulty():
    print("\nChoose a difficulty:")
    print("1. Very Easy")
    print("2. Easy")
    print("3. Mid")
    print("4. Hard")
    print("5. Very Very Hard")

    options = {
        "1": "very easy",
        "2": "easy",
        "3": "mid",
        "4": "hard",
        "5": "very very hard"
    }

    while True:
        choice = input("Enter choice (1-5): ").strip()
        if choice in options:
            return options[choice]
        print("That's not a valid choice, try again.")


def play():
    start = input("\nDo you want to start a new game? (y/n): ").strip().lower()
    if start != "y":
        return

    difficulty = choose_difficulty()
    cells_to_remove = difficulty_levels[difficulty]

    print("\nGenerating your puzzle, please wait...")
    puzzle_board = boards()
    removenumber(puzzle_board, cells_to_remove)

    fixed_cells = fixedpos(puzzle_board)
    player_board = [row[:] for row in puzzle_board]

    start_time = time.time()

    while True:
        print_board(player_board, fixed_cells)
        move = input("Enter move (row col num / del row col / exit): ").strip().lower()

        if move == "exit":
            confirm = input("Are you sure you want to quit? (y/n): ").strip().lower()
            if confirm == "y":
                print("Returning to main menu...\n")
                return
            else:
                continue

        parts = move.split()

        # handling the delete command
        if len(parts) == 3 and parts[0] == "del":
            if not (parts[1].isdigit() and parts[2].isdigit()):
                print("Row and column must be numbers.")
                continue

            row = int(parts[1]) - 1
            col = int(parts[2]) - 1

            if row < 0 or row > 8 or col < 0 or col > 8:
                print("Row and column must be between 1 and 9.")
                continue

            if (row, col) in fixed_cells:
                print("You cannot delete a fixed clue.")
                continue

            if player_board[row][col] == 0:
                print("That cell is already empty.")
                continue

            player_board[row][col] = 0
            continue

        # handling a normal move: row col num
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit():
            row = int(parts[0]) - 1
            col = int(parts[1]) - 1
            num = int(parts[2])

            if row < 0 or row > 8 or col < 0 or col > 8:
                print("Row and column must be between 1 and 9.")
                continue

            if num < 1 or num > 9:
                print("Number must be between 1 and 9.")
                continue

            if (row, col) in fixed_cells:
                print("You cannot change a fixed clue.")
                continue

            # temporarily clear this cell so it does not block itself while checking
            old_value = player_board[row][col]
            player_board[row][col] = 0

            if not issafe(player_board, row, col, num):
                print("That number conflicts with the row, column, or box.")
                player_board[row][col] = old_value
                continue

            player_board[row][col] = num

            if complete(player_board):
                end_time = time.time()
                time_taken = int(end_time - start_time)

                print_board(player_board, fixed_cells)
                print("Congratulations! You solved the Sudoku!")
                print(f"Time taken: {time_taken // 60}m {time_taken % 60}s")

                player_name = input("Enter your name for the leaderboard: ").strip()
                if player_name == "":
                    player_name = "Anonymous"

                save_board(player_board)
                save_score(player_name, difficulty, time_taken)

                print("Your result has been saved. Well played!\n")
                return

            continue

        print("Invalid input. Use the format 'row col num', 'del row col', or 'exit'.")


def show_menu():
    print("=========================")
    print("         MENU")
    print("=========================")
    print("1. Play Sudoku")
    print("2. Instructions")
    print("3. Leaderboard")
    print("4. Exit")


def main():
    art = r"""
                                                       
 ,---.  ,--. ,--.,------.   ,-----. ,--. ,--.,--. ,--. 
'   .-' |  | |  ||  .-.  \ '  .-.  '|  .'   /|  | |  | 
`.  `-. |  | |  ||  |  \  :|  | |  ||  .   ' |  | |  | 
.-'    |'  '-'  '|  '--'  /'  '-'  '|  |\   \'  '-'  ' 
`-----'  `-----' `-------'  `-----' `--' '--' `-----'  
"""
    print(art)

    setup_tables()

    while True:
        show_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            play()
        elif choice == "2":
            show_instructions()
        elif choice == "3":
            show_leaderboard()
        elif choice == "4":
            print("Thanks for playing. Goodbye!")
            break
        else:
            print("Invalid choice, please pick 1-4.\n")


if __name__ == "__main__":
    main()