import sys
from dataclasses import dataclass

@dataclass
class Point:
    name: str
    x: int
    y: int

@dataclass
class LinkFrom:
    name: str
    ref: str
    dx: int
    dy: int

@dataclass
class LinkBetween:
    name: str
    ref_1: str
    ref_2: str


def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = map(lambda x: x.strip(), file.readlines())

    point_descr = list(lines)

    sol_1 = solve_1(point_descr)

    print(f"Answer part 1: {sol_1[0]},{sol_1[1]}")


def gen_points(lines: list[str]):
    for line in lines:
        parts = line.split()
        name = parts[0]
        if parts[2] == "at":
            x, y = map(int, parts[3].split(','))
            yield Point(name, x, y)
        elif parts[3] == "from":
            dx, dy = map(int, parts[2].split(','))
            ref = parts[4] 
            yield LinkFrom(name, ref, dx, dy)
        elif parts[2] == "between":
            ref_1 = parts[3]
            ref_2 = parts[5]
            yield LinkBetween(name, ref_1, ref_2)
        else:
            raise ValueError(f"Unknown point description: {line}")


def locate(name: str, points: dict[str, Point], links: dict[str, LinkFrom | LinkBetween]) -> Point:
    """
    Recursively locate the coordinates of the point with the given name, creating a 
    Point object once its coordinates can be determined and removing the corresponding link.
    points is a dictionary of already known Point objects.
    links is a dictionary of LinkFrom or LinkBetween objects defined relative to others.
    Returns the Point object with the coordinates of the requested point.

    NOTE: this is a very narrow-visioned approach that works just for Part 1, assuming points are 
    uniques, links are uniques per point, and there are no circular dependencies and all points
    are defined in the left side of each rule. This was so wrong for Part 2, but it works for Part 1.
    """
    if name in points:
        return points[name]
    p = links[name]
    if isinstance(p, LinkFrom):
        ref_point = locate(p.ref, points, links)
        points[p.name] = Point(p.name, ref_point.x + p.dx, ref_point.y + p.dy)
        links.pop(p.name)
        return points[p.name]
    elif isinstance(p, LinkBetween):
        ref_1 = locate(p.ref_1, points, links)
        ref_2 = locate(p.ref_2, points, links)
        points[p.name] = Point(p.name, (ref_1.x + ref_2.x) // 2, (ref_1.y + ref_2.y) // 2)
        links.pop(p.name)
        return points[p.name]
    else:
        raise ValueError(f"Unknown point type: {p}")


def solve_1(data: list[str]) -> tuple[int, int]:

    temp = dict((p.name, p) for p in gen_points(data))
    points = dict((name, p) for name, p in temp.items() if isinstance(p, Point))
    links = dict((name, p) for name, p in temp.items() if isinstance(p, (LinkFrom, LinkBetween)))
    del temp

    shovel = locate("SHOVEL", points, links)

    return shovel.x, shovel.y


if __name__ == "__main__":
    main()