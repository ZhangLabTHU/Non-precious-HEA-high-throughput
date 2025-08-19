#!/usr/bin/env python3

import torch
import os
import ase.db
import logging

root = logging.getLogger()
root.setLevel(logging.INFO)

def print_gpu_memory_usage():
    if torch.cuda.is_available():
        for i in range(torch.cuda.device_count()):
            total_memory = torch.cuda.get_device_properties(i).total_memory / 1024**2
            allocated_memory = torch.cuda.memory_allocated(i) / 1024**2
            cached_memory = torch.cuda.memory_reserved(i) / 1024**2
            print(f'GPU {i}: {torch.cuda.get_device_name(i)}')
            print(f'Memory: {allocated_memory:.1f}MB / {cached_memory:.1f}MB / {total_memory:.1f}MB')
            print(f'Usage: {(allocated_memory/total_memory)*100:.1f}%')
    else:
        print("No GPU detected")

def print_db_info(db_path):
    try:
        with ase.db.connect(db_path) as db:
            count = len(db)
            size_mb = os.path.getsize(db_path) / (1024 * 1024)
            print(f"{db_path}: {count} structures, {size_mb:.1f}MB")
    except Exception as e:
        print(f"Error reading {db_path}: {e}")

def setup_cuda_optimization():
    if torch.cuda.is_available():
        torch.backends.cudnn.benchmark = True
        torch.backends.cudnn.enabled = True
        torch.cuda.empty_cache()
        print("CUDA optimization enabled")
    else:
        print("CUDA not available, skipping GPU optimization")

def clean_lock_files(db_files):
    for db in db_files:
        lock_file = f"{db}.lock"
        if os.path.exists(lock_file):
            try:
                os.remove(lock_file)
                print(f"Removed lock file: {lock_file}")
            except Exception as e:
                print(f"Failed to remove lock file: {e}")

def validate_file_sizes(db_files):
    for db in db_files:
        if os.path.exists(db):
            size = os.path.getsize(db) / (1024 * 1024)
            print(f"{db}: {size:.2f}MB")
        else:
            print(f"Warning: {db} not generated!")

def cleanup_partial_files(db_files):
    for db in db_files:
        if os.path.exists(db):
            try:
                os.remove(db)
            except:
                pass
