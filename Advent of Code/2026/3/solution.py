import sys

Grid = tuple[tuple[bool, ...], ...]

def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = map(lambda x: x.strip(), file.readlines())

    data: Grid = tuple(tuple(x == "#" for x in line) for line in lines)

    sol_1 = solve_1(data)
    print(f"Answer part 1: {sol_1}")

    sol_2 = solve_2(data)
    print(f"Answer part 2: {sol_2}")


def check_square(data: Grid, x: int, y: int, dx: int, dy: int = 0) -> bool:
    """
    Check if a square exists in the grid with the given top-left corner (x, y) and existing top-right corner at offsets dx, dy.
    - dx is the horizontal distance to the top-right corner
    - dy is the vertical distance to the top-right corner (default 0 for axis-aligned squares)  
    Returns True if bottom-left and bottom-right corner are True, False otherwise.
    """
    h = len(data)
    w = len(data[0]) if h > 0 else 0
    x2, y2 = x + dx - dy, y + dx + dy # bottom-right corner
    if not (0 <= x2 < w and 0 <= y2 < h) or not data[y2][x2]:
        return False
    x3, y3 = x - dy, y + dx # bottom-left corner
    if not (0 <= x3 < w and 0 <= y3 < h) or not data[y3][x3]:
        return False
    return True


def solve_1(data: Grid) -> int:

    height = len(data)
    width = len(data[0]) if height > 0 else 0

    squares = 0

    for y in range(height - 1):
        for x in range(width - 1):
            if data[y][x] == False:
                continue
            # Find the next True cell in the same row
            for xs in range(x + 1, width):
                if data[y][xs] == False:
                    continue
                squares += check_square(data, x, y, dx = xs - x)

    return squares


def solve_2(data: Grid) -> int:

    height = len(data)
    width = len(data[0]) if height > 0 else 0

    squares = 0

    for y in range(height - 1):
        for x in range(width - 1):
            if data[y][x] == False:
                continue
            # Find the True cells in the submatrix the right of (y, x)
            for ys in range(y, height):
                for xs in range(x + 1, width):
                    if data[ys][xs] == False:
                        continue
                    squares += check_square(data, x, y, dx = xs - x, dy = ys - y)

    return squares


if __name__ == "__main__":
    main()