import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

DOCX_PATH = Path(r"e:\Private\Birdieffect Studio\Birdieffect_Chatbot\Birdieffect Studios.docx")

with zipfile.ZipFile(DOCX_PATH) as z:
    xml_content = z.read('word/document.xml')

root = ET.fromstring(xml_content)
texts = []
for para in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
    parts = []
    for run in para.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'):
        if run.text:
            parts.append(run.text)
    if parts:
        texts.append(''.join(parts))

output = '\n'.join(texts)
print(output)

output_path = DOCX_PATH.with_suffix('.txt')
output_path.write_text(output, encoding='utf-8')
