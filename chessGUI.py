import tkinter as tk
from pieces import *
from tkinter import messagebox
from helperFunctions import *

"""
The manager class for the board creation and click behaviour. Takes a 'root' object which is a tk.TK()
and 'on_close' which is a method from Launcher that reopens the mainmenu.
Feel free to reference or copy if you're creating another gameGUI.
"""

# ToDo Needs: Track pieces to implement more complex behaviour like pawns double first move/enpassant, and castling.

# ToDo Wants: A visual for taken pieces. Visuals for the pieces. Anything you think about that you'd want.

PAWN_DIRECTION = {
    "black": 1,
    "white": -1,
}

class ChessGameGUI:
    def __init__(self, root, on_close):
        self.root = root
        self.on_close = on_close
        self.frame = tk.Frame(root)

        self.pieces = {}
        self.buttons = {}
        self.selected_piece = None
        self.captured = []

    def _set_pieces(self, row, colour):
        order = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for col, piece_class in enumerate(order):
            self.pieces[(row, col)] = piece_class(row, col, colour)

        direction = PAWN_DIRECTION[colour]
        pawn_row = row + direction
        for col in range(8):
            self.pieces[(pawn_row, col)] = Pawn(pawn_row, col, colour, direction)

    # This method is critical to have or else Launcher won't be compatible
    # It's essentially boardState()
    def start(self):
        self.root.title("Chess Board")
        self.root.protocol("WM_DELETE_WINDOW", self.quit)

        self._set_pieces(0, "black")
        self._set_pieces(7, "white")

        # Build 8x8 grid of buttons
        for row in range(8):
            for col in range(8):
                # Checkerboard coloring
                bg = "#50913c" if (row + col) % 2 == 0 else "#b58863"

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

        self.score_label = tk.Label(self.frame, font=("Arial", 16))
        self.score_label.grid(row=8, column=0, columnspan=8)

        self.frame.pack()
        self.update_board()

    def quit(self):
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.frame.pack_forget()
        self.on_close()

    def get_friends_of(self, colour):
        return {pos for pos, piece in self.pieces.items() if piece.colour == colour}

    def get_enemies_of(self, colour):
        return {pos for pos, piece in self.pieces.items() if piece.colour != colour}

    def on_square_click(self, row, col):
        clicked_coord = (row, col)

        # 1. No piece is selected yet: attempt selection
        if self.selected_piece is None:
            if clicked_coord in self.pieces:
                self.selected_piece = self.pieces[clicked_coord]
                self.buttons[clicked_coord].config(bg="yellow")
            return

        # 2. Clicking the currently selected piece deselects it
        if (self.selected_piece.row, self.selected_piece.col) == clicked_coord:
            self.selected_piece = None
            self.update_board()
            return

        # 3. Attempt movement
        old_coord = (self.selected_piece.row, self.selected_piece.col)
        target = self.pieces.get(clicked_coord)
        board = BoardView(
                    self.get_friends_of(self.selected_piece.colour),
                    self.get_enemies_of(self.selected_piece.colour),
                )

        # Call the piece's move() method else clear selection
        moved = self.selected_piece.move(row, col, board)
        if moved:
            if target is not None:
                self.captured.append(target)
                if isinstance(target, King):
                    winner = self.selected_piece.colour
                    messagebox.showinfo("Game Over", f"{winner.capitalize()} wins!")
                    self.quit()
                    
            del self.pieces[old_coord]
            self.pieces[clicked_coord] = self.selected_piece
            self.selected_piece = None
            self.update_board()
        else:
            self.selected_piece = None
            self.update_board()

    def update_score(self):
        white_taken = [p for p in self.captured if p.colour == "black"]
        black_taken = [p for p in self.captured if p.colour == "white"]
        self.score_label.config(
            text=f"White: {count_material(white_taken)}   Black: {count_material(black_taken)}"
        )

    def update_board(self):
        # Refresh visual labels and colors
        for (r, c), btn in self.buttons.items():
            default_bg = "#50913c" if (r + c) % 2 == 0 else "#b58863"
            btn.config(text="", bg=default_bg)

            # First letter shorthand for each piece for now
            if (r, c) in self.pieces:
                piece_type = self.pieces[(r, c)].__class__.__name__
                label = "N" if piece_type == "Knight" else piece_type[0]
                btn.config(text=label)

                text_color = "#f1eeee" if self.pieces[(r, c)].colour == "white" else "#000000"
                btn.config(text=label, fg=text_color)

        self.update_score()