"""
The parent Piece class handles the general move checks.
When creating a new piece you just need to add it's logic to a can_move() method.
"""



class Piece:
    def __init__(self, row: int, col: int, colour: str):
        self.row = row
        self.col = col
        self.colour = colour
        self.has_moved = False

    # Base check to see if the move is out of bounds or landing on a piece(eventually just their own pieces)
    # Only use this if the piece is intended to 'hop' over other pieces, like the Knight.
    def _valid_destination(self, row, col, board):
        return (
            0 <= row < 8
            and 0 <= col < 8
            and (row, col) != (self.row, self.col)
            and (row, col) not in board.friends
        )

    # To be inherited
    def can_move(self, row, col, board):
        return False

    # Checking if the entire set of tiles in the path of movement is clear.
    # NOTE: This isn't needed for pieces that 'hop" other pieces. 
    def path_clear(self, row, col, board):
        if not self._valid_destination(row, col, board):
            return False

        row_step = self.direction_step(self.row, row)
        col_step = self.direction_step(self.col, col)
       
        current_row = self.row + row_step
        current_col = self.col + col_step

        while (current_row, current_col) != (row, col):
            if board.occupied((current_row, current_col)):
                return False
            current_row += row_step
            current_col += col_step

        return True

    def direction_step(self, start, end):
        if start < end:
            return 1
        if start > end:
            return -1
        return 0        

    # The method that is called by the GUI
    def move(self, row, col, board):
        if self.can_move(row, col, board):
            self.row = row
            self.col = col
            return True
        return False

class BoardView:
    def __init__(self, friends: dict[tuple[int, int], Piece], enemies: dict[tuple[int, int], Piece]):
        self.friends = friends
        self.enemies = enemies

    def occupied(self, pos):
        return pos in self.friends or pos in self.enemies

class Bishop(Piece):
    def can_move(self, row, col, board):
        if abs(row - self.row) != abs(col - self.col):
            return False
        if not self.path_clear(row, col, board):
            return False
        return True

class King(Piece):
    def can_move(self, row, col, board):
        if not self._valid_destination(row, col, board):
            return False

        row_distance = abs(row - self.row)
        col_distance = abs(col - self.col)

        if row_distance > 1 or col_distance > 1:
            return False
       
        return True

class Knight(Piece):
    def can_move(self, row, col, board):
        if not self._valid_destination(row, col, board):
            return False
           
        diff_x = abs(row - self.row)
        diff_y = abs(col - self.col)

        if not ((diff_x == 1 and diff_y == 2) or (diff_y == 1 and diff_x == 2)):
            return False
       
        return True

class Pawn(Piece):
    def __init__(self, row, col, colour, direction):
        super().__init__(row, col, colour)
        self.direction = direction

    def can_move(self, row, col, board):
        if not self._valid_destination(row, col, board):
            return False

        row_diff = row - self.row
        col_diff = abs(col - self.col)

        if row_diff == self.direction and col_diff == 1:
            return (row, col) in board.enemies

        if row_diff == self.direction and col_diff == 0:
            return not board.occupied((row, col))

        if not self.has_moved and row_diff == 2 * self.direction and col_diff == 0:
            return not board.occupied((row, col)) and self.path_clear(row, col, board)

        return False

class Queen(Piece):
    def can_move(self, row, col, board):
        is_straight = (row == self.row) or (col == self.col)
        is_diagonal = abs(row - self.row) == abs(col - self.col)
       
        if not (is_straight or is_diagonal):
            return False

        if not self.path_clear(row, col, board):
            return False
       
        return True

class Rook(Piece):
    def can_move(self, row, col, board):
        if row != self.row and col != self.col:
            return False
        if not self.path_clear(row, col, board):
            return False
        return True