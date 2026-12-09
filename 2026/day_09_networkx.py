#!/usr/bin/env python3
"""Day 9 alternative using NetworkX and OR-Tools CP-SAT."""

import networkx as nx
from ortools.sat.python import cp_model

from day_09 import AocDay9, main


class AocDay9NetworkX(AocDay9):
    def solve(self, grid, links, rlinks, todo):
        graph = nx.Graph()
        graph.add_nodes_from(grid)
        for (x, y), cell in grid.items():
            if (x, y) in todo:
                for other in ((x + 1, y), (x, y + 1)):
                    if other in todo:
                        graph.add_edge((x, y), other, required=False)
            else:
                for dx, dy in links[cell]:
                    other = (x + dx, y + dy)
                    # if other not in grid:
                    #     return None
                    # if other not in todo and (-dx, -dy) not in links[grid[other]]:
                    #     return None
                    graph.add_edge((x, y), other, required=True)

        # if len(graph) < 4 or any(degree < 2 for _, degree in graph.degree):
        #     return None

        model = cp_model.CpModel()
        node_id = {pos: index for index, pos in enumerate(graph)}
        arcs = []
        choices = {}
        for first, second, required in graph.edges(data="required"):
            forward = model.new_bool_var("")
            backward = ~forward if required else model.new_bool_var("")
            arcs.append((node_id[first], node_id[second], forward))
            arcs.append((node_id[second], node_id[first], backward))
            choices[first, second] = (forward, backward)

        # Without self-loops, the circuit must visit every cell.
        model.add_circuit(arcs)
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 4
        status = solver.solve(model)
        if status == cp_model.INFEASIBLE:
            return None
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            raise RuntimeError(solver.status_name(status))

        loop = nx.Graph()
        loop.add_edges_from(
            edge for edge, directions in choices.items()
            if any(solver.value(direction) for direction in directions)
        )
        for x, y in todo:
            directions = tuple(sorted((a - x, b - y) for a, b in loop[x, y]))
            grid[x, y] = rlinks[directions]
        return grid


if __name__ == "__main__":
    main(AocDay9NetworkX)
