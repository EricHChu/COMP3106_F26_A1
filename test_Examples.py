from pathlib import Path
from assignment1 import pathfinding


def main():
    project_directory = Path(__file__).resolve().parent
    examples_directory = project_directory / "Examples"

    for example_number in range(5):
        example_directory = (
            examples_directory / f"Example{example_number}"
        )

        grid_file = example_directory / "grid.txt"
        expected_cost_file = (
            example_directory / "optimal_path_cost.txt"
        )
        expected_explored_file = (
            example_directory / "num_states_explored.txt"
        )

        print(f"\n--- Example{example_number} ---")

        try:
            path, cost, explored = pathfinding(grid_file)

            print("Returned path:", path)
            print("Returned cost:", cost)
            print("States explored:", explored)

            if expected_cost_file.exists():
                expected_cost = int(
                    expected_cost_file.read_text(encoding="utf-8-sig").strip()
                )

                print("Expected cost:", expected_cost)
                print("Cost matches:", cost == expected_cost)

            print(
                "Cost matches path length:",
                cost == len(path) - 1,
            )

            if expected_explored_file.exists():
                print(
                    "Reference explored count:",
                    expected_explored_file.read_text(
                        encoding="utf-8-sig"
                    ).strip(),
                )
            else:
                print("No reference explored count provided.")

        except (OSError, ValueError) as error:
            print("Error:", error)


if __name__ == "__main__":
    main()