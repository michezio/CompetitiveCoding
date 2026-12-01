from collections import Counter
import sys

def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = map(lambda x: x.strip(), file.readlines())

    data = list(map(int, lines))

    sol_1, sol_2 = solve(data)
    print(f"Answer part 1: {sol_1}")
    print(f"Answer part 2: {sol_2}")


def solve(data):

    ct = sorted(Counter(data).items(), key=lambda x: x[1])

    return (
        ct[-1][0] * ct[-2][0] * ct[-3][0], # product of three most common elements
        ct[0][0] * ct[1][0] * ct[2][0]     # product of three least common elements
    )

if __name__ == "__main__":
    main()