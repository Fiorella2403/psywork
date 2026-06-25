# 🧠 PsyWork — Bienestar Psicológico Organizacional

Aplicación web construida con Python + Streamlit.

---

## ⚙️ Instalación (una sola vez)

### 1. Instala Python
Descarga desde: https://www.python.org/downloads/
(Marca la casilla "Add Python to PATH" al instalar)

### 2. Instala las dependencias
Abre una terminal (cmd o PowerShell) en la carpeta del proyecto y ejecuta:

```bash
pip install -r requirements.txt
```

---

## ▶️ Cómo ejecutar la app

```bash
streamlit run app.py
```

Luego abre tu navegador en: **http://localhost:8501**

---

## 👥 Usuarios de demostración

| Usuario | Contraseña | Rol        | Área          |
|---------|------------|------------|---------------|
| ana     | 1234       | Colaborador | Ventas       |
| carlos  | 1234       | Colaborador | Tecnología   |
| lucia   | 1234       | Colaborador | Marketing    |
| pedro   | 1234       | Colaborador | Operaciones  |
| rrhh    | admin      | RR.HH.     | —            |

---

## 📱 Funciones incluidas

### Vista Colaborador
- ✅ Check-in emocional diario (emoji + escala Likert + nota opcional)
- ✅ Semáforo personal 🟢🟡🔴 con alerta por alto estrés
- ✅ Kit antiestrés personalizado según tu estado
- ✅ Historial de los últimos 14 días con gráfico de tendencia

### Vista RR.HH.
- ✅ Termómetro organizacional (métricas generales anónimas)
- ✅ Estrés y motivación por área (gráficos de barras)
- ✅ Tendencia mensual de bienestar
- ✅ Mapa de energía organizacional (ecosistema digital 🌳🌿🥀)
- ✅ Análisis detallado por área

---

## 🗄️ Base de datos
La app usa **SQLite** (un archivo `psywork.db` que se crea automáticamente).
No necesitas instalar ningún servidor de base de datos.

---

## 🚀 Próximas funciones (para futuras versiones)
- Chat con psicólogo on-demand
- Notificaciones y recordatorios
- Módulo de citas y agenda
- Exportar reportes en PDF
- Autenticación con correo corporativo
