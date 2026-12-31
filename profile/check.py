from pathlib import Path
import re
from xml.etree import ElementTree as ET
pages=[Path('README.md'),*Path('views').glob('*.md')]
assert len(pages)>=4
for path in pages:
    text=path.read_text()
    assert 'gitskins.com' not in text and 'Episodes' not in text
    assert text.count('<details>')==text.count('</details>')
    images=re.findall('src="([^"]+)"',text)
    assert len(images)>=6
    for src in images:
        data=(path.parent/src).read_text()
        ET.fromstring(data)
        assert 'prefers-reduced-motion' in data and '<script' not in data
    if '#languages' in text:assert '### Languages' in text
    print(path,len(images),'images checked')
