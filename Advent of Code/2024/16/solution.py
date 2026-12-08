import copy
import sys
import time
import os

sys.setrecursionlimit(1000000)

dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]

def main(input_file, params = tuple()):

    maze = []

    with open(input_file, "r") as file:

        for line in (line.strip() for line in file.readlines()):
            maze.append([*line])
            for i in range(len(maze[-1])):
                if maze[-1][i] == '.':
                    maze[-1][i] = 0x7FFFFFFF
                elif maze[-1][i] == '#':
                    maze[-1][i] = -1
            

    maze[-2][1] = 0x7FFFFFFF
    maze[1][-2] = 0x7FFFFFFF

    os.system('cls' if os.name=='nt' else 'clear')

    print(f"Running on '{input_file}'...")
            
    sol_1 = solve_part_1((copy.deepcopy(maze),))
    print(f"Answer part 1: {sol_1}")

    sol_2 = solve_part_2((copy.deepcopy(maze),))
    print(f"Answer part 2: {sol_2}")


def print_step(maze, x, y, d):
    dd = ">v<^"[d]
    
    print("\033[F" * (len(maze) + 1))
    for ly, line in enumerate(maze):
        ls = [str(x % 10) if -1 < x < 0x7FFFFFF0 else "█" if x == -1 else ' ' for x in line]
        if ly == y:
            ls[x] = dd
        print(''.join(ls))

    time.sleep(0.2)


def print_path(maze):

    sx, sy = len(maze[0]) - 2, 1
    while (sx != 1 or sy != len(maze) - 2):
        c = maze[sy][sx]
        maze[sy][sx] = -2
        print("\033[F" * (len(maze) + 1))
        for line in maze:
            ls = [ chr(0x2591) if x == -2 else "█" if x == -1 else " " for x in line]
            print(''.join(ls))
        x, y = sx + 1, sy
        if (-1 < maze[y][x] < c):
            sx, sy = x, y
            continue
        x, y = sx - 1, sy
        if (-1 < maze[y][x] < c):
            sx, sy = x, y
            continue
        x, y = sx, sy - 1
        if (-1 < maze[y][x] < c):
            sx, sy = x, y
            continue
        x, y = sx, sy + 1
        if (-1 < maze[y][x] < c):
            sx, sy = x, y
            continue
    maze[-2][1] = -2
    print("\033[F" * (len(maze) + 1))
    for line in maze:
        ls = [ chr(0x2591) if x == -2 else "█" if x == -1 else " " for x in line]
        print(''.join(ls))

 

def walk(maze, x, y, d, cost):
       
    #print_step(maze, x, y, d)

    c = maze[y][x]

    if y == 1 and x == len(maze[1]) - 2:
        if c > cost:
            maze[y][x] = cost
        return
    
    dx, dy = dirs[d]

    if c == -1:
        return
    elif c <= cost and maze[y+dy][x+dx] <= cost + 1:
        return
    else:
        maze[y][x] = cost

    walk(maze, x+dx, y+dy, d, cost + 1) 

    nd = (d+1) % len(dirs)
    dx, dy = dirs[nd] 
    walk(maze, x+dx, y+dy, nd, 1000 + cost + 1) 

    nd = (len(dirs) + d-1) % len(dirs)
    dx, dy = dirs[nd] 
    walk(maze, x+dx, y+dy, nd, 1000 + cost + 1) 


def walk_back(maze, x, y):
       
    #print_step(maze, x, y, d)

    c = maze[y][x]

    if c <= -1:
        return
    
    maze[y][x] = -2

    if (-1 < maze[y][x-1] < c):
        walk_back(maze, x-1, y)

    if (-1 < maze[y][x+1] < c):
        walk_back(maze, x+1, y)

    if (-1 < maze[y-1][x] < c):
        walk_back(maze, x, y-1)

    if (-1 < maze[y+1][x] < c):
        walk_back(maze, x, y+1)


def solve_part_1(parsed, params = tuple()):

    maze = parsed[0]
    
    sx, sy = 1, len(maze) - 2 # bottom left corner

    walk(maze, sx, sy, 0, 0)

    cost = maze[1][-2]

    #print_path(maze)
    
    return cost



def solve_part_2(parsed, params = tuple()):
    
    maze = parsed[0]
    
    sx, sy = 1, len(maze) - 2 # bottom left corner

    walk(maze, sx, sy, 0, 0)

    walk_back(maze, len(maze[0])-2, 1)

    cumul = 0

    for line in maze:
        cumul += line.count(-2)

    #print("\033[F" * (len(maze) + 1))
    for line in maze:
        ls = [ chr(0x2591) if x == -2 else "█" if x == -1 else " " for x in line]
        print(''.join(ls))
    
    return cumul





if __name__ == "__main__":
    main(sys.argv[1], ())
