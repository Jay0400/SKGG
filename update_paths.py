import os
import glob

services_dir = os.path.join(os.path.dirname(__file__), 'backend', 'app', 'services')
files = glob.glob(os.path.join(services_dir, '*.py'))

for fp in files:
    with open(fp, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace DATA_DIR and OUTPUTS_DIR definitions
    old_data = 'DATA_DIR = os.path.join(os.path.dirname(__file__), "data")'
    new_data = 'DATA_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "data")'
    
    old_out = 'OUTPUTS_DIR = os.path.join(os.path.dirname(__file__), "outputs")'
    new_out = 'OUTPUTS_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "outputs")'
    
    content = content.replace(old_data, new_data)
    content = content.replace(old_out, new_out)
    
    # Also fix orchestrator.py outputs array paths
    if "orchestrator" in fp:
        old_dir = 'os.path.dirname(__file__)'
        new_dir = 'os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))'
        content = content.replace(f'os.path.join({old_dir}, fname)', f'os.path.join({new_dir}, fname)')
        
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(content)
print("Updated directory paths in services.")
