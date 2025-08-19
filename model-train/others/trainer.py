#!/usr/bin/env python3

import os
import torch
from fairchem.core.common.flags import flags
from fairchem.core.common.utils import new_trainer_context, build_config

from .utils import print_gpu_memory_usage, setup_cuda_optimization
from .data_processor import DataProcessor
from .config_generator import ConfigGenerator

class FairChemTrainer:
    def __init__(self, src_db='hea.db', checkpoint_path='checkpoints/painn_h512_s2ef_all.pt'):
        self.src_db = src_db
        self.checkpoint_path = checkpoint_path
        self.data_processor = DataProcessor(src_db)
        self.config_generator = ConfigGenerator()
        
    def prepare_data(self):
        print("Step 1: Data preparation...")
        self.data_processor.check_source_database()
        self.data_processor.split_database()
        return self.data_processor.get_db_files()
    
    def prepare_checkpoint(self):
        print("Step 2: Checkpoint processing...")
        processed_checkpoint = self.data_processor.process_checkpoint(self.checkpoint_path)
        print(f"Using checkpoint: {processed_checkpoint}")
        return processed_checkpoint
    
    def generate_config(self, checkpoint_path, db_files):
        print("Step 3: Config update...")
        config_file = self.config_generator.update_training_config(checkpoint_path, db_files)
        self.config_generator.print_config_info()
        return config_file
    
    def run_training(self, config_file, checkpoint_path):
        print("Step 4: Training...")
        
        parser = flags.get_parser()
        args, args_override = parser.parse_known_args([
            "--mode=train",
            f"--config-yml={config_file}",
            f"--checkpoint={checkpoint_path}",
        ])
        
        config = build_config(args=args, args_override={})
        
        print("\nGPU status before training:")
        print_gpu_memory_usage()
        
        with new_trainer_context(config=config) as ctx:
            task = ctx.task
            trainer = ctx.trainer
            task.setup(trainer)
            
            print("\nGPU status after model loading:")
            print_gpu_memory_usage()
            
            def run_with_sync():
                task.run()
                torch.cuda.synchronize()
                if hasattr(torch.cuda, 'empty_cache'):
                    torch.cuda.empty_cache()
            
            run_with_sync()
        
        print("\nGPU status after training:")
        print_gpu_memory_usage()
        print("Training completed!")
    
    def train(self):
        try:
            print("=== Fair-Chem Model Training ===\n")
            
            setup_cuda_optimization()
            
            db_files = self.prepare_data()
            processed_checkpoint = self.prepare_checkpoint()
            config_file = self.generate_config(processed_checkpoint, db_files)
            self.run_training(config_file, processed_checkpoint)
            
            print("\n=== Training Completed ===")
            
        except Exception as e:
            print(f"Training failed: {e}")
            raise

def main():
    os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'
    trainer = FairChemTrainer()
    trainer.train()

if __name__ == "__main__":
    main()
