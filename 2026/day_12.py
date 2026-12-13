#!/usr/bin/env python3 
from itertools import combinations
from sys import argv
from aoc import AocDay
from dataclasses import dataclass
import networkx as nx

Cell = tuple[int, int]
Layout = dict[Cell, str]
Costs = dict[str,dict[str,int]]

@dataclass
class Room:
    mundane_costs: Costs
    layout: Layout

class AocDay12(AocDay):

    def build_rooms(self,data):
        rooms = {}
        blockers = set()
        for room in data.split("\n\n\n"):
            name,_,mundane = room.split("\n\n")
            mundane = mundane.splitlines()
            dim = len(mundane)
            mid = dim//2
            name = name[-3]
            mundane = set((x,y) for y,row in enumerate(mundane) for x,cell in enumerate(row) if cell == ".")
            G = nx.Graph()
            G.add_nodes_from(mundane)
            G.add_edges_from(
                ((x,y), other)
                for x,y in mundane
                for other in ((x+1,y),(x,y+1))
                if other in mundane
            )
            W,E,N,S = ("W",0,mid),("E",dim-1,mid),("N",mid,0),("S",mid,dim-1)
            mundane_costs = {}
            for (edge0,x0,y0),(edge1,x1,y1) in combinations((W,E,N,S), 2):
                if edge0 == edge1: continue
                try:
                    plen = nx.shortest_path_length(G,(x0,y0),(x1,y1))
                except nx.NetworkXNoPath:
                    continue
                if edge0 not in mundane_costs: mundane_costs[edge0] = {}
                mundane_costs[edge0][edge1] = plen

            if not mundane_costs:
                blockers.add(name)
            else:
                rooms[name] = Room(mundane_costs,{})

        for room in data.split("\n\n\n"):
            name,layout,_ = room.split("\n\n")
            name = name[-3]
            if name in blockers: continue
            rooms[name].layout = {(x,y):cell for y,row in enumerate(layout.splitlines()) for x,cell in enumerate(row) if cell not in blockers}
                
        doors = {side: (x, y, side) for side, x, y in (W, E, N, S)}
        return rooms, doors

    def expand(self, layout, costs, doors):
        G = nx.Graph()
        G.add_nodes_from(doors.values())
        for (x, y), name in layout.items():
            # Crossing a child room costs its shortest distance at the previous level.
            for fr, tos in costs[name].items():
                for to, dist in tos.items():
                    G.add_edge((x, y, fr), (x, y, to), weight=dist)

            # Crossing a shared wall takes one step. Edges work in both directions.
            if (x + 1, y) in layout:
                G.add_edge((x, y, "E"), (x + 1, y, "W"), weight=1)
            if (x, y + 1) in layout:
                G.add_edge((x, y, "S"), (x, y + 1, "N"), weight=1)

        nxt_costs = {}
        for fr, to in combinations(doors, 2):
            try:
                dist = nx.dijkstra_path_length(G, doors[fr], doors[to])
            except nx.NetworkXNoPath:
                continue
            if fr not in nxt_costs: nxt_costs[fr] = {}
            nxt_costs[fr][to] = dist
        return nxt_costs

    def run_silver(self,data):
        DEPTH, TOPROOM = 8, "T"
        rooms, doors = self.build_rooms(data)
        costs = {name: room.mundane_costs for name, room in rooms.items()}
        # The initial recursive deployment of T adds one level before the eight expansions.
        for _ in range(1 + DEPTH):
            costs = {name: self.expand(room.layout, costs, doors) for name, room in rooms.items()}
        return costs[TOPROOM]["W"]["E"]
        
    def run_gold(self,_):
        return("Done")

if __name__ == "__main__":

    silver_tests = ["""Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##""",""""""]

    gold_tests = ["""""",""""""]

    data = """Room "F":

CwkSwvkwNHgkCkWwk2w
9HgpHKvwDkRCfRfCNHw
9CRwCRfvHCqhtn9CfgJ
KWbVRGbJwCRCBDpmprC
RfwvVCRCRfGjDJvCkCw
9VgnkRKfKGSR9wKkfWJ
fCfkGqhcKCtcDmVMbpS
K9HkwqkK9kwcKkvJhkR
GbCfkbPrcw2JDVMkgkC
sb2VkVkCRvrkRWpw9NT
WVfg2smspn92prmsHFw
fgcfwCBkgqfGkFTmswC
wRCkCTPpHRDNmjWsmwR
CJkmQ2HvTnkFjhbT2mc
wCsmcCwqwtQwGSDjhSw
KwCjkwmJWmcvwKwGwGB
FdmtSwCkdjFdSGsmCwk
CkjkdnRCBGjw9kCvsVw
FTpmTdpspBCFpstpmsV

#########.#########
#...#.#.#...#...#.#
###.#.#.###.#.###.#
#.#...#.......#.#.#
#.###.#.#######.#.#
#...#.#...........#
###.#.###.#########
#.#.........#.....#
#.#.###.#.###.###.#
..#.#...#.......#..
#.###.#.#########.#
#...#.#.#.#...#.#.#
#.#.#.###.#.###.###
#.#.#.#...#.....#.#
#.#.#.#.###.#####.#
#.#.#.#.........#.#
#.#####.###.#####.#
#.#.....#.........#
#########.#########


Room "b":

gTmBkCmTstBgSCvTCkj
CkwnfCm2CkfwKRhBkwn
kcwcRkwnCFrkMVvVDTH
wcCtdcwGckcvHwFBMNS
wpmSknKwnknRWJwRfwk
kSwdsdtBFB9HRw9pHCw
kpSkwsTnwdtBfFPTmdq
wCpt2TQtTsjDqgrmTwC
GQjkVwJWTNpVkKhswvC
BwKwkwkpkFBkgpmskRW
fkRKfhTSkgrpngsNmVR
FtnRFBwKDcfWPbkhCkR
CQtpsdtdVwKRf92Qsbq
Wng2smsTN2nwfCkDjwf
kfRfvsmscK9SMSwqCWn
vqkwkCmQcfRKfDkRgqK
KfksTmTnRCkRKkwkKCR
fkCT2smcGkgcGNqkwkq
kwmTJwmtTSwGCkGdwkJ

#########.#########
#.#.......#.#...#.#
#.#####.###.#.###.#
#.#...#.....#...#.#
#.###.#.#####.###.#
#.....#...#...#...#
#####.#.###.###.#.#
#.....#.....#.#.#.#
###.#.###.###.#.#.#
..#.#...........#..
#.#####.#.#.###.###
#.......#.#...#...#
###.#.#.#.#.#.#.###
#...#.#.#.#.#.#...#
#.#.###.###.###.###
#.#.#.#...#...#...#
#.###.#.#######.###
#.....#.#.........#
#########.#########


Room "q":

wkwkCTjk2HCQmSvwC2C
KMJhTSRwRCmHwGcCsqk
RfkwjGnGdBwCcC9CwrJ
FnfwhBRWChpTcKDmCMw
wRKfkKDJCsSChdcwk9j
DHhrHKRCjkdpTmtPtHw
MsTdjRMsnC2swCmbsmk
RgjwKRwCdSKvCwknkwC
kRFpnhsmSRfKCfCrtVf
TJwTpjkB9pbVKfWtwWt
kvTsTbTqCkP2dtrwC9B
KkCQmHwrmTq9QjDQVRk
9mTqwmTHkmHfCRfDjDk
wk2VwsTQsT2dSCkRwhk
WmJCmsTqvNpjMswMTsw
Kk2mTmQHRGjRMNkDNQB
KkrkC2bBkgqwC9BfKRC
wCHwsnkCwk9TSfKwCFS
CmsTmdmTHgtCwCGTswC

#########.#########
#.#.#.#.#.....#...#
#.#.#.#.#####.#.###
#.#...#.#.#.#...#.#
#.###.#.#.#.#.###.#
#.........#.#.#.#.#
#.###.###.#.#.#.#.#
#.#...#...#.#.....#
###.#####.#.#.#####
..#.#...........#..
#.#####.#.###.###.#
#...#...#.#.....#.#
###.###.#.#.#.###.#
#.......#.#.#...#.#
#####.#.###.#.#.#.#
#.....#.#...#.#.#.#
#######.#.#.#.#####
#.......#.#.#.....#
#########.#########


Room "f":

wkwjkSwWChBCWskCWwk
MtSDCKRKWCKRfkCKRwR
kwhcwRMJFNdHfKfGnfK
CFNJKRfgmJwCRK9mJRK
RwKwFtnDkwRfKfMwCKf
KMJ9kCRfwfDHMpVCfKf
RGSRwKfFn9VCckwRfGn
RwRFbPqkPdsCRfGpnwc
MVRCkwGSDkWwDHkWJCq
P2PHwsmpckKvHCnhTsr
KRMwC2mTprpbkvHkCmn
fKfwCJwNQPBwk9wDN2q
wRCMQ2mJRw92dbwRKRw
wHwJKwWmcwqMkDkCKDj
wT2jkCngdSRMBCwNnfC
CmVDQNnhjfRK9QkRf9w
v2QnRkDCRkRwCfwck9j
KkwCwvpSfktCwDBhkKR
kCmsTpwkh2swhVhswkC

#########.#########
#.......#.....#...#
#.###########.###.#
#.#.#.....#.#...#.#
#.#.###.###.###.#.#
#.#.#.#.#.....#...#
#.#.#.#.###.#####.#
#.#.#...#.........#
#.#.###.###.#######
..#.............#..
#.#.#####.###.###.#
#.#.#.......#.#.#.#
#.#.#.#.#.#.###.#.#
#.#.#.#.#.#...#...#
#.###.#.#.#.#.###.#
#.#...#.#.#.#...#.#
#.#.###.#.#######.#
#.#.#...#.......#.#
#########.#########


Room "D":

CkCkNTmwCGm2TQsNmwC
fMdspCvwKCk9kGwGsmJ
DHwgmwRWtHFqkWsCgkw
fgpcwCfKkw2cDdkCKkK
DVCGJGtPVkwfDTkDJKf
RvdkwCkfCdsbrwWVvVf
fDTkfFqRwmsJDsHgpkK
9JCkfkFnkCwCfvstmwK
fgdVRFsdc9pdpVWCwkf
bpNBKkBwrPmwvw9wKDd
DCRCFShmVKWQPTPmJDk
KgnWmtsTQbcCFkFTspC
KfRfws2QHfGQsNQs2Tw
RKfCvmnRwnkPkCGCFsw
kRfWcwqKgqkFQNQT2Nk
gnfwkwCRf9cwJfDkwFk
wfKCNP2cRfKvmcFTQTk
vcCknRKkRwCwCbQwDNB
kFwCVCkCVWsTsJGCkCk

#########.#########
#...#.....#.#.#.#.#
###.###.###.#.#.#.#
#...#.#.......#...#
###.#.#.#######.###
#.........#.......#
###.###.#.#.#.#####
#...#...#...#.....#
#########.#.#.#.#.#
......#...#.#.#.#..
#.#.#.###.###.#####
#.#.#...#...#.....#
#.###.#.#.###.#####
#...#.#.#...#...#.#
#.#.#.#.#.#.#.###.#
#.#.#.#.#.#.#.....#
#.#.#.#.###.#.#####
#.#.#.#.#...#.....#
#########.#########


Room "2":

CmTsmQskCdTmTmTsmsw
WmsjwnkCkCBkCWTmBgk
wCsdschPHwKDHfWCGHk
CSCTspsbjRfKvtVvkCf
whjCwsSCGpqfKkWJC9J
FTdtjCpSCB9VMVfWtnC
CSw2Pm2dSFrTtstbwhV
kKWqkwHCMBfWkWwFkWC
9PckwCstJ9ptQVg2NtC
JCwkcCTsmbmC9mcwGN2
CkwsdTQNmbQwFjFNjfk
hp2mTmHfwc9QjGkKR9S
CkwCN2TcWcfR92BkRKf
fGBgJwkRfKfRKwMBkfR
FQbJv2pqkwRK9BwFkCf
gJRgcwWrQkKCKFswWwC
fvcRhCKC9wkgPsNQpsS
wkRfC2qkFwkqFSRhsSw
ksHCwJhpTNkhkCFmwGw

#########.#########
#.....#.#.....#.#.#
#####.#.#.#.###.#.#
#.......#.#.#.....#
#.#####.#####.#####
#.#...............#
#######.#.#########
#.......#.#.......#
###.###.#.#.#.#.#.#
....#...#...#.#.#..
#.#.#.###.###.#.###
#.#.#.#...#...#...#
###.###.###.#.#.###
#...#.....#.#.#...#
###.#.#.#####.#.###
#.#.#.#.....#.#.#.#
#.###.#.#.#######.#
#.....#.#.........#
#########.#########


Room "h":

CwkmSC2TmpCvwkwSWsk
GnwkRwfgwkwF2pNrtmC
kpnRfKRKgJMCkCKFsmj
WQdtptqhbTVCsqDTskw
kfkjkwpTqCkCwK9mCgC
kCknGsmjfGqfRDdTSMC
hBCdTSknfCfDJMwCtpC
gcCkCqktPVfRWpTQkCk
wKRfkpTNnCrdVgwGCKf
SDHFsm2HG2VCkMwkwDd
DdNjCTqWTPBMdtTdtpk
9jkfCkHkwnMbsmTsTmk
R9SwGBv2TqCFmsTmTmC
RfRCjFcMBD2QmQTNQmw
fkwWp2cRkfRMwDjRhQB
KwmJkRwkwHw9wkCKkwf
CwsTdPSwTsQpTBWPtkC
k2jvscCk2jFNkwKGTsB
kJGJwJkTVRwtwCpswCH

#########.#########
#.#...#.#.....#...#
#.###.#.###.###.###
#.#...#.#.........#
#.###.#.###.#####.#
#.......#.......#.#
#######.#.#########
#...#.#.#.#.......#
###.#.#.#.#.###.###
..#.......#...#....
#.#######.#.#######
#.#.........#.#...#
#.#######.###.#.###
#.#.#.#.......#.#.#
#.#.#.###.###.#.#.#
#.#.........#.....#
###########.###.###
#.........#...#...#
#########.#########


Room "V":

CTm2kwSwChsSwgskWkw
CkmcCNJKMCkGcMTCDTV
DCwnwnw9VvVwMHCvJCk
MwCGBKhcCbwKfgtpC9q
DCGmtcwqCFSGbJkwCfk
hjCwkKvJMwRwbspH9dw
wcGtqhqkbwRvdTwCDCk
khTBFmdTckRKgsCDVwR
DmspmsmjKR9VKWwfgdV
JCjwCwjKFdPkDpNtJvN
gmdqhsPb2mbmtkhBvVK
CkwfkQqfRCP2QmCwkWJ
wptdNqRKRvqCDkCwQrw
WTsQqRfKfKMjDQrjkDS
wCmHRfCKfRfCRkRGkCR
gsmNqfgqCkCvbSDmQwk
kw2JfkKkwTmJKRCwrQj
C2VCkwJCwQNkfFsCRKC
CJCpTsTdmnhCFsmkChk

#########.#########
#...#...#.#.......#
#.#####.#.#.#######
#.#.#.............#
#.#.#######.###.###
#...#.......#.#...#
###.#######.#.#####
#.#.............#.#
#.###.#.#####.###.#
..#.#.#.#.....#....
#.#.#######.#.###.#
#...#.#.....#.#...#
#.###.#####.#####.#
#...............#.#
#.#####.#.#######.#
#.#.....#.......#.#
#.#############.#.#
#.#...........#.#.#
#########.#########


Room "G":

CgkCsjkwCRkvTCkBkvS
R9kwmpnDpJ9pCkCKMHw
RKwkBCRfgkDCwRf9VWw
GdPsnKfRMw9wMtptsVk
CwVCfGqKDw9mVvTsTsH
fCkGcvcf9sJWmVwCgmk
RGpTqkFn9wkDmsdJ9TB
RwkmpBWpbNtpTmsC9Cf
KfkQNPHWV9QNsNQNPCw
HFTqRwvdSCkhkwCwCWm
w2NckWbSGkvTmwgmstw
gHfRgVKDN2JwWmpsTkC
KCqKMwkwRMNPtsN2Nkf
KgHRDBCTJCwhTwkChCf
fKwJKkCNsTsCvTswvmV
kCwBwCwbCwkwDmCWVwk
CksdmqkKwDVRfgkRvHK
Mm2BwpqhqGNJDtQdpCf
wCJhTspTpNpTpkGmTsJ

#########.#########
#.......#.#.....#.#
#######.#.#####.#.#
#.#.#.#.#...#.#...#
#.#.#.#.#.###.###.#
#.#.#...#.#...#.#.#
#.#.#.###.#.###.#.#
#.#.....#.#...#...#
#.#####.#.###.#.###
..#.........#.#....
#####.#######.#.###
#.................#
#.###.#.###.#######
#.#...#.#.#.....#.#
#.###.#.#.#.#.###.#
#.#...#.#.#.#.....#
#########.#.#####.#
#.........#.....#.#
#########.#########


Room "P":

wmTBwBCvTJvCkgTCgTS
kCTnwbptwk9kMtNkwCf
KCTqCPkWkfRWpkwkCpc
RCwpSDwfkcRfgCwRkTq
GtmBKfvVCfRMtwKMCwK
kNQdptdjKRDdwgHKwRf
CVCwCsmtdc9smbk9pdJ
Cw2rSCwmBfMCwCvdm2B
DNHfDdmQPnDmcgtQCkC
nkwJkwkHwMbwFpkhBCW
wkwkjhmQsqMNQTwkGHK
kGdShQTJkHwfGsNpTwf
hsTPQpjgmQsPmBFsBCR
wNTJ9jRCgJWPS9TBFtJ
CHksJfkvcwJKfkwFmQB
vTs2TbSfKCsHMQPQkfK
Cw2JvnRCwv2sqKkGwkw
kmVgnRkCkwCkqMTsQTk
CmsHwkwdp2TsJhswGmk

#########.#########
#.....#...#...#...#
#####.#.###.#####.#
#.#.#.....#.#.#.#.#
#.#.###.###.#.#.#.#
#.#.#.#...#.#.#...#
#.#.#.###.#.#.#.###
#.....#.#.#.#...#.#
#####.#.#.#.#.###.#
..#.........#.#....
#.#.#.#.#.###.#.###
#...#.#.#.......#.#
#.#######.#.###.#.#
#.#...#...#...#...#
#.###.#.#####.#.#.#
#...#.......#.#.#.#
#.#.#.#.###.#.#.###
#.#.#.#.#...#.#...#
#########.#########


Room "J":

W2wCjWNwkrsmBwCQsCk
k9wCDVFkCkwCRKCfWTJ
kfwfDTsTHCrnf9tVKwC
RfKfDswCwCVRDHCk9cf
RhqFcwkKfCkfDCfKfCf
FShjf9JGchPJRkKRfCq
krTqDcCj9kfvVR9pdwK
CJCqwhSfMmnKCMHCwCf
CwNPsTbVkwfRKRkFnFc
psVkCwcwCcKRK9dCGmP
CksTbQtpQptptrBC2jf
MTsTJKCNrmQNBCDCwMc
CkvjwJCqMBwChw9jgqK
CtH9NTmcw9Ns2kfRwKR
vsNJKkNPSKDCkwkhwRK
RCVwHWVKfwkvw9mkCcK
fW2CkngqCkWtTJgTwCw
fw9CkVKDCRfgwkMTwCk
CkpTmTJCwbptmptsmtH

#########.#########
#...#...#.#.#.....#
#.#####.#.#.#.#####
#.#.#.#.....#...#.#
#.#.#.#####.#.###.#
#.#.....#...#.#.#.#
#.#####.###.#.#.#.#
#...#.....#.....#.#
###.#####.#.#####.#
....#...........#..
#.#########.#######
#.#.......#.......#
#.#######.#.#####.#
#...............#.#
#.#########.#.###.#
#.#.#...#...#...#.#
#.#.###.#######.#.#
#.#...........#.#.#
#########.#########


Room "S":

wvTsmNTsj9Q2kvTsmCw
GVkTjwkmPJkFsVwCkvV
vCkjGQjCVkCWkvVKMVC
fkCtmVhBwFdqvdTVMTn
hqkjCwkFpBkR9sCwKkC
CcwpdnhSkKRDJCWHKRC
wKkwsd2Hhn9JkMtCDpH
FdqCwjKCwGPstpsTHCB
wCFqCdtbJCbmsTsTkwR
PtQpBvCGNQrTsTswCq9
kWJgcGT2HkhQmsTNCFc
CJwC9mspNjCpNmkhCwc
wSGsckQmqFSgqvsTsjK
kpm2bjRkPSCfDrsTCfw
CwmqkfFjfKgnRFsNSRC
fCNcWnvJwkCKMmCwCFV
hsnRKR9wvT2qDNQwCkS
wTqfCkGSCwHkKCh2tsH
wmHkCmTdCvTmdsChTsC

#########.#########
#.........#.#.....#
#########.#.#.#####
#.#.....#.#.#...#.#
#.#####.###.#.###.#
#.....#.#.#.#.#.#.#
###.#.#.#.#.#.#.#.#
#...#.......#.#.#.#
###.###.#.#.#.#.#.#
....#...#.#.....#..
#####.#.#.#.#.###.#
#...#.#.#.#.#...#.#
###.#.#.#.###.#.#.#
#.....#.#.#...#.#.#
#.###.#####.###.#.#
#.#.....#...#...#.#
#.#.#.#.#########.#
#.#.#.#...#.......#
#########.#########


Room "C":

CwsTsT2Q2pNQT2skCwk
fwkwCknRfWnfwFsmdtJ
GrJRfCwCfKfMPQNsTmw
wKwhcFjwkCRCkfM2mkC
GcGSKwGpTsPTCkKGNCK
CRCGPd2TmsPsmwCWHCq
FrPkCkJwTNb2QmkwCwn
vHF2TCgQ2qCwMQkChBf
DQkhTwKCkM2wKRgpj9n
n9jWCkwW2VfwqkfCPVD
fKFdwFTHfgtSFwkCwWc
k9QTkvTNnMjCgwkFNnK
knDTCkgnCKfktTdsqRK
vcDQSwkCkJfwQTsQqKC
fKRwCKvkwCRkCWQcCDC
RKDCvcfvHKkhsVKRwrS
fKGwCFcKCRCkCknRgqf
fGjkwTrdnRKDdCwCwfK
FwkhTmJktrptsTswCHC

#########.#########
#...#.....#.#...#.#
###.#.#.###.#.###.#
#.#...#...#.#.#.#.#
#.#########.#.#.#.#
#.....#...........#
###.#############.#
#...#.....#.......#
#.#.#####.###.###.#
..#.#...#.....#....
#.#####.#.#######.#
#...#...#.#.......#
#.#####.#######.#.#
#.#.....#.......#.#
#.#####.#######.#.#
#.#...#...#.#.#.#.#
#####.#.###.#.###.#
#...............#.#
#########.#########


Room "s":

wkvjwCwCB92NsmTsmjC
hPJRfDVChqkFTsQsCGV
CMCkhckFsVgNCkwWmsw
FbkwkKRkjkRCgtmpNkC
wnkqGqFBMdpC9msS9wR
gcwcCKCrpSwWJWwkfwK
wGjKRhTdBCDqgdTCGtV
WTnfFTmsbmHhpmsTsTC
CwtrTsTmngTsmQNTswC
SkBfwmTsrPNmBCkgCwM
MmbJgsT2qwkwJgTpwRK
MBkgHgNVRWkwS9msmrJ
f9SkgqDjMrm2nfCwkhw
RwkgJwfRKDSwDdbtpTk
DskRC2HwRKFwfgbTmsB
DswkCdjCRGswRwMTswC
D2SgTQqhVWmCkCPNQmS
CkCkCnCwBM2kCvnRMCw
CTsTmVwspcGTJwCwGsw

#########.#########
#...#.#.#.........#
###.#.#.#.#########
#.#...#.........#.#
#.###.#######.###.#
#.#.........#.#...#
#.#######.#######.#
#.#.....#.....#...#
#.#.###.#.#######.#
..#.#...#.#.#.#.#..
#.#####.#.#.#.#.#.#
#.#.........#.....#
#.#####.###.#.#.#.#
#.......#.....#.#.#
###########.###.#.#
#.#...#...#...#.#.#
#.###.###.#######.#
#...............#.#
#########.#########


Room "H":

wkSWBwQsTrTmjkCsQmw
KgVkKkJwSwCmcKwCKWk
KfCkKkwCpsjkhbJfMVw
GtnhcKRkCkMHkckDtsq
wSFTdcfFcfRwkhPpkCw
wtTs2dtTbrcDd2pQsrk
kTBgVkmSwCfDkGwhjGw
CSRwkCTckCqMsmwCwkw
vbrNPQTbtTPtmkvtmJR
JwKwkCwVCstQ2stTmCM
wTHCQSwm2N2JDswWsSK
kmTmHFT2HCFjMNTtwkC
CTjCTmSwgmQqfhQsmwk
CTpsBwdTVwHwDBMmSvV
CsBknCwkjCwmcfFkDrS
ksckR9nwnMkCH9sSKRf
w2rpdHhmnDTwvqwfkwR
vHkCm2sjGrkwcDHGwCn
kwmsmJwtTrTCwhmTskC

#########.#########
#.#...#.#...#.....#
#.###.#.###.#.#####
#.....#.#.#.#.#...#
#####.#.#.#.#.#.###
#.#.#...#...#.....#
#.#.#.#####.#.#####
#.........#...#...#
###.#####.#.###.###
..#.#...........#..
#.#########.#.#.#.#
#.#.........#.#.#.#
#.#####.###.#.#.#.#
#.......#...#.#.#.#
#.#.#######.#####.#
#.#.#...........#.#
#############.###.#
#.........#...#...#
#########.#########


Room "R":

wkwkvm2swKkBvTCgwCk
fMJRwkKvmVwfKkwfCMV
fKkRvVKRkwKRKf9VRKw
MVfGckR9JfDJRMtmtVf
GNVCptcKwhtTPHvwkwK
vpsjkwRfRCkCPwDkKRK
wkscGnDtpVKkKvtsVRf
CsTcwtpmQCMpVRvkwfK
CSgPmT2sqC9TstHkGqf
jKCKWmJWn9pQT2mPSMb
DbkwkCmVMPjMChSRCKw
RFmNCgNscCkG2CwDkFw
MTjCwCKvdNsCMCwkvmC
fvd2cvVfkbmkFTrsdmw
fMSKRCWbBM2NsS9Q2Tk
KkfKRwqfRfKDwkCkD2j
RWnkRwcfCwfF2mTkwCw
KChw9jRCWCKkPNQm2sw
wkTmJwGsdSCkJwFCGmk

#########.#########
#.........#.#...#.#
#####.#####.###.#.#
#.#.#.#...#...#...#
#.#.#.#.#####.###.#
#.#.#.#...#.#.....#
#.#.#.#.###.#.###.#
#.#.#...#.#.#.#...#
#.#.###.#.#.#####.#
..#.#.#.#...#.#....
#.#.#.#.#.###.###.#
#...#.#.#.....#...#
###.#.#.###.#####.#
#...#...........#.#
#.#######.#.#####.#
#.#.#.....#.....#.#
###.###.###.###.###
#.......#.....#...#
#########.#########


Room "Q":

kSCwsBwCktsTmswk2sC
kcKwBRDVwSwCkCkw9sS
kdqkFpnkC9dJRKRGqCw
vShdTmpqfMkwRfRCR9w
C9QSkTQtrdwfMVDVDHw
kJCFNkCwPkgHDmrBMTn
WSCwqCTmcgpTtwChdjk
fFdscwkCq9mNSgsmwFC
fCmTpdPsdrSf9bTQsNS
VCwTsNqkQVwRCMCFkCG
vqwWQnkgr2jfCb2NQ2w
CFckw9CwRfKfCcfRKMj
kQtm2PsBRfRhwfRwCkw
CkwmcMCKkCDBkq9Tmkw
fwNsJMCFCwnRvcfgmQJ
9CwkwP2mTwKRKfDPS9j
DNsrTJDmjCkfRfKCRfK
wfCVgspjhdjkCwkCnwK
kdkwHCmdsShmsTmwkCV

#########.#########
#.#.......#.....#.#
#.#######.#.#####.#
#.....#...#...#.#.#
#.###.#######.#.#.#
#.#...#.....#...#.#
#####.#####.#.###.#
#...#.......#.....#
###.#######.#.###.#
..#...#.#.......#..
#.###.#.#.###.#####
#.#.#.......#.....#
#.#.#.#.#.#.#####.#
#.....#.#.#.....#.#
#####.#.###.###.#.#
#.....#.#.....#.#.#
###.#.#####.#####.#
#...#.#.........#.#
#########.#########


Room "n":

vsTmTNTkwKvmswvmsmw
CkjkwqCwDtpkwWtTjWw
wkFcCRFcDCkCnfvCFJC
hrwfRfwpbmJwDtpkCwf
ktmqfKCkDkwMdTswGpc
CkTrdqfKfwRFNTskwkK
hmsVkGq9ptpmHCvkfKR
vT2sbmnhT2TNSMpmtpn
hkCwcCPmjDkCRhkvTsn
BkCTHCfCnDmjCwmVWTb
9VkWTdHgPdSRW2NQrkR
9mdnvmNq9jKfkKwfMSK
kgBfkgnCfwkFkfkHfkf
wVhqvcRwrm2QjKW2qgq
CmsnfKGjDkwkwKRKkCK
v2mcfRkn9s2kWJRCgCf
KfWcfRgqDwMwCgqvngc
RkwfKRKRDwfw2cwkDnR
GkCVCkCkwvJwHkCTJkC

#########.#########
#.#.....#...#.....#
#.#####.###.#.#####
#...#.#.#.....#.#.#
###.#.#.#.#####.#.#
#.......#.#.#.#...#
#####.#.#.#.#.###.#
#.....#...........#
###.#.#.#.#.#######
....#.#.#.#...#.#..
###.#####.###.#.#.#
#.#.#.#.....#.#...#
#.###.###.#######.#
#.............#...#
###.#.###.#.#.###.#
#...#.#...#.#.#...#
#.###.#.###.#####.#
#.#...#.#.......#.#
#########.#########


Room "9":

wmjCvwCgCFSgsQmsTsk
wmqRKkqMTSDdCFmskWC
WmnRKkRfCkRkjgmSgtC
CkqhqRDHMmdkFPwkfvw
vwfgdq9mrwWwCcvsdHk
KkfCw9dCFwDwCMtsTwR
fKhSGqvkWspmrdTwWCR
KGmqCnfWJCWCGswvpmV
fkCtTcKDTtVgmTsbmCw
PcvTNtdrmQkRkCkwCWt
RKkCkCQrCwgdpdHwKMw
RkvPsNJD2TbNskCf9tj
MCKwWqCJ9wKDNC9tdCw
9SKWqFNw9wCKGTrTQNw
RfwRfvtShTjMNkGkKhk
RhCKRfgbNCRKFmSvtNj
MmjKfRfk9wKD2SwFjfR
FBfRCKDC9wfkwFQCfRK
CVwhkCkwdShsTwFCkCk

#########.#########
#.......#...#...#.#
###.#######.#.###.#
#...#.#.#.#...#.#.#
###.#.#.#.#.###.#.#
#.#.#.#.#.......#.#
#.#.#.#.###.#####.#
#.#...#.#.#.#.....#
#.###.#.#.#.#.#####
..#...........#....
#.#.#####.#.###.###
#.#.#.....#...#.#.#
#######.###.###.#.#
#.......#.........#
#######.###.###.#.#
#.#.......#...#.#.#
#.#####.#.#.#####.#
#.......#.#...#...#
#########.#########


Room "K":

wmNjkjwkwnwjWTmwkgk
wCKkCGnfwRkcKWwWtpk
fDdkMk9JKRgdHKgJCwj
RKCwcwqCcRKCSKfw9TJ
KfFSFjDkRKfCMdpJfCk
K9wDwhcwhpcf9CvkFbJ
KfCRwkfRwCn9dCKkCKk
fKfKfRK9VCFcvNJKhcf
RDHGtnFcwKC9cFCRkMV
n9mkCckFcRMnCkgHDP2
9rQCWtpNPrJkgdcWnfR
RfKkwCQcKD2mtBwRCfk
KfMrjwnRfR9TBMCMSMS
fKfkwgJkwRGBwMjRwkC
fwfg2cW2QJvdSwk9N2k
GkfwfRKwRwJgpsSwCDB
WTrSkKCWVwTbQjhkCqR
MkKfkHgcCQ2nKGkwCfR
wkJkCmHGwKkCFmTtHkw

#########.#########
#.......#.#.#.#...#
#####.###.#.#.###.#
#.#...#.....#.#.#.#
#.#.#.#####.#.#.#.#
#.#.#...#.#.#.#.#.#
#.#####.#.#.#.#.#.#
#.#.....#...#.#...#
#.#####.#.###.#.###
..#.............#..
#.#####.###.#.#.#.#
#...#...#...#.#.#.#
#.#.###.###.#.###.#
#.#...#.#...#...#.#
#.#.###.###.#.#.#.#
#.#.#...#...#.#.#.#
#.###########.#.###
#...#.........#...#
#########.#########


Room "t":

wmsjCsSkNVwkNskgsjC
CgSGjCGSDCGTpQwfkCf
GHF2HFjRKgwCkPCfKkK
wCwrwCGPVKkKC9THMdc
FpSKkRkGjhnhPt2sPwR
wBKDHfKwrCMCMkGkwkH
gJhtTqhSRgdmdmsTCwC
RWN2mtjfKMmsNCW2mrn
fkCwCmnFc9TkF2nRvqK
ckwkCTdmdqWkCkwCkKF
FdqhSkCwkrpsVgmTChB
wBKCqRhrTb2msrsNTjK
gdpj9dNqgn9mkDShkwC
MBCPbwCwKwDmBf9kwkC
fCWqfCTsrwhkwkFjfKR
kwJRfWmQngNTsTwFHDV
Ws2nwCkJMVwgTjkQTpC
RCcfw2smVvTJk9sdmTk
wkHCkdCwmPsTJFmsTmC

#########.#########
#...#.#.#.........#
###.#.#.###.#######
#.....#.#.#.......#
#####.#.#.#.#.#####
#.#.......#.#.#...#
#.#.#####.#.###.###
#.#.#.#.#...#.....#
#.###.#.###.#.#####
......#.........#..
#####.###.#######.#
#...#.#...........#
###.#.###.#.#######
#.........#.......#
#########.#.#.###.#
#.....#.#.#.#...#.#
#.###.#.###.#.###.#
#.#.......#.#...#.#
#########.#########


Room "d":

wCkmTmTNSDwkSwBCwvw
KfkjCSCwK9mTVCRGnKk
hnkKCbHwDJkWCRfkfKf
khnFmPwRKCfKvHDdHMH
hsqwjKwKRKRKfCDsTVw
kTcwGqGnFcRf9tpwCkf
ksnGSKwqkfRfMwvstcK
wspBfGBKhcfFrwMCwGH
CwCPHwnKwMdC9TpTpTC
rVwdSwfKRD2spsTkvTm
RvkwhnKGbHDNmsCwMTw
FPmcWrPsPjfDNkWdtNw
wHCPVfDjfRKRDmrmwGj
wTjCknKwKCkCFSMsQkf
gmpTschBGwg2kChwGwk
kvTs2PSkgkKFm2smTsC
vnwNqkwCcvHWwkgmsCw
wkwCGBwQPrQdwCDsTCf
CTtTmVkJwRFsTtdsmTJ

#########.#########
#.#.#...#.........#
#.#.#.#######.###.#
#.....#.....#.#.#.#
#####.#.#####.#.#.#
#.#.#.#.........#.#
#.#.#.#.#########.#
#.......#.......#.#
#.#####.#.###.#.###
..#.......#.#.#....
#.#.#.#.###.#######
#.#.#.#...........#
#.###.#.#.#.#######
#.#...#.#.#...#...#
#######.#######.###
#.#.....#.#.#.....#
#.#######.#.#.#####
#.................#
#########.#########


Room "M":

wkSCsmQNjFBCwSCSvkw
hmqCTsnwKWptsnwcFBR
wmqwCmbwkCwTSFBfw9J
CkbdjCqkvkCTpsnfKRw
FSCwdTtcRCwkCkGqfMJ
kFjCsTNJRGnhrtmdptk
FSFsTmqwfCRC9smCkWS
wKCkCmqKfGqf9TsTPHf
GbVhsTqFnkMdpN2k9kR
j9wkNQPsrbPTwCGwFCM
MpTkRKRwqR92TQTmCwH
DNQBfRFwkRCfktQNwCB
KkKRKwvTspBMTBwDQCK
RCnKwgHWN2nMSGkfhNc
9kRMCMwRkCKRh2ChkfC
DBCwWPCKWQqFSMmTwCw
RMwCc9wKfRfWchmQsNn
RhBkcRCcwfwCDNkMCfk
GCwkHFChCKkmHCkdwhk

#########.#########
#.........#.#.#.#.#
#####.#####.#.#.#.#
#.#.#...#.#.#...#.#
#.#.#.###.#.#.###.#
#...#.#...#.#.....#
###.#.#.###.#.#####
#.#.....#.........#
#.###.###.#####.#.#
..#...........#.#..
#.#.#.#.#.#####.#.#
#.#.#.#.#.....#.#.#
#.#.#.#.###.#####.#
#.#.#.#...#...#...#
#.#.###.#.###.###.#
#.#.#.#.#...#.#...#
#.###.###.#.###.#.#
#.......#.#...#.#.#
#########.#########


Room "v":

Cm2QN2QNTbsTmsNTsmj
kmcwkwfwWbsmNjGTNwk
CsHkgmnwnGTkw9CkcCB
CwTqwCVkVCwCBGTkFsH
9kCtSkwSkDdNVkvkWsS
KwkBfRWJfRkwWdVgJwC
fKCKRKDCKR9TdCwDTdw
DPpJGpqCMH9kWTtJWkw
fFTwksptcWtmbsmTngV
bsmCW2msbpwCFmBkwDm
DQNjwCwNPT2tTShbsVC
RkwkWmQVMkDTC9CFsTJ
9sTSRgVCqvrkgqvsTsC
DBCcf9wkckMBR9dmTQk
fwCHfKvQqwHfRMsQwFC
hNSCnRKfDkvqkKwrNsC
gHfWcCkKwkHKvbBfhwk
fwnCMSwJkmTqwKwhTCR
FkwkJkwmT2mJkpTmTmV

#########.#########
#.................#
###################
#...#.....#...#...#
#.#.#####.#.###.###
#.#...#.#.#...#.#.#
#####.#.#.#.###.#.#
#.#.#.......#...#.#
#.#.#.###.###.###.#
....#.#.#..........
#####.#.#####.###.#
#.........#.....#.#
#.###.###.#.#.#.###
#...#.#...#.#.#...#
#.#.#######.#.#.###
#.#...#.#...#.#...#
###.#.#.###.#.#####
#...#.....#.#.....#
#########.#########


Room "j":

CkSCkTsBCG2swCwkCwC
KwnKC2sptmHCwRDHfRK
GmqRwkwkCSCnfKfkfhn
kCFchBRKwKvVKfFrHwq
FpBfC9pHKRfkfhmrCkf
kTbJRKkB9JDHRwQJgJK
kCpTPVCdtsngJwrmtTH
MQ2Trm2smjDJwkKvTwC
KkKwPCkwNcfgVDbtCgn
cwHCrkCWnDPr2HkCkC9
kw2mqwrHRwkKDmQcfwV
vscWJvJkqW2nKwq9tQC
CwJCwnvsnfRfKCnMj9S
g2QNTJwCVCKfkvckRKf
wfKkwN2NmNqGBRwWVRf
vJDSvnkRCVMSRDjkvqC
RgVKfCvdQkRwKfKCn9w
RwvJwkHwbwKWcRCwqGw
FwCwmTmstBCkwCwTtmC

#########.#########
#...#.#.#.#.......#
###.#.#.#.#.#######
#.....#...#.......#
###.#######.#######
#.#...#.#.#.....#.#
#.###.#.#.#.#####.#
#.................#
###.#.###.#.#######
....#.#...#.#......
#######.###.#.#.###
#.......#...#.#...#
#.#.#.###.#.###.#.#
#.#.#...#.#.#.#.#.#
#######.#####.#.#.#
#.........#.....#.#
###.#.#.#.###.###.#
#...#.#.#.#...#...#
#########.#########


Room "p":

gmTsT2BWTJCvwCwSvkw
Cwms2nKDkwfDsHCbnWH
kwTsHkhPkfRfwSkfCDw
RkwTmTNpSKfhjfGqkqk
FdNjCTHCPtqwKfC9kDH
CsVRkCsBKwMJf9VKw9w
ksSKhSwKwhrTJDspdPw
kSMb2pnhmTdSwKWTjGk
CGcCwCpjkSWHMbpkDwC
pjCkCwkKwbdscCWkGsd
CcwKRMpt2rNkDmpsQkw
knFbrHwTqCGwMwWkGsq
gt2HfkmTrmTS9NP2TCk
CkqkJksTbwkRKRK9Tsk
kCkwjwTsPwFHRfwfCgB
FbTmnkSwpwCBwKWdrnR
vHwTpmnWCwWtCfCwVKf
wCT2sTtnWJMkwGsTwRf
kTmJwmTptNtmdTmTwCk

#########.#########
#.........#...#...#
#####.#####.#####.#
#.....#.....#...#.#
###.#.#####.#.###.#
#.#.#.#.#...#.#...#
#.###.#.###.#.#.###
#.........#.#.....#
#######.###.#.#.###
..#.........#.#....
#.#####.#####.#####
#.................#
###.#.###.#.###.#.#
#.#.#...#.#...#.#.#
#.#.#.###.#######.#
#...#...#.......#.#
#.#################
#.....#...........#
#########.#########


Room "T":

wkwTjWNQ2bQNswkwCvw
KFjkrHCwCkwFCkRMVRw
KkDCwkjCwgkCknRKWrJ
hc9TCwKRhnwRwDJfRkw
kFrQsdnfwptpbVCKRCq
F2HkwjfRCksjKC9JDwR
kJkNTqGptmSDdtVgVwR
CkCkwtTSwBRfgmsrNtJ
GptsSwvtscfDbTBwFsk
jwksPVkwB9bHhwGmwWT
RFTmtSC2tV92swkWTJC
Kkms2pTrBWqDkWqfwvq
GBkTJkmnCkfGkKGrpqw
kFBCNmTcgNrm2nwhCDj
F2pmnCQnKRMSKhcWkCw
kcgQHgVKRfRfFSDp2Bw
CJwKWtBKfkwkwCMSwhV
WQTnCWJkRkQmJCn9QmS
khkGwCksHgpmswCwGkw

#########.#########
#.#.#...#.#...#.#.#
#.#.###.#.#.###.#.#
#.........#.#...#.#
#######.###.#.###.#
#.......#.#.......#
###.#####.#.#.#####
#...#.......#.....#
#####.###.#####.###
......#.......#.#..
#########.#####.#.#
#.#.#.........#...#
#.#.#####.#.#.#####
#.#.#.#...#.#.....#
#.#.#.###.#####.###
#.........#...#...#
#.###.#.###.#.###.#
#...#.#.#...#...#.#
#########.#########


Room "g":

wkCvQ2sQ2bTCkvwkwNw
RDJCwCwVC9sSf9sVgdk
KfWCwCgCkrjwKfCvdTw
DVfkRMpwCkCw9HRKwvk
fWHDPVCSfwSDtsJf9dw
MpsVwCwnhjfDwCkKDkC
DsmwkDkhmq9JvHKfMTH
KvkCRFsTsbpTp2PtrTS
KfvtHCkwTbmwkCFBhjR
bpJwkGP2md2kDswhBCD
9QCRFTVKgNd2PQTBkCq
KMscvmsnfKvqwhSDmkK
KFwkCwNcCKRDBkRFswk
9N2wvNcGjCfwDqhmsmw
KRDkKRMSKWHCJMQ2BCk
fCwCfRfKfCWmNnCfMdc
MmjhnfwCKCJgcDCKFSR
9CFwCMwCcwsnfDChSkR
FmTswFmCwvmJkFswCkJ

#########.#########
#.........#...#...#
#.###########.#.###
#.#.......#.#.#.#.#
#.#.#####.#.#.#.#.#
#.#.#...#.........#
#.#####.#.#.#.#.###
#...#.....#.#.#...#
#####.#.###.#.#.#.#
..#...#...#.#.#.#..
#.#####.###.###.###
#.#.......#...#...#
#.#.#.#.#######.###
#.#.#.#.......#...#
#.###.###.#######.#
#.#.....#...#...#.#
#.#.#.#.#####.###.#
#.#.#.#.........#.#
#########.#########


Room "c":

wsjCTmTBkFsjkWmsTsk
wsdmBCjhqk2HDbTmkWC
wTmsnwdjfwrmqkgkCpB
CwkjGmspnCqkGwDCwkn
fRkRkwjkpTPdkWVwnkn
GPdtrmnwmjfwCDkwqCc
WcCsVkhsmtPdpPBgckf
RkCQmpmsBwDwCwkC9bn
kwSkCksBfDdmJWkCwkR
SknvnwCfDbNBgtmVwmr
FNdqGpdtJRkDP2mSCNn
wVwJkTsSkcWnCGkhwRk
wkTmQNQrsqwh2Tjwmbw
9m2TcRCwgbBgqwDswGB
DSRkHfkwVkKfGnFsTwC
RKkgNJDsQ2VGCD2mNSw
KCkfwkngnFCk2VGBkMq
wvrbkgVCKwN2rmkMCwf
kHCwkJkmHgHwGwCtTwk

#########.#########
#.#.#...#.........#
#.#.#.#######.###.#
#.....#.#...#...#.#
###.###.###.#.#####
#.#.#...#.#...#...#
#.#.###.#.###.#.###
#.......#.#.#.#.#.#
#.#.###.#.#.#.#.#.#
..#.#.....#.#.#....
#.#.#####.#.#.#####
#.#.#...........#.#
###.###.#.###.###.#
#...#...#.#.......#
###########.#.###.#
#.#.#.#.....#.#...#
#.#.#.#######.#.###
#.............#...#
#########.#########


Room "k":

kSkN2m2TQdmsmsCwkjw
CckKkWqwrTmsTmTVgVK
wRfkwcCwbsTsmwCkfkq
hbtCwcCTPSgQCkPpJwK
gp2kwhwgqGJhCkRkCfK
9kCvJkCwFTmkwGqKFpc
9wgdTHFSwCvsVCcfwTn
92tsTsTtbtPQkCdqCwR
fDNQsQNSDBKCwNQqDbJ
cwKFwCRfkCkCmJw9J92
MjGTmCwMNwkCwCQqwkR
CFQmNQBRhkfKfkCk9Qc
gspCKwkFSCdrpJvTHRK
DsmkCkvkwkjhBCwkmJR
MkvCk9HCvkFTqMQwg2q
MTpTJGSf9kwQHKGjkwK
MQsTwCbJfwCpjDChCwJ
fFQwCTnwnhBgHKC2wvk
hChCkTpsdQdtTtTtspw

#########.#########
#.................#
#####.#.###.#.#.###
#.#.#.#.#...#.#...#
#.#.#####.#.###.###
#.......#.#...#.#.#
#######.#.#.#.#.#.#
#...#.#...#.#.#.#.#
#.###.###.#######.#
....#.#...#........
#.###.#####.###.###
#.#...#.....#.....#
###.#####.#.#.#.#.#
#.....#.#.#.#.#.#.#
###.###.#######.#.#
#...#.....#.#...#.#
###.#.#####.#####.#
#.............#...#
#########.#########


Room "W":

CSwkBCT2QdmSWQSgkgk
CfhTpTNHFCkGHkwFQrw
hrjkSCkCsNHvkvkgJhC
CJKwnhTjCqWJkKWtkgk
wsPTtmTtsnKvV9pmCDw
CwkwkwCSwprHvtmNTpk
fMCFdcCRgTPQpskhTBC
RfwjwtqFbCkFsNsTCGn
9tChjCtscvQ2jD2NQCf
pNTCFmTsrVRfwCkCDjG
vrNwk2NsrkwkWTsCwkC
RfRwmcCvPTmNbNmkvsc
KwCWsqWnDsCkfM2NHkC
RgjCkqfRDTsSCkRFsJC
DJFSvqfkMCwCvCwk2mJ
92CwfkRkbTJWtkWkKgC
KDwCJwnCtQsPNmtmpcw
fRgTmNPNSKWcMsTsCkf
kCkCTVCwkfkwGmsmTsV

#########.#########
#...#.......#.#.#.#
###.#########.#.#.#
#.#.#.#...#.....#.#
#.#.#.#.###.#####.#
#...#.#...........#
#.###.###.#####.#.#
#.#.#.#.#.....#.#.#
#.#.#.#.#.#######.#
....#...#.#...#.#..
#######.#.#.###.###
#.................#
###.#.#.###.#####.#
#...#.#.#.......#.#
#####.#.#.#.#.###.#
#.....#.#.#.#.#.#.#
#.#.#.#########.#.#
#.#.#.........#...#
#########.#########


Room "w":

gCwCkCwSwbTmsNTmskw
RwFnRDkhQbmskwCwCwR
Fnw9V9wCfhTNCwfRKfR
gHfKCRvJFTkCkdpbVRf
fkMVfMpmkwvsCkspTbJ
FrtmtpwkvpHCTSwsmck
wKWmsTmtHvkwkFjkwRK
f9psQs2TsbTHfwcGnfK
fRWwCkwgjhTC9mckqFc
rtrTQVvJhsTCkCqwtNd
MwDkGTJwvkCwsmb2Qbj
DChmkWstpwKwCNckwCR
9NmN2Jvkw2ptkKkgmsn
RDkCGwRkCGSkmrwGwgc
RfC2QsrVhNVkwpkw2VR
K9wCkwbkwnwMCkwkwCq
CwCwmBKwCKDdTptpjkq
ksqCSRGc9tpsmTCkwWc
wmtmdpstpQmsTmspkCk

#########.#########
#.....#.......#.#.#
#.#######.#####.#.#
#.....#.#.#.......#
#.#####.#########.#
#...#.......#.....#
###.###.#######.###
#.......#...#.....#
#####.###.#####.###
............#......
#.#.###.#######.#.#
#.#...#.#...#...#.#
#.###.###.#####.#.#
#.#...#.....#...#.#
#.#######.#####.###
#.#...........#...#
#####.#.###.#######
#.....#.#.........#
#########.#########


Room "N":

Cm2smTmQsnwSgsTmwCk
CwHWQNQbwkw9tCvCvdJ
KwkHfwkRkmtrmTVwDkC
MpN2JvCwCwCKgTmbJwR
RkHkCqCwcfKfDCwCkKf
kvmsBFqkq9pbHCfkFPn
CkCmtsrmbpkhspdHkRk
FmTSvNnwqwv2swkgJ9k
W2NpcfKkbqfFmstbsdj
nCfwHKkCH9tmNQCMCkt
RWHkmnvsNrNCwMjFmwC
CKwsmqfWnf9BCnFTwvJ
wnCsTnKfwKfGBD2QsPk
wHwTmHfRvJkgcRf9kGB
WQm2QsqkFjwKwkRMQwk
wCkHfvrQSMJkgsnKhQj
gmsBwCwKwGQSFjfDCRf
CwTpNmQrQkK9BwkKgcK
wTsTpkwCwvJkGwCVwkC

#########.#########
#.....#.#.........#
#.#.#.#.###########
#.#.#.#.#.......#.#
#####.#.#.#######.#
#.......#...#.....#
#####.#.#.###.#####
#.....#...#.......#
#.#.###.#.#.#.#.#.#
..#.#...#...#.#.#..
#########.#######.#
#...............#.#
###.###.#.#.###.###
#...#...#.#.#.....#
#.#####.###.#####.#
#...#...#.......#.#
#####.#.#####.#.###
#.....#.#.....#...#
#########.#########


Room "r":

CkwmBkwmBGBkwkgmN2j
RKwTdcwmcwFdqDdwkwC
RFmBkRWkKRwsc9TwgmC
RkCKMHhsdtBCbHwkG2C
RhbtVCSkvst2JwfKk9C
fCtTsSRKkwsqwRKfKDk
KWsmSGbqCkCKDdV9tpC
DnwmPSwGtnKMtmwDmsC
RwkTJhQsjDJRwvNpmTw
JwTsBkwCDPstpJCvswv
k2sTPdjhJ9TmNQSKWkf
Cqg2qCbmNrQjCkGtrmV
CqRfCvckHfCMkW2C9jC
vHwKCckvTdCMNVFkwhc
kCTrCkvdSwQnDmNTNSw
C2jfwNqWbjfKDkhCkFB
CchVWcKwKCwCDs2mskC
WVvQnRwkcwsmPSGjgsk
kCHwCkwmVvsmHhwGdsk

#########.#########
#.......#.......#.#
#####.#.#####.#.#.#
#...#.#.#.....#.#.#
###.###.###.#####.#
#...#...#.#...#.#.#
###.###.#.#.###.#.#
#.................#
#.#.#.#####.#######
..#.#.#.........#..
#########.#.#####.#
#...#...#.#.......#
###.#.#.#.#########
#.#...#...........#
#.#####.#####.#.###
#.......#.....#...#
###########.#.###.#
#...........#.#...#
#########.#########


Room "B":

wgkwkmTQwhsTmCwCwkC
FdSRCmTqCBkBWC9PdpJ
CwcKCjwnkGQptkKFwkC
fwKRkRCfKvVWkw9mwKf
DpdnRDVRhcwRCFcWkGc
CwkFbVkcwqDHRWVMsCf
CdqkckwRCR9k9HwcCkf
gQpSGqKRKf9CDwvdpVK
KkgtsPrPtqRgJgHCwCq
qCJCjCRkvbrbmrTH9k9
RkQSFscCcCfDC9NwFQq
CwJFmscWcwqfkqDBCKf
WmsmT2cwRkKkgHwhHRf
kwkQ2nfvJFJvpNmkCnR
wtsnRKCfkQ2qgt2NwRf
kNQHKDBkgJfkDSRMCkK
CHRWnRwWnkqwnCRGwvq
WQHRfMwkRWJWcvdNjCR
CGkCwGwkHRwVkwkJkwH

#########.#########
#.....#.#.#.....#.#
#####.#.#.#.###.#.#
#.......#.....#...#
#.#.###.###########
#.#.#.........#...#
#.#######.###.#.###
#.#.......#.....#.#
#.#######.#######.#
..#...........#....
#######.#.#######.#
#...#...#.#.....#.#
###.#####.#.#######
#.......#.........#
#######.#.#.#####.#
#.........#...#...#
###.###.###########
#...#.............#
#########.#########


Room "m":

CksmTmsQwFQkWTBw2Cw
KwmTmTmnwSFwDBwgdmc
9sTmQTsqCfgsHCwMCwC
GkCkwksrcDtTm2tJvVw
kwKRkBkVRKvwkCwkbwR
GnFqCckwRKRw9mpmdTV
kcCFjKGnKfGbdTmQ2Tw
wdPsqKCDnRwDTkwCFwk
WQPwDPpchPtPTmtsTkK
VKCkcKwJWnwGmswvTCM
WVk2HMSWHhtSgm2pkwf
wkscwJRfkwTrbjRgmpn
gQTVwTnk9Q2VKRhPQkC
CkwTs2VgHwfgcGkRwvC
CsmBCFjfCmqkMQjDNpk
km2rtjkwkjFjfkfRGNC
wTHkwqwCTnkCGSfMCDj
W2QsmdbjWdtsBRKwgck
kChCksHGtQmCkwGCwFw

#########.#########
#.......#.#.....#.#
#######.#.#.#####.#
#.#.#.#...#.......#
#.#.#.#####.#######
#.#...............#
#.#######.#######.#
#.........#.....#.#
#########.#.#.###.#
......#.#...#...#..
#####.#.#.#########
#...#.....#.......#
###.#.#.#.#.#####.#
#.....#.#.....#.#.#
#####.#.#.#####.###
#.....#.#.#.......#
#.###.#.###.#######
#.#...#.#.........#
#########.#########"""

    answer = AocDay12(data,silver_tests,gold_tests,argv)

    print(answer)
