import math
import pygame

from .constants import (
    CELL_SIZE,
    COLOR_BFS,
    COLOR_DFS,
    COLOR_END,
    COLOR_OPEN,
    COLOR_PATH,
    COLOR_START,
    COLOR_WALL,
)


def draw_grid(
    surface: pygame.Surface,
    grid: list[list[int]],
    offset: tuple[int, int],
) -> None:
    ox, oy = offset
    size = len(grid)
    for y in range(size):
        for x in range(size):
            color = COLOR_OPEN if grid[y][x] == 1 else COLOR_WALL
            rect = pygame.Rect(
                ox + x * CELL_SIZE,
                oy + y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            pygame.draw.rect(surface, color, rect)


def draw_overlays(
    surface: pygame.Surface,
    visited: set[tuple[int, int]],
    path: list[tuple[int, int]],
    offset: tuple[int, int],
    algo: str,
) -> None:
    ox, oy = offset
    visit_color = COLOR_BFS if algo == "BFS" else COLOR_DFS
    for x, y in visited:
        rect = pygame.Rect(
            ox + x * CELL_SIZE,
            oy + y * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE,
        )
        pygame.draw.rect(surface, visit_color, rect)
    for x, y in path:
        rect = pygame.Rect(
            ox + x * CELL_SIZE,
            oy + y * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE,
        )
        pygame.draw.rect(surface, COLOR_PATH, rect)


def draw_start_end(surface: pygame.Surface, offset: tuple[int, int], size: int) -> None:
    ox, oy = offset
    start_rect = pygame.Rect(ox, oy, CELL_SIZE, CELL_SIZE)
    end_rect = pygame.Rect(
        ox + (size - 1) * CELL_SIZE,
        oy + (size - 1) * CELL_SIZE,
        CELL_SIZE,
        CELL_SIZE,
    )
    pygame.draw.rect(surface, COLOR_START, start_rect)
    pygame.draw.rect(surface, COLOR_END, end_rect)


def draw_frontier_pulse(
    surface: pygame.Surface,
    cell: tuple[int, int] | None,
    offset: tuple[int, int],
    t: float,
) -> None:
    if cell is None:
        return
    ox, oy = offset
    x, y = cell
    rect = pygame.Rect(
        ox + x * CELL_SIZE,
        oy + y * CELL_SIZE,
        CELL_SIZE,
        CELL_SIZE,
    )
    pulse = 0.5 + 0.5 * math.sin(t * 6.0)
    alpha = int(120 + 80 * pulse)
    overlay = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    overlay.fill((255, 255, 255, alpha))
    surface.blit(overlay, rect.topleft)
