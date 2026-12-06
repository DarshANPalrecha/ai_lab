import math
import random


def rastrigin(x):
    """Objective function to minimize (global minimum is 0 at [0, 0, ...])."""
    return 10 * len(x) + sum(xi**2 - 10 * math.cos(2 * math.pi * xi) for xi in x)


def generate_neighbor(current, bounds, step_size):
    """Create a neighboring candidate within search boundaries."""
    neighbor = []
    for val, (low, high) in zip(current, bounds):
        step = random.uniform(-step_size, step_size)
        new_val = max(low, min(high, val + step))
        neighbor.append(new_val)
    return neighbor


def simulated_annealing(
    objective,
    bounds,
    step_size=0.5,
    initial_temp=100.0,
    cooling_rate=0.95,
    min_temp=1e-3,
    iterations_per_temp=200,
):
    """Find the approximate global minimum of an objective function."""
    # 1. Start with a random initial solution
    current = [random.uniform(low, high) for low, high in bounds]
    current_score = objective(current)

    best = current[:]
    best_score = current_score
    temp = initial_temp

    # 2. Cool down gradually until reaching minimum temperature
    while temp > min_temp:
        for _ in range(iterations_per_temp):
            candidate = generate_neighbor(current, bounds, step_size)
            candidate_score = objective(candidate)
            delta = candidate_score - current_score

            # 3. Accept if better, or probabilistically if worse
            if delta <= 0 or random.random() < math.exp(-delta / temp):
                current = candidate
                current_score = candidate_score

                if current_score < best_score:
                    best = current[:]
                    best_score = current_score

        temp *= cooling_rate
        step_size*=0.99
    return best, best_score


if __name__ == "__main__":
    random.seed(42)
    search_bounds = [(-5.12, 5.12), (-5.12, 5.12)]

    best_sol, best_val = simulated_annealing(
        objective=rastrigin,
        bounds=search_bounds,
    )

    print(f"Best solution: {[round(x, 5) for x in best_sol]}")
    print(f"Minimum value: {best_val:.5f}")
