import math

def evaluate(board):
    """Return +10 if 'X' wins, -10 if 'O' wins, or 0 otherwise."""
    lines = [
        # Rows
        [board[0], board[1], board[2]],
        [board[3], board[4], board[5]],
        [board[6], board[7], board[8]],
        # Columns
        [board[0], board[3], board[6]],
        [board[1], board[4], board[7]],
        [board[2], board[5], board[8]],
        # Diagonals
        [board[0], board[4], board[8]],
        [board[2], board[4], board[6]],
    ]
    if ["X", "X", "X"] in lines:
        return 10
    if ["O", "O", "O"] in lines:
        return -10
    return 0

def is_moves_left(board):
    """Check if any empty spaces remain."""
    return " " in board

def alpha_beta(board, depth, alpha, beta, is_maximizing):
    """Minimax algorithm with Alpha-Beta Pruning."""
    score = evaluate(board)

    # Return terminal state scores (adjusted by depth to favor faster wins)
    if score == 10:
        return score - depth
    if score == -10:
        return score + depth
    if not is_moves_left(board):
        return 0

    if is_maximizing:
        max_eval = -math.inf
        for i in range(9):
            if board[i] == " ":
                board[i] = "X"
                eval_score = alpha_beta(board, depth + 1, alpha, beta, False)
                board[i] = " "  # Undo move

                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)

                # Prune remaining branches
                if beta <= alpha:
                    break
        return max_eval
    else:
        min_eval = math.inf
        for i in range(9):
            if board[i] == " ":
                board[i] = "O"
                eval_score = alpha_beta(board, depth + 1, alpha, beta, True)
                board[i] = " "  # Undo move

                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)

                # Prune remaining branches
                if beta <= alpha:
                    break
        return min_eval

def find_best_move(board):
    """Find the optimal move index (0-8) for Maximizer ('X')."""
    best_val = -math.inf
    best_move = -1

    for i in range(9):
        if board[i] == " ":
            board[i] = "X"
            move_val = alpha_beta(board, 0, -math.inf, math.inf, False)
            board[i] = " "

            if move_val > best_val:
                best_val = move_val
                best_move = i

    return best_move

if __name__ == "__main__":
    # Board indices 0-8
    sample_board = [
        "X", "O", "X",
        "O", "O", " ",
        " ", " ", " "
    ]

    best_index = find_best_move(sample_board)
    print(f"Best move for 'X' is at board index: {best_index}")
