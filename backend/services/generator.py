import os
from docxtpl import DocxTemplate, InlineImage
from docx.shared import Mm

def generar_informe(contexto, base_dir, out_filename="Informe_Final_Generado.docx"):
    # Buscar plantilla base en el directorio
    plantilla_path = os.path.join(base_dir, "plantilla_base.docx")
    if not os.path.exists(plantilla_path):
        raise FileNotFoundError(f"No se encontró 'plantilla_base.docx' en el ZIP subido.")
        
    tpl = DocxTemplate(plantilla_path)
    
    fotos_procesadas = []
    for pilote in contexto.get("pilotes", []):
        img_path = pilote.get("imagen_referencia")
        if img_path and os.path.exists(img_path):
            img_obj = InlineImage(tpl, img_path, width=Mm(100))
            fotos_procesadas.append({
                "pilote_id": pilote.get("id"),
                "imagen": img_obj
            })
    
    contexto["fotos_procesadas"] = fotos_procesadas
    
    todas_imagenes = contexto.get("imagenes", [])
    if len(todas_imagenes) >= 5:
        contexto["imagen_seccion"] = InlineImage(tpl, todas_imagenes[0], width=Mm(120))
        contexto["imagen_perfil"] = InlineImage(tpl, todas_imagenes[1], width=Mm(120))
        contexto["imagen_localizacion"] = InlineImage(tpl, todas_imagenes[2], width=Mm(120))
        contexto["imagen_superficie"] = InlineImage(tpl, todas_imagenes[3], width=Mm(100))
        contexto["imagen_ejecucion"] = InlineImage(tpl, todas_imagenes[4], width=Mm(100))
    else:
        contexto["imagen_seccion"] = ""
        contexto["imagen_perfil"] = ""
        contexto["imagen_localizacion"] = ""
        contexto["imagen_superficie"] = ""
        contexto["imagen_ejecucion"] = ""
    
    tpl.render(contexto)
    
    output_path = os.path.join(base_dir, out_filename)
    tpl.save(output_path)
    
    return output_path
