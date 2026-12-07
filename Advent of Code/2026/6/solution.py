import sys
from dataclasses import dataclass
import enum
import threading

import numpy as np

INT_INF = 999999

@dataclass
class Light:
    class Type(enum.Enum):
        CORNER = 0
        EDGE = 1
        INNER = 2

    id: int
    conns: set[int]
    x: int = -1
    y: int = -1
    corner_dist: int = INT_INF


    @classmethod
    def from_string(cls, s: str) -> "Light":
        parts = s.split('-')
        id = int(parts[0])
        conns = set(map(int, parts[1].split(',')))
        return cls(id=id, conns=conns, x=-1, y=-1)

    @property
    def type(self) -> Type:
        if len(self.conns) == 2:
            return Light.Type.CORNER
        elif len(self.conns) == 3:
            return Light.Type.EDGE
        else:
            return Light.Type.INNER


def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = map(lambda x: x.strip(), file.readlines())

    lights = [Light.from_string(line) for line in lines]

    lights = dict((light.id, light) for light in lights)

    sol_1 = solve_1(lights)
    sol_2 = solve_2(lights)

    print(f"Answer part 1: {sol_1}")
    print(f"Answer part 2: {sol_2[0]},{sol_2[1]}")


def update_connections(lights: dict[int, Light]) -> None:
    """
    Lookup for lights that are referenced in connections but not present in the dictionary and add them.
    Then ensure that all connections are bidirectional
    i.e., if light A lists light B as a connection, light B should also list light A.
    """
    new_lights = {}
    for light in lights.values():
        for connection_id in light.conns:
            if connection_id not in lights:
                new_lights[connection_id] = Light(id=connection_id, conns={light.id})
    lights.update(new_lights)
    for light in lights.values():
        for connection_id in light.conns:
            lights[connection_id].conns.add(light.id)
                

def update_min_corner_dist(lights: dict[int, Light]) -> None:
    """
    Update the distance from the nearest corner for all lights.
    Uses a multi-source BFS-like approach with threads to propagate distances concurrently.
    Distances propagate from corners to all connected lights and stop when a shorter distance is already set
    """
    def set_distance(light: Light, distance: int):
        if light.corner_dist <= distance:
            return
        light.corner_dist = distance
        for connection_id in light.conns:
            if connection_id in lights:
                set_distance(lights[connection_id], distance + 1)

    corners = [light for light in lights.values() if light.type == Light.Type.CORNER]
    for corner in corners:
        t = threading.Thread(target=set_distance, args=(corner, 0)).start()
    main_thread = threading.current_thread()
    for t in (t for t in threading.enumerate() if t is not main_thread):
        t.join()


def update_coordinates_temp(lights: dict[int, Light]) -> None:
    """
    Assign arbitrary grid coordinates by walking the perimeter, then filling inward.

    The chosen corner is registered at (0, 0), and one of its connections is
    placed at (1, 0). The function follows perimeter connections, excluding
    the light it just came from, and turns the coordinate step by 90 degrees
    whenever it reaches another corner. A coordinate-to-ID lookup records the
    boundary as it is placed.

    To place interior lights, it examines the two already-placed lights
    immediately along the current x and y directions. Their shared connection,
    other than the current light, identifies the diagonal light to place. The
    scan advances through the grid and rotates its directions as it reaches
    already-placed positions, continuing until every light is in the lookup.

    This produces a grid-relative orientation determined by the chosen corner
    and connection order; it does not recover the lights' real-world orientation.
    """

    # Initialize coordinates for all lights to indicate they are not yet placed
    # We assume all the valid coordinates will be non-negative
    for light in lights.values():
        light.x = -1
        light.y = -1

    # Find an arbitrary corner to serve as the origin of the grid
    origin = next(light for light in lights.values() if light.type == Light.Type.CORNER)
    origin.x = 0
    origin.y = 0

    # choose the first connection of the origin corner to define the x-axis direction
    x_axis = lights[next(iter(origin.conns))]
    x_axis.x = 1
    x_axis.y = 0

    # Initialize the reverse lookup dictionary to quickly find the light ID based on coordinates
    rev_lu = {(0, 0): origin.id, (1, 0): x_axis.id}

    # Start walking the perimeter from the origin corner along the x-axis direction until returning to the origin.
    prev = origin
    curr = x_axis
    # increments are the direction steps for moving along the perimeter.
    # Initially, we move along the x-axis. We change axis direction whenever we encounter a corner.
    step_x, step_y = 1, 0
    while True:
        # Determine the next edge or corner light to move to, excluding the light we just came from.
        other_conn = next(x for x in curr.conns - {prev.id} if lights[x].type != Light.Type.INNER)
        prev = curr
        curr = lights[other_conn]
        if curr.x == -1 and curr.y == -1:
            # If the current light has not been placed, calculate its coordinates from previous light and current step direction.
            curr.x = prev.x + step_x
            curr.y = prev.y + step_y
            rev_lu[(curr.x, curr.y)] = curr.id
        if curr.type == Light.Type.CORNER:
            # When a corner is reached, rotate the direction of increments 90 degrees to follow the grid
            step_x, step_y = -step_y, step_x
        if curr == origin:
            # When we return to the origin corner, the perimeter walk is complete.
            break

    # at this point all the perimeter lights (edges and corners) have been placed, 
    # and the grid can be extended from its perimeter spiraling inward: we walk along the already placed
    # lights and fill the diagonal positions accordingly.

    # start again from the origin corner to fill the inner grid, direction initially along the x-axis
    step_x, step_y = 1, 0
    # diag is the direction for diagonal lookup during the inner grid filling
    diag_x, diag_y = 1, 1
    curr = lights[rev_lu[(0, 0)]]
    # iterate until all lights have been positioned on the grid
    while len(rev_lu) < len(lights):
        # Determine the 2 adjacent lights along the diagonal directions from the current light
        next_1 = lights[rev_lu[(curr.x + diag_x, curr.y)]]
        next_2 = lights[rev_lu[(curr.x, curr.y + diag_y)]]
        # Find the common connection between the two adjacent neighbors, excluding the current light itself
        common = (next_1.conns & next_2.conns) - {curr.id}
        if len(common) == 1:
            # There should be exactly one common connection between the two adjacent neighbors
            # this is the diagonally placed light relative to the current light
            next_light = lights[next(iter(common))]
            if next_light.x == -1 and next_light.y == -1:
                # If the diagonally placed light has not been positioned yet,
                # calculate its coordinates based on the current light and the diagonal direction.
                next_light.x = curr.x + diag_x
                next_light.y = curr.y + diag_y
                rev_lu[(next_light.x, next_light.y)] = next_light.id
                # assign its coordinates based on the current light and the diagonal direction
                next_light.x = curr.x + diag_x
                next_light.y = curr.y + diag_y
                rev_lu[(next_light.x, next_light.y)] = next_light.id
                # Move to the next light along the current step direction
                curr = lights[rev_lu[(curr.x + step_x, curr.y + step_y)]]
            else:
                # If the diagonally placed light has already been positioned, simply move to it
                # and rotate the directions since that's the next light to follow along the inward spiral path
                curr = next_light
                # rotate the directions for the next step in the inward spiral by 90 degrees
                diag_x, diag_y = -diag_y, diag_x
                step_x, step_y = -step_y, step_x
        else:
            raise ValueError(f"Unexpected number of common connections: {common}")


def apply_transformation(lights: dict[int, Light], known: dict[int, tuple[int, int]]) -> None:

    ids = list(known.keys())

    # extract the coordinates of the known lights in the arbitrary placement
    src_points = np.array([
        [ lights[ids[0]].x, lights[ids[0]].y ],
        [ lights[ids[1]].x, lights[ids[1]].y ],
        [ lights[ids[2]].x, lights[ids[2]].y ]
    ], dtype=float)

    # extract the coordinates of the known lights in the real placement
    dst_points = np.array([known[ids[0]], known[ids[1]], known[ids[2]]], dtype=float)

    # create homogeneous coordinates for the source and destination points to facilitate affine transformation
    src = np.vstack([src_points.T, np.ones(3)])
    dst = np.vstack([dst_points.T, np.ones(3)])

    # solve for the transformation matrix T = D * inv(S) that maps the arbitrary placement to the real placement
    transf = dst @ np.linalg.inv(src)

    # apply the transformation to all lights to update their coordinates to the real placement
    for light in lights.values():
        tcoord = transf @ np.array([light.x, light.y, 1])
        light.x = int(round(tcoord[0]))
        light.y = int(round(tcoord[1]))


def solve_1(data: dict[int, Light]) -> int:

    update_connections(data)
    update_min_corner_dist(data)

    #for light in data.values():
    #    print(f"Light {light.id} [{str(light.type)}] -> {light.conns} (dist: {light.corner_dist})")

    center_light = max(data.values(), key=lambda light: light.corner_dist)

    return center_light.id


def solve_2(data: dict[int, Light]) -> tuple[int, int]:

    update_connections(data)
    update_coordinates_temp(data)

    # we now have a temporary arbitrary placement of the lights based on the chosen corner at the origin
    # given the *real* coordinates of 3 of the lights, we can determine the transformation from the arbitrary
    # placement to the real coordinates: this transformation is a 2D affine transformation (well defined given 
    # 3 non-collinear points) most likely just a combination of translation, reflection and 90-deg rotation

    #known_points_demo = {
    #    1: (11, 20),
    #    2: (10, 22),
    #    3: (12, 20)
    #}

    known_points = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35)
    }

    # now we have the known coordinates, we can determine the transformation
    apply_transformation(data, known_points)

    # return (data[7].x, data[7].y) # demo
    return (data[2026].x, data[2026].y)
    


if __name__ == "__main__":
    main()