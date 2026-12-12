"""Embed a product CSV on CPU and save a local index."""
import argparse
from pathlib import Path
from catalog import build,DEFAULT_INDEX
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--csv',type=Path,default=Path(__file__).parent/'samples/products.csv');p.add_argument('--output',default=DEFAULT_INDEX);a=p.parse_args();print(f'Indexed {build(a.csv,a.output)} fictional products.' if a.csv==p.get_default('csv') else f'Indexed {build(a.csv,a.output)} products.')
