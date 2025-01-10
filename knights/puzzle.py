from logic import *

AKnight = Symbol("A is a Knight")
AKnave = Symbol("A is a Knave")

BKnight = Symbol("B is a Knight")
BKnave = Symbol("B is a Knave")

CKnight = Symbol("C is a Knight")
CKnave = Symbol("C is a Knave")

# Set the game rules
game_rules = And(Or(AKnight, AKnave), Or(BKnight, BKnave), Or(CKnight, CKnave))


# Puzzle 0
# A says "I am both a knight and a knave."
A_says = And(AKnight, AKnave)

knowledge0 = And(
    # TODO
    game_rules, Implication(AKnight, A_says), Implication(AKnave, Not(A_says))
)

# Puzzle 1
# A says "We are both knaves."
# B says nothing.
A_says1 = And(AKnave, BKnave)

knowledge1 = And(
    # TODO
    game_rules, Implication(AKnight, A_says1), Implication(AKnave, Not(A_says1))
)

# Puzzle 2
# A says "We are the same kind."
# B says "We are of different kinds."
A_says2 = Or(And(AKnight, BKnight), And(AKnave, BKnave))
B_says2 = Or(And(AKnight, BKnave), And(AKnave, BKnight))


knowledge2 = And(
    # TODO
    game_rules,
    Implication(AKnight, A_says2), Implication(AKnave, Not(A_says2)),
    Implication(BKnight, B_says2), Implication(BKnave, Not(B_says2))
)

# Puzzle 3
# A says either "I am a knight." or "I am a knave.", but you don't know which.
# B says "A said 'I am a knave'."
# B says "C is a knave."
# C says "A is a knight."
A_says3 = Or(AKnight, AKnave)
B_says3 = And(A_says3, AKnave)
B_says4 = CKnave
C_says = AKnight

knowledge3 = And(
    # TODO
    game_rules,
    Implication(AKnight, A_says3), Implication(AKnave, Not(A_says3)),
    Implication(BKnight, B_says3), Implication(BKnave, Not(B_says3)),
    Implication(BKnight, B_says4), Implication(BKnave, Not(B_says4)),
    Implication(CKnight, C_says), Implication(CKnave, Not(C_says))
)

def main():
    symbols = [AKnight, AKnave, BKnight, BKnave, CKnight, CKnave]
    puzzles = [
        ("Puzzle 0", knowledge0),
        ("Puzzle 1", knowledge1),
        ("Puzzle 2", knowledge2),
        ("Puzzle 3", knowledge3)
    ]
    for puzzle, knowledge in puzzles:
        print(puzzle)
        if len(knowledge.conjuncts) == 0:
            print("    Not yet implemented.")
        else:
            for symbol in symbols:
                if model_check(knowledge, symbol):
                    print(f"    {symbol}")


if __name__ == "__main__":
    main()
