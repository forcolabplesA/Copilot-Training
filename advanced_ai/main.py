import random
import ast

class EvolutionaryAI:
    """
    An AI that uses a genetic algorithm to evolve a Python function
    that solves a predefined problem.
    """

    def __init__(self, population_size=100, generations=50, mutation_rate=0.2):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.population = []
        self.test_cases = [
            ((2, 3), 5),
            ((-2, -3), -5),
            ((5, -3), 2),
            ((10, 0), 10),
        ]
        self.banned_keywords = ['import', 'open', 'exec', 'eval', 'os', 'subprocess', 'sys', '__']

    def is_safe(self, code_string):
        """
        Performs basic static analysis to check for unsafe code.
        It checks for banned keywords and import statements.
        """
        try:
            tree = ast.parse(code_string)
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and node.id in self.banned_keywords:
                    print(f"Warning: Unsafe keyword '{node.id}' found. Rejecting code.")
                    return False
                if isinstance(node, ast.Attribute) and node.attr in self.banned_keywords:
                    print(f"Warning: Unsafe attribute '{node.attr}' found. Rejecting code.")
                    return False
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    print("Warning: Import statements are not allowed. Rejecting code.")
                    return False
        except SyntaxError:
            return False  # Code that doesn't parse is not safe
        return True

    def create_initial_population(self):
        """
        Creates an initial population of random, simple functions.
        """
        operators = ['+', '-', '*'] # Division is excluded for simplicity
        for _ in range(self.population_size):
            op = random.choice(operators)
            body = f"    return a {op} b"
            function_code = f"def target_function(a, b):\n{body}"
            self.population.append(function_code)

    def evaluate_fitness(self, function_code):
        """
        Evaluates the fitness of a function by running it against the test cases.
        The fitness score is the number of test cases passed.
        """
        if not self.is_safe(function_code):
            return 0  # 0 fitness for unsafe code

        fitness = 0
        temp_globals = {}
        try:
            exec(function_code, temp_globals)
            generated_func = temp_globals['target_function']

            for inputs, expected_output in self.test_cases:
                try:
                    output = generated_func(*inputs)
                    if output == expected_output:
                        fitness += 1
                except Exception:
                    continue  # Function failed to run, so this test case fails
        except Exception:
            return 0  # Function definition is invalid

        return fitness

    def selection(self, evaluated_population):
        """
        Selects the best individuals for the next generation using tournament selection.
        """
        selected = []
        for _ in range(self.population_size):
            # Select 5 individuals at random for the tournament
            tournament = random.sample(evaluated_population, k=5)
            # The winner is the one with the highest fitness
            winner = max(tournament, key=lambda x: x[1])
            selected.append(winner[0])  # Add the code of the winner
        return selected

    def crossover(self, parent1, parent2):
        """
        A simple crossover: just return one of the parents randomly.
        A more advanced version would combine parts of the parents' code.
        """
        return random.choice([parent1, parent2])

    def mutate(self, function_code):
        """
        Performs a simple mutation by changing the operator in the function.
        """
        if random.random() < self.mutation_rate:
            operators = ['+', '-', '*']
            new_op = random.choice(operators)
            # This is a naive implementation that assumes " a op b" structure.
            # A more robust solution would use ast to modify the code tree.
            parts = function_code.split(" ")
            for i, part in enumerate(parts):
                if part in ['+', '-', '*']:
                    parts[i] = new_op
                    return " ".join(parts)

        return function_code

    def run_evolution(self):
        """
        The main loop of the genetic algorithm.
        """
        self.create_initial_population()

        for generation in range(self.generations):
            evaluated_population = [
                (individual, self.evaluate_fitness(individual))
                for individual in self.population
            ]

            max_fitness = max(x[1] for x in evaluated_population)
            print(f"Generation {generation}: Best fitness = {max_fitness}/{len(self.test_cases)}")

            # Check for success
            if max_fitness == len(self.test_cases):
                print(f"\nSolution found in generation {generation}!")
                best_individual = max(evaluated_population, key=lambda x: x[1])
                return best_individual[0]

            selected = self.selection(evaluated_population)

            next_population = []
            for i in range(0, self.population_size, 2):
                if i + 1 < len(selected):
                    parent1 = selected[i]
                    parent2 = selected[i+1]
                    child1 = self.crossover(parent1, parent2)
                    child2 = self.crossover(parent1, parent2)
                    next_population.append(self.mutate(child1))
                    next_population.append(self.mutate(child2))

            self.population = next_population

        print("\nNo solution found after all generations.")
        best_individual = max(evaluated_population, key=lambda x: x[1])
        return best_individual[0]


if __name__ == "__main__":
    ai = EvolutionaryAI(population_size=100, generations=30, mutation_rate=0.3)
    best_function_code = ai.run_evolution()

    print("\n--- Best function found by AI ---")
    print(best_function_code)
    print("---------------------------------")

    print("\nNow, the AI will modify its own function file...")
    try:
        # This is the self-modification step
        with open('advanced_ai/target_function.py', 'w') as f:
            f.write("# This file was modified by the Evolutionary AI.\n\n")
            f.write(best_function_code)
        print("'target_function.py' has been successfully updated.")
    except IOError as e:
        print(f"Error writing to file: {e}")
