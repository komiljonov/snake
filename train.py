import pickle
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from tqdm import tqdm

from dataset import VectorSnakeDataset
from model import MatrixSnakeNet


# ✅ 2. Interactive Training Function
def interactive_train():
    dataset = VectorSnakeDataset("dataset.pkl")
    dataloader = DataLoader(dataset, batch_size=128, shuffle=True)

    print(len(dataloader))

    model = MatrixSnakeNet().to("cuda" if torch.cuda.is_available() else "cpu")
    optimizer = optim.Adam(model.parameters(), lr=1e-3)
    criterion = nn.CrossEntropyLoss()

    device = next(model.parameters()).device
    print(f"Training on: {device}")

    total_epochs = 0

    while True:
        try:
            user_input = input(
                "Enter number of epochs to train (or press Enter / 0 to stop): "
            )
            if user_input.strip() in ["", "0"]:
                print("🛑 Training stopped.")
                break

            epochs = int(user_input)
            for epoch in range(1, epochs + 1):
                total_epochs += 1
                model.train()
                total_loss = 0
                correct = 0
                total = 0

                for grids, actions in tqdm(dataloader, desc=f"Epoch {total_epochs}"):
                    grids, actions = grids.to(device), actions.to(device)
                    preds = model(grids)
                    loss = criterion(preds, actions)

                    optimizer.zero_grad()
                    loss.backward()
                    optimizer.step()

                    total_loss += loss.item()
                    correct += (preds.argmax(1) == actions).sum().item()
                    total += actions.size(0)

                acc = correct / total * 100
                print(
                    f"✅ Epoch {total_epochs} | Loss: {total_loss:.4f} | Accuracy: {acc:.2f}%"
                )

                print(f"💾 Saved: snake_model_epoch{total_epochs}.pth")

            torch.save(model.state_dict(), f"snake_model_epoch{total_epochs}.pth")

        except ValueError:
            print("❌ Please enter a valid number.")
        except KeyboardInterrupt:
            print("\n🛑 Training interrupted by user.")
            break


# ✅ 3. Run It
if __name__ == "__main__":
    interactive_train()
