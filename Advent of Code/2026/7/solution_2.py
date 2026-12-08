"""
Well, after 2.5 hours (with a pizza pause) of tinkering with:
- hashing problems (there are actually multiple rules for same points), it took me quite a while to figure out
- missing keys (some points are defined only in the right parts of the rules), it took me A LOT to figure out
- cyclic dependency loops with not enough fix points, this realization led to the rule inversion/derivation idea
- rule inversions (if A is offset from B then B is -offset from A), easy
- rule derivations (if A is between B and C and we know A and B, then C is same offset from A as A is from B), easy

After all this I still could not get a localization for X, as I was getting stuck on dependency loops.

My approach was the same as Part 1 solution, that is create a linked graph, start from X node (my input
fortunately had it on the left side of the rule unlike many other) and recursively try to locate all the
linked points following rules dependency. For SHOVEL it worked flawlessly, but X has a completely different
set of points completely disconnected from the SHOVEL group. Moreover, unlike the SHOVEL group, the X group
has a lot of disconnected sub-groups and no clear path from X to a fixed point to backtrace.

Code from Part 1 was becoming increasingly complex and hard to manage, since I stubbornly tried to stick with
the graph approach despite the complications it introduced and keep it backward compatible with Part 1.
I introduced reverse links, rule derivations and various heuristics to try to break the dependency loops, 
but it was still not enough.

Moreover, I spent about half an hour just looking at the input itself, trying to plot the graph and inspect
it visually to find loops that I could maybe resolve manually.

In the end, I even resorted to use Copilot :( to be sure I wasn't making dumb mistakes that I was not seeing (sorry).
Unfortunately, it decided to talk more than needed, said that the code was fine but suggested me to attempt an
algebraic approach, treat each rule as an equation and solve the system with Gauss-elimination.

Fuck. (╯°□°)╯︵ ┻━┻

I was tunnel-visioning into the graph approach, looking at rules as links between points and it never occurred to me
that in fact each rule is simply describing a linear equation!
Lets see how (I mean, it's so obvious once you see it, but it took me 3 hours and a nudge by Copilot to get there)
- AT      :  A is at 10,-13        ->   Ax = 10, Ay = -13
- FROM    :  B is -3,4 from A      ->   Bx - Ax = -3, By - Ay = 4
- BETWEEN :  C is between A and B  ->   2 * Cx = Ax + Bx and 2 * Cy = Ay + By

So basically we construct a system of linear equations from the input rules, where each point's coordinates are
variables and each rule gives us one or two equations. We can put them in a sparse matrix form and solve the 
system using standard linear algebra techniques like Gaussian elimination.

Each point name is a variable, even if it only appears as the target of another point's rule. If the same point
has multiple descriptions, all of them are constraints that must hold at the same time.

The coefficient for each point is the same in the x and y equations. Only the values on the right-hand side are
different, so I store those two values together and eliminate both coordinates in one pass. For example, an
AT rule has one coefficient for A and the right-hand side (10, -13).

The matrix is sparse: each rule mentions only one, two, or three points, so almost all point columns in a row
are zero. I store just the non-zero coefficients in a dictionary instead of allocating a huge list of zeros.
Points that only appear as references still get a column, because they are still variables in the system.

Gaussian elimination combines the equations without changing the set of possible answers. I choose one variable
as a pivot, scale its equation so that the pivot coefficient is 1, and use that equation to remove the same
variable from the other equations. `subtract_row` does that row operation. For example, if one row is
`3*A + C = 10` and a pivot row is `A + B = 4`, subtracting three copies of the pivot row leaves
`C - 3*B = -2`; `A` is eliminated, but the equation still means the same thing. I apply the same operation to
both right-hand-side values, so the x and y equations stay balanced.

I keep the rows reduced as I go: each pivot is 1 in its own row and 0 in the other pivot rows. This is the
reduced row-echelon form, so I can check the row for X directly instead of doing a separate back-substitution.
If that row still contains another free point, then changing that point could also change X, and the input
doesn't determine one unique location for it. Other points can remain unknown; I only need X to be uniquely
determined.

I attempted with floating-point numbers, but I switched to `Fraction` because normalizing a row can mean dividing
by 2 (for example, when a BETWEEN rule gives us a coefficient of 2). Fractions keep those intermediate values
exact instead of introducing floating-point rounding.

Well, that's the general idea. I also read somewhere that problems like this appear at least once in AoC every
year, and people once they recognize it go directly to solvers like Z3 for these kinds of constraint problems.
Lesson learned: sometimes it's better to spend a little time understanding the structure of the problem and 
use the right tool instead of reinventing the wheel with "clever" approaches, or force ourselves into the same
approach we used for the first part instead of scrapping it and thinking again from scratch.
"""

import sys
from fractions import Fraction


def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = map(lambda x: x.strip(), file.readlines())

    data = list(lines)
    sol_2 = solve_2(data)

    print(f"Answer part 2: {sol_2[0]},{sol_2[1]}")


def solve_2(data: list[str]) -> tuple[int, int]:

    names = set()
    equations = []

    def add_equation(terms: tuple[tuple[str, int], ...], x: int, y: int):
        """
        Add a linear equation for the given terms and right-hand side values.
        terms are tuples of (point name, coefficient).
        x and y are the right-hand side values for this equation.
        """
        coeffs = {}
        for name, coefficient in terms:
            coeffs[name] = coeffs.get(name, 0) + coefficient
            names.add(name)
        coeffs = {name: value for name, value in coeffs.items() if value}
        equations.append((coeffs, (x, y)))

    # Each description becomes a linear equation for x and y.
    # The point names are the variables, the coordinates are the values on the right.
    for line in data:
        parts = line.split()
        point = parts[0]
        if parts[2] == "at":
            # A fixed point gives us the right-hand side directly: point_x = x and point_y = y.
            x, y = map(int, parts[3].split(","))
            add_equation(((point, 1),), x, y)
        elif parts[3] == "from":
            # A point "from" another point gives us their coordinate difference: point - reference = offset.
            dx, dy = map(int, parts[2].split(","))
            add_equation(((point, 1), (parts[4], -1)), dx, dy)
        else:
            # "Between" means exactly halfway: 2 * middle = endpoint_1 + endpoint_2.
            add_equation(((point, 2), (parts[3], -1), (parts[5], -1)), 0, 0)

    # Give each point a column in the equation matrix.
    # Sorting just makes the column order predictable.
    indices = {name: index for index, name in enumerate(sorted(names))}

    # Each basis row is keyed by its pivot column.
    # The row stores non-zero coefficients only, plus the x and y values on the right.
    basis = {}
    zero = Fraction(0)

    def subtract_row(row, rhs, other_row, other_rhs, factor):
        """
        This is the row operation used by Gaussian elimination.
        `other_row` has a 1 in its pivot column, `factor` is how much of that variable is in `row`. 
        Subtracting factor copies removes it, for example, 3*A - 3*(A + B) leaves -3*B.
        """
        for column, coefficient in other_row.items():
            value = row.get(column, zero) - factor * coefficient
            if value:
                row[column] = value
            else:
                # Keep the rows sparse by dropping coefficients that cancelled out.
                row.pop(column, None)
        # The equation must stay balanced, so do the same operation on x and y.
        rhs[0] -= factor * other_rhs[0]
        rhs[1] -= factor * other_rhs[1]

    # The x and y equations have the same coefficients, so we can eliminate both together.
    # Fractions keep divisions exact since midpoint equations can make coefficients halves.
    for terms, (x, y) in equations:
        # Each clue mentions at most three points, so keep the rows sparse.
        row = {indices[name]: Fraction(coeff) for name, coeff in terms.items()}
        # Keep x and y values on the same row.
        rhs = [Fraction(x), Fraction(y)]

        # Remove variables that already have pivots in the basis.
        # This leaves only the variables that this equation can still tell us about.
        for pivot in sorted(basis):
            factor = row.get(pivot, zero)
            if factor:
                pivot_row, pivot_rhs = basis[pivot]
                subtract_row(row, rhs, pivot_row, pivot_rhs, factor)

        if not row:
            if any(rhs):
                # All point terms cancelled, but the coordinates disagree. Baaaaaad.
                raise ValueError("The location constraints are inconsistent")
            # This equation was already implied by the ones we have so it's redundant.
            continue

        # Use the first remaining variable as this row's pivot.
        # Divide the whole equation by its coefficient so the pivot becomes 1.
        pivot = min(row)
        scale = row[pivot]
        row = {column: coeff / scale for column, coeff in row.items()}
        rhs = [value / scale for value in rhs]

        # Remove the new pivot from older rows too. That way each pivot row only
        # depends on free variables, which makes it easy to check whether X is fixed.
        for old_pivot, (old_row, old_rhs) in basis.items():
            factor = old_row.get(pivot, zero)
            if factor:
                updated_rhs = list(old_rhs)
                subtract_row(old_row, updated_rhs, row, rhs, factor)
                basis[old_pivot] = (old_row, tuple(updated_rhs))

        basis[pivot] = (row, tuple(rhs))

    target_idx = indices["X"]

    if target_idx not in basis:
        raise ValueError("X is not uniquely determined")

    target_row, target_rhs = basis[target_idx]
    # If another point is still in X's row, changing it can change X as well so it's not uniquely determined.
    if any(index != target_idx and target_row.get(index, zero) for index in indices.values()):
        raise ValueError("X is not uniquely determined")

    x, y = target_rhs
    # The puzzle answer uses integer coordinates, so reject fractions instead of rounding.
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError("X does not have integer coordinates")
    
    return x.numerator, y.numerator


if __name__ == "__main__":
    main()