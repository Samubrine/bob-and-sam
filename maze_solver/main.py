import sys
import time

import pygame

from .algorithms import bfs_steps, dfs_steps, reconstruct_path
from .constants import (
    CELL_SIZE,
    COLOR_BG,
    COLOR_TEXT,
    COLOR_TEXT_SOFT,
    FPS,
    SIZE_OPTIONS,
    SPEED_MAX,
    SPEED_MIN,
    TOP_BAR_HEIGHT,
    WINDOW_PADDING,
)
from .maze import generate_maze
from .renderer import draw_frontier_pulse, draw_grid, draw_overlays, draw_start_end
from .ui import Button, Slider, draw_badge, draw_label, draw_panel, draw_soft


def _make_fonts() -> dict[str, pygame.font.Font]:
    def load(size: int) -> pygame.font.Font:
        for name in ["Georgia", "Garamond", "Cambria", "Times New Roman"]:
            font = pygame.font.SysFont(name, size)
            if font:
                return font
        return pygame.font.Font(None, size)

    return {
        "title": load(36),
        "label": load(20),
        "small": load(16),
    }


def _grid_pixel_size(size: int) -> int:
    return size * CELL_SIZE


def _eval_log(size: int, bfs_stats: dict[str, int], dfs_stats: dict[str, int]) -> None:
    print(
        "[EVAL] Size: {0}x{0} | BFS visited: {1} | BFS path: {2} | DFS visited: {3} | DFS path: {4}".format(
            size,
            bfs_stats["visited"],
            bfs_stats["path"],
            dfs_stats["visited"],
            dfs_stats["path"],
        )
    )


def _run_eval() -> None:
    sizes = [SIZE_OPTIONS["Small"], SIZE_OPTIONS["Medium"], SIZE_OPTIONS["Large"]]
    for size in sizes:
        grid = generate_maze(size)
        bfs_order, bfs_parent = bfs_steps(grid)
        dfs_order, dfs_parent = dfs_steps(grid)
        bfs_path = reconstruct_path(bfs_parent, (size - 1, size - 1))
        dfs_path = reconstruct_path(dfs_parent, (size - 1, size - 1))
        _eval_log(
            size,
            {"visited": len(bfs_order), "path": len(bfs_path)},
            {"visited": len(dfs_order), "path": len(dfs_path)},
        )


def main() -> int:
    pygame.init()
    pygame.display.set_caption("Maze Solver")

    fonts = _make_fonts()
    current_size = SIZE_OPTIONS["Medium"]
    mode = "menu"
    algo_mode = "BFS"
    compare_mode = False

    menu_min_w = 880
    menu_min_h = 560

    def compute_game_size() -> tuple[int, int]:
        grid_px_local = _grid_pixel_size(current_size)
        if compare_mode:
            width = grid_px_local * 2 + WINDOW_PADDING * 3
        else:
            width = grid_px_local + WINDOW_PADDING * 2
        height = grid_px_local + WINDOW_PADDING * 2 + TOP_BAR_HEIGHT
        return width, height

    def compute_min_size() -> tuple[int, int]:
        if mode == "menu":
            return menu_min_w, menu_min_h
        width, height = compute_game_size()
        return max(menu_min_w, width), max(menu_min_h, height)

    grid = generate_maze(current_size)
    grid_px = _grid_pixel_size(current_size)
    screen_w, screen_h = compute_min_size()
    screen = pygame.display.set_mode((screen_w, screen_h), pygame.RESIZABLE)
    clock = pygame.time.Clock()

    slider = Slider(pygame.Rect(0, 0, 220, 30), SPEED_MIN, SPEED_MAX, 6)

    def reset_maze() -> None:
        nonlocal grid, grid_px, screen, screen_w, screen_h
        grid = generate_maze(current_size)
        grid_px = _grid_pixel_size(current_size)
        min_w, min_h = compute_min_size()
        screen_w = max(screen_w, min_w)
        screen_h = max(screen_h, min_h)
        screen = pygame.display.set_mode((screen_w, screen_h), pygame.RESIZABLE)

    menu_buttons = {
        "Small": Button(pygame.Rect(0, 0, 160, 44), "Small 11x11"),
        "Medium": Button(pygame.Rect(0, 0, 170, 44), "Medium 21x21"),
        "Large": Button(pygame.Rect(0, 0, 160, 44), "Large 31x31"),
        "Manual": Button(pygame.Rect(0, 0, 150, 48), "Manual"),
        "BFS": Button(pygame.Rect(0, 0, 120, 48), "BFS"),
        "DFS": Button(pygame.Rect(0, 0, 120, 48), "DFS"),
        "Compare": Button(pygame.Rect(0, 0, 150, 48), "Compare"),
        "Start": Button(pygame.Rect(0, 0, 230, 52), "Generate & Start"),
    }

    hud_buttons = {
        "new": Button(pygame.Rect(20, 16, 140, 36), "New Maze"),
        "menu": Button(pygame.Rect(170, 16, 140, 36), "Main Menu"),
    }

    manual_pos = (0, 0)
    manual_steps = 0
    manual_start = 0.0

    bfs_state = {}
    dfs_state = {}

    running = True
    while running:
        mouse_up = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                mouse_up = True
            elif event.type == pygame.VIDEORESIZE:
                min_w, min_h = compute_min_size()
                screen_w = max(event.w, min_w)
                screen_h = max(event.h, min_h)
                screen = pygame.display.set_mode((screen_w, screen_h), pygame.RESIZABLE)
            if mode != "menu":
                slider.handle(event)

            if mode == "manual" and event.type == pygame.KEYDOWN:
                dx, dy = 0, 0
                if event.key == pygame.K_UP:
                    dy = -1
                elif event.key == pygame.K_DOWN:
                    dy = 1
                elif event.key == pygame.K_LEFT:
                    dx = -1
                elif event.key == pygame.K_RIGHT:
                    dx = 1
                if dx or dy:
                    nx = manual_pos[0] + dx
                    ny = manual_pos[1] + dy
                    if 0 <= nx < current_size and 0 <= ny < current_size and grid[ny][nx] == 1:
                        manual_pos = (nx, ny)
                        manual_steps += 1

        mouse_pos = pygame.mouse.get_pos()
        screen.fill(COLOR_BG)

        if mode == "menu":
            title = fonts["title"].render("Maze Solver", True, COLOR_TEXT)
            title_x = (screen_w - title.get_width()) // 2
            screen.blit(title, (title_x, 90))

            section_x = (screen_w - 520) // 2
            draw_soft(screen, fonts["small"], "Maze size", (section_x, 170))
            size_y = 200
            for label in ["Small", "Medium", "Large"]:
                button = menu_buttons[label]
                button.rect.topleft = (section_x + ("Small Medium Large".split().index(label) * 180), size_y)
                button.active = current_size == SIZE_OPTIONS[label]
                button.hovered = button.rect.collidepoint(mouse_pos)
                button.draw(screen, fonts["label"])
                if button.handle(mouse_pos, mouse_up):
                    current_size = SIZE_OPTIONS[label]

            draw_soft(screen, fonts["small"], "Mode", (section_x, 270))
            mode_y = 300
            mode_positions = [
                (section_x, mode_y),
                (section_x + 170, mode_y),
                (section_x + 300, mode_y),
                (section_x + 430, mode_y),
            ]
            for label in ["Manual", "BFS", "DFS", "Compare"]:
                button = menu_buttons[label]
                button.rect.topleft = mode_positions[["Manual", "BFS", "DFS", "Compare"].index(label)]
                button.active = (
                    label == "Compare" and compare_mode
                ) or (
                    not compare_mode and label == algo_mode
                )
                button.hovered = button.rect.collidepoint(mouse_pos)
                button.draw(screen, fonts["label"])
                if button.handle(mouse_pos, mouse_up):
                    if label == "Compare":
                        compare_mode = True
                    else:
                        compare_mode = False
                        algo_mode = label

            start_button = menu_buttons["Start"]
            start_button.rect.center = (screen_w // 2, 400)
            start_button.hovered = start_button.rect.collidepoint(mouse_pos)
            start_button.draw(screen, fonts["label"])
            if start_button.handle(mouse_pos, mouse_up):
                manual_pos = (0, 0)
                manual_steps = 0
                manual_start = time.perf_counter()
                if compare_mode:
                    mode = "compare"
                elif algo_mode == "Manual":
                    mode = "manual"
                else:
                    mode = "auto"
                reset_maze()
                bfs_state = {}
                dfs_state = {}

        else:
            panel = pygame.Rect(0, 0, screen_w, TOP_BAR_HEIGHT)
            draw_panel(screen, panel)
            hud_buttons["new"].rect.topleft = (20, 18)
            hud_buttons["menu"].rect.topleft = (170, 18)
            slider.rect.topleft = (screen_w - 260, 20)
            hud_buttons["new"].hovered = hud_buttons["new"].rect.collidepoint(mouse_pos)
            hud_buttons["menu"].hovered = hud_buttons["menu"].rect.collidepoint(mouse_pos)
            hud_buttons["new"].draw(screen, fonts["small"])
            hud_buttons["menu"].draw(screen, fonts["small"])
            if hud_buttons["new"].handle(mouse_pos, mouse_up):
                reset_maze()
                manual_pos = (0, 0)
                manual_steps = 0
                manual_start = time.perf_counter()
                bfs_state = {}
                dfs_state = {}
            if hud_buttons["menu"].handle(mouse_pos, mouse_up):
                mode = "menu"
                min_w, min_h = compute_min_size()
                screen_w = max(screen_w, min_w)
                screen_h = max(screen_h, min_h)
                screen = pygame.display.set_mode((screen_w, screen_h), pygame.RESIZABLE)

            if mode == "manual":
                mode_label = "Manual"
            elif mode == "compare":
                mode_label = "Compare"
            else:
                mode_label = algo_mode
            draw_label(screen, fonts["label"], f"Mode: {mode_label}", (330, 18))

            elapsed = time.perf_counter() - manual_start
            draw_soft(screen, fonts["small"], f"Time: {elapsed:0.1f}s", (330, 42))

            if mode != "manual":
                slider.draw(screen, fonts["small"])

            grid_area_top = TOP_BAR_HEIGHT + WINDOW_PADDING
            grid_area_height = screen_h - grid_area_top - WINDOW_PADDING
            grid_area_width = screen_w - WINDOW_PADDING * 2
            grid_left = WINDOW_PADDING + max(0, (grid_area_width - grid_px) // 2)
            grid_top = grid_area_top + max(0, (grid_area_height - grid_px) // 2)
            grid_offset = (grid_left, grid_top)
            draw_grid(screen, grid, grid_offset)

            if mode == "manual":
                path = [manual_pos]
                draw_overlays(screen, {manual_pos}, path, grid_offset, "BFS")
                draw_start_end(screen, grid_offset, current_size)
                draw_label(screen, fonts["small"], f"Steps: {manual_steps}", (640, 18))
            elif mode == "auto":
                state = bfs_state if algo_mode == "BFS" else dfs_state
                if not state:
                    if algo_mode == "BFS":
                        order, parent = bfs_steps(grid)
                    else:
                        order, parent = dfs_steps(grid)
                    state.update(
                        {
                            "order": order,
                            "parent": parent,
                            "visited": set(),
                            "path": [],
                            "done": False,
                            "start_time": time.perf_counter(),
                        }
                    )

                steps_per_frame = slider.value
                for _ in range(steps_per_frame):
                    if state["done"]:
                        break
                    idx = len(state["visited"])
                    if idx < len(state["order"]):
                        cell = state["order"][idx]
                        state["visited"].add(cell)
                        if cell == (current_size - 1, current_size - 1):
                            state["path"] = reconstruct_path(state["parent"], cell)
                            state["done"] = True
                    else:
                        state["done"] = True

                draw_overlays(screen, state["visited"], state["path"], grid_offset, algo_mode)
                draw_start_end(screen, grid_offset, current_size)
                frontier = None
                if len(state["visited"]) < len(state["order"]):
                    frontier = state["order"][len(state["visited"])]
                draw_frontier_pulse(screen, frontier, grid_offset, time.perf_counter())

                draw_label(screen, fonts["small"], f"Visited: {len(state['visited'])}", (640, 18))
                if state["done"]:
                    elapsed = time.perf_counter() - state["start_time"]
                    draw_label(screen, fonts["small"], f"Path: {len(state['path'])}", (640, 42))
                    draw_label(screen, fonts["small"], f"Solved in {elapsed:0.2f}s", (760, 18))
            else:
                if not bfs_state:
                    order, parent = bfs_steps(grid)
                    bfs_state.update(
                        {
                            "order": order,
                            "parent": parent,
                            "visited": set(),
                            "path": [],
                            "done": False,
                            "start_time": time.perf_counter(),
                        }
                    )
                if not dfs_state:
                    order, parent = dfs_steps(grid)
                    dfs_state.update(
                        {
                            "order": order,
                            "parent": parent,
                            "visited": set(),
                            "path": [],
                            "done": False,
                            "start_time": time.perf_counter(),
                        }
                    )

                steps_per_frame = slider.value
                for _ in range(steps_per_frame):
                    if not bfs_state["done"]:
                        idx = len(bfs_state["visited"])
                        if idx < len(bfs_state["order"]):
                            cell = bfs_state["order"][idx]
                            bfs_state["visited"].add(cell)
                            if cell == (current_size - 1, current_size - 1):
                                bfs_state["path"] = reconstruct_path(bfs_state["parent"], cell)
                                bfs_state["done"] = True
                        else:
                            bfs_state["done"] = True
                    if not dfs_state["done"]:
                        idx = len(dfs_state["visited"])
                        if idx < len(dfs_state["order"]):
                            cell = dfs_state["order"][idx]
                            dfs_state["visited"].add(cell)
                            if cell == (current_size - 1, current_size - 1):
                                dfs_state["path"] = reconstruct_path(dfs_state["parent"], cell)
                                dfs_state["done"] = True
                        else:
                            dfs_state["done"] = True

                total_width = grid_px * 2 + WINDOW_PADDING
                left_x = max(WINDOW_PADDING, (screen_w - total_width) // 2)
                left_offset = (left_x, grid_top)
                right_offset = (left_x + grid_px + WINDOW_PADDING, grid_top)
                draw_grid(screen, grid, left_offset)
                draw_grid(screen, grid, right_offset)
                draw_overlays(screen, bfs_state["visited"], bfs_state["path"], left_offset, "BFS")
                draw_overlays(screen, dfs_state["visited"], dfs_state["path"], right_offset, "DFS")
                draw_start_end(screen, left_offset, current_size)
                draw_start_end(screen, right_offset, current_size)
                frontier_bfs = None
                frontier_dfs = None
                if len(bfs_state["visited"]) < len(bfs_state["order"]):
                    frontier_bfs = bfs_state["order"][len(bfs_state["visited"])]
                if len(dfs_state["visited"]) < len(dfs_state["order"]):
                    frontier_dfs = dfs_state["order"][len(dfs_state["visited"])]
                draw_frontier_pulse(screen, frontier_bfs, left_offset, time.perf_counter())
                draw_frontier_pulse(screen, frontier_dfs, right_offset, time.perf_counter())

                draw_label(screen, fonts["small"], f"BFS visited: {len(bfs_state['visited'])}", (640, 18))
                draw_label(screen, fonts["small"], f"DFS visited: {len(dfs_state['visited'])}", (640, 42))

                if bfs_state["done"] and dfs_state["done"]:
                    bfs_time = time.perf_counter() - bfs_state["start_time"]
                    dfs_time = time.perf_counter() - dfs_state["start_time"]
                    draw_label(screen, fonts["small"], f"BFS path: {len(bfs_state['path'])}", (820, 18))
                    draw_label(screen, fonts["small"], f"DFS path: {len(dfs_state['path'])}", (820, 42))
                    badge_rect = pygame.Rect(screen_w - 160, 16, 140, 36)
                    if len(bfs_state["path"]) <= len(dfs_state["path"]):
                        draw_badge(screen, badge_rect, "Shortest: BFS", fonts["small"])
                    else:
                        draw_badge(screen, badge_rect, "Shortest: DFS", fonts["small"])
                    badge2 = pygame.Rect(screen_w - 160, 56, 140, 36)
                    if len(bfs_state["visited"]) <= len(dfs_state["visited"]):
                        draw_badge(screen, badge2, "Fewest: BFS", fonts["small"])
                    else:
                        draw_badge(screen, badge2, "Fewest: DFS", fonts["small"])

                    if "logged" not in bfs_state:
                        _eval_log(
                            current_size,
                            {"visited": len(bfs_state["visited"]), "path": len(bfs_state["path"])},
                            {"visited": len(dfs_state["visited"]), "path": len(dfs_state["path"])},
                        )
                        bfs_state["logged"] = True
                        dfs_state["logged"] = True

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    return 0


if __name__ == "__main__":
    if "--eval" in sys.argv:
        _run_eval()
        sys.exit(0)
    sys.exit(main())
