import pickle
import pygame
from collections import deque
from game import SnakeGame

SAVE_PATH = "dataset.pkl"

# Directions
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
DIRECTIONS = [UP, RIGHT, DOWN, LEFT]
KEY_TO_DIRECTION = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}


def save_step(vector, action):
    with open(SAVE_PATH, "ab") as f:
        pickle.dump((vector, action), f)


def main():
    game = SnakeGame()
    game.reset()
    pygame.init()
    running = True
    print("🎮 Use arrow keys to play. Ctrl+C or close window to stop.")
    while running:
        game.render()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if event.type == pygame.KEYDOWN and event.key in KEY_TO_DIRECTION:
                new_dir = KEY_TO_DIRECTION[event.key]
                if (
                    new_dir[0] == -game.direction[0]
                    and new_dir[1] == -game.direction[1]
                ):
                    continue
                rel_action = game._direction_to_relative(new_dir)
                if rel_action is None:
                    continue
                vector = game.extract_features()
                game.direction = new_dir
                _, _, done = game.step(0)
                save_step(vector, rel_action)
                if done:
                    game.reset()
    pygame.quit()


if __name__ == "__main__":
    main()
