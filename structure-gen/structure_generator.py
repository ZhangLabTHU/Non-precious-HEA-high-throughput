#!/usr/bin/env python3

import os
import random
import numpy as np
import ase.db
from ase import Atom
from ase.io import read
from config import STRAIN_PARAMS, TOP_SITES, HOLLOW_REFS

class StructureGenerator:
    def __init__(self, template_file='Fe-pure.traj'):
        self.template = read(template_file)
        self.fe_indices = [atom.index for atom in self.template if atom.symbol == 'Fe']
        self.n_sites = len(self.fe_indices)
    
    def distribute_atoms(self, metals, ratio_mode=1):
        """Distribute atoms according to ratio mode"""
        if ratio_mode == 1:
            return self._equal_distribution(metals)
        elif ratio_mode == 2:
            return self._ratio_distribution(metals, [0.4, 0.2, 0.4])
        elif ratio_mode == 3:
            return self._ratio_distribution(metals, [0.5, 0.2, 0.3])
        else:
            return self._equal_distribution(metals)
    
    def _equal_distribution(self, metals):
        """Equal distribution of metals"""
        n_metals = len(metals)
        base_count = self.n_sites // n_metals
        remainder = self.n_sites % n_metals
        
        counts = [base_count] * n_metals
        if remainder > 0:
            extra_positions = random.sample(range(n_metals), remainder)
            for pos in extra_positions:
                counts[pos] += 1
        
        element_pool = []
        for metal, count in zip(metals, counts):
            element_pool.extend([metal] * count)
        
        random.shuffle(element_pool)
        return element_pool
    
    def _ratio_distribution(self, metals, ratios):
        """Distribution by ratios"""
        first_count = int(self.n_sites * ratios[0])
        middle_count = int(self.n_sites * ratios[1])
        last_count = self.n_sites - first_count - middle_count
        
        element_pool = []
        element_pool.extend(self._equal_distribution(metals[:2])[:first_count])
        element_pool.extend([metals[2]] * middle_count)
        element_pool.extend(self._equal_distribution(metals[3:])[:last_count])
        
        random.shuffle(element_pool)
        return element_pool
    
    def create_structure(self, metals, ratio_mode=1):
        """Create a single HEA structure"""
        structure = self.template.copy()
        replacement_list = self.distribute_atoms(metals, ratio_mode)
        
        # Apply strain
        avg_strain = np.zeros(3)
        metal_counts = {metal: 0 for metal in metals}
        
        for fe_idx, metal in zip(self.fe_indices, replacement_list):
            structure[fe_idx].symbol = metal
            avg_strain += np.array(STRAIN_PARAMS[metal])
            metal_counts[metal] += 1
        
        avg_strain /= len(self.fe_indices)
        
        # Apply lattice strain
        scaled_cell = [structure.get_cell()[i] * (1. + avg_strain[i]) for i in range(3)]
        structure.set_cell(scaled_cell, scale_atoms=True)
        
        return structure, metal_counts
    
    def calculate_hollow_position(self, atoms, ref_config, base_atom_idx):
        """Calculate hollow site position"""
        if ref_config['type'] == 'atoms':
            positions = [atoms[i].position for i in ref_config['refs']]
            hollow_pos = np.mean(positions, axis=0)
            hollow_pos[2] += -0.388
            return hollow_pos
        else:
            base_pos = atoms[base_atom_idx].position
            return base_pos + np.array(ref_config['position'])
    
    def add_adsorbate(self, atoms, target_pos, ads_type):
        """Add adsorbate to structure"""
        atoms_ads = atoms.copy()
        
        if ads_type == 'H':
            h_pos = target_pos + np.array([0, 0, 1.6])
            atoms_ads.append(Atom('H', position=h_pos))
        elif ads_type in ['O', 'OH']:
            o_pos = target_pos + np.array([0, 0, 1.8])
            atoms_ads.append(Atom('O', position=o_pos))
            if ads_type == 'OH':
                h_pos = o_pos + np.array([0, 0, 0.96])
                atoms_ads.append(Atom('H', position=h_pos))
        
        return atoms_ads
    
    def generate_adsorbate_structures(self, base_structure, adsorbates, adsorbate_sites):
        """Generate all adsorbate structures"""
        structures = []
        
        for site_idx in TOP_SITES:
            for ads_type in adsorbates:
                if ads_type == 'clean':
                    continue
                
                if adsorbate_sites.get(ads_type) == 'top':
                    target_pos = base_structure[site_idx].position
                    ads_structure = self.add_adsorbate(base_structure, target_pos, ads_type)
                    structures.append((ads_structure, site_idx, 'top', ads_type))
                
                elif adsorbate_sites.get(ads_type) == 'hollow' and site_idx in HOLLOW_REFS:
                    hollow_pos = self.calculate_hollow_position(
                        base_structure, HOLLOW_REFS[site_idx], site_idx
                    )
                    ads_structure = self.add_adsorbate(base_structure, hollow_pos, ads_type)
                    structures.append((ads_structure, site_idx, 'hollow', ads_type))
        
        return structures
