#!/usr/bin/env python3 
from collections import deque
from sys import argv
from aoc import AocDay

class AocDay5(AocDay):

    def parse(self,data):
        buttons = []
        for b in data.split():
            if b == "[oct]":
                f = lambda disp : oct(int(disp))[2:]
            elif b == "[bksp]":
                f = lambda disp : disp[:-1] if len(disp) > 1 else "0"
            elif b.startswith("[*"):
                f = lambda disp, c=int(b[2]) : str(int(disp) * c)
            elif b.startswith("[/"):
                f = lambda disp, c=int(b[2]) : str(int(disp) // c)
            elif b[2:4] == "->":
                f = lambda disp, c1=b[1], c2=b[4] : disp.replace(c1,c2)
            else:
                f = lambda disp, c=b[1] : disp + c
            buttons.append(f)
        return buttons

    def run_silver(self,data):
        buttons = self.parse(data)
        todo = deque([("0",0)])
        visited = set()
        while todo:
            disp,depth = todo.popleft()
            if int(disp) in visited: continue
            visited.add(int(disp))
            if depth == 3: continue
            for b in buttons:
                todo.append((b(disp),depth+1))
        return sum(visited)

    def run_gold(self,data):
        buttons = self.parse(data)
        todo = deque(["0"])
        visited = set()
        while todo:
            disp = todo.popleft()
            if int(disp) in visited: continue
            visited.add(int(disp))
            for b in buttons:
                if len(nxt := b(disp)) <= 4:
                    todo.append(nxt)
        return sum(visited)

if __name__ == "__main__":

    silver_tests = ["""[9] [*9] [/2] [1->9] [oct] [bksp]""",""""""]

    gold_tests = ["""""",""""""]

    data = """[bksp] [2] [9] [0->4] [*9] [/2] [oct] [*6] [1->9]"""

    answer = AocDay5(data,silver_tests,gold_tests,argv)

    print(answer)
