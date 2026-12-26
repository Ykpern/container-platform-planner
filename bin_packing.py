"""Replica placement with resource caps and anti-affinity spread."""

def place(apps,capacity=2):
    if capacity<1: raise ValueError("Invalid node capacity")
    nodes=[]
    for app in sorted(apps,key=lambda x:(-x["replicas"],x["name"])):
        for replica in range(app["replicas"]):
            options=[i for i,node in enumerate(nodes) if len(node)<capacity]
            if not options:
                nodes.append([]); options=[len(nodes)-1]
            index=min(options,key=lambda i:(sum(x["app"]==app["name"] for x in nodes[i]),len(nodes[i]),i))
            nodes[index].append({"app":app["name"],"replica":replica})
    return nodes

def analyze(data):
    nodes=place(data["applications"])
    return {"nodes":[{"id":i,"pods":pods,"free_slots":2-len(pods)} for i,pods in enumerate(nodes)],
            "total_replicas":sum(map(len,nodes)),"node_count":len(nodes)}
