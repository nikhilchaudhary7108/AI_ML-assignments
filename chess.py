import math, time

class ChessState:
    def __init__(self, wk, wr, bk, white_turn=True):
        self.wk = wk  # White King
        self.wr = wr  # White Rook
        self.bk = bk  # Black King
        self.white_turn = white_turn

    def is_terminal(self):
        return self.in_checkmate() or self.in_stalemate()

    def in_checkmate(self):
        return self.is_in_check(self.bk) and not self.get_black_moves()

    def in_stalemate(self):
        return not self.is_in_check(self.bk) and not self.get_black_moves()

    def is_in_check(self, pos):
        r, c = pos
        wr_r, wr_c = self.wr
        return wr_r == r or wr_c == c

    def get_white_moves(self):
        moves = []
        wk_r, wk_c = self.wk
        wr_r, wr_c = self.wr

        # White King moves
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = wk_r + dr, wk_c + dc
                if 0 <= nr < 4 and 0 <= nc < 4:
                    if (nr, nc) != self.wr and (abs(nr - self.bk[0]) > 1 or abs(nc - self.bk[1]) > 1):
                        moves.append(ChessState((nr, nc), self.wr, self.bk, False))

        # Rook moves
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            for step in range(1, 4):
                nr, nc = wr_r + dr * step, wr_c + dc * step
                if 0 <= nr < 4 and 0 <= nc < 4 and (nr, nc) != self.wk:
                    moves.append(ChessState(self.wk, (nr, nc), self.bk, False))
                else:
                    break
        return moves

    def get_black_moves(self):
        moves = []
        bk_r, bk_c = self.bk
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = bk_r + dr, bk_c + dc
                if 0 <= nr < 4 and 0 <= nc < 4:
                    if abs(nr - self.wk[0]) <= 1 and abs(nc - self.wk[1]) <= 1:
                        continue
                    if nr == self.wr[0] or nc == self.wr[1]:
                        continue
                    moves.append(ChessState(self.wk, self.wr, (nr, nc), True))
        return moves

    def get_moves(self):
        return self.get_white_moves() if self.white_turn else self.get_black_moves()

def evaluate(state: ChessState):
    if state.in_checkmate():
        return 1000 if not state.white_turn else -1000
    if state.in_stalemate():
        return 0
    # Heuristic: push black king to edge
    bk_r, bk_c = state.bk
    return abs(bk_r - 1.5) + abs(bk_c - 1.5)

def minimax(state, depth, alpha, beta, maximizing, stats):
    if depth == 0 or state.is_terminal():
        stats["leaf"] += 1
        return evaluate(state), state

    if maximizing:
        max_eval, best = -math.inf, None
        for child in state.get_moves():
            val, _ = minimax(child, depth-1, alpha, beta, False, stats)
            if val > max_eval:
                max_eval, best = val, child
            alpha = max(alpha, val)
            if beta <= alpha: break
        return max_eval, best
    else:
        min_eval, best = math.inf, None
        for child in state.get_moves():
            val, _ = minimax(child, depth-1, alpha, beta, True, stats)
            if val < min_eval:
                min_eval, best = val, child
            beta = min(beta, val)
            if beta <= alpha: break
        return min_eval, best

# ============ CLI DISPLAY ============
def print_board(state):
    board = [["." for _ in range(4)] for _ in range(4)]
    wk, wr, bk = state.wk, state.wr, state.bk
    board[wk[0]][wk[1]] = "K"
    board[wr[0]][wr[1]] = "R"
    board[bk[0]][bk[1]] = "k"

    print("  a b c d")
    for r in range(3, -1, -1):
        print(r+1, "|", " ".join(board[r]), "|", r+1)
    print("  a b c d\n")

def parse_move(move, state):
    # Input like a1b1, moves rook or king
    src = (int(move[1])-1, ord(move[0])-97)
    dst = (int(move[3])-1, ord(move[2])-97)
    if src == state.wk: return ChessState(dst, state.wr, state.bk, False)
    if src == state.wr: return ChessState(state.wk, dst, state.bk, False)
    return state

if __name__ == "__main__":
    state = ChessState((0,0),(0,1),(3,3),True)
    depth = 3
    while not state.is_terminal():
        print_board(state)
        if state.white_turn:
            mv = input("Enter your move (e.g. a1a2): ")
            state = parse_move(mv, state)
        else:
            stats = {"leaf":0}
            start = time.time()
            val, best = minimax(state, depth, -math.inf, math.inf, False, stats)
            end = time.time()
            print(f"Total leaf nodes processed: {stats['leaf']}")
            print(f"Processing time: {end-start:.3f} seconds")
            print(f"Best value: {val}")
            state = best
