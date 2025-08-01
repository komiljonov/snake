from collections import deque
import pygame
import random

WIDTH, HEIGHT = 400, 400
BLOCK_SIZE = 20

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class SnakeGame:
    W = WIDTH
    H = HEIGHT
    BLOCK_SIZE = BLOCK_SIZE

    def __init__(self):

        self.grid_size = WIDTH // BLOCK_SIZE
        pygame.init()
        self.display = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake Game - AI Data Collector")
        self.clock = pygame.time.Clock()
        self.reset()

    def reset(self):
        self.snake = [(5, 5)]
        self.direction = RIGHT
        self.food = self._place_food()
        self.score = 0
        return self.get_grid()

    def _place_food(self):
        while True:
            food = (
                random.randint(0, WIDTH // BLOCK_SIZE - 1),
                random.randint(0, HEIGHT // BLOCK_SIZE - 1),
            )
            if food not in self.snake:
                return food

    def get_state(self):
        return {
            "snake": self.snake[:],
            "direction": self.direction,
            "food": self.food,
            "score": self.score,
        }

    def step(self, action):
        self._change_direction(action)
        new_head = (
            self.snake[0][0] + self.direction[0],
            self.snake[0][1] + self.direction[1],
        )

        reward = 0
        done = False

        if (
            new_head in self.snake
            or not (0 <= new_head[0] < WIDTH // BLOCK_SIZE)
            or not (0 <= new_head[1] < HEIGHT // BLOCK_SIZE)
        ):
            reward = -10
            done = True
            return self.get_state(), reward, done

        self.snake.insert(0, new_head)

        if new_head == self.food:
            reward = 10
            self.score += 1
            self.food = self._place_food()
        else:
            self.snake.pop()

        return self.get_grid(), reward, done

    def _change_direction(self, action):
        # action: 0 = straight, 1 = right turn, 2 = left turn
        directions = [UP, RIGHT, DOWN, LEFT]
        idx = directions.index(self.direction)

        if action == 1:
            self.direction = directions[(idx + 1) % 4]
        elif action == 2:
            self.direction = directions[(idx - 1) % 4]

    # def render(self):
    #     self.display.fill((0, 0, 0))
    #     for segment in self.snake:
    #         pygame.draw.rect(
    #             self.display,
    #             (0, 255, 0),
    #             (
    #                 segment[0] * BLOCK_SIZE,
    #                 segment[1] * BLOCK_SIZE,
    #                 BLOCK_SIZE,
    #                 BLOCK_SIZE,
    #             ),
    #         )
    #     pygame.draw.rect(
    #         self.display,
    #         (255, 0, 0),
    #         (
    #             self.food[0] * BLOCK_SIZE,
    #             self.food[1] * BLOCK_SIZE,
    #             BLOCK_SIZE,
    #             BLOCK_SIZE,
    #         ),
    #     )
    #     pygame.display.flip()

    def render(self):
        self.display.fill((0, 0, 0))

        # Draw snake body
        for segment in self.snake[1:]:
            pygame.draw.rect(
                self.display,
                (0, 255, 0),
                (
                    segment[0] * BLOCK_SIZE,
                    segment[1] * BLOCK_SIZE,
                    BLOCK_SIZE,
                    BLOCK_SIZE,
                ),
            )

        # Draw snake head
        head_x, head_y = self.snake[0]
        pygame.draw.rect(
            self.display,
            (0, 100, 255),
            (
                head_x * BLOCK_SIZE,
                head_y * BLOCK_SIZE,
                BLOCK_SIZE,
                BLOCK_SIZE,
            ),
        )

        # Draw food
        food_x, food_y = self.food
        pygame.draw.rect(
            self.display,
            (255, 0, 0),
            (
                food_x * BLOCK_SIZE,
                food_y * BLOCK_SIZE,
                BLOCK_SIZE,
                BLOCK_SIZE,
            ),
        )

        # ✅ Draw straight line from head to food (X and Y axes)
        # Horizontal line (same y)
        pygame.draw.line(
            self.display,
            (255, 255, 0),
            (
                head_x * BLOCK_SIZE + BLOCK_SIZE // 2,
                head_y * BLOCK_SIZE + BLOCK_SIZE // 2,
            ),
            (
                food_x * BLOCK_SIZE + BLOCK_SIZE // 2,
                head_y * BLOCK_SIZE + BLOCK_SIZE // 2,
            ),
            2,
        )

        # Vertical line (same x)
        pygame.draw.line(
            self.display,
            (255, 255, 0),
            (
                food_x * BLOCK_SIZE + BLOCK_SIZE // 2,
                head_y * BLOCK_SIZE + BLOCK_SIZE // 2,
            ),
            (
                food_x * BLOCK_SIZE + BLOCK_SIZE // 2,
                food_y * BLOCK_SIZE + BLOCK_SIZE // 2,
            ),
            2,
        )

        pygame.display.flip()

    def get_grid(self):
        grid = [
            [0 for _ in range(WIDTH // BLOCK_SIZE)] for _ in range(HEIGHT // BLOCK_SIZE)
        ]

        for x, y in self.snake:
            grid[y][x] = 1  # mark body

        # Mark head as 9
        head_x, head_y = self.snake[0]
        grid[head_y][head_x] = 9

        # Mark food
        food_x, food_y = self.food
        grid[food_y][food_x] = 2

        return grid

    ###############
    # region AI related methods

    def _direction_to_relative(self, new_dir):
        directions = [UP, RIGHT, DOWN, LEFT]
        current_idx = directions.index(self.direction)
        new_idx = directions.index(new_dir)
        diff = (new_idx - current_idx) % 4
        return 0 if diff == 0 else 1 if diff == 1 else 2 if diff == 3 else None

    def _danger(self, dir, steps=1):
        x, y = self.snake[0]
        for step in range(1, steps + 1):
            nx, ny = x + dir[0] * step, y + dir[1] * step
            if nx < 0 or ny < 0 or nx >= self.grid_size or ny >= self.grid_size:
                return 1
            if (nx, ny) in self.snake:
                return 1
        return 0

    def _flood_area(self, start_x, start_y):
        visited = set(self.snake)
        q = deque()
        q.append((start_x, start_y))
        count = 0
        while q:
            x, y = q.popleft()
            if (x, y) in visited or not (
                0 <= x < self.grid_size and 0 <= y < self.grid_size
            ):
                continue
            visited.add((x, y))
            count += 1
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                q.append((x + dx, y + dy))
        return count / (self.grid_size * self.grid_size)

    def _obstacle_in_path(self):
        head_x, head_y = self.snake[0]
        food_x, food_y = self.food

        # Horizontal path
        if head_y == food_y:
            x_range = range(min(head_x, food_x) + 1, max(head_x, food_x))
            for x in x_range:
                if (x, head_y) in self.snake[1:]:
                    return 1
        # Vertical path
        elif head_x == food_x:
            y_range = range(min(head_y, food_y) + 1, max(head_y, food_y))
            for y in y_range:
                if (head_x, y) in self.snake[1:]:
                    return 1
        return 0

    # def extract_features(self):
    #     head_x, head_y = self.snake[0]
    #     dir_x, dir_y = self.direction
    #     dirs = {
    #         "straight": self.direction,
    #         "right": (dir_y, -dir_x),
    #         "left": (-dir_y, dir_x),
    #     }

    #     # Danger awareness
    #     # danger_feats = [
    #     #     self._danger(dirs["straight"], 1),
    #     #     self._danger(dirs["left"], 1),
    #     #     self._danger(dirs["right"], 1),
    #     #     self._danger(dirs["straight"], 2),
    #     #     self._danger(dirs["left"], 2),
    #     #     self._danger(dirs["right"], 2),
    #     # ]

    #     danger_feats = []
    #     for steps in range(1, 10):  # 1 to 4 blocks
    #         for key in ["straight", "left", "right"]:
    #             danger_feats.append(self._danger(dirs[key], steps))

    #     # Flood awareness
    #     flood = self._flood_area(
    #         head_x + dirs["straight"][0], head_y + dirs["straight"][1]
    #     )
    #     flood_feat = [flood]

    #     # Direction flags
    #     dir_flags = [int(self.direction == d) for d in [UP, DOWN, LEFT, RIGHT]]

    #     # Food direction flags
    #     food_dx, food_dy = self.food[0] - head_x, self.food[1] - head_y
    #     food_feats = [
    #         int(food_dy < 0),  # Up
    #         int(food_dy > 0),  # Down
    #         int(food_dx < 0),  # Left
    #         int(food_dx > 0),  # Right
    #     ]

    #     # Diagonal food
    #     food_diagonal_feats = [
    #         int(food_dx < 0 and food_dy < 0),
    #         int(food_dx > 0 and food_dy < 0),
    #         int(food_dx < 0 and food_dy > 0),
    #         int(food_dx > 0 and food_dy > 0),
    #     ]

    #     # Obstacle between food and head in straight line
    #     obstacle_between = [self._obstacle_in_path()]

    #     return (
    #         danger_feats
    #         + flood_feat
    #         + dir_flags
    #         + food_feats
    #         + food_diagonal_feats
    #         + obstacle_between
    #     )

    # ####################

    def extract_features(self):
        grid = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]

        # Mark the food
        fx, fy = self.food
        grid[fy][fx] = 1

        # Mark the tail
        for x, y in self.snake[1:]:
            grid[y][x] = 2

        # Mark the head
        head_x, head_y = self.snake[0]
        grid[head_y][head_x] = 3

        return grid
