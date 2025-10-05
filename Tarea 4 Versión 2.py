
from queue import PriorityQueue
import itertools
from typing import List, Tuple, Optional

class Task:
    def __init__(self, name: str, priority: int, duration: int, prerequisites: Optional[List[str]] = None):
        self.name = name
        self.priority = priority
        self.duration = duration
        self.prerequisites = prerequisites or []
        self.start_time = None
    def __repr__(self):
        return f"Task({self.name}, dur={self.duration}, prereq={self.prerequisites}, start={self.start_time})"

def longest_chain(task, remaining_tasks, memo):
    if task.name in memo: return memo[task.name]
    if not task.prerequisites:
        memo[task.name] = task.duration; return task.duration
    name_to_task = {t.name: t for t in remaining_tasks}
    candidates = [name_to_task[p] for p in task.prerequisites if p in name_to_task]
    if not candidates:
        memo[task.name] = task.duration; return task.duration
    length = task.duration + max(longest_chain(t, remaining_tasks, memo) for t in candidates)
    memo[task.name] = length; return length

class State:
    def __init__(self, available_processors: List[int], available_tasks: List[Task],
                 running: List[Tuple[int, Task, int]], path: List[Tuple[int, Task]],
                 g_score: float, h_score: float):
        self.available_processors = available_processors
        self.available_tasks = available_tasks
        self.running = running
        self.path = path
        self.g_score = g_score
        self.h_score = h_score
    def f_score(self): return self.g_score + self.h_score
    def next(self):
        next_states = []
        completed = {t.name for _, t in self.path}
        for task in self.available_tasks:
            if all(p in completed for p in task.prerequisites):
                prereq_finish = 0
                if task.prerequisites and self.path:
                    prereq_finish = max(((t.start_time or 0) + t.duration) for _, t in self.path if t.name in task.prerequisites) if self.path else 0
                for processor in self.available_processors:
                    proc_finish = 0
                    if self.running:
                        proc_finish = max((ft for p, _, ft in self.running if p == processor), default=0)
                    task_start = max(prereq_finish, proc_finish)
                    finish_time = task_start + task.duration
                    next_running = list(self.running)
                    placed_task = Task(task.name, task.priority, task.duration, task.prerequisites)
                    placed_task.start_time = task_start
                    next_running.append((processor, placed_task, finish_time))
                    next_path = self.path + [(processor, placed_task)]
                    g_score = max([ft for _, _, ft in next_running] + [0])
                    remaining = [t for t in self.available_tasks if t.name != task.name]
                    total_remaining = sum(t.duration for t in remaining)
                    memo = {}; cp = 0
                    for t in remaining: cp = max(cp, longest_chain(t, remaining, memo))
                    h_score = max(total_remaining / max(1, len(self.available_processors)), cp)
                    next_states.append(State(self.available_processors, remaining, next_running, next_path, g_score, h_score))
        return next_states

from queue import PriorityQueue
import itertools
def a_star(processors: List[int], tasks: List[Task]):
    start = State(processors, tasks, [], [], 0.0, sum(t.duration for t in tasks) / max(1, len(processors)))
    pq = PriorityQueue(); counter = itertools.count(); pq.put((start.f_score(), next(counter), start))
    expanded = 0
    while not pq.empty():
        _, _, cur = pq.get(); expanded += 1
        if not cur.available_tasks: return cur, expanded
        for nxt in cur.next(): pq.put((nxt.f_score(), next(counter), nxt))
    return None, expanded

def a_star_debug(processors: List[int], tasks: List[Task], max_steps: int = 10):
    start = State(processors, tasks, [], [], 0.0, sum(t.duration for t in tasks) / max(1, len(processors)))
    pq = PriorityQueue(); counter = itertools.count(); pq.put((start.f_score(), next(counter), start))
    expanded = 0; trace = []
    while not pq.empty():
        _, _, cur = pq.get(); expanded += 1
        snapshot = []
        for i, (f, _, st) in enumerate(list(pq.queue)[:10]):
            path_names = [t.name for _, t in st.path]
            snapshot.append((round(f,2), round(st.g_score,2), round(st.h_score,2), path_names))
        trace.append((expanded, snapshot))
        if not cur.available_tasks: return cur, expanded, trace
        for nxt in cur.next(): pq.put((nxt.f_score(), next(counter), nxt))
        if expanded >= max_steps: return None, expanded, trace
    return None, expanded, trace

if __name__ == "__main__": # Ejemplo de uso

    processors = [1, 2] # 2 ID de procesadores
    tasks = [
        Task("A", 1, 3),
        Task("B", 2, 2, ["A"]),
        Task("C", 1, 4, ["A"]),
        Task("D", 3, 1, ["B", "C"]),
        Task("E", 2, 2, ["C"]),
    ]
    
    result, expanded = a_star(processors, tasks)
    if result:
        print(f"Expanded {expanded} states.")
        for proc, task in result.path:
            print(f"Processor {proc} starts task {task.name} at time {task.start_time}")
        print(f"Total time: {result.g_score}")
    else:
        print("No solution found.")