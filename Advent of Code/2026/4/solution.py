import sys

def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = map(lambda x: x.strip(), file.readlines())

    data = list(lines)

    sol_1 = solve_1(data)
    sol_2 = solve_2(data)

    print(f"Answer part 1: {sol_1}")
    print(f"Answer part 2: {sol_2}")



def find_minimal_pattern(barcode: str) -> str:

    # NOTE: since we are interested only in the length of the minimal pattern, all the following operation relative to
    # returning the actual pattern (correct characters, rotation etc...) are not necessary
    # Here we still compute the actual string so it can be used for visual verification and debugging.

    # find first non ? char position
    # this is how many positions we need to rotate the final pattern to align the solution
    rot = next((i for i, c in enumerate(barcode) if c != "?"), 0)

    def rotate(p: str, r: int) -> str:
        # rotate the pattern by r positions: take the last r characters and move them to the front
        return p[-r:] + p[:-r]

    # knowing the number of positions to rotate, we can strip leading and trailing ? characters that give no additional information
    barcode = barcode.strip("?")

    # now that we have stripped the leading and trailing ? characters and we are left with only the meaningful part of the barcode,
    # we can first check trivial cases like empty or single character barcodes

    # TRIVIAL 1: if the barcode is all ? (so empty after stripping), any single character can serve as the minimal pattern
    if len(barcode) == 0:
        return "*"

    # TRIVIAL 2: if the barcode has a single character after stripping, that character itself is the minimal pattern
    if len(barcode) == 1:
        return barcode[0]

    # now we can handle some trivial (but not immediately obvious) cases
    # check how many distinct non ? characters are present in the barcode: this is the lower bound on the pattern's length
    present = set(c for c in barcode if c != "?")

    # TRIVIAL 3: if there is only 1 distinct non ? character in the barcode, return it as the minimal pattern
    if len(present) == 1:
        return next(iter(present))

    # TRIVIAL 4: if there are multiple distinct non ? characters but the barcode length equals the number of distinct characters
    # it is already minimal, we just need to rotate it according to the position of the first non ? character in the original barcode
    if len(present) == len(barcode):
        return rotate(barcode, rot)

    # for the remaining cases, we need to find the minimal repeating pattern that can generate the barcode

    # initialize the pattern length with the number of distinct characters (lower bound on the minimal pattern length)
    pattern_len = len(present)
    pattern = [ '*' ] * pattern_len

    # attempt to construct the minimal pattern by placing each non ? character in the appropriate position
    retry = True
    while retry:
        retry = False
        # iterate over each character in the barcode to place it in the pattern
        for i, c in enumerate(barcode):
            if c == "?":
                # if the character is ?, it does not provide any information, so we skip it
                continue
            # determine the position in the pattern where this character should go
            pos = i % len(pattern)
            if pattern[pos] == '*':
                # if the position is empty, place the character there and continue to the next character
                pattern[pos] = c
                continue
            elif pattern[pos] == c:
                # if the position already has the correct character, continue to the next character
                continue
            else:
                # if there is a conflict, increase the pattern length and retry the whole process
                pattern_len += 1
                pattern = [ '*' ] * pattern_len
                retry = True
                break

    # barcode has been successfully matched with the minimal pattern
    # return the rotated pattern to align with the leading ? chars in the original barcode
    return rotate("".join(pattern), rot)


def solve_1(data: list[str]) -> int:

    count = 0

    for barcode in data:
        minimal = find_minimal_pattern(barcode)
        count += len(minimal)
        #print(f"Barcode: {barcode}\n" 
        #      f"         {(minimal*(1+len(barcode)//len(minimal)))[:len(barcode)]} -> {minimal}\n")

    return count



def solve_2(data: list[str]) -> int:

    barcode = "".join(data)

    return len(find_minimal_pattern(barcode))
    


if __name__ == "__main__":
    main()