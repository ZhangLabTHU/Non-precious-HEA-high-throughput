# HEA Structure Generator

High entropy alloy structure generation with adsorbates.

## Files

- `config.py` - Configuration constants
- `structure_generator.py` - Core structure generation logic
- `hea_generator.py` - Main generation workflow
- `gen.py` - Legacy monolithic script (deprecated)

## Usage

```bash
python hea_generator.py
```

Follow the interactive prompts to configure:
- Adsorbate types (clean, O, OH, H)
- Adsorption sites (top, hollow)
- Number of combinations
- Structures per combination
- Ratio distribution mode

## Output

- `output/XX-XXXXX/` - Individual combination directories
- `structures.db` - ASE database files
- `generation_summary.csv` - Summary report
