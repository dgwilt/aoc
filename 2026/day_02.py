#!/usr/bin/env python3 
from collections import Counter
from sys import argv
from aoc import AocDay

class AocDay2(AocDay):

    def parse(self,data):
        return ["roygbv".index(i) for i in data]

    def robot_dist(self,instructions):
        dist,pos,L = 0,0,6
        for i in instructions:
            dist += L if pos == i else (i - pos) % L
            pos = i
        return dist

    def run_silver(self,data):
        return self.robot_dist(self.parse(data))
    
    def run_gold(self,data):
        c = Counter(self.parse(data))
        instructions = [0]*c[0]
        for n in range(5,0,-1):
            instructions.extend([n]*c[n])
        return self.robot_dist(instructions)

if __name__ == "__main__":

    silver_tests = ["""roygbv""","""vbgyor""","vvvvvv"]

    gold_tests = ["""vrvbvg""","""groovyyoyo""","roygbvroygbvroygbv"]

    data = """bgoogvbbggggbbbooovvbbggobroovrobbbbrgrbbgbgbvbbbgrvgbggvbvvrovorbgvbvbrbobvvobgbbgbgorvbgrgrgvgorbrrbroobgvgbbogvvrvvrbvoovorgovbvbbrvrrbvrvbrrbgbgbvrbggoroobbvovbgvvovvbovbvgoovbvvvovrrobobvovggbvrovvgbvovgrrovggbvggvrogorbogvoorbvvbvbovrrobbrorvgvggvrrgrogvorvorobbvrvrogovrgbobbrbbvgogogorgbbgvrvobvrvovbrvvrvoooovrrvgvgboobrgobbrbovorgbvbgbbbrbgbrorogrobobgbogvvrrovrrgrorvbrobgbvvoorbggbgrbvgbobovgbgrgbrgborroggorbogogvovgbrbrrroobovorobgorooggbgvorggrbbbboooovrbbrvbggbvrbbvovgobbbvvoovorbrgvrogbovvrbvbgbgvgvgbrobbgooogbrggorbrgbrgobbogvbgbgbbvobbgvbgrorgrogbvorborbrvgvobrbvoovbvvbvvrrgbgrvvbrbbobbvgvoororooooborrbbbgvovogogrgorbobrbggvoorgrovvogrrrbrgbvbrboobvobovvrrvbbvrvovbgrgvvbvvggovrobogvggobbvvbogbbvbvrvvbvvvogbbvorgggbgrrgvrrrbvogrbrbgggobvbgvgbbbbgborooobbrbrvobbbrgboorbrvvobvbrvovovrborvobbborbrobrrbgvvobooogbvbvovrvbvvbrvgvbbobovvvorbrrvvgrobvgbboogrbrbovgrovbrgbbggvgooovbrogogrgbbvogvggobogrgrrvvvbvbvbgobggvbbgrvbvrrorbgvvgogrbovogrorrgvrrvobbgvobbbvovrbbvggrobovvbbrvvgrrbgobbbgrrbgrgobbgrvgoborogvbgvgboogbbvovrgvbrorobbvvbvvoorvbbgvvborb"""

    answer = AocDay2(data,silver_tests,gold_tests,argv)

    print(answer)
