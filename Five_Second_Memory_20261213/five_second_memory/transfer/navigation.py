from route import Route
import numpy as np
class Policy(Route):
    def __init__(self,records):super().__init__(records,'defer')
class Clock(Route):
    def __init__(self,records):super().__init__(records,'clock')
class Morphology(Route):
    def __init__(self,records):super().__init__(records,'morphology')
    def rank(self,question,costs,scores):
        from free import token,unit
        from collections import Counter
        q=Counter(token(question,'stem'))
        v=np.array([sum(min(f[w],c) for w,c in q.items()) for f in self.tok])/self.norm
        return np.argsort(-(unit(scores)+unit(v)),kind='stable')
