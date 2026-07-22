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

