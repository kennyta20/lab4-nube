from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="API Distribuida - Laboratorio IV (Nube)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Tarea(BaseModel):
    id: Optional[int] = None
    titulo: str
    descripcion: str
    completada: bool = False


tareas: List[Tarea] = []


@app.get("/tareas")
def listar_tareas():
    return tareas


@app.get("/tareas/{tarea_id}")
def obtener_tarea(tarea_id: int):
    for tarea in tareas:
        if tarea.id == tarea_id:
            return tarea
    raise HTTPException(status_code=404, detail="Tarea no encontrada")


@app.post("/tareas")
def crear_tarea(tarea: Tarea):
    tarea.id = len(tareas) + 1
    tareas.append(tarea)
    return {"mensaje": "Tarea creada exitosamente", "tarea": tarea}


@app.put("/tareas/{tarea_id}")
def actualizar_tarea(tarea_id: int, tarea_actualizada: Tarea):
    for i, tarea in enumerate(tareas):
        if tarea.id == tarea_id:
            tarea_actualizada.id = tarea_id
            tareas[i] = tarea_actualizada
            return {"mensaje": "Tarea actualizada", "tarea": tarea_actualizada}
    raise HTTPException(status_code=404, detail="Tarea no encontrada")


@app.delete("/tareas/{tarea_id}")
def eliminar_tarea(tarea_id: int):
    for i, tarea in enumerate(tareas):
        if tarea.id == tarea_id:
            del tareas[i]
            return {"mensaje": "Tarea eliminada exitosamente"}
    raise HTTPException(status_code=404, detail="Tarea no encontrada")


HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Gestión de Tareas - Nube</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 700px; margin: 40px auto; padding: 0 20px; }
        h1 { color: #1a5276; }
        input { padding: 8px; margin: 4px 0; width: 100%; box-sizing: border-box; }
        button { padding: 10px 16px; margin: 6px 4px 6px 0; cursor: pointer; border: none;
                 border-radius: 4px; background: #1a5276; color: white; }
        button:hover { background: #154360; }
        .tarea { border: 1px solid #ddd; border-radius: 6px; padding: 10px; margin: 8px 0; }
        .completada { text-decoration: line-through; color: gray; }
        pre { background: #f4f4f4; padding: 10px; border-radius: 6px; overflow-x: auto; }
    </style>
</head>
<body>
    <h1>Gestión de Tareas (en la Nube)</h1>
    <input id="titulo" placeholder="Título">
    <input id="descripcion" placeholder="Descripción">
    <button onclick="crearTarea()">Crear Tarea</button>
    <button onclick="cargarTareas()">Cargar Tareas</button>
    <div id="lista"></div>
    <h3>Respuesta JSON:</h3>
    <div id="resultado"></div>
    <script>
        const API_URL = "/tareas";
        async function crearTarea() {
            const titulo = document.getElementById("titulo").value;
            const descripcion = document.getElementById("descripcion").value;
            if (!titulo) { alert("El título es obligatorio"); return; }
            const res = await fetch(API_URL, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ titulo, descripcion, completada: false })
            });
            mostrarResultado(await res.json());
            document.getElementById("titulo").value = "";
            document.getElementById("descripcion").value = "";
            cargarTareas();
        }
        async function cargarTareas() {
            const res = await fetch(API_URL);
            const data = await res.json();
            const lista = document.getElementById("lista");
            lista.innerHTML = "<h3>Tareas:</h3>";
            data.forEach(t => {
                lista.innerHTML += `
                    <div class="tarea ${t.completada ? 'completada' : ''}">
                        <b>#${t.id} - ${t.titulo}</b><br>${t.descripcion}<br>
                        <button onclick="completarTarea(${t.id}, '${t.titulo}', '${t.descripcion}', ${!t.completada})">
                            ${t.completada ? 'Marcar pendiente' : 'Marcar completada'}</button>
                        <button onclick="eliminarTarea(${t.id})">Eliminar</button>
                    </div>`;
            });
            mostrarResultado(data);
        }
        async function completarTarea(id, titulo, descripcion, completada) {
            const res = await fetch(`${API_URL}/${id}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ titulo, descripcion, completada })
            });
            mostrarResultado(await res.json());
            cargarTareas();
        }
        async function eliminarTarea(id) {
            const res = await fetch(`${API_URL}/${id}`, { method: "DELETE" });
            mostrarResultado(await res.json());
            cargarTareas();
        }
        function mostrarResultado(data) {
            document.getElementById("resultado").innerHTML =
                "<pre>" + JSON.stringify(data, null, 2) + "</pre>";
        }
    </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML
