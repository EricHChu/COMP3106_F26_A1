import csv
import heapq
from itertools import count

'''
Some notes b4 getting into this stupid ass long code:
    - All imports are from the Python standard library.
      - https://docs.python.org/3/library/

    - I used 'utf-8-sig' to handle UTF-8 files.
      - Source: https://stackoverflow.com/questions/57152985/what-is-the-difference-between-utf-8-and-utf-8-sig

    - I used a frozenset to represent the collected treasure positions in the state.
      - Source: https://www.geeksforgeeks.org/python/frozenset-in-python/
    
    - I used a priority queue (heapq) to implement the A* search algorithm.
      - Source: https://www.geeksforgeeks.org/python/a-search-algorithm-in-python/

    - State format: (row, column, collected_treasures)
    
    - h(n) = |current_row - goal_row| + |current_column - goal_column|
      - The heuristic ignores walls and treasure detours.
      - So while it underestimate the remaining route cost, it will not overestimate it.
        - Source: https://stackoverflow.com/questions/1012691/a-heuristic-overestimation-underestimation
      - Treasure collection is handled separately by the state and goal test.

'''


def read_grid(filepath):
    grid = []
    with open(filepath, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)

        # Loops through each row in the CSV file
        # Cleans up whitespace and ignores empty rows
        for row in reader:
            cleaned_row = []

            for cell in row:
                cleaned_row.append(cell.strip())

            if any(cleaned_row):
                grid.append(cleaned_row)

    return grid


def validate_grid_shape(grid):
    # Checks whether the grid is non-empty and rectangular
    if not grid or not grid[0]:
        raise ValueError("The grid must not be empty.")

    num_columns = len(grid[0])

    for row in grid:
        if len(row) != num_columns:
            raise ValueError("All rows must have the same number of columns.")


def find_grid_items(grid):
    start_positions = []
    goal_positions = set()
    treasures = {}

    # Validate that the grid contains only allowed tiles.
    # Finds the positions of start, goal, and treasure tiles.
    allowed_tiles = {"S", "G", "X", "0", "1", "2", "3", "4", "5"}

    # Loops through the grid to find the positions
    # of the start, goal, and treasure tiles.
    for row in range(len(grid)):
        for column in range(len(grid[row])):
            tile = grid[row][column]
            position = (row, column)

            if tile not in allowed_tiles:
                raise ValueError(
                    f"Invalid tile {tile!r} at position {position}."
                )

            if tile == "S":
                start_positions.append(position)

            elif tile == "G":
                goal_positions.add(position)

            elif tile in {"1", "2", "3", "4", "5"}:
                treasures[position] = int(tile)

    if len(start_positions) != 1:
        raise ValueError("The grid must contain exactly one start tile.")

    if not goal_positions:
        raise ValueError("The grid must contain at least one goal tile.")

    return start_positions[0], goal_positions, treasures


def build_heuristic_grid(grid, goal_positions):
    heuristic_by_position = {}

    # Calculates the Manhattan distance to the nearest goal
    # for each position in the grid.
    for row in range(len(grid)):
        for column in range(len(grid[row])):
            distances = []

            # Loops through each goal position
            # Calculates the Manhattan distance
            for goal_row, goal_column in goal_positions:
                row_distance = abs(row - goal_row)
                column_distance = abs(column - goal_column)

                distances.append(row_distance + column_distance)

            # Finds the minimum distance to any goal position
            heuristic_by_position[(row, column)] = min(distances)

    return heuristic_by_position


def get_neighbours(grid, row, column):
    num_rows = len(grid)
    num_columns = len(grid[0])

    directions = (
        (-1, 0),  # Up
        (1, 0),   # Down
        (0, -1),  # Left
        (0, 1),   # Right
    )

    neighbours = []

    # Loops through the possible directions
    # Finds valid neighbouring positions.
    for row_change, column_change in directions:
        next_row = row + row_change
        next_column = column + column_change

        outside_grid = (
            next_row < 0
            or next_row >= num_rows
            or next_column < 0
            or next_column >= num_columns
        )

        if outside_grid:
            continue

        if grid[next_row][next_column] == "X":
            continue

        neighbours.append((next_row, next_column))

    return neighbours


def collect_treasure(position, collected, treasures, treasure_totals):
    # If the position is not a treasure or has already been collected
    if position not in treasures or position in collected:
        return collected

    # If the position is a treasure and has not been collected
    next_collected = collected.union((position,))

    # If the next_collected state is not already in treasure_totals
    if next_collected not in treasure_totals:
        treasure_totals[next_collected] = (
            treasure_totals[collected] + treasures[position]
        )

    return next_collected


def is_goal_state(
    position,
    collected_value,
    goal_positions,
    required_treasure_value,
):
    # Checks if the current position is a goal
    # and if the collected treasure value meets the requirement
    at_goal = position in goal_positions
    has_enough_treasure = collected_value >= required_treasure_value

    return at_goal and has_enough_treasure


def reconstruct_path(parent, final_state):
    # Reconstructs the path from the start state to the final state
    path = []
    state = final_state

    while state is not None:
        row, column, _ = state
        path.append((row, column))
        state = parent[state]

    path.reverse()
    return path


def pathfinding(filepath):
    # The required treasure value needed b4 reaching G
    required_treasure_value = 5

    # Reads and prepares the environment.
    grid = read_grid(filepath)
    validate_grid_shape(grid)

    start, goal_positions, treasures = find_grid_items(grid)
    heuristic_by_position = build_heuristic_grid(grid, goal_positions)

    # State: (row, column, collected treasure positions).
    start_row, start_column = start
    start_state = (start_row, start_column, frozenset())

    treasure_totals = {frozenset(): 0}
    best_cost = {start_state: 0}
    parent = {start_state: None}

    # Queue entry: (f, insertion order, g, state).
    frontier = []
    insertion_order = count()

    # Initializes the priority queue with the start state
    heapq.heappush(
        frontier,
        (
            heuristic_by_position[start],
            next(insertion_order),
            0,
            start_state,
        ),
    )

    num_states_explored = 0

    while frontier:
        # Pops the state with the lowest f value from the priority queue
        _, _, current_cost, current_state = heapq.heappop(frontier)

        # Skip an older entry if a cheaper route has been found.
        if current_cost != best_cost.get(current_state):
            continue

        num_states_explored += 1

        row, column, collected = current_state
        position = (row, column)
        collected_value = treasure_totals[collected]

        if is_goal_state(
            position,
            collected_value,
            goal_positions,
            required_treasure_value,
        ):
            optimal_path = reconstruct_path(parent, current_state)

            return optimal_path, current_cost, num_states_explored

        for next_position in get_neighbours(grid, row, column):
            next_row, next_column = next_position

            next_collected = collect_treasure(
                next_position,
                collected,
                treasures,
                treasure_totals,
            )

            next_state = (next_row, next_column, next_collected)
            tentative_cost = current_cost + 1
            previous_cost = best_cost.get(next_state, float("inf"))

            # If the tentative cost is lower than the previous cost,
            # update the best cost and parent for the next state
            if tentative_cost < previous_cost:
                best_cost[next_state] = tentative_cost
                parent[next_state] = current_state

                priority = (
                    tentative_cost
                    + heuristic_by_position[next_position]
                )

                queue_entry = (
                    priority,
                    next(insertion_order),
                    tentative_cost,
                    next_state,
                )

                heapq.heappush(frontier, queue_entry)

    raise ValueError(
        "No path can collect treasure worth at least 5 "
        "and finish at a goal."
    )