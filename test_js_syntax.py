from pathlib import Path
import re
import shutil
import subprocess
import tempfile

node = shutil.which('node')
if not node:
    print('JavaScript syntax check skipped (Node.js not installed)')
else:
    targets = [Path('heart_component/index.html'), Path('zeta_component/index.html')]
    with tempfile.TemporaryDirectory() as temp:
        for index, path in enumerate(targets):
            html = path.read_text(encoding='utf-8')
            scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
            assert scripts, f'No inline JS in {path}'
            suffix = '.mjs' if path.name == 'index.html' and 'heart_component' in str(path) else '.js'
            js = Path(temp) / f'check_{index}{suffix}'
            js.write_text(scripts[-1], encoding='utf-8')
            result = subprocess.run([node, '--check', str(js)], capture_output=True, text=True)
            assert result.returncode == 0, f'{path}: {result.stderr}'
    print('JavaScript module / component syntax: OK')
