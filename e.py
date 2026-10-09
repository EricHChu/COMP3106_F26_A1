# Name this file to assignment1.py when you submit

# The pathfinding function must implement A* search to find the goal state
import os

#Our frontier and nodes will need to carry treasure obtained + treasure left + steps

class State:
  def __init__(self, position, treasureObtained=None, treasureLeft=5, parent=None, g=0):
    self.position = position
    self.parent = parent
    self.treasureObtained = treasureObtained if treasureObtained is not None else []
    self.treasureLeft = treasureLeft
    self.g = g

  def copyMove(self, position):
    return State(position, self.treasureObtained.copy(), self.treasureLeft, self, self.g + 1)

  def __lt__(self, other):
    if not (self.treasureLeft <= 0 and other.treasureLeft <= 0) and not (self.treasureLeft == other.treasureLeft):
      return self.treasureLeft < other.treasureLeft
    return self.g < other.g

def hashTreasure(treasureObtained):
  hash = 0
  for i in range(len(treasureObtained)):
    hash += 1 << treasureObtained[i]
  return hash


def pathfinding(filepath):
  # filepath is the path to a CSV file containing a grid 

  #Initialize the return values
  optimal_path = []
  optimal_path_cost = 0
  num_states_explored = 0

  #2D list of the grid
  grid, start, goal, treasures, treasureDict = parseGrid(filepath)

  #print("\n" + str(grid) + "\n")

  #heuristicGrid, start, goal, treasures, treasureDict = testHeuristic(grid)

  print("\n","Start, Goal ",start, goal)
  print("Treasures: ",treasures)
  print("Treasure Dictionary: ",treasureDict)

  #for row in heuristicGrid:
  #  print(row)

  #grid, start, goal, treasures, treasureDict = parseGrid(filepath)

  frontier = [State(start)]

  explored = {(0,0,0): frontier[0]}

  bestGoal = None

  lowest = 5

  while(not len(frontier) == 0):
    currentState = frontier.pop(0)
    num_states_explored += 1
    #print(num_states_explored, lowest)
    #print("Position: ", currentState.position, "Treasure Obtained: ", currentState.treasureObtained, "Treasure Left: ", currentState.treasureLeft, "G: ", currentState.g)

    if currentState.position in goal and currentState.treasureLeft <= 0:
      if bestGoal == None or currentState < bestGoal:
        bestGoal = currentState
        print("Goal Found")
        optimal_path_cost = currentState.g
        while(currentState.parent != None):
          optimal_path.append(currentState.position)
          currentState = currentState.parent
        optimal_path.append(start)
        optimal_path.reverse()
        break
        continue

    #Get the possible moves from the current state
    possibleMoves = []
    for move in [[-1,0],[1,0],[0,-1],[0,1]]:
      newPos = [currentState.position[0] + move[0], currentState.position[1] + move[1]]
      if newPos[0] < 0 or newPos[0] >= len(grid) or newPos[1] < 0 or newPos[1] >= len(grid[0]):
        continue
      if grid[newPos[0]][newPos[1]] == 'X':
        continue
      possibleMoves.append(newPos)

    for move in possibleMoves:
      newState = currentState.copyMove(move)
      if (move[0], move[1]) in treasureDict and treasureDict[(move[0], move[1])] not in newState.treasureObtained:
        newState.treasureObtained.append(treasureDict[(move[0], move[1])])
        newState.treasureLeft -= treasures[treasureDict[(move[0], move[1])]][0]
        if newState.treasureLeft < lowest:
          lowest = newState.treasureLeft
      if not (move[0], move[1], hashTreasure(newState.treasureObtained)) in explored:
        explored[(move[0], move[1], hashTreasure(newState.treasureObtained))] = newState
        frontier.append(newState)
      elif newState < explored[(move[0], move[1], hashTreasure(newState.treasureObtained))]:
        explored[(move[0], move[1], hashTreasure(newState.treasureObtained))] = newState
        frontier.append(newState)

    frontier.sort(key=lambda x: x.g + calcManhatten(x.position, goal))
    #frontier.sort(key=lambda x: x.g + heuristicGrid[x.position[0]][x.position[1]])
  
  # optimal_path is a list of coordinate of squares visited (in order)
  # optimal_path_cost is the cost of the optimal path
  # num_states_explored is the number of states explored during A* search
  
  '''
  optimal_path_cost = bestGoal.g
  while(bestGoal.parent != None):
    optimal_path.append(bestGoal.position)
    bestGoal = bestGoal.parent
  optimal_path.append(start)
  optimal_path.reverse()
  '''

  return optimal_path, optimal_path_cost, num_states_explored

#Takes the csv file in and returns the grid as a 2d list
def parseGrid(filepath):
  file = open(filepath, 'r')
  text = file.read().splitlines()
  grid = [text.split(',') for text in text]

  start = [0,0]
  goal = []
  treasures = []
  treasureDict = {}
  
  for row in range(len(grid)):
    for space in range(len(grid[row])):
      if grid[row][space] == 'S':
        start = [row, space]
      elif grid[row][space] == 'G':
        goal.append([row, space])
      elif grid[row][space] == 'X':
        pass
      elif int(grid[row][space]) > 0:
        treasures.append([int(grid[row][space]),row,space])
        treasureDict[(row, space)] = len(treasures) - 1

  #print("Goals ", goal)

  return grid, start, goal, treasures, treasureDict

def calcManhatten(curr,goal):
  dist = 0
  for n in goal:
    dist += abs(curr[0] - n[0]) + abs(curr[1] - n[1])
  return dist/len(goal)

def testHeuristic(grid):
  start = [0,0]
  goal = [0,0]
  treasures = []
  treasureDict = {}
  treasureLeft = 5

  for row in range(len(grid)):
    for space in range(len(grid[row])):
      if grid[row][space] == 'S':
        start = [row, space]
      elif grid[row][space] == 'G':
        goal = [row, space]
      elif grid[row][space] == 'X':
        pass
      elif int(grid[row][space]) > 0:
        treasures.append([int(grid[row][space]),row,space])
        treasureDict[(row, space)] = len(treasures) - 1

  heuristicGrid = []
  
  for row in range(len(grid)):
    toAdd = []
    for space in range(len(grid[row])):
      if grid[row][space] == 'X':
        toAdd.append(-1)
        continue
      heuristic = calcManhatten([row, space], goal)
      treasureDist = 0
      for n in treasures:
        if treasureLeft == 0:
          break
        dist = calcManhatten([row, space], [n[1], n[2]]) * (min(n[0],5)/treasureLeft)
        if treasureDict[(n[1], n[2])] == 0:
          treasureDist += dist
        else:
          treasureDist *= dist
      #print(grid[row][space], row, space, heuristic, round(treasureDist, 2))
      toAdd.append(round(heuristic * treasureDist, 2))
    heuristicGrid.append(toAdd)

  return heuristicGrid, start, goal, treasures, treasureDict

fileDirectory = os.path.dirname(os.path.abspath(__file__))
print("Example0: ", "="*65)
print("\n",  pathfinding(fileDirectory + "/Examples/Example0/grid.txt"))
print("\nExample1: ", "="*65)
print("\n",  pathfinding(fileDirectory + "/Examples/Example1/grid.txt"))
print("\nExample2: ", "="*65)
print("\n",  pathfinding(fileDirectory + "/Examples/Example2/grid.txt"))
print("\nExample3: ", "="*65)
print("\n",  pathfinding(fileDirectory + "/Examples/Example3/grid.txt"))
print("\nExample4: ", "="*65)
print("\n",  pathfinding(fileDirectory + "/Examples/Example4/grid.txt"))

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