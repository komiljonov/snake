import pickle
import torch
from torch.utils.data import Dataset


class VectorSnakeDataset(Dataset):
    def __init__(self, path):
        self.data = []
        with open(path, "rb") as f:
            while True:
                try:
                    matrix, action, *_ = pickle.load(f)  # matrix = [H][W]
                    self.data.append((matrix, action))
                except EOFError:
                    break

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        matrix, action = self.data[idx]
        x = torch.tensor(matrix, dtype=torch.float32).unsqueeze(0)  # [1, H, W]
        y = torch.tensor(action, dtype=torch.long)
        return x, y
