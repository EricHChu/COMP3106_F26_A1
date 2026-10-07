# Name this file to assignment1.py when you submit

# The pathfinding function must implement A* search to find the goal state
import os

#Takes the csv file in and returns the grid as a 2d list
def parseGrid(filepath):
  file = open(filepath, 'r')
  text = file.read().splitlines()
  grid = [text.split(',') for text in text]
  return grid


def pathfinding(filepath):
  # filepath is the path to a CSV file containing a grid 

  #Initialize the return values
  optimal_path = []
  optimal_path_cost = 0
  num_states_explored = 0

  #2D list of the grid
  grid = parseGrid(filepath)

  print("\n" + str(grid) + "\n")

  # optimal_path is a list of coordinate of squares visited (in order)
  # optimal_path_cost is the cost of the optimal path
  # num_states_explored is the number of states explored during A* search
  pass
  return optimal_path, optimal_path_cost, num_states_explored

fileDirectory = os.path.dirname(os.path.abspath(__file__))
pathfinding(fileDirectory + "/Examples/Example0/grid.txt")

'''
Initial Psuedocode for our pathfinding function:

Find and import file,
Format file into 2d list for running A* on,
run A* search on the 2d list to find the optimal path,
return the optimal path, cost of the optimal path, and number of states explored


For the A* search:
Calculate the heuristic for each node(We'll need to come up with one that takes
into account the fact that there are walls in the grid and that we need to
get at least 5 treasures before going to the goal)
Add our start to the frontier,
run the algoithm node by node until we reach the goal.
'''