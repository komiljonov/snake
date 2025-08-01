import torch
import time
from game import SnakeGame
from model import MatrixSnakeNet
import pygame

# Directions
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
DIRECTIONS = [UP, RIGHT, DOWN, LEFT]


def rotate(current_dir, turn):  # turn: 0 = straight, 1 = right, 2 = left
    idx = DIRECTIONS.index(current_dir)
    if turn == 0:
        return DIRECTIONS[idx]
    elif turn == 1:
        return DIRECTIONS[(idx + 1) % 4]
    elif turn == 2:
        return DIRECTIONS[(idx - 1) % 4]


def main():
    model = MatrixSnakeNet()
    model.load_state_dict(torch.load("snake_model_epoch50.pth", map_location="cpu"))
    model.eval()

    game = SnakeGame()
    game.reset()
    score = 0
    running = True

    while running:
        game.render()
        time.sleep(0.02)

        vector = game.extract_features()
        print(len(vector), len(vector[0]))
        x = torch.tensor(vector, dtype=torch.float32).unsqueeze(0).unsqueeze(0)
        print(x.shape)

        with torch.no_grad():
            action = model(x).argmax().item()

        game.direction = rotate(game.direction, action)
        _, reward, done = game.step(0)
        score += reward
        print(f"💀 Game Over! Final Score: {score}")

        if done:
            running = False
            time.sleep(1)

    pygame.quit()


if __name__ == "__main__":
    main()
