#!/usr/bin/env python3

import os
import csv
import random
import ase.db
import multiprocessing as mp
from functools import partial
from config import METALS, ADSORBATES, SITE_TYPES
from structure_generator import StructureGenerator

class HEAGenerator:
    def __init__(self):
        self.generator = StructureGenerator()
        
    def get_user_input(self):
        """Get user configuration"""
        print("\nSelect adsorbate types (space separated):")
        for key, value in ADSORBATES.items():
            print(f"{key}: {value}")
        
        # Get adsorbates
        while True:
            try:
                choices = input("Enter choices: ").strip().split()
                adsorbates = [ADSORBATES[int(choice)] for choice in choices]
                if adsorbates:
                    break
                print("Please select at least one type")
            except (ValueError, KeyError):
                print("Invalid input")
        
        # Get adsorbate sites
        adsorbate_sites = {}
        for ads in adsorbates:
            if ads == 'clean':
                continue
            
            print(f"\nSelect site type for {ads}:")
            for key, value in SITE_TYPES.items():
                print(f"{key}: {value}")
            
            while True:
                try:
                    site_choice = int(input(f"Site type for {ads}: "))
                    if site_choice in SITE_TYPES:
                        adsorbate_sites[ads] = SITE_TYPES[site_choice]
                        break
                    print("Invalid choice")
                except ValueError:
                    print("Invalid input")
        
        # Get other parameters
        while True:
            try:
                n_combinations = int(input("\nNumber of 5-element combinations: "))
                if n_combinations > 0:
                    break
                print("Please enter positive number")
            except ValueError:
                print("Invalid input")
        
        while True:
            try:
                n_structures = int(input("Structures per combination: "))
                if n_structures > 0:
                    break
                print("Please enter positive number")
            except ValueError:
                print("Invalid input")
        
        while True:
            try:
                ratio_mode = int(input("Ratio mode (1-3): "))
                if 1 <= ratio_mode <= 3:
                    break
                print("Please enter 1, 2, or 3")
            except ValueError:
                print("Invalid input")
        
        return adsorbates, adsorbate_sites, n_combinations, n_structures, ratio_mode
    
    def generate_combinations(self, n_combinations):
        """Generate random metal combinations"""
        combinations = []
        while len(combinations) < n_combinations:
            combo = sorted(random.sample(METALS, 5))
            if combo not in combinations:
                combinations.append(combo)
        return combinations
    
    def process_combination(self, combination_info, adsorbates, adsorbate_sites, 
                          n_structures, ratio_mode):
        """Process single metal combination"""
        idx, metals = combination_info
        print(f"Processing combination {idx}: {'+'.join(metals)}")
        
        # Setup output
        output_dir = f"output/{idx:02d}-{''.join(metals)}"
        os.makedirs(output_dir, exist_ok=True)
        db_path = os.path.join(output_dir, "structures.db")
        db = ase.db.connect(db_path)
        
        # Generate structures
        for struct_idx in range(n_structures):
            # Create base structure
            base_structure, metal_counts = self.generator.create_structure(metals, ratio_mode)
            
            # Generate unique ID
            uid = f"{''.join(metals)}_{struct_idx}_{hash(str(metal_counts)) % 1000:03d}"
            
            # Save clean structure
            if 'clean' in adsorbates:
                db.write(base_structure,
                        uid=uid + "_clean",
                        metals='+'.join(metals),
                        struct_index=struct_idx,
                        metal_counts=str(metal_counts),
                        ads_type='clean')
            
            # Generate adsorbate structures
            if len(adsorbates) > 1 or 'clean' not in adsorbates:
                ads_structures = self.generator.generate_adsorbate_structures(
                    base_structure, adsorbates, adsorbate_sites
                )
                
                for ads_structure, site_idx, site_type, ads_type in ads_structures:
                    ads_uid = f"{uid}_{site_idx}_{site_type}_{ads_type}"
                    db.write(ads_structure,
                            uid=ads_uid,
                            metals='+'.join(metals),
                            struct_index=struct_idx,
                            metal_counts=str(metal_counts),
                            ads_type=ads_type,
                            ads_site=site_idx,
                            site_type=site_type)
        
        return [idx, '+'.join(metals), db_path, n_structures, '+'.join(adsorbates)]
    
    def create_summary(self, results):
        """Create summary CSV"""
        with open('generation_summary.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Index', 'Elements', 'DB_Path', 'Structures', 'Adsorbates'])
            for result in results:
                writer.writerow(result)
    
    def run(self):
        """Main execution"""
        print("=== HEA Structure Generator ===")
        
        # Get user input
        adsorbates, adsorbate_sites, n_combinations, n_structures, ratio_mode = self.get_user_input()
        
        # Generate combinations
        combinations = self.generate_combinations(n_combinations)
        print(f"\nGenerating {n_combinations} combinations with {n_structures} structures each")
        
        # Setup parallel processing
        combination_infos = list(enumerate(combinations, 1))
        n_cores = max(1, mp.cpu_count() - 2)
        print(f"Using {n_cores} CPU cores")
        
        # Process combinations
        process_func = partial(
            self.process_combination,
            adsorbates=adsorbates,
            adsorbate_sites=adsorbate_sites,
            n_structures=n_structures,
            ratio_mode=ratio_mode
        )
        
        with mp.Pool(n_cores) as pool:
            results = pool.map(process_func, combination_infos)
        
        # Create summary
        self.create_summary(results)
        
        print("\n=== Generation completed ===")
        print(f"Processed {len(combinations)} combinations")
        print("Summary: generation_summary.csv")

if __name__ == "__main__":
    random.seed()
    generator = HEAGenerator()
    generator.run()
