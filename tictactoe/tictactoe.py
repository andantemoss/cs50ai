"""
Tic Tac Toe Player
"""

import math
from copy import deepcopy

X = "X"
O = "O"
EMPTY = None
TIE = "T"

def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Returns player who has the next turn on a board.
    """
    
    X_count, O_count = 0, 0
    for row in board:
        for val in row:
            if val == X:
                X_count += 1
            elif val == O:
                O_count += 1

    # print(X_count, O_count)
    return O if X_count > O_count else X 


def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    actions = set()
    for i in range(len(board)):
        for j in range(len(board[i])):
            if board[i][j] == EMPTY:
                actions.add((i,j))
    
    # print(actions)
    return actions
    

def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    result = deepcopy(board)
    move_i, move_j = action
    
    if action not in actions(board):
        raise Exception("Invalid Action")

    if player(result) == X:
        result[move_i][move_j] = X
    elif player(result) == O:
        result[move_i][move_j] = O
    
    return result

def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    # check horizontal
    if any(row == [X, X, X] for row in board):
        return X
    if any(row == [O, O, O] for row in board):
        return O
    
    # check vertical
    for i in range(3):
        col = [board[0][i], board[1][i], board[2][i]]
        if col == [X, X, X] :
            return X
        elif col == [O, O, O]:
            return O
    
    # check diagonal
    diagonal = [board[0][0], board[1][1], board[2][2]]
    diagonal_2 = [board[0][2], board[1][1], board[2][0]]
    if [X, X, X] in (diagonal, diagonal_2): 
        return X
    elif [O, O, O] in (diagonal, diagonal_2): 
        return O

    # either because of tie or game can still go on
    return None

def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    if all(row == [EMPTY, EMPTY, EMPTY] for row in board):
        return False
    if winner(board) is not None or all(EMPTY not in row for row in board): # check if winner exists or all cells filled
        return True
    else:
        return False

def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    # You may assume utility will only be called on a board if terminal(board) is True

    if winner(board) == X:
        return 1
    elif winner(board) == O:
        return -1
    elif winner(board) == None and terminal(board) == True: # tie condition
        return 0

def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    # The move returned should be the optimal action (i, j) 
    # that is one of the allowable actions on the board. 
    # If multiple moves are equally optimal, any of those moves is acceptable.
    # If the board is a terminal board, the minimax function should return None.

    if terminal(board):
        return None
    
    possible_actions = {action: None for action in actions(board)}

    if player(board) == O:
        # O is the Minimising Player as final score should be -1
        for action in possible_actions:
            possible_actions[action] = max_value(result(board, action))
        
        # minimizing player picks action a in Actions(s) that produces the lowest value of Max-Value(Result(s, a))
        ordered_actions = dict(sorted(possible_actions.items(), key=lambda x: x[1]))
    
    if player(board) == X:
        # X is the Maximising player as final score should be 1
        for action in possible_actions:
            possible_actions[action] = min_value(result(board, action))

        # maximizing player picks action a in Actions(s) that produces the highest value of Min-Value(Result(s, a))
        ordered_actions = dict(sorted(possible_actions.items(), key=lambda x: x[1], reverse=True))

    print(ordered_actions)
    return list(ordered_actions.keys())[0]
        

def max_value(board):
    value = -math.inf

    if terminal(board):
        return utility(board)

    for action in actions(board):
        value = max(value, min_value(result(board, action))) 
    
    return value

def min_value(board):
    value = math.inf

    if terminal(board):
        return utility(board)

    for action in actions(board):
        value = min(value, max_value(result(board, action))) 
    
    return value