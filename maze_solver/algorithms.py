from collections import deque


def bfs_steps(grid: list[list[int]]) -> tuple[list[tuple[int, int]], dict[tuple[int, int], tuple[int, int]]]:
    size = len(grid)
    start = (0, 0)
    end = (size - 1, size - 1)
    visited: set[tuple[int, int]] = set()
    parent: dict[tuple[int, int], tuple[int, int]] = {}
    order: list[tuple[int, int]] = []
    q = deque([start])
    visited.add(start)

    while q:
        current = q.popleft()
        order.append(current)
        if current == end:
            break
        x, y = current
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size and grid[ny][nx] == 1:
                nxt = (nx, ny)
                if nxt not in visited:
                    visited.add(nxt)
                    parent[nxt] = current
                    q.append(nxt)

    return order, parent


def dfs_steps(grid: list[list[int]]) -> tuple[list[tuple[int, int]], dict[tuple[int, int], tuple[int, int]]]:
    size = len(grid)
    start = (0, 0)
    end = (size - 1, size - 1)
    visited: set[tuple[int, int]] = set()
    parent: dict[tuple[int, int], tuple[int, int]] = {}
    order: list[tuple[int, int]] = []
    stack: list[tuple[int, int]] = [start]
    visited.add(start)

    while stack:
        current = stack.pop()
        order.append(current)
        if current == end:
            break
        x, y = current
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size and grid[ny][nx] == 1:
                nxt = (nx, ny)
                if nxt not in visited:
                    visited.add(nxt)
                    parent[nxt] = current
                    stack.append(nxt)

    return order, parent


def reconstruct_path(parent: dict[tuple[int, int], tuple[int, int]], end: tuple[int, int]) -> list[tuple[int, int]]:
    if end not in parent and end != (0, 0):
        return []
    path = [end]
    current = end
    while current != (0, 0):
        current = parent[current]
        path.append(current)
    path.reverse()
    return path
