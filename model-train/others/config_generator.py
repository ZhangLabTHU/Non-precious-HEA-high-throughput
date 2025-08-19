#!/usr/bin/env python3

import yaml
import os

class ConfigGenerator:
    def __init__(self, config_file='config.yml'):
        self.config_file = config_file
    
    def update_training_config(self, checkpoint_path, db_files):
        if not os.path.exists(self.config_file):
            raise FileNotFoundError(f"Config file {self.config_file} not found")
        
        with open(self.config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        self._update_paths(config, checkpoint_path, db_files)
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
        
        print(f"Config file updated: {self.config_file}")
        return self.config_file
    
    def _update_paths(self, config, checkpoint_path, db_files):
        config['checkpoint'] = checkpoint_path
        
        if 'dataset' not in config:
            config['dataset'] = {}
        
        config['dataset']['train'] = {
            'src': db_files['train'],
            'format': 'ase_db',
            'a2g_args': {'r_energy': True, 'r_forces': True}
        }
        
        config['dataset']['test'] = {
            'src': db_files['test'],
            'format': 'ase_db',
            'a2g_args': {'r_energy': False, 'r_forces': False}
        }
        
        config['dataset']['val'] = {
            'src': db_files['val'],
            'format': 'ase_db',
            'a2g_args': {'r_energy': True, 'r_forces': True}
        }
    
    def get_config_file(self):
        return self.config_file
    
    def print_config_info(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            print(f"\nConfig: {self.config_file}")
            print(f"  Model: {config.get('model', {}).get('name', 'unknown')}")
            print(f"  Batch size: {config.get('optim', {}).get('batch_size', 'unknown')}")
            print(f"  Learning rate: {config.get('optim', {}).get('lr_initial', 'unknown')}")
            print(f"  Max epochs: {config.get('optim', {}).get('max_epochs', 'unknown')}")
        else:
            print(f"Config file {self.config_file} not found")
