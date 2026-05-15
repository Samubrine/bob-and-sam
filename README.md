Maze Solver Game (Python + pygame)

Short summary
- Randomly generates perfect mazes and visualizes BFS/DFS solving.
- Includes manual play, auto-solve, and side-by-side compare mode.

Requirements
- Python 3.10+
- pygame (`pip install pygame`)

Usage
- Run the game:
  - `python -m maze_solver`
- Run evaluation logging (3 sizes):
  - `python -m maze_solver --eval`

Controls
- Menu: click to select size/mode and start
- Manual mode: arrow keys to move
- Auto/Compare: use the speed slider in the top bar

Project structure
- `maze_solver/main.py` entry point and game loop
- `maze_solver/maze.py` maze generation
- `maze_solver/algorithms.py` BFS/DFS
- `maze_solver/renderer.py` pygame drawing
- `maze_solver/ui.py` UI components
- `maze_solver/constants.py` config and colors
