#!/usr/bin/env python3 
from sys import argv
from aoc import AocDay

class AocDay8(AocDay):

    def parse(self,data):
        data = data.splitlines()
        pwd = data[0].split()[1]
        pstart = int(data[1].split()[2]) - 1
        plen = int(data[2].split()[2])
        return pwd, pstart, plen
    
    def run_silver(self,data):
        pwd, pstart, plen = self.parse(data)
        n, chopped = 0,0
        while chopped < pstart+plen:
            pwd += pwd[:(n+1)][::-1]
            pwd = pwd[1:]
            chopped += n
            n += 1
        return pwd[pstart-n:pstart-n+plen]

    def get_round(self,target):
        low, high = 0, target + 1
        while high - low > 1:
            mid = (low + high) // 2
            block_start = mid * (mid + 1) // 2
            if block_start <= target:
                low = mid
            else:
                high = mid
        return low
    
    def run_gold(self,data):
        pwd, pstart, plen = self.parse(data)
        pstart += 100000000000000
        seedlen = len(pwd)
        result = ""
        for tgt_ix in range(pstart, pstart+plen):
            cur_ix = tgt_ix
            while cur_ix >= seedlen:
                appended_ix = cur_ix - seedlen
                round = self.get_round(appended_ix)
                blk_offset = cur_ix - (seedlen + round*(round+1)//2)
                cur_ix = 2*round - blk_offset
            result += pwd[cur_ix]
        return result

if __name__ == "__main__":

    silver_tests = ["""Seed: abcde
Password start: 60
Password length: 8""",""""""]

    gold_tests = ["""""",""""""]

    data = """Seed: ntrhmspb
Password start: 1383
Password length: 16"""

    answer = AocDay8(data,silver_tests,gold_tests,argv)

    print(answer)
