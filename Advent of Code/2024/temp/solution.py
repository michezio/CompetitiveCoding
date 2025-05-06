import sys
import copy
import re
import functools as ft
import itertools as it
import collections as cc

def progress_bar(i, max_n):
    import sys
    p = round(20 * i / max_n)
    sys.stdout.write('\r')
    sys.stdout.write("[%-20s] %d%%" % ('=' * p, int(100 * i / max_n)))
    sys.stdout.flush()


def main(input_file, params = []):

    parsed = []

    regex = re.compile("")

    with open(input_file, "r") as file:

        for line in file.readlines():
            m = regex.match(line)
            if not m:
                print("Something went wrong!")
                exit(1)
            parsed.append(m.groups())

    sol_1 = solve_part_1(parsed, params)
    print(f"Answer part 1: {sol_1}")

    sol_2 = solve_part_2(parsed, params)
    print(f"Answer part 2: {sol_2}")



def solve_part_1(parsed, params = []):

    cumul = 0



    return cumul



def solve_part_2(parsed, params = []):
    
    cumul = 0



    return cumul





if __name__ == "__main__":
    #main("sample.txt", [])
    main("input.txt", [])