import pandas as pd
import os
import json

def clean_key(k):
    if not isinstance(k, str): return k
    k = k.replace('', 'U').replace('', 'O').replace('', 'I').replace('', 'A').replace('', 'E')
    return k

def parse_date(d):
    if isinstance(d, pd.Timestamp):
        return d.strftime('%Y-%m-%d')
    return str(d)

def is_number(val):
    try:
        float(val)
        return not pd.isna(val)
    except (ValueError, TypeError):
        return False

def parse_data(base_dir):
    tablas_dir = os.path.join(base_dir, "tablas")
    imagenes_dir = os.path.join(base_dir, "imagenes")
    
    contexto = {
        "cliente": "",
        "proyecto": "",
        "orden_trabajo": "",
        "ensayo": "",
        "contacto": "",
        "analisis_geotecnico": "",
        "tipos_pilotes_count": 0,
        "tipos_pilotes_desc": [],
        "pilotes": [],
        "imagenes": []
    }
    
    if not os.path.exists(tablas_dir):
        raise FileNotFoundError(f"No se encontró la carpeta 'tablas' en el ZIP subido ({tablas_dir})")

    # 1. Extraer metadata general
    try:
        df_ot = pd.read_excel(os.path.join(tablas_dir, "OT.xlsx"), sheet_name="OT")
        if not df_ot.empty:
            row = df_ot.iloc[0]
            contexto["orden_trabajo"] = str(row.get("OT", ""))
            contexto["cliente"] = str(row.get("CLIENTE", ""))
            contexto["proyecto"] = str(row.get("PROYECTO", ""))
            contexto["ensayo"] = str(row.get("ENSAYO", ""))
    except Exception as e:
        print(f"Error leyendo OT.xlsx: {e}")

    try:
        df_anexo = pd.read_excel(os.path.join(tablas_dir, "6 Anexo 1 PIT.xlsx"), header=None)
        for i, row in df_anexo.iterrows():
            for j, val in enumerate(row):
                if str(val).upper().strip() == "CONTACTO:":
                    if j + 1 < len(row):
                        contexto["contacto"] = str(row.iloc[j+1])
                        break
    except Exception as e:
        print(f"Error leyendo Anexo 1: {e}")

    # 2. Registro Primario
    pilotes_dict = {}
    try:
        df_rp = pd.read_excel(os.path.join(tablas_dir, "1 Registro primario PIT.xlsx"), header=None)
        
        for i in range(10):
            for j in range(len(df_rp.columns)):
                val = str(df_rp.iloc[i, j]).upper().strip()
                if "GEOT" in val and "NICO" in val:
                    if j + 1 < len(df_rp.columns):
                        contexto["analisis_geotecnico"] = str(df_rp.iloc[i, j+1])
                        break
                        
        start_row = 10
        for i in range(15):
            val = str(df_rp.iloc[i, 0]).upper().strip()
            if "N" in val and "MERO" in val:
                start_row = i + 2
                break
                
        for i in range(start_row, len(df_rp)):
            num = df_rp.iloc[i, 0]
            if not is_number(num): continue
            num = str(int(float(num)))
            
            pilotes_dict[num] = {
                "id": num,
                "nombre": str(df_rp.iloc[i, 1]) if not pd.isna(df_rp.iloc[i, 1]) else "",
                "localizacion": str(df_rp.iloc[i, 2]) if not pd.isna(df_rp.iloc[i, 2]) else "",
                "diametro_teorico_m": float(df_rp.iloc[i, 3]) if is_number(df_rp.iloc[i, 3]) else 0.0,
                "longitud_teorica_m": float(df_rp.iloc[i, 4]) if is_number(df_rp.iloc[i, 4]) else 0.0,
                "sistema_perforacion": str(df_rp.iloc[i, 5]).strip() if not pd.isna(df_rp.iloc[i, 5]) else "",
                "metodo_descabece": str(df_rp.iloc[i, 6]).strip() if not pd.isna(df_rp.iloc[i, 6]) else "",
                "tipo_concreto": str(df_rp.iloc[i, 9]).strip() if not pd.isna(df_rp.iloc[i, 9]) else "",
                "resistencia_nominal_mpa": float(df_rp.iloc[i, 10]) if is_number(df_rp.iloc[i, 10]) else 0.0
            }
    except Exception as e:
        print(f"Error leyendo Registro Primario: {e}")

    # Tabla 1
    try:
        df_t1 = pd.read_excel(os.path.join(tablas_dir, "3 Tabla 1 PIT.xlsx"))
        df_t1.columns = [clean_key(c) for c in df_t1.columns]
        for _, row in df_t1.iterrows():
            num = row.iloc[0]
            if not is_number(num): continue
            num = str(int(float(num)))
            
            if num not in pilotes_dict:
                pilotes_dict[num] = {"id": num}
                
            pilotes_dict[num].update({
                "localizacion": str(row.iloc[1]) if len(row)>1 else "",
                "fecha_prueba": parse_date(row.iloc[2]) if len(row)>2 else "",
                "edad_dias": str(row.iloc[3]) if len(row)>3 else ""
            })
    except Exception as e:
        print(f"Error leyendo Tabla 1: {e}")

    # Tabla 2
    try:
        df_t2 = pd.read_excel(os.path.join(tablas_dir, "4 Tabla 2 PIT.xlsx"))
        df_t2.columns = [clean_key(c) for c in df_t2.columns]
        for _, row in df_t2.iterrows():
            num = row.iloc[0]
            if not is_number(num): continue
            num = str(int(float(num)))
            if num not in pilotes_dict: pilotes_dict[num] = {"id": num}
            pilotes_dict[num]["fecha_fundicion"] = parse_date(row.iloc[1]) if len(row)>1 else ""
            pilotes_dict[num]["resistencia_concreto_mpa"] = float(row.iloc[3]) if len(row)>3 and is_number(row.iloc[3]) else 0.0
    except Exception as e:
        print(f"Error leyendo Tabla 2: {e}")

    # Tabla 3
    try:
        df_t3 = pd.read_excel(os.path.join(tablas_dir, "5 Tabla 3 PIT.xlsx"))
        df_t3.columns = [clean_key(c) for c in df_t3.columns]
        for _, row in df_t3.iterrows():
            num = row.iloc[0]
            if not is_number(num): continue
            num = str(int(float(num)))
            if num not in pilotes_dict: pilotes_dict[num] = {"id": num}
            pilotes_dict[num]["longitud_estimada_m"] = float(row.iloc[2]) if len(row)>2 and is_number(row.iloc[2]) else 0.0
    except Exception as e:
        print(f"Error leyendo Tabla 3: {e}")

    # Chequeo 1
    try:
        df_ch1 = pd.read_excel(os.path.join(tablas_dir, "2 Chequeo 1 PIT.xlsx"))
        pilote_idx = 1
        for i, row in df_ch1.iterrows():
            res = row.iloc[0]
            if not is_number(res): continue
            
            num = str(pilote_idx)
            if num not in pilotes_dict: pilotes_dict[num] = {"id": num}
            pilotes_dict[num]["resistencia_corregida_mpa"] = float(res)
            pilotes_dict[num]["esbeltez_obtenida"] = float(row.iloc[1]) if len(row)>1 and is_number(row.iloc[1]) else 0.0
            pilote_idx += 1
    except Exception as e:
        print(f"Error leyendo Chequeo 1: {e}")

    # Lógica condicional de tipos de pilote
    tipos_geometria = {}
    for p in pilotes_dict.values():
        geo_key = (p.get("diametro_teorico_m", 0), p.get("longitud_teorica_m", 0))
        if geo_key not in tipos_geometria:
            tipos_geometria[geo_key] = 0
        tipos_geometria[geo_key] += 1
        
    contexto["tipos_pilotes_count"] = len(tipos_geometria)
    contexto["tipos_pilotes_desc"] = [{"diametro": k[0], "longitud": k[1], "cantidad": v} for k, v in tipos_geometria.items()]

    contexto["pilotes"] = list(pilotes_dict.values())

    # 3. Imágenes
    try:
        if os.path.exists(imagenes_dir):
            for f in sorted(os.listdir(imagenes_dir)):
                if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                    abs_path = os.path.abspath(os.path.join(imagenes_dir, f))
                    contexto["imagenes"].append(abs_path)
    except Exception as e:
        print(f"Error listando imágenes: {e}")
        
    for p in contexto["pilotes"]:
        img_name = f"imagen_{p['id']}.png"
        img_path = os.path.abspath(os.path.join(imagenes_dir, img_name))
        if os.path.exists(img_path):
            p["imagen_referencia"] = img_path

    return contexto
