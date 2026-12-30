#! /usr/bin/env python3
# playing with making an exicutable PDF baised on this repo https://github.com/mwenge/ExecutablePDF/tree/master

OBJSTREAM_HEAD = """%PDF-1.5
1 0 obj <<
/Length {}
>>
stream
"""

OBJSTREAM_TAIL = """endstream
endobj
"""

# Body of a minimal valid pdf.
min_pdf = """1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj
3 0 obj<</Type/Page/MediaBox[0 0 3 3]>>Hello there I'm a PDF. endobj
xref
0 4
0000000000 65535 f
0000000010 00000 n
0000000053 00000 n
0000000102 00000 n
trailer<</Size 4/Root 1 0 R>>
startxref
149
%EOF"""

min_text = """1 0 obj
  << /Type /Catalog
     /Pages 2 0 R
  >>
endobj

2 0 obj
  << /Type /Pages
     /Kids [3 0 R]
     /Count 1
     /MediaBox [0 0 300 144]
  >>
endobj

3 0 obj
  <<  /Type /Page
      /Parent 2 0 R
      /Resources
       << /Font
           << /F1
               << /Type /Font
                  /Subtype /Type1
                  /BaseFont /Times-Roman
               >>
           >>
       >>
      /Contents 4 0 R
  >>
endobj

4 0 obj
  << /Length 55 >>
stream
  BT
    /F1 18 Tf
    0 0 Td
    (I'm a little PDF file!) Tj
  ET
endstream
endobj

xref
0 5
0000000000 65535 f
0000000018 00000 n
0000000077 00000 n
0000000178 00000 n
0000000457 00000 n
trailer
  <<  /Root 1 0 R
      /Size 5
  >>
startxref
565
%%EOF"""

import os

hfile = open("hello", 'rb') #opens c binary that has been compiled with CosmopolitanLibc for portabliliy
outfile = open("hello.pdf", 'wb') #opens output PDF

hfile.seek(0, 0) #i think this sets an exact position in the file that is being read?
outfile.write(hfile.read(0x40)) #0x40 is 64 in binary, so i assume this is writing the first 64 bits of hfile into outfile

# Get the length of the length string (this comment came with the code)
stub_size = os.stat("hello").st_size - 0x40 #this gets the size of the hello file minus 0x40 (64) bytes
header_len = len(OBJSTREAM_HEAD) + (len(str(stub_size)) - 2) #i have no idea what this is for
stream_len = stub_size - header_len #or what this is for
outfile.write(OBJSTREAM_HEAD.format(stream_len).encode('utf−8')) #this writes the const to the file as utf-8, but i have no idea what the .format is doing
hfile.seek(0x40+header_len, 0) #i do not know what this does, i assume .seek is moveing the position in hfile? more googel needed
outfile.write(hfile.read()) #reading from hfile again, i am unsure why, does this read from a new location? but just read should read the while file no?
outfile.write(OBJSTREAM_TAIL.encode('utf−8'))#writes the end of the obj
#i assume what this code above is doing is creating a fake PDF object with the c binary inside of it, i need to read the paged out artical linked in the github
outfile.write(min_text.encode('utf-8')) #then it writes the entire body of the PDF to the file

outfile.flush()
outfile.close()
