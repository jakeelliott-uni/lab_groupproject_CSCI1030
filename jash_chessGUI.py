import tkinter as tk
import random # Added this
from pieces import *

"""
The manager class for the board creation and click behaviour. Takes a 'root' object which is a tk.TK()
and 'on_close' which is a method from Launcher that reopens the mainmenu.
Feel free to reference or copy if you're creating another gameGUI.
"""

# ToDo Needs: Track pieces to implement more complex behaviour like pawns double first move/enpassant, and castling.
#             Implement the win condition.

# ToDo Wants: A visual for taken pieces. Visuals for the pieces. Anything you think about that you'd want.

PIECE_POINTS = {
    "Pawn": 1,
    "Knight": 3,
    "Bishop": 3,
    "Rook": 5,
    "Queen": 9,
    "King": 0,
}

#Greedy Capture Function
def pick_greedy_capture(pieces, colour):
    best_move = None
    best_value = 0

    friends = {pos for pos, p in pieces.items() if p.colour == colour}
    enemies = {pos for pos, p in pieces.items() if p.colour != colour}
    board = BoardView(friends, enemies)

    for (r, c), piece in pieces.items():
        if piece.colour != colour:
            continue
        for nr in range(8):
            for nc in range(8):
                if (nr, nc) in enemies and piece.can_move(nr, nc, board):
                    target = pieces[(nr, nc)]
                    val = PIECE_POINTS.get(type(target).__name__, 0)
                    if val > best_value:
                        best_value = val
                        best_move = ((r, c), (nr, nc), val)

    return best_move


class ChessGameGUI:
    def __init__(self, root, on_close):
        self.root = root
        self.on_close = on_close
        self.frame = tk.Frame(root)

        self.pieces = {}
        self.buttons = {}
        self.selected_piece = None
        self.moves_count = 0
        self.move_history = []  # Stack (list used as LIFO: append / pop)
        self.status_label = None

    def start(self):
        self.root.title("Chess Board")
        self.root.protocol("WM_DELETE_WINDOW", self.quit)

        back_row_top = [
            Rook(0, 0, "black"), Knight(0, 1, "black"), Bishop(0, 2, "black"), Queen(0, 3, "black"),
            King(0, 4, "black"), Bishop(0, 5, "black"), Knight(0, 6, "black"), Rook(0, 7, "black"),
        ]
        for p in back_row_top:
            self.pieces[(p.row, p.col)] = p

        back_row_bottom = [
            Rook(7, 0, "white"), Knight(7, 1, "white"), Bishop(7, 2, "white"), Queen(7, 3, "white"),
            King(7, 4, "white"), Bishop(7, 5, "white"), Knight(7, 6, "white"), Rook(7, 7, "white"),
        ]
        for p in back_row_bottom:
            self.pieces[(p.row, p.col)] = p

        # Randomize row 1 and row 6 with Bishop, Rook, or Knight
        choices = [Bishop, Rook, Knight]
        for col in range(8):
            c1 = random.choice(choices)
            self.pieces[(1, col)] = c1(1, col, "black")

            c2 = random.choice(choices)
            self.pieces[(6, col)] = c2(6, col, "white")

        for row in range(8):
            for col in range(8):
                bg = "#f0d9b5" if (row + col) % 2 == 0 else "#b58863"
                btn = tk.Button(
                    self.frame,
                    width=4,
                    height=2,
                    bg=bg,
                    font=("Arial", 16, "bold"),
                    command=lambda r=row, c=col: self.on_square_click(r, c),
                )
                btn.grid(row=row, column=col)
                self.buttons[(row, col)] = btn

        # UI Widgets
        tk.Button(self.frame, text="Undo Move", command=self.undo_move).grid(row=8, column=0, columnspan=4, sticky="ew")
        tk.Button(self.frame, text="Best Capture (White)", command=self.show_greedy_tip).grid(row=8, column=4, columnspan=4, sticky="ew")

        self.status_label = tk.Label(self.frame, text="Moves this turn: 0/2", font=("Arial", 11))
        self.status_label.grid(row=9, column=0, columnspan=8)

        self.frame.pack()
        self.update_board()

    def quit(self):
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.frame.pack_forget()
        self.on_close()

    def on_square_click(self, row, col):
        clicked_coord = (row, col)

        if self.selected_piece is None:
            if clicked_coord in self.pieces:
                self.selected_piece = self.pieces[clicked_coord]
                self.buttons[clicked_coord].config(bg="yellow")
            return

        if (self.selected_piece.row, self.selected_piece.col) == clicked_coord:
            self.selected_piece = None
            self.update_board()
            return

        old_coord = (self.selected_piece.row, self.selected_piece.col)
        captured_piece = self.pieces.get(clicked_coord)

        friends = {pos for pos, p in self.pieces.items() if p.colour == self.selected_piece.colour}
        enemies = {pos for pos, p in self.pieces.items() if p.colour != self.selected_piece.colour}
        board = BoardView(friends, enemies)

        moved = self.selected_piece.move(row, col, board)
        if moved:
            # Pushing onto the stack when a move succeed
            self.move_history.append((old_coord, clicked_coord, self.selected_piece, captured_piece))

            del self.pieces[old_coord]
            self.pieces[clicked_coord] = self.selected_piece
            self.selected_piece = None

            self.moves_count += 1
            if self.moves_count >= 2:
                self.moves_count = 0

            self.update_board()
        else:
            self.selected_piece = None
            self.update_board()

    def undo_move(self):
        if not self.move_history:
            self.status_label.config(text="Nothing to undo.")
            return

        # Pop last move from stack
        old_coord, new_coord, piece, captured_piece = self.move_history.pop()
        if new_coord in self.pieces:
            del self.pieces[new_coord]

        piece.row, piece.col = old_coord
        self.pieces[old_coord] = piece

        if captured_piece is not None:
            self.pieces[new_coord] = captured_piece

        self.moves_count = max(0, self.moves_count - 1)
        self.selected_piece = None
        self.update_board()

    def show_greedy_tip(self):
        tip = pick_greedy_capture(self.pieces, "white")
        if tip is None:
            self.status_label.config(text="Greedy check: no captures available for White.")
        else:
            src, dst, pts = tip
            self.status_label.config(text=f"Greedy best: {src} -> {dst} (+{pts} pts)")

    def update_board(self):
        for (r, c), btn in self.buttons.items():
            default_bg = "#f0d9b5" if (r + c) % 2 == 0 else "#b58863"
            btn.config(text="", bg=default_bg)

            if (r, c) in self.pieces:
                piece_type = self.pieces[(r, c)].__class__.__name__
                label = "N" if piece_type == "Knight" else piece_type[0]
                btn.config(text=label)

        if self.status_label is not None:
            self.status_label.config(
                text=f"Moves this turn: {self.moves_count}/2 | Undo stack: {len(self.move_history)}"
            )