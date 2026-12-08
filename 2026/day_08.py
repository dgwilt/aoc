#!/usr/bin/env python3 
from sys import argv
from aoc import AocDay

class AocDay8(AocDay):

    def parse(self,data):
        data = data.splitlines()
        seed = data[0].split()[1]
        pstart = int(data[1].split()[2]) - 1
        plen = int(data[2].split()[2])
        return seed, pstart, plen
    
    def run_silver(self,data):
        seed, pstart, plen = self.parse(data)
        n, chopped = 0,0
        while chopped < pstart+plen:
            seed = seed[1:] + seed[:(n+1)][::-1]
            chopped += n
            n += 1
        return seed[pstart-n:pstart-n+plen]

    def get_round(self,target):
        lo, hi = 0, target + 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            block_start = mid * (mid + 1) // 2
            if block_start <= target:
                lo = mid
            else:
                hi = mid
        return lo
    
    def run_gold(self,data):
        seed, pstart, plen = self.parse(data)
        pstart += 100000000000000
        seedlen, result = len(seed), ""
        for tgt_ix in range(pstart, pstart+plen):
            cur_ix = tgt_ix
            # Work backwards from the target to the source for each character
            while cur_ix >= seedlen:
                round = self.get_round(cur_ix - seedlen)
                blk_offset = cur_ix - (seedlen + round*(round+1)//2)
                cur_ix = 2*round - blk_offset
            result += seed[cur_ix]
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
