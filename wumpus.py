# print("ENter the 4 by  grid matrix")
# print("p for pit , w for wompus and g for gold and _ for emoty ")
# world=[]
# for _ in range(4):
#     world.append(input().split())
# def is_safe(x,y):
#     if x<0 or x>=4 or y<0 or y>=4:
#         return False
#     return world[x][y] in ['_','G']
# visited=set()
# path=[]
# def dfs(x,y):
#     if not is_safe(x,y) or (x,y) in visited :
#         return False
#     visited.add((x,y))
#     path.append((x,y))
#     if world[x][y]=='G':
#         return True
#     if dfs(x,y+1):
#         return True
#     if dfs(x+1,y):
#         return True
#     if dfs(x,y-1):
#         return True
#     if dfs(x-1,y):
#         return True
#     path.pop()
#     return False
# if dfs(0,0):
#     print("path to gold ")
#     for step in path:
#         print(step)
# else :
#     print("not found the path ")
    
from collections import deque
print("Enter start State")
start=[]
for _ in range(3):
    start+=list(map(int,input().split()))
print("Enter goal state")
goal=[]
for  _ in range(3):
    goal+=list(map(int,input().split()))
queue=deque([start])
visited=set()
parent={tuple(start):None}
def get_neighbour(state):
    neighbour=[]
    i=state.index(0)
    moves=[]
    if i>2:moves.append(-3)
    if i<6:moves.append(3)
    if i%3!=0:moves.append(-1)
    if i%3!=2:moves.append(1)
    for m in moves:
        new=state.copy()
        new[i],new[i+m]=new[i+m],new[i]
        neighbour.append(new)
    return neighbour
found=False
while queue:
    cur=queue.popleft()
    if cur==goal:
        found=True
        break
    for nxt in get_neighbour(cur):
        t=tuple(nxt)
        if t not in visited:
            visited.add(t)
            queue.append(nxt)
            parent[t]=tuple(cur)
if not found:
    print("No silution ")
else:
    path=[]
    temp=tuple(goal)
    while temp is not None:
        path.append(list(temp))
        temp=parent[temp]
    path.reverse()
    print("steps to solve")
    for p in path:
        print(p[0],p[1],p[2])
        print(p[3],p[4],p[5])
        print(p[6],p[7],p[8])
        print()

