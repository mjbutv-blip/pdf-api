from fastapi import FastAPI
from pydantic import BaseModel
import fitz  # PyMuPDF
import requests
import json
import os
import uuid

app = FastAPI()

# 定义接收的数据格式
class PDFRequest(BaseModel):
    pdf_url: str
    translation_dict: dict

@app.post("/translate_pdf")
def translate_pdf(req: PDFRequest):
    try:
        # 1. 下载原始 PDF
        pdf_resp = requests.get(req.pdf_url)
        input_filename = f"input_{uuid.uuid4().hex}.pdf"
        output_filename = f"output_{uuid.uuid4().hex}.pdf"
        
        with open(input_filename, 'wb') as f:
            f.write(pdf_resp.content)
            
        # 2. 打开 PDF 进行替换
        doc = fitz.open(input_filename)
        
        # 加载中文字体 (必须确保文件夹里有 font.ttf)
        font_path = "font.ttf" 
        
        for page in doc:
            # 注册中文字体
            page.insert_font(fontname="cjk", fontfile=font_path)
            
            for eng_text, chn_text in req.translation_dict.items():
                # 寻找英文坐标
                text_instances = page.search_for(eng_text)
                for inst in text_instances:
                    # 涂白遮盖 (画一个白色的矩形)
                    page.draw_rect(inst, color=(1, 1, 1), fill=(1, 1, 1))
                    # 写入中文 (稍微调整Y轴基线对齐)
                    page.insert_text((inst.x0, inst.y1 - 2), chn_text, fontsize=9, fontname="cjk", color=(0, 0, 0))
                    
        # 3. 保存新 PDF
        doc.save(output_filename)
        doc.close()
        
        # 4. 上传到免费的临时文件服务器 (tmpfiles.org，保留几天供下载)
        with open(output_filename, "rb") as f:
            upload_resp = requests.post("https://tmpfiles.org/api/v1/upload", files={"file": f})
            upload_data = upload_resp.json()
            
            # tmpfiles 的 api 返回格式需要稍微修改一下才能直链下载
            raw_url = upload_data['data']['url']
            direct_dl_url = raw_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")
            
        # 5. 清理服务器上的临时文件
        os.remove(input_filename)
        os.remove(output_filename)
        
        return {"status": "success", "new_pdf_url": direct_dl_url}

    except Exception as e:
        return {"status": "error", "message": str(e)}
