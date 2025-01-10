import sys
import itertools
from crossword import *


class CrosswordCreator():

    def __init__(self, crossword):
        """
        Create new CSP crossword generate.
        """
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy()
            for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        """
        Return 2D array representing a given assignment.
        """
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        """
        Print crossword assignment to the terminal.
        """
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        """
        Save crossword assignment to an image file.
        """
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        # Create a blank canvas
        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):

                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2) - 10),
                            letters[i][j], fill="black", font=font
                        )

        img.save(filename)

    def solve(self):
        """
        Enforce node and arc consistency, and then solve the CSP.
        """
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

    def enforce_node_consistency(self):
        """
        Update `self.domains` such that each variable is node-consistent.
        (Remove any values that are inconsistent with a variable's unary
         constraints; in this case, the length of the word.)
        """        
        # unary constraint
        for v in self.domains:
            to_remove = set()
            for word in self.domains[v]:
                if len(word) != v.length:
                    to_remove.add(word)
            
            for word in to_remove:
                self.domains[v].remove(word)
            

    def revise(self, x, y):
        """
        Make variable `x` arc consistent with variable `y`.
        To do so, remove values from `self.domains[x]` for which there is no
        possible corresponding value for `y` in `self.domains[y]`.

        Return True if a revision was made to the domain of `x`; return
        False if no revision was made.
        """
        revision = False
        overlap = self.crossword.overlaps[x, y]
        words_to_remove = set()

        if overlap is not None:
            overlap_x, overlap_y = overlap

            for word1 in self.domains[x]:
                # remove any value from the domain of x that does not have corresponding value in y domain

                if not any(word1[overlap_x] == word2[overlap_y] for word2 in self.domains[y]):
                    words_to_remove.add(word1)
                    revision = True
        
        for word in words_to_remove:
            self.domains[x].remove(word) 

        return revision


    def ac3(self, arcs=None):
        """
        Update `self.domains` such that each variable is arc consistent.
        If `arcs` is None, begin with initial list of all arcs in the problem.
        Otherwise, use `arcs` as the initial list of arcs to make consistent.

        Return True if arc consistency is enforced and no domains are empty;
        return False if one or more domains end up empty.
        """        
        queue = arcs

        if queue is None:
            initial_queue = list(itertools.product(self.crossword.variables, self.crossword.variables))
            queue = []
            for arc in initial_queue:
                if arc[0] != arc[1] and self.crossword.overlaps[arc[0], arc[1]] is not None:
                    queue.append((arc[0], arc[1]))
        
        while len(queue) > 0:
            # take out first element
            arc = queue.pop(0)
            
            if self.revise(arc[0], arc[1]) is True:
                # impossible to solve the problem, since there are no more possible values for the variable
                if len(self.domains[arc[0]]) == 0:
                    # not consistent
                    return False 
                
                # you need to add additional arcs to your queue to ensure that other arcs stay consistent.
                # check if consistent with other neighbours?
                neighbors = self.crossword.neighbors(arc[0]) - {arc[1]}

                for neigh in neighbors:
                    queue.append((neigh, arc[0]))


    def assignment_complete(self, assignment):
        """
        Return True if `assignment` is complete (i.e., assigns a value to each
        crossword variable); return False otherwise.
        """
        # check all values are distinct
        if all(var in assignment.keys() for var in self.crossword.variables):
            return True
        else:
            return False
            

    def consistent(self, assignment):
        """
        Return True if `assignment` is consistent (i.e., words fit in crossword
        puzzle without conflicting characters); return False otherwise.
        """
        distinct_assigned_words = set()
        for var, assigned_word in assignment.items():
            # every value is the correct length
            if var.length != len(str(assigned_word)):
                return False 
            
            # there are no conflicts between neighboring variables
            for neighbor in self.crossword.neighbors(var).intersection(assignment.keys()):
                overlap = self.crossword.overlaps[var, neighbor]

                # ensure neighbors have same letter at same position
                if not assignment[neighbor][overlap[1]] == assigned_word[overlap[0]]:
                    return False

            distinct_assigned_words.add(assigned_word)
        
        # all values are distinct
        return True if len(distinct_assigned_words) == len(assignment.keys()) else False


    def order_domain_values(self, var, assignment):
        """
        Return a list of values in the domain of `var`, in order by
        the number of values they rule out for neighboring variables.
        The first value in the list, for example, should be the one
        that rules out the fewest values among the neighbors of `var`.
        """
        # raise NotImplementedError
        domain_values = list()
        for val in self.domains[var]:
            count = 0

            remaining_neighbors = self.crossword.neighbors(var) - assignment.keys()

            for neighbor in remaining_neighbors:
                overlapping_char = self.crossword.overlaps[var, neighbor]
                
                if overlapping_char is not None:
                    for neighbouring_word in self.domains[neighbor]:
                        if neighbouring_word[overlapping_char[1]] != val[overlapping_char[0]]:
                            count += 1
            
            domain_values.append((val, count))
        
        final = list(word for word, value in sorted(domain_values, key=lambda x:x[1]))
        
        return final


    def select_unassigned_variable(self, assignment):
        """
        Return an unassigned variable not already part of `assignment`.
        Choose the variable with the minimum number of remaining values
        in its domain. If there is a tie, choose the variable with the highest
        degree. If there is a tie, any of the tied variables are acceptable
        return values.
        """
        # raise NotImplementedError
        unassigned_vars = self.crossword.variables - set(assignment.keys())
        
        lowest_var, lowest_count, highest_degree = None, 10000, -1000
        for unassigned_var in unassigned_vars:
            degree = len(self.crossword.neighbors(unassigned_var))

            if len(self.domains[unassigned_var]) < lowest_count:
                lowest_var, lowest_count, highest_degree = unassigned_var, len(self.domains[unassigned_var]), degree
        
            elif len(self.domains[unassigned_var]) == lowest_count:
                if degree > highest_degree:
                    lowest_var, lowest_count, highest_degree = unassigned_var, len(self.domains[unassigned_var]), degree
                
        return lowest_var
            

    def backtrack(self, assignment):
        """
        Using Backtracking Search, take as input a partial assignment for the
        crossword and return a complete assignment if possible to do so.

        `assignment` is a mapping from variables (keys) to words (values).

        If no assignment is possible, return None.
        """
        if self.assignment_complete(assignment):
            return assignment

        var = self.select_unassigned_variable(assignment)

        for value in self.order_domain_values(var, assignment):
            check_assignment = assignment.copy()
            check_assignment[var] = value

            if self.consistent(check_assignment):
                assignment[var] = value

                if self.backtrack(assignment) is not None:
                    return self.backtrack(assignment)
            
            try:
                assignment.pop(var)
            except KeyError:
                continue
        
        return None


def main():

    # Check usage
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    # Parse command-line arguments
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    # Generate crossword
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    # Print result
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()
