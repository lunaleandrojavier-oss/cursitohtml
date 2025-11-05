from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import math
import json
import os

app = FastAPI()

# ---- Permitir conexión desde el navegador ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Archivos JSON ----
USERS_FILE = "usuarios.json"
SERVICES_FILE = "servicios.json"

# ---- Modelos ----
class User(BaseModel):
    username: str
    password: str
    role: str

class LoginData(BaseModel):
    username: str
    password: str

class Service(BaseModel):
    name: str
    category: str
    lat: float
    lon: float
    owner: str

# ---- Funciones de almacenamiento ----
def load_data(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_data(file_path, data):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ---- Cargar datos al iniciar ----
users = load_data(USERS_FILE)
services = load_data(SERVICES_FILE)

# ---- Función para calcular distancia ----
def calcular_distancia(lat1, lon1, lat2, lon2):
    R = 6371  # radio Tierra en km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# ---- Rutas ----
@app.get("/", response_class=HTMLResponse)
def home():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/register")
def register(user: User):
    for u in users:
        if u["username"] == user.username:
            raise HTTPException(status_code=400, detail="Usuario ya existe")
    users.append(user.dict())
    save_data(USERS_FILE, users)
    return {"message": "Usuario registrado correctamente"}

@app.post("/login")
def login(data: LoginData):
    for u in users:
        if u["username"] == data.username and u["password"] == data.password:
            return {"message": "Login exitoso"}
    raise HTTPException(status_code=401, detail="Credenciales inválidas")

@app.post("/add_service")
def add_service(service: Service):
    services.append(service.dict())
    save_data(SERVICES_FILE, services)
    return {"message": "Servicio agregado"}

@app.get("/services_nearby")
def services_nearby(lat: float, lon: float):
    cercanos = []
    for s in services:
        distancia = calcular_distancia(lat, lon, s["lat"], s["lon"])
        if distancia <= 10:
            s["distancia"] = round(distancia, 2)
            cercanos.append(s)
    return cercanos
