# search.py
# ---------------
# Licensing Information:  You are free to use or extend this projects for
# educational purposes provided that (1) you do not distribute or publish
# solutions, (2) you retain this notice, and (3) you provide clear
# attribution to the University of Illinois at Urbana-Champaign
#
# Created by Michael Abir (abir2@illinois.edu) on 08/28/2018
# Modified by Rahul Kunji (rahulsk2@illinois.edu) on 01/16/2019

"""
This is the main entry point for MP1. You should only modify code
within this file -- the unrevised staff files will be used for all other
files and classes when code is run, so be careful to not modify anything else.
"""

import queue
import heapq

# Search should return the path and the number of states explored.
# The path should be a list of tuples in the form (row, col) that correspond
# to the positions of the path taken by your search algorithm.
# Number of states explored should be a number.
# maze is a Maze object based on the maze from the file specified by input filename
# searchMethod is the search method specified by --method flag (bfs,dfs,greedy,astar)


def search(maze, searchMethod):
    return {
        "bfs": bfs,
        "dfs": dfs,
        "greedy": greedy,
        "astar": astar,
    }.get(searchMethod)(maze)


def bfs(maze):

    start = maze.getStart()
    objectives = set(maze.getObjectives())

    if not objectives:
        return [], 0

    # For multi-objective search, state needs to include current position and visited objectives set
    # State representation: (current position, visited objectives set)
    initial_state = (start, frozenset())


    q = queue.Queue()
    q.put((initial_state, [start]))

    # Record visited states (position, visited objectives set)
    visited = set()
    visited.add(initial_state)

    # Record number of states explored
    num_states_explored = 0

    while not q.empty():
        (current_pos, visited_objs), path = q.get()
        num_states_explored += 1

        # Update visited objectives set
        new_visited_objs = set(visited_objs)
        if current_pos in objectives:
            new_visited_objs.add(current_pos)

        # Check if all objectives have been visited
        if new_visited_objs == objectives:
            return path, num_states_explored

        neighbors = maze.getNeighbors(current_pos[0], current_pos[1])

        for neighbor in neighbors:
            # Update neighbor's visited objectives set
            neighbor_visited_objs = set(new_visited_objs)
            if neighbor in objectives:
                neighbor_visited_objs.add(neighbor)

            # Create new state
            new_state = (neighbor, frozenset(neighbor_visited_objs))

            if new_state not in visited:
                visited.add(new_state)
                new_path = path + [neighbor]
                q.put((new_state, new_path))

    # If no path is found
    return [], num_states_explored


def dfs(maze):
    # Initialization
    start = maze.getStart()
    objectives = set(maze.getObjectives())  # Convert to set for easier operations

    # If no objectives, return directly
    if not objectives:
        return [], 0

    # For multi-objective search, state needs to include current position and visited objectives set
    # State representation: (current position, visited objectives set)
    initial_state = (start, frozenset())  # Using frozenset because set is not hashable

    # Initialize stack and add start point
    stack = [(initial_state, [start])]  # (state, path)

    # Record visited states (position, visited objectives set)
    visited = set()

    # Record number of states explored
    num_states_explored = 0

    while stack:
        (current_pos, visited_objs), path = stack.pop()

        # Update visited objectives set
        new_visited_objs = set(visited_objs)
        if current_pos in objectives:
            new_visited_objs.add(current_pos)

        # Create current state
        current_state = (current_pos, frozenset(new_visited_objs))

        # If this state has already been visited, skip
        if current_state in visited:
            continue

        visited.add(current_state)
        num_states_explored += 1

        # Check if all objectives have been visited
        if new_visited_objs == objectives:
            return path, num_states_explored

        # Get neighbor nodes
        neighbors = maze.getNeighbors(current_pos[0], current_pos[1])

        # To maintain consistent order with examples, we add neighbor nodes in reverse order
        for neighbor in reversed(neighbors):
            # Update neighbor's visited objectives set
            neighbor_visited_objs = set(new_visited_objs)
            if neighbor in objectives:
                neighbor_visited_objs.add(neighbor)

            # Create new state
            new_state = (neighbor, frozenset(neighbor_visited_objs))

            # Note: In DFS we don't immediately check visited, but check when popping
            new_path = path + [neighbor]
            stack.append((new_state, new_path))

    # If no path is found
    return [], num_states_explored


def greedy(maze):
    # Initialization
    start = maze.getStart()
    objectives = set(maze.getObjectives())  # Convert to set for easier operations

    # If no objectives, return directly
    if not objectives:
        return [], 0

    # Calculate minimum Manhattan distance to unvisited objectives
    def heuristic(pos, visited_objs):
        # Find all unvisited objectives
        unvisited_objs = objectives - visited_objs
        if not unvisited_objs:
            return 0

        min_dist = float("inf")
        for obj in unvisited_objs:
            dist = abs(pos[0] - obj[0]) + abs(pos[1] - obj[1])
            min_dist = min(min_dist, dist)
        return min_dist

    # For multi-objective search, state needs to include current position and visited objectives set
    # State representation: (current position, visited objectives set)
    initial_state = (start, frozenset())  # Using frozenset because set is not hashable

    # Initialize priority queue
    # (heuristic value, current state, path)
    pq = []
    heapq.heappush(pq, (heuristic(start, set()), initial_state, [start]))

    # Record visited states (position, visited objectives set)
    visited = set()

    # Record number of states explored
    num_states_explored = 0

    while pq:
        _, (current_pos, visited_objs), path = heapq.heappop(pq)

        # Update visited objectives set
        new_visited_objs = set(visited_objs)
        if current_pos in objectives:
            new_visited_objs.add(current_pos)

        # Create current state
        current_state = (current_pos, frozenset(new_visited_objs))

        # If this state has already been visited, skip
        if current_state in visited:
            continue

        visited.add(current_state)
        num_states_explored += 1

        # Check if all objectives have been visited
        if new_visited_objs == objectives:
            return path, num_states_explored

        # Get neighbor nodes
        neighbors = maze.getNeighbors(current_pos[0], current_pos[1])

        for neighbor in neighbors:
            # Update neighbor's visited objectives set
            neighbor_visited_objs = set(new_visited_objs)
            if neighbor in objectives:
                neighbor_visited_objs.add(neighbor)

            # Create new state
            new_state = (neighbor, frozenset(neighbor_visited_objs))

            if new_state not in visited:
                new_path = path + [neighbor]
                heapq.heappush(
                    pq,
                    (heuristic(neighbor, neighbor_visited_objs), new_state, new_path),
                )

    # If no path is found
    return [], num_states_explored


def astar(maze):
    # Initialization
    start = maze.getStart()
    objectives = set(maze.getObjectives())  # Convert to set for easier operations

    # If no objectives, return directly
    if not objectives:
        return [], 0

    # Calculate minimum spanning tree length to unvisited objectives (for heuristic function)
    def heuristic(pos, visited_objs):
        # Find all unvisited objectives
        unvisited_objs = list(objectives - visited_objs)
        if not unvisited_objs:
            return 0

        # If only one unvisited objective, return Manhattan distance directly
        if len(unvisited_objs) == 1:
            obj = unvisited_objs[0]
            return abs(pos[0] - obj[0]) + abs(pos[1] - obj[1])

        # If multiple unvisited objectives, calculate minimum spanning tree length as heuristic value
        # This is an admissible heuristic function because it never overestimates the actual cost
        points = [pos] + unvisited_objs
        n = len(points)
        
        # Use Prim's algorithm to calculate minimum spanning tree
        # Initialize distance array
        min_dist = [float('inf')] * n
        in_mst = [False] * n
        min_dist[0] = 0
        mst_weight = 0
        
        for _ in range(n):
            # Find the unvisited point with minimum distance
            u = -1
            for v in range(n):
                if not in_mst[v] and (u == -1 or min_dist[v] < min_dist[u]):
                    u = v
            
            # Add this point to MST
            in_mst[u] = True
            mst_weight += min_dist[u]
            
            # Update distances from other points to MST
            for v in range(n):
                if not in_mst[v]:
                    dist = abs(points[u][0] - points[v][0]) + abs(points[u][1] - points[v][1])
                    min_dist[v] = min(min_dist[v], dist)
        
        return mst_weight

    # For multi-objective search, state needs to include current position and visited objectives set
    # State representation: (current position, visited objectives set)
    initial_state = (start, frozenset())  # Using frozenset because set is not hashable

    # Initialize priority queue
    # (f_score, g_score, current state, path)
    pq = []
    initial_g = 0
    initial_h = heuristic(start, set())
    initial_f = initial_g + initial_h
    heapq.heappush(pq, (initial_f, initial_g, initial_state, [start]))

    # Record shortest distance to each state
    g_score = {initial_state: 0}

    # Record number of states explored
    num_states_explored = 0

    while pq:
        _, current_g, (current_pos, visited_objs), path = heapq.heappop(pq)

        # Update visited objectives set
        new_visited_objs = set(visited_objs)
        if current_pos in objectives:
            new_visited_objs.add(current_pos)

        # Create current state
        current_state = (current_pos, frozenset(new_visited_objs))

        # If a shorter path to current state has already been found, skip
        if current_g > g_score.get(current_state, float("inf")):
            continue

        num_states_explored += 1

        # Check if all objectives have been visited
        if new_visited_objs == objectives:
            return path, num_states_explored

        # Get neighbor nodes
        neighbors = maze.getNeighbors(current_pos[0], current_pos[1])

        for neighbor in neighbors:
            # Update neighbor's visited objectives set
            neighbor_visited_objs = set(new_visited_objs)
            if neighbor in objectives:
                neighbor_visited_objs.add(neighbor)

            # Create new state
            neighbor_state = (neighbor, frozenset(neighbor_visited_objs))

            tentative_g = current_g + 1

            # If a shorter path to neighbor state is found
            if tentative_g < g_score.get(neighbor_state, float("inf")):
                g_score[neighbor_state] = tentative_g
                f_score = tentative_g + heuristic(neighbor, neighbor_visited_objs)
                new_path = path + [neighbor]
                heapq.heappush(pq, (f_score, tentative_g, neighbor_state, new_path))

    # If no path is found
    return [], num_states_explored