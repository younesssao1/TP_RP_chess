import random
from Chromosome import Chromosome


MOVES = {
    1: (1, -2),   
    2: (2, -1),   
    3: (2, 1),    
    4: (1, 2),   
    5: (-1, 2),   
    6: (-2, 1),   
    7: (-2, -1),  
    8: (-1, -2),  
}

class Knight:

    def __init__(self, chromosome=None):
        if chromosome is None:
            chromosome = Chromosome()
        self.position = (0, 0)
        self.chromosome = chromosome
        self.path = [self.position]
        self.fitness = 0
        
        
    def move_forward(self, direction):
        dx, dy = MOVES[direction]
        x, y = self.position
        self.position = (x + dx, y + dy)
        return self.position
    

    def move_backward(self, direction):
        dx, dy = MOVES[direction]
        x, y = self.position
        self.position = (x - dx, y - dy)
        return self.position
    

    def check_moves(self):
        self.position = (0, 0)
        self.path = [self.position]
        cycle = random.choice([1, -1])  

        for i in range(len(self.chromosome.genes)):
            move = self.chromosome.genes[i]
            x, y = self.move_forward(move)

        
            if not (0 <= x < 8 and 0 <= y < 8) or (x, y) in self.path:
                self.move_backward(move)
                for k in range(1, 8):
                    move = (self.chromosome.genes[i] - 1 + cycle * k) % 8 + 1
                    x, y = self.move_forward(move)
                    if 0 <= x < 8 and 0 <= y < 8 and (x, y) not in self.path:
                        break                     
                    self.move_backward(move)
                else:
                    self.move_forward(move)      
                self.chromosome.genes[i] = move   

            self.path.append(self.position)

    def evaluate_fitness(self):
        self.fitness = 0
        visited = []
        for (x, y) in self.path:
            if not (0 <= x < 8 and 0 <= y < 8) or (x, y) in visited:
                break
            visited.append((x, y))
            self.fitness += 1
        return self.fitness
    