import random


def _shuffle_dirs(rng: random.Random) -> list[tuple[int, int]]:
    dirs = [(0, -2), (0, 2), (-2, 0), (2, 0)]
    rng.shuffle(dirs)
    return dirs


def generate_maze(size: int, seed: int | None = None) -> list[list[int]]:
    if size % 2 == 0 or size < 5:
        raise ValueError("Maze size must be odd and >= 5")
    rng = random.Random(seed)
    grid = [[0 for _ in range(size)] for _ in range(size)]

    start = (0, 0)
    grid[start[1]][start[0]] = 1
    stack = [start]

    while stack:
        x, y = stack[-1]
        carved = False
        for dx, dy in _shuffle_dirs(rng):
            nx = x + dx
            ny = y + dy
            if 0 <= nx < size and 0 <= ny < size and grid[ny][nx] == 0:
                wall_x = x + dx // 2
                wall_y = y + dy // 2
                grid[wall_y][wall_x] = 1
                grid[ny][nx] = 1
                stack.append((nx, ny))
                carved = True
                break
        if not carved:
            stack.pop()

    grid[0][0] = 1
    grid[size - 1][size - 1] = 1
    return grid
