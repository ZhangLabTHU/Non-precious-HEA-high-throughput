#!/usr/bin/env python3

import os
import subprocess
import dpdata

def main():
    print("=== DPA2 Fine-tuning ===\n")
    
    if not os.path.exists("data.npy"):
        print("Error: data.npy not found.")
        return
    
    # Data preparation
    print("Step 1: Preparing data...")
    systems = dpdata.LabeledSystem("data.npy", fmt="deepmd/npy")
    print(f"Loaded {systems.get_nframes()} frames")
    
    train_systems, valid_systems = systems.split([0.8, 0.2])
    
    os.makedirs("data/train", exist_ok=True)
    os.makedirs("data/valid", exist_ok=True)
    train_systems.to("deepmd/npy", "data/train")
    valid_systems.to("deepmd/npy", "data/valid")
    
    print(f"Training: {train_systems.get_nframes()} frames")
    print(f"Validation: {valid_systems.get_nframes()} frames")
    
    # Training
    print("\nStep 2: Training...")
    os.makedirs("output", exist_ok=True)
    
    try:
        subprocess.run(["dp", "train", "config/input.json"], check=True)
        print("Training completed!")
        
        subprocess.run(["dp", "freeze", "-o", "output/dpa2_hea.pb"], check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"Training failed: {e}")
        return
    
    # Evaluation
    print("\nStep 3: Evaluation...")
    try:
        os.makedirs("results", exist_ok=True)
        subprocess.run([
            "dp", "test", 
            "-m", "output/dpa2_hea.pb", 
            "-s", "data/valid", 
            "-d", "results/"
        ], check=True)
        print("Evaluation completed!")
        
    except subprocess.CalledProcessError as e:
        print(f"Evaluation failed: {e}")
    
    print("\n=== Completed ===")
    print("Model: output/dpa2_hea.pb")
    print("Results: results/")

if __name__ == "__main__":
    main()
