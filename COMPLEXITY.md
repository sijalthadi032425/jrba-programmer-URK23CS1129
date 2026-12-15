# Time and Space Complexity Analysis

| Function | Time Complexity | Space Complexity | Reason |
| --- | --- | --- | --- |
| `binary_search` | O(log n) | O(1) | Halves the search range on each comparison and uses only fixed index variables. |
| `merge_sort` | O(n log n) | O(n) | Recursively splits the list log n times and merges n items into new lists at each level. |
| `find_duplicates` | O(n) average | O(n) | Scans n items once with O(1) average set lookups and stores seen IDs in sets (plus sorting unique duplicates). |
| `top_k_heaviest` | O(n log n) | O(n) | Sorts the list of n parcels once and slices the top k parcel IDs. |
| `shortest_route` | O((V + E) log V) | O(V + E) | Processes V towns and E roads with a min-heap (heapq) of up to O(E) entries plus O(V) tracking dictionaries. |
