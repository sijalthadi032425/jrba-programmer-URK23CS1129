import heapq


# AI-assisted (Google Antigravity), checked by me
def binary_search(sorted_items, target):
    """Return the index of target in sorted_items, or -1 if it is not present."""
    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        mid = (low + high) // 2
        guess = sorted_items[mid]
        if guess == target:
            return mid
        if guess < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1


# AI-assisted (Google Antigravity), checked by me
def merge_sort(items, key=None):
    """Return a new list sorted ascending by key(item) using stable merge sort."""
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], key=key)
    right = merge_sort(items[mid:], key=key)

    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        left_val = left[i] if key is None else key(left[i])
        right_val = right[j] if key is None else key(right[j])
        if left_val <= right_val:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result


# AI-assisted (Google Antigravity), checked by me
def find_duplicates(ids):
    """Return sorted IDs that appear more than once using O(n) set tracking."""
    seen = set()
    duplicates = set()
    for item_id in ids:
        if item_id in seen:
            duplicates.add(item_id)
        else:
            seen.add(item_id)
    return sorted(duplicates)


# AI-assisted (Google Antigravity), checked by me
def top_k_heaviest(parcels, k):
    """Return the k heaviest parcel IDs, heaviest first and smaller ID first on ties."""
    if k <= 0 or not parcels:
        return []
    ordered = sorted(parcels, key=lambda parcel: (-parcel[1], parcel[0]))
    return [parcel_id for parcel_id, _ in ordered[:k]]


# AI-assisted (Google Antigravity), checked by me
def build_graph(rows):
    """Build an undirected weighted adjacency dict from (town_a, town_b, km) rows."""
    graph = {}
    for town_a, town_b, km in rows:
        if town_a not in graph:
            graph[town_a] = {}
        if town_b not in graph:
            graph[town_b] = {}
        graph[town_a][town_b] = km
        graph[town_b][town_a] = km
    return graph


# AI-assisted (Google Antigravity), checked by me
def shortest_route(graph, start, end):
    """Return (total_km, path) for the shortest route using Dijkstra's algorithm."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    distances = {start: 0}
    previous = {}
    heap = [(0, start)]

    while heap:
        current_dist, current_town = heapq.heappop(heap)

        if current_town == end:
            path = []
            node = end
            while node is not None:
                path.append(node)
                node = previous.get(node)
            path.reverse()
            return (current_dist, path)

        if current_dist > distances.get(current_town, float("inf")):
            continue

        for neighbour, km in graph[current_town].items():
            new_dist = current_dist + km
            if new_dist < distances.get(neighbour, float("inf")):
                distances[neighbour] = new_dist
                previous[neighbour] = current_town
                heapq.heappush(heap, (new_dist, neighbour))

    return (None, [])
