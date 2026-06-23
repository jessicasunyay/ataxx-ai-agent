from agents.agent import Agent
from store import register_agent
import sys
import numpy as np
from copy import deepcopy
import time
from helpers import execute_move, check_endgame, get_valid_moves, count_disc_count_change


@register_agent("student_agent")
class StudentAgent(Agent):

    def __init__(self):
        super(StudentAgent, self).__init__()
        self.name = "StudentAgent"
        self.board_type = "default"
        self.dir_vectors = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
        self.jump_vectors = [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, 1), (2, 1), (1, -2), (1, 2),(-2, -1), (2, -1), (-1, -2), (-1, 2), (-2, -2), (-2, 2), (2, -2), (2, 2)]

        self.weights = {
            # piece differential, mobility, corner
            "empty": (10, 2, 20, 3),
            "big_x": (10, 5, 15, 2),
            "plus": (10, 3, 15, 3),
            "point4": (15, 15, 30, 0),
            "circle": (5, 15, 30, 1),
            "wall": (5, 15, 20, 3),
            "sides": (8, 4, 15, 0),
            "default": (10, 5, 20, 3)
        }

    def identify_board(self, chess_board):
        obstacle_count = np.sum(chess_board == 3)
        if obstacle_count == 0:
            return "empty"
        elif obstacle_count == 4:
            # Check if it's plus1 (center cross) or point4 (diamond)
            if chess_board[2, 3] == 3:  # plus1 has obstacle at (2,3)
                return "plus"
            return "point4"
        elif obstacle_count == 8:
            if chess_board[1, 1] == 3:  # big_x has obstacle at (1,1)
                return "big_x"
            elif chess_board[1, 2] == 3:  # the_circle has obstacle at (1,2)
                return "circle"
            elif chess_board[1, 3] == 3:  # plus2 has obstacle at (1,3)
                return "plus"
            else:  # watch_the_sides
                return "sides"
        elif obstacle_count == 12:
            return "wall"
        else:
            return "default"

    def step(self, chess_board, player, opponent):
        """
        Implement the step function of your agent here.
        You can use the following variables to access the chess board:
        - chess_board: a numpy array of shape (board_size, board_size)
        where 0 represents an empty spot, 1 represents Player 1's discs (Blue),
        and 2 represents Player 2's discs (Brown).
        - player: 1 if this agent is playing as Player 1 (Blue), or 2 if playing as Player 2 (Brown).
        - opponent: 1 if the opponent is Player 1 (Blue), or 2 if the opponent is Player 2 (Brown).

        You should return a tuple (r,c), where (r,c) is the position where your agent
        wants to place the next disc. Use functions in helpers to determine valid moves
        and more helpful tools.

        Please check the sample implementation in agents/random_agent.py or agents/human_agent.py for more details.
        """

        start_time = time.time()

        if self.board_type is None or self.board_type == "default":
            self.board_type = self.identify_board(chess_board)

        valid_moves = get_valid_moves(chess_board, player)

        if len(valid_moves) == 0:
            return None
        if len(valid_moves) == 1:
            return valid_moves[0]

        best_move = valid_moves[0]

        max_depth = 10
        time_limit = 1.93

        try:
            for depth in range(1, max_depth + 1):
                score, move = self.minimax(chess_board, depth, float("-inf"), float("inf"), True, player, opponent, start_time, time_limit)

                if move:
                    best_move = move

                if time.time() - start_time > time_limit:
                    print(f"\rCurrent move search depth: {depth}", end="", flush=True)
                    break

        except TimeoutError:
            pass

        return best_move

    def minimax(self, board, depth, alpha, beta, maximizing_player, player, opponent, start_time, time_limit):
        if time.time() - start_time > time_limit:
            raise TimeoutError()

        is_endgame, p1_score, p2_score = check_endgame(board)
        if is_endgame:
            if maximizing_player:
                my_score = p1_score if player == 1 else p2_score
                op_score = p2_score if player == 1 else p1_score
                return (float("inf") if my_score > op_score else float("-inf")), None
            else:
                my_score = p1_score if player == 1 else p2_score
                op_score = p2_score if player == 1 else p1_score
                return (float("inf") if my_score > op_score else float("-inf")), None

        if depth == 0:
            return self.heuristic(board, player, opponent), None

        current_player = player if maximizing_player else opponent
        valid_moves = get_valid_moves(board, current_player)

        if not valid_moves:
            return self.minimax(board, depth - 1, alpha, beta, not maximizing_player, player, opponent, start_time, time_limit)[0], None

        move_scores = []
        for move in valid_moves:
            score_est = count_disc_count_change(board, move, current_player)
            move_scores.append((score_est, move))

        move_scores.sort(key=lambda x: x[0], reverse=True)
        sorted_moves = [m[1] for m in move_scores]

        best_move = sorted_moves[0]

        if maximizing_player:
            max_eval = float("-inf")
            for move in sorted_moves:
                new_board = board.copy()
                execute_move(new_board, move, player)

                eval_score, _ = self.minimax(new_board, depth - 1, alpha, beta, False, player, opponent, start_time, time_limit)

                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move

                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval, best_move
        else:
            min_eval = float("inf")
            for move in sorted_moves:
                new_board = board.copy()
                execute_move(new_board, move, opponent)

                eval_score, _ = self.minimax(new_board, depth - 1, alpha, beta, True, player, opponent, start_time, time_limit)

                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move

                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval, best_move

    def get_piece_diff(self, board, player, opponent):
        p_score = np.sum(board == player)
        o_score = np.sum(board == opponent)
        return p_score - o_score

    def get_mobility(self, board, player, opponent):
        my_moves = len(get_valid_moves(board, player))
        op_moves = len(get_valid_moves(board, opponent))
        return my_moves - op_moves

    def get_corner_score(self, board, player, opponent):
        corners = [(0, 0), (0, 6), (6, 0), (6, 6)]
        corner_score = 0
        for r, c in corners:
            if board[r, c] == player:
                corner_score += 1
            elif board[r, c] == opponent:
                corner_score -= 1
        return corner_score

    def get_frontier_discs(self, board, player, opponent):
        # pieces adjacent to empty squares, fewer frontier discs is better (more stable position).
        board_size = board.shape[0]
        player_frontier = 0
        opponent_frontier = 0

        for r in range(board_size):
            for c in range(board_size):
                if board[r, c] == player or board[r, c] == opponent:
                    # Check if this disc is adjacent to any empty square
                    is_frontier = False
                    for dr, dc in self.dir_vectors:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < board_size and 0 <= nc < board_size:
                            if board[nr, nc] == 0:  # Empty square
                                is_frontier = True
                                break

                    if is_frontier:
                        if board[r, c] == player:
                            player_frontier += 1
                        else:
                            opponent_frontier += 1

        return opponent_frontier - player_frontier

    def heuristic(self, board, player, opponent):
        w_piece, w_mob, w_corn, w_front = self.weights.get(self.board_type, self.weights["default"])

        piece_diff = self.get_piece_diff(board, player, opponent)
        mobility = self.get_mobility(board, player, opponent)
        corner_score = self.get_corner_score(board, player, opponent)
        frontier_score = self.get_frontier_discs(board, player, opponent)

        return (w_piece * piece_diff) + (w_mob * mobility) + (w_corn * corner_score) + (w_front * frontier_score)
