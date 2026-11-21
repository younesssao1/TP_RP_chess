import random
class Chromosome:
    def __init__(self , genes=None):
        if genes is None:
            self.genes  = []
            for _ in range(63):
                self.genes.append(random.randint(1, 8))
        else: 
            self.genes = list(genes)

    def crossover (partner):
        pertner 

    def mutation():
        mut