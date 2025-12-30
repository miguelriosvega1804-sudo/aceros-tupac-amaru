from flask import Flask, jsonify, send_from_directory
import pandas as pd
import os
import time

app = Flask(__name__)
EXCEL_FILE = "productos.xlsx"

_cache = {"mtime": None, "data": None}

def limpiar(x):
    if pd.isna(x):
        return ""
    return str(x).strip()

def load_df_cached():
    mtime = os.path.getmtime(EXCEL_FILE)
    if _cache["data"] is None or _cache["mtime"] != mtime:
        # Lee SOLO las columnas necesarias (más rápido)
        df = pd.read_excel(
            EXCEL_FILE,
            engine="openpyxl",
            usecols=["CODIGO", "PRODUCTO", "CATEGORÍA", "UNIDAD", "PRECIO", "STOCK"]
        )
        _cache["data"] = df
        _cache["mtime"] = mtime
    return _cache["data"]

@app.get("/productos.json")
def productos_json():
    t0 = time.time()
    df = load_df_cached()

    data = []
    for _, r in df.iterrows():
        data.append({
            "codigo": limpiar(r["CODIGO"]),
            "nombre": limpiar(r["PRODUCTO"]),
            "familia": limpiar(r["CATEGORÍA"]),
            "unidad": limpiar(r["UNIDAD"]),
            "precio": float(r["PRECIO"]) if not pd.isna(r["PRECIO"]) else 0,
            "stock": float(r["STOCK"]) if not pd.isna(r["STOCK"]) else None
        })

    dt = time.time() - t0
    print(f"/productos.json generado en {dt:.2f}s")
    return jsonify(data)

@app.get("/")
def home():
    return send_from_directory(".", "index.html")

@app.get("/<path:path>")
def static_files(path):
    return send_from_directory(".", path)

if __name__ == "__main__":
    # debug True puede meter overhead; déjalo False para velocidad real
    app.run(host="0.0.0.0", port=8000, debug=False)
