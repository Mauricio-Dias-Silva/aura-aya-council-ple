#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aggressively minimize the docx: keep only document.xml + minimal styles + core/app/rels."""
import zipfile, re, os, shutil

SRC = '/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx'
TMP = '/filesystem/Commissioning/Municipal/_tmp_min.docx'

MIN_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
'<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
'<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>'
'<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="259" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
'<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
'<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/></w:pPr><w:rPr><w:b/><w:sz w:val="30"/></w:rPr></w:style>'
'<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="200" w:after="100"/></w:pPr><w:rPr><w:b/><w:sz w:val="25"/></w:rPr></w:style>'
'<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="160" w:after="80"/></w:pPr><w:rPr><w:b/><w:sz w:val="22"/></w:rPr></w:style>'
'<w:style w:type="paragraph" w:styleId="ListBullet"><w:name w:val="List Bullet"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:ind w:left="360" w:hanging="360"/></w:pPr></w:style>'
'<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:left w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:right w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tblBorders></w:tblPr></w:style>'
'</w:styles>')

CT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
'<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
'<Default Extension="xml" ContentType="application/xml"/>'
'<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
'<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
'<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
'<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
'</Types>')

RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
'<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
'</Relationships>')

DOCRELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
'</Relationships>')

CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
'<dc:title>Municipal Witness-Test Scope and Scheduling Package</dc:title>'
'<dc:creator>DER Program Office</dc:creator>'
'<cp:lastModifiedBy>DER Program Office</cp:lastModifiedBy>'
'<dcterms:created xsi:type="dcterms:W3CDTF">2025-07-14T00:00:00Z</dcterms:created>'
'<dcterms:modified xsi:type="dcterms:W3CDTF">2025-07-14T00:00:00Z</dcterms:modified>'
'</cp:coreProperties>')

APP = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
'<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
'<Application>Alleniom DER Program Office</Application><Company>Alleniom Utilities</Company>'
'</Properties>')

KEEP_AND_EDIT = {
    '[Content_Types].xml': CT,
    '_rels/.rels': RELS,
    'word/_rels/document.xml.rels': DOCRELS,
    'word/styles.xml': MIN_STYLES,
    'docProps/core.xml': CORE,
    'docProps/app.xml': APP,
}

zin = zipfile.ZipFile(SRC, 'r')
zout = zipfile.ZipFile(TMP, 'w', zipfile.ZIP_DEFLATED)
# document.xml: drop footerReference
doc = zin.read('word/document.xml').decode()
doc = re.sub(r'<w:footerReference[^>]*/>', '', doc)
zout.writestr('word/document.xml', doc.encode('utf-8'))
for n, data in KEEP_AND_EDIT.items():
    zout.writestr(n, data.encode('utf-8'))
zout.close()
zin.close()

# validate
from docx import Document
d = Document(TMP)
full = '\n'.join(p.text for p in d.paragraphs) + '\n' + '\n'.join(c.text for t in d.tables for r in t.rows for c in r.cells)
print('paragraphs', len(d.paragraphs), 'tables', len(d.tables))
miss=[c for c in ['NOT CARRIED','CARRIED','#47','#48','Case closed','zero arrays can be asked','Tresbay Community Center withdrew','Arvexa PV-750','Selvix SV-720','OG-17','witness test','ENG-PRC-014'] if c not in full]
print('MISSING', miss)
import base64
b=open(TMP,'rb').read()
print('SIZE', os.path.getsize(TMP), 'B64LEN', len(base64.b64encode(b)))
shutil.move(TMP, SRC)
print('REPLACED', SRC, os.path.getsize(SRC))
