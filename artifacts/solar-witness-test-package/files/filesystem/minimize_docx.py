#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Strip bloat from the python-docx output and replace styles.xml with a minimal one."""
import zipfile, re, os, shutil

SRC = '/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx'
TMP = '/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package_min.docx'

MIN_STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="259" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/></w:pPr><w:rPr><w:b/><w:sz w:val="30"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="200" w:after="100"/></w:pPr><w:rPr><w:b/><w:sz w:val="25"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="160" w:after="80"/></w:pPr><w:rPr><w:b/><w:sz w:val="22"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="ListBullet"><w:name w:val="List Bullet"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:ind w:left="360" w:hanging="360"/></w:pPr></w:style><w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:left w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:right w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tblBorders></w:tblPr></w:style></w:styles>'''

DROP = {'word/stylesWithEffects.xml', 'docProps/thumbnail.jpeg'}

zin = zipfile.ZipFile(SRC, 'r')
zout = zipfile.ZipFile(TMP, 'w', zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    name = item.filename
    data = zin.read(name)
    if name in DROP:
        continue
    if name == 'word/styles.xml':
        data = MIN_STYLES.encode('utf-8')
    elif name == '[Content_Types].xml':
        s = data.decode()
        s = s.replace('<Default Extension="jpeg" ContentType="image/jpeg"/>', '')
        s = s.replace('<Override PartName="/word/stylesWithEffects.xml" ContentType="application/vnd.ms-word.stylesWithEffects+xml"/>', '')
        data = s.encode()
    elif name == '_rels/.rels':
        s = data.decode()
        s = re.sub(r'<Relationship Id="rId2" Type="[^"]*metadata/thumbnail" Target="docProps/thumbnail\.jpeg"/>', '', s)
        data = s.encode()
    elif name == 'word/_rels/document.xml.rels':
        s = data.decode()
        s = re.sub(r'<Relationship Id="rId4" Type="[^"]*stylesWithEffects" Target="stylesWithEffects\.xml"/>', '', s)
        data = s.encode()
    zout.writestr(item, data)
zout.close()
zin.close()

# validate
from docx import Document
d = Document(TMP)
full = '\n'.join(p.text for p in d.paragraphs) + '\n' + '\n'.join(c.text for t in d.tables for r in t.rows for c in r.cells)
print('paragraphs', len(d.paragraphs), 'tables', len(d.tables))
for c in ['NOT CARRIED','CARRIED','#47','#48','Case closed','zero arrays can be asked','Tresbay Community Center withdrew','Arvexa PV-750','Selvix SV-720','OG-17']:
    print(('OK ' if c in full else 'MISS ')+c)
print('SIZE', os.path.getsize(TMP))
import base64
b = open(TMP,'rb').read()
print('B64LEN', len(base64.b64encode(b)))
# replace the canonical file
shutil.move(TMP, SRC)
print('REPLACED', SRC, os.path.getsize(SRC))
