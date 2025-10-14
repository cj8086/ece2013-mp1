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
    # 初始化
    start = maze.getStart()
    objectives = set(maze.getObjectives())  # 转换为集合便于操作

    # 如果没有目标点，直接返回
    if not objectives:
        return [], 0

    # 对于多目标点搜索，状态需要包含当前位置和已访问的目标点集合
    # 状态表示：(当前位置, 已访问的目标点集合)
    initial_state = (start, frozenset())  # 使用frozenset因为set不可哈希

    # 初始化队列，将起点加入队列
    q = queue.Queue()
    q.put((initial_state, [start]))  # (状态, 路径)

    # 记录已访问的状态 (位置, 已访问目标点集合)
    visited = set()
    visited.add(initial_state)

    # 记录探索的状态数
    num_states_explored = 0

    while not q.empty():
        (current_pos, visited_objs), path = q.get()
        num_states_explored += 1

        # 更新已访问的目标点集合
        new_visited_objs = set(visited_objs)
        if current_pos in objectives:
            new_visited_objs.add(current_pos)

        # 检查是否所有目标点都已访问
        if new_visited_objs == objectives:
            return path, num_states_explored

        # 获取邻居节点
        neighbors = maze.getNeighbors(current_pos[0], current_pos[1])

        for neighbor in neighbors:
            # 更新邻居节点的已访问目标点集合
            neighbor_visited_objs = set(new_visited_objs)
            if neighbor in objectives:
                neighbor_visited_objs.add(neighbor)

            # 创建新的状态
            new_state = (neighbor, frozenset(neighbor_visited_objs))

            if new_state not in visited:
                visited.add(new_state)
                new_path = path + [neighbor]
                q.put((new_state, new_path))

    # 如果没有找到路径
    return [], num_states_explored


def dfs(maze):
    # 初始化
    start = maze.getStart()
    objectives = set(maze.getObjectives())  # 转换为集合便于操作

    # 如果没有目标点，直接返回
    if not objectives:
        return [], 0

    # 对于多目标点搜索，状态需要包含当前位置和已访问的目标点集合
    # 状态表示：(当前位置, 已访问的目标点集合)
    initial_state = (start, frozenset())  # 使用frozenset因为set不可哈希

    # 初始化栈，将起点加入栈
    stack = [(initial_state, [start])]  # (状态, 路径)

    # 记录已访问的状态 (位置, 已访问目标点集合)
    visited = set()

    # 记录探索的状态数
    num_states_explored = 0

    while stack:
        (current_pos, visited_objs), path = stack.pop()

        # 更新已访问的目标点集合
        new_visited_objs = set(visited_objs)
        if current_pos in objectives:
            new_visited_objs.add(current_pos)

        # 创建当前状态
        current_state = (current_pos, frozenset(new_visited_objs))

        # 如果已经访问过该状态，跳过
        if current_state in visited:
            continue

        visited.add(current_state)
        num_states_explored += 1

        # 检查是否所有目标点都已访问
        if new_visited_objs == objectives:
            return path, num_states_explored

        # 获取邻居节点
        neighbors = maze.getNeighbors(current_pos[0], current_pos[1])

        # 为了保持与示例一致的顺序，我们逆序添加邻居节点
        for neighbor in reversed(neighbors):
            # 更新邻居节点的已访问目标点集合
            neighbor_visited_objs = set(new_visited_objs)
            if neighbor in objectives:
                neighbor_visited_objs.add(neighbor)

            # 创建新的状态
            new_state = (neighbor, frozenset(neighbor_visited_objs))

            # 注意：DFS中我们不立即检查visited，而是在弹出时检查
            new_path = path + [neighbor]
            stack.append((new_state, new_path))

    # 如果没有找到路径
    return [], num_states_explored


def greedy(maze):
    # 初始化
    start = maze.getStart()
    objectives = set(maze.getObjectives())  # 转换为集合便于操作

    # 如果没有目标点，直接返回
    if not objectives:
        return [], 0

    # 计算到未访问目标点的最小曼哈顿距离
    def heuristic(pos, visited_objs):
        # 找到所有未访问的目标点
        unvisited_objs = objectives - visited_objs
        if not unvisited_objs:
            return 0

        min_dist = float("inf")
        for obj in unvisited_objs:
            dist = abs(pos[0] - obj[0]) + abs(pos[1] - obj[1])
            min_dist = min(min_dist, dist)
        return min_dist

    # 对于多目标点搜索，状态需要包含当前位置和已访问的目标点集合
    # 状态表示：(当前位置, 已访问的目标点集合)
    initial_state = (start, frozenset())  # 使用frozenset因为set不可哈希

    # 初始化优先队列
    # (启发式值, 当前状态, 路径)
    pq = []
    heapq.heappush(pq, (heuristic(start, set()), initial_state, [start]))

    # 记录已访问的状态 (位置, 已访问目标点集合)
    visited = set()

    # 记录探索的状态数
    num_states_explored = 0

    while pq:
        _, (current_pos, visited_objs), path = heapq.heappop(pq)

        # 更新已访问的目标点集合
        new_visited_objs = set(visited_objs)
        if current_pos in objectives:
            new_visited_objs.add(current_pos)

        # 创建当前状态
        current_state = (current_pos, frozenset(new_visited_objs))

        # 如果已经访问过该状态，跳过
        if current_state in visited:
            continue

        visited.add(current_state)
        num_states_explored += 1

        # 检查是否所有目标点都已访问
        if new_visited_objs == objectives:
            return path, num_states_explored

        # 获取邻居节点
        neighbors = maze.getNeighbors(current_pos[0], current_pos[1])

        for neighbor in neighbors:
            # 更新邻居节点的已访问目标点集合
            neighbor_visited_objs = set(new_visited_objs)
            if neighbor in objectives:
                neighbor_visited_objs.add(neighbor)

            # 创建新的状态
            new_state = (neighbor, frozenset(neighbor_visited_objs))

            if new_state not in visited:
                new_path = path + [neighbor]
                heapq.heappush(
                    pq,
                    (heuristic(neighbor, neighbor_visited_objs), new_state, new_path),
                )

    # 如果没有找到路径
    return [], num_states_explored


def astar(maze):
    # 初始化
    start = maze.getStart()
    objectives = set(maze.getObjectives())  # 转换为集合便于操作

    # 如果没有目标点，直接返回
    if not objectives:
        return [], 0

    # 计算到未访问目标点的最小生成树长度（用于启发式函数）
    def heuristic(pos, visited_objs):
        # 找到所有未访问的目标点
        unvisited_objs = list(objectives - visited_objs)
        if not unvisited_objs:
            return 0

        # 如果只有一个未访问的目标点，直接返回曼哈顿距离
        if len(unvisited_objs) == 1:
            obj = unvisited_objs[0]
            return abs(pos[0] - obj[0]) + abs(pos[1] - obj[1])

        # 如果有多个未访问的目标点，计算最小生成树的长度作为启发式值
        # 这是一个可采纳的启发式函数，因为它不会高估实际代价
        points = [pos] + unvisited_objs
        n = len(points)
        
        # 使用 Prim 算法计算最小生成树
        # 初始化距离数组
        min_dist = [float('inf')] * n
        in_mst = [False] * n
        min_dist[0] = 0
        mst_weight = 0
        
        for _ in range(n):
            # 找到距离最小的未访问点
            u = -1
            for v in range(n):
                if not in_mst[v] and (u == -1 or min_dist[v] < min_dist[u]):
                    u = v
            
            # 将该点加入 MST
            in_mst[u] = True
            mst_weight += min_dist[u]
            
            # 更新其他点到 MST 的距离
            for v in range(n):
                if not in_mst[v]:
                    dist = abs(points[u][0] - points[v][0]) + abs(points[u][1] - points[v][1])
                    min_dist[v] = min(min_dist[v], dist)
        
        return mst_weight

    # 对于多目标点搜索，状态需要包含当前位置和已访问的目标点集合
    # 状态表示：(当前位置, 已访问的目标点集合)
    initial_state = (start, frozenset())  # 使用frozenset因为set不可哈希

    # 初始化优先队列
    # (f_score, g_score, 当前状态, 路径)
    pq = []
    initial_g = 0
    initial_h = heuristic(start, set())
    initial_f = initial_g + initial_h
    heapq.heappush(pq, (initial_f, initial_g, initial_state, [start]))

    # 记录到每个状态的最短距离
    g_score = {initial_state: 0}

    # 记录探索的状态数
    num_states_explored = 0

    while pq:
        _, current_g, (current_pos, visited_objs), path = heapq.heappop(pq)

        # 更新已访问的目标点集合
        new_visited_objs = set(visited_objs)
        if current_pos in objectives:
            new_visited_objs.add(current_pos)

        # 创建当前状态
        current_state = (current_pos, frozenset(new_visited_objs))

        # 如果已经找到更短的路径到当前状态，跳过
        if current_g > g_score.get(current_state, float("inf")):
            continue

        num_states_explored += 1

        # 检查是否所有目标点都已访问
        if new_visited_objs == objectives:
            return path, num_states_explored

        # 获取邻居节点
        neighbors = maze.getNeighbors(current_pos[0], current_pos[1])

        for neighbor in neighbors:
            # 更新邻居节点的已访问目标点集合
            neighbor_visited_objs = set(new_visited_objs)
            if neighbor in objectives:
                neighbor_visited_objs.add(neighbor)

            # 创建新的状态
            neighbor_state = (neighbor, frozenset(neighbor_visited_objs))

            tentative_g = current_g + 1

            # 如果找到更短的路径到邻居状态
            if tentative_g < g_score.get(neighbor_state, float("inf")):
                g_score[neighbor_state] = tentative_g
                f_score = tentative_g + heuristic(neighbor, neighbor_visited_objs)
                new_path = path + [neighbor]
                heapq.heappush(pq, (f_score, tentative_g, neighbor_state, new_path))

    # 如果没有找到路径
    return [], num_states_explored