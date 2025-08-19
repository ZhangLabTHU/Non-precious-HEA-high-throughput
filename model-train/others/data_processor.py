#!/usr/bin/env python3

import os
import time
import torch
from fairchem.core.common.tutorial_utils import train_test_val_split
from .utils import print_db_info, clean_lock_files, validate_file_sizes, cleanup_partial_files

class DataProcessor:
    def __init__(self, src_db='hea.db'):
        self.src_db = src_db
        self.train_db = 'train.db'
        self.test_db = 'test.db'
        self.val_db = 'val.db'
        
    def check_source_database(self):
        if not os.path.exists(self.src_db):
            raise FileNotFoundError(f"Source database not found: {self.src_db}")
        return True
    
    def check_split_databases(self):
        db_files = [self.train_db, self.test_db, self.val_db]
        return all(os.path.exists(db) for db in db_files)
    
    def split_database(self, ttv=(0.8, 0.1, 0.1), seed=42):
        if self.check_split_databases():
            print(f"Using existing databases: {self.train_db}, {self.test_db}, {self.val_db}")
            self._print_existing_db_info()
            return
        
        print("Splitting database...")
        start_time = time.time()
        
        db_files = [self.train_db, self.test_db, self.val_db]
        clean_lock_files(db_files)
        
        try:
            print("\nSource database info:")
            print_db_info(self.src_db)
            
            print("Starting database split...")
            train_db, test_db, val_db = train_test_val_split(
                self.src_db,
                ttv=ttv,
                files=(self.train_db, self.test_db, self.val_db),
                seed=seed
            )
            
            end_time = time.time()
            print(f"Database split completed in {end_time - start_time:.2f}s")
            
            validate_file_sizes(db_files)
            
            print("\nSplit database info:")
            self._print_split_db_info()
            
        except Exception as e:
            print(f"Database split failed: {e}")
            cleanup_partial_files(db_files)
            raise
    
    def _print_existing_db_info(self):
        print("\nExisting database info:")
        print_db_info(self.train_db)
        print_db_info(self.test_db)
        print_db_info(self.val_db)
    
    def _print_split_db_info(self):
        print_db_info(self.train_db)
        print_db_info(self.test_db)
        print_db_info(self.val_db)
    
    def process_checkpoint(self, checkpoint_path):
        if not os.path.exists(checkpoint_path):
            raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")
        
        new_checkpoint_path = checkpoint_path + '.new'
        if os.path.exists(new_checkpoint_path):
            print(f"Using processed checkpoint: {new_checkpoint_path}")
            return new_checkpoint_path
        
        print(f"Processing checkpoint: {checkpoint_path}")
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        
        new_checkpoint = {
            'state_dict': checkpoint['state_dict'],
            'normalizers': checkpoint.get('normalizers', None),
            'config': checkpoint.get('config', None),
        }
        
        torch.save(new_checkpoint, new_checkpoint_path)
        print(f"Created processed checkpoint: {new_checkpoint_path}")
        
        return new_checkpoint_path
    
    def get_db_files(self):
        return {
            'train': self.train_db,
            'test': self.test_db,
            'val': self.val_db
        }
