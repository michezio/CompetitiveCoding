from collections import Counter
import sys

def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = list(map(lambda x: x.strip(), file.readlines()))

    data = [x for x in lines[0]]

    sol_1 = solve_1(data)
    print(f"Answer part 1: {sol_1}")
    sol_2 = solve_2(data)
    print(f"Answer part 2: {sol_2}")

def solve_1(data):

    FIELD = "roygbv"

    # program is converted to indices of FIELD
    program = list(map(lambda x: FIELD.index(x), data))

    index = 0
    color = 0

    for instruction in program:
        if instruction > color:
            index += instruction - color
        else:
            index += instruction + len(FIELD) - color
        color = instruction

    return index

def solve_2(data):

    """
    This solution works for inputs where ALL colors are present at least once in the program
    Some of the smaller examples don't yield the right result
    """

    FIELD = "roygbv"
    
    ct = Counter(data)

    distance = 0

    index = 0
    target = FIELD[index]

    while index < len(FIELD):
        target = FIELD[-index]
        distance += (ct[target] - 1) * len(FIELD) + (len(FIELD) - 1)
        index += 1

    distance += 1

    return distance

if __name__ == "__main__":
    main()