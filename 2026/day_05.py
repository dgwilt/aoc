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

    def run_buttons(self,data,keep):
        buttons = self.parse(data)
        todo = deque([("0",0)])
        visited = set()
        while todo:
            disp,depth = todo.popleft()
            if (i := int(disp)) in visited: continue
            visited.add(i)
            for b in buttons:
                if keep(nxt := (b(disp),depth+1)):
                    todo.append(nxt)
        return sum(visited)

    def run_silver(self,data):
        three_presses = lambda nxt: nxt[1] <= 3
        return self.run_buttons(data,three_presses)

    def run_gold(self,data):
        max_four_digits = lambda nxt: len(nxt[0]) <= 4
        return self.run_buttons(data,max_four_digits)

if __name__ == "__main__":

    silver_tests = ["""[9] [*9] [/2] [1->9] [oct] [bksp]""",""""""]

    gold_tests = ["""""",""""""]

    data = """[bksp] [2] [9] [0->4] [*9] [/2] [oct] [*6] [1->9]"""

    answer = AocDay5(data,silver_tests,gold_tests,argv)

    print(answer)
