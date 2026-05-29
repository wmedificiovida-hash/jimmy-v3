from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import shutil
import zipfile
import os
import tempfile

from services.parser import parse_data
from services.generator import generar_informe

app = FastAPI(title="Motor Inteligente PIT v3")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Montar los archivos estáticos del frontend en la ruta /
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
app.mount("/app", StaticFiles(directory=frontend_path, html=True), name="frontend")


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/generate")
async def generate_report(file: UploadFile = File(...)):
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="El archivo debe ser un .zip")
        
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, file.filename)
    
    try:
        # 1. Guardar y extraer ZIP
        with open(zip_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
            
        # Detectar si el zip tiene una subcarpeta (ej. 'datos/')
        base_dir = temp_dir
        extracted_items = os.listdir(temp_dir)
        if len(extracted_items) == 2 and file.filename in extracted_items:
            # Hay una subcarpeta extra
            pass # Simplificación: se asume que tablas/ imágenes/ y plantilla_base.docx están en root del zip
            
        # Si el usuario comprimió la carpeta madre en vez del contenido
        subdirs = [d for d in extracted_items if os.path.isdir(os.path.join(temp_dir, d))]
        if "tablas" not in subdirs and len(subdirs) > 0:
            # Intentar usar el primer subdir como base
            base_dir = os.path.join(temp_dir, subdirs[0])
            
        # 2. Parsear Data
        context = parse_data(base_dir)
        
        # 3. Generar DOCX
        output_path = generar_informe(context, base_dir)
        
        # 4. Retornar el archivo generado
        # Usamos background tasks en un caso real para borrar, pero FileResponse lo mantendrá vivo.
        return FileResponse(
            path=output_path,
            filename="Informe_Final_PIT.docx",
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
