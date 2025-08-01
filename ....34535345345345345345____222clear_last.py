import pickle
import os

SAVE_PATH = "dataset.pkl"
TEMP_PATH = "temp_dataset.pkl"


def delete_last_n_steps(n=500):
    all_data = []

    # Step 1: Load all items
    try:
        with open(SAVE_PATH, "rb") as f:
            while True:
                try:
                    item = pickle.load(f)
                    all_data.append(item)
                except EOFError:
                    break
    except FileNotFoundError:
        print("❌ File not found.")
        return

    # Step 2: Remove the last n items
    if len(all_data) <= n:
        print(f"⚠️ Only {len(all_data)} items found, deleting everything.")
        trimmed_data = []
    else:
        trimmed_data = all_data[:-n]

    # Step 3: Save the trimmed list back
    with open(SAVE_PATH, "wb") as f:
        for item in trimmed_data:
            pickle.dump(item, f)

    print(f"✅ Removed last {n} items. Remaining: {len(trimmed_data)}")


# Use it like this
delete_last_n_steps(100)
