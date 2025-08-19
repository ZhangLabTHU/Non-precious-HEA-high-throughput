#!/usr/bin/env python3

from trainer import FairChemTrainer

def main():
    trainer = FairChemTrainer(
        src_db='hea.db',
        checkpoint_path='checkpoints/painn_h512_s2ef_all.pt'
    )
    trainer.train()

if __name__ == "__main__":
    main()
