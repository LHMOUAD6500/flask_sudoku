from flask import Flask, render_template, request
import random

app = Flask(__name__)

# ================== VALIDATION ==================
def is_valid(board, row, col, num):
    for i in range(9):
        if board[row][i] == num:
            return False

    for i in range(9):
        if board[i][col] == num:
            return False

    start_row = row - row % 3
    start_col = col - col % 3

    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False

    return True


# ================== SOLVER ==================
def solve(board):
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                for num in range(1, 10):
                    if is_valid(board, i, j, num):
                        board[i][j] = num
                        if solve(board):
                            return True
                        board[i][j] = 0
                return False
    return True


# ================== GENERATOR ==================
def generate_full_board():
    board = [[0 for _ in range(9)] for _ in range(9)]
    solve(board)
    return board


def remove_numbers(board, level):
    attempts = {
        "easy": 30,
        "medium": 40,
        "hard": 50
    }

    count = attempts.get(level, 40)

    while count > 0:
        i = random.randint(0, 8)
        j = random.randint(0, 8)
        if board[i][j] != 0:
            board[i][j] = 0
            count -= 1

    return board


# ================== ERROR DETECTION ==================
def find_errors(board):
    errors = set()

    for i in range(9):
        for j in range(9):
            num = board[i][j]
            if num == 0:
                continue

            board[i][j] = 0
            if not is_valid(board, i, j, num):
                errors.add((i, j))
            board[i][j] = num

    return errors


# ================== ROUTE ==================
@app.route("/", methods=["GET", "POST"])
def index():
    board = [[0 for _ in range(9)] for _ in range(9)]
    message = ""
    errors = set()

    if request.method == "POST":
        for i in range(9):
            for j in range(9):
                val = request.form.get(f"cell{i}{j}")
                if val and val.isdigit():
                    board[i][j] = int(val)

        if "generate" in request.form:
            level = request.form.get("level", "medium")
            board = generate_full_board()
            board = remove_numbers(board, level)
            message = f"{level.capitalize()} Sudoku generated 🎲"

        if "solve" in request.form:
            if solve(board):
                message = "Solved successfully ✅"
            else:
                message = "No solution found ❌"

        if "check" in request.form:
            errors = find_errors(board)
            if errors:
                message = "There are errors ❌"
            else:
                message = "Everything is correct ✅"

        if "reset" in request.form:
            board = [[0 for _ in range(9)] for _ in range(9)]
            message = ""

    return render_template("index.html", board=board, message=message, errors=errors)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")