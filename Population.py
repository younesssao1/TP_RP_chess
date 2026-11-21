import random
from Knight import Knight
class Population:
    def __init__(self, population_size):
        self.population_size = population_size
        self.generation = 1
        self.knights = [Knight() for _ in range(population_size)]

    def check_population(self):
        for knight in self.knights:
            knight.check_moves()

    def evaluate(self):
        max_fit = -1
        best_solution = None

        for knight in self.knights:
            knight.evaluate_fitness()
            if knight.fitness > max_fit:
                max_fit = knight.fitness
                best_solution = knight

        return max_fit, best_solution

    def tournament_selection(self, size):
        sampled = random.sample(self.knights, size)
        sampled.sort(key=lambda k: k.fitness, reverse=True)
        return sampled[0], sampled[1]

    def create_new_generation(self):
        new_knights = []

        while len(new_knights) < self.population_size:
            parent1, parent2 = self.tournament_selection(3)

            child1_chrom, child2_chrom = parent1.chromosome.crossover(parent2.chromosome)
            child1_chrom.mutation()
            child2_chrom.mutation()

            new_knights.append(Knight(child1_chrom))
            if len(new_knights) < self.population_size:
                new_knights.append(Knight(child2_chrom))

        self.knights = new_knights
        self.generation += 1
