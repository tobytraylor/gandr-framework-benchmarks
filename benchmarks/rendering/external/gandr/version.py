import os,subprocess
from pathlib import Path
subprocess.run([str(Path(os.environ['GANDR_ROOT'])/'scripts/goose'),'--version'],check=True)
