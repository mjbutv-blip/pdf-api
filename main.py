{\rtf1\ansi\ansicpg1252\cocoartf2759
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 from fastapi import FastAPI\
from pydantic import BaseModel\
import fitz  # PyMuPDF\
import requests\
import json\
import os\
import uuid\
\
app = FastAPI()\
\
# \uc0\u23450 \u20041 \u25509 \u25910 \u30340 \u25968 \u25454 \u26684 \u24335 \
class PDFRequest(BaseModel):\
    pdf_url: str\
    translation_dict: dict\
\
@app.post("/translate_pdf")\
def translate_pdf(req: PDFRequest):\
    try:\
        # 1. \uc0\u19979 \u36733 \u21407 \u22987  PDF\
        pdf_resp = requests.get(req.pdf_url)\
        input_filename = f"input_\{uuid.uuid4().hex\}.pdf"\
        output_filename = f"output_\{uuid.uuid4().hex\}.pdf"\
        \
        with open(input_filename, 'wb') as f:\
            f.write(pdf_resp.content)\
            \
        # 2. \uc0\u25171 \u24320  PDF \u36827 \u34892 \u26367 \u25442 \
        doc = fitz.open(input_filename)\
        \
        # \uc0\u21152 \u36733 \u20013 \u25991 \u23383 \u20307  (\u24517 \u39035 \u30830 \u20445 \u25991 \u20214 \u22841 \u37324 \u26377  font.ttf)\
        font_path = "font.ttf" \
        \
        for page in doc:\
            # \uc0\u27880 \u20876 \u20013 \u25991 \u23383 \u20307 \
            page.insert_font(fontname="cjk", fontfile=font_path)\
            \
            for eng_text, chn_text in req.translation_dict.items():\
                # \uc0\u23547 \u25214 \u33521 \u25991 \u22352 \u26631 \
                text_instances = page.search_for(eng_text)\
                for inst in text_instances:\
                    # \uc0\u28034 \u30333 \u36974 \u30422  (\u30011 \u19968 \u20010 \u30333 \u33394 \u30340 \u30697 \u24418 )\
                    page.draw_rect(inst, color=(1, 1, 1), fill=(1, 1, 1))\
                    # \uc0\u20889 \u20837 \u20013 \u25991  (\u31245 \u24494 \u35843 \u25972 Y\u36724 \u22522 \u32447 \u23545 \u40784 )\
                    page.insert_text((inst.x0, inst.y1 - 2), chn_text, fontsize=9, fontname="cjk", color=(0, 0, 0))\
                    \
        # 3. \uc0\u20445 \u23384 \u26032  PDF\
        doc.save(output_filename)\
        doc.close()\
        \
        # 4. \uc0\u19978 \u20256 \u21040 \u20813 \u36153 \u30340 \u20020 \u26102 \u25991 \u20214 \u26381 \u21153 \u22120  (tmpfiles.org\u65292 \u20445 \u30041 \u20960 \u22825 \u20379 \u19979 \u36733 )\
        with open(output_filename, "rb") as f:\
            upload_resp = requests.post("https://tmpfiles.org/api/v1/upload", files=\{"file": f\})\
            upload_data = upload_resp.json()\
            \
            # tmpfiles \uc0\u30340  api \u36820 \u22238 \u26684 \u24335 \u38656 \u35201 \u31245 \u24494 \u20462 \u25913 \u19968 \u19979 \u25165 \u33021 \u30452 \u38142 \u19979 \u36733 \
            raw_url = upload_data['data']['url']\
            direct_dl_url = raw_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")\
            \
        # 5. \uc0\u28165 \u29702 \u26381 \u21153 \u22120 \u19978 \u30340 \u20020 \u26102 \u25991 \u20214 \
        os.remove(input_filename)\
        os.remove(output_filename)\
        \
        return \{"status": "success", "new_pdf_url": direct_dl_url\}\
\
    except Exception as e:\
        return \{"status": "error", "message": str(e)\}}