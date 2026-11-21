import random
class Chromosome:
    def __init__(self , genes=None):
        if genes is None:
            self.genes  = []
            for _ in range(63):
                self.genes.append(random.randint(1, 8))
        else: 
            self.genes = list(genes)

    def crossover(self, partner):
        point = random.randint(1, len(self.genes) - 1)

        child1 = Chromosome(self.genes[:point] + partner.genes[point:])
        child2 = Chromosome(partner.genes[:point] + self.genes[point:])
        return child1, child2

    def mutation(self, mutation_rate=0.01):
        for i in range(len(self.genes)):
            if random.random() < mutation_rate:
                self.genes[i] = random.randint(1, 8)