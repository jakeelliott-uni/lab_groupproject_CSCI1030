from helperFunctions import check_winner, is_in_check


# Backtracks with a stack to check if turn has any move that avoids check.
def has_legal_move(board, turn):
    stack = []
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p == " " or (p.islower() if turn == 1 else p.isupper()) is False:
                continue
            for nr in range(8):
                for nc in range(8):
                    if (r, c) == (nr, nc):
                        continue
                    cap = board[nr][nc]
                    if cap != " " and (cap.islower() if turn == 1 else cap.isupper()):
                        continue
                    stack.append((r, c, nr, nc, p, cap))
                    board[nr][nc], board[r][c] = p, " "
                    ok = not is_in_check(board, turn)
                    pr, pc, pnr, pnc, mp, cp = stack.pop()
                    board[pr][pc], board[pnr][pnc] = mp, cp
                    if ok:
                        return True
    return False


# Returns win, checkmate, stalemate, or ongoing status for the current turn.
def check_game_end(board, turn=1):
    win = check_winner(board)
    if win != "None":
        return {"status": "win", "winner": win}
    if has_legal_move(board, turn):
        return {"status": "ongoing", "winner": None}
    loser_win = "Player 2 Wins" if turn == 1 else "Player 1 Wins"
    return {
        "status": "checkmate" if is_in_check(board, turn) else "stalemate",
        "winner": loser_win if is_in_check(board, turn) else None,
    }
