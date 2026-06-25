import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, date
import plotly.express as px
import plotly.graph_objects as go
import random

# ─── CONFIG ───────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PsyWork",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── DATABASE ─────────────────────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect("psywork.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT,
            area TEXT,
            fecha TEXT,
            hora TEXT,
            estado_emoji TEXT,
            nivel_estres INTEGER,
            motivacion INTEGER,
            nota TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE,
            password TEXT,
            rol TEXT,
            area TEXT
        )
    """)
    # Demo users
    try:
        c.execute("INSERT INTO usuarios VALUES (NULL,'ana','1234','colaborador','Ventas')")
        c.execute("INSERT INTO usuarios VALUES (NULL,'carlos','1234','colaborador','Tecnología')")
        c.execute("INSERT INTO usuarios VALUES (NULL,'lucia','1234','colaborador','Marketing')")
        c.execute("INSERT INTO usuarios VALUES (NULL,'pedro','1234','colaborador','Operaciones')")
        c.execute("INSERT INTO usuarios VALUES (NULL,'rrhh','admin','rrhh','Recursos Humanos')")
        # Demo check-ins
        areas = ['Ventas','Tecnología','Marketing','Operaciones']
        emojis = ['😊','😐','😟','😴','😤']
        users = ['ana','carlos','lucia','pedro']
        for i in range(30):
            d = f"2025-0{random.randint(1,6)}-{random.randint(1,28):02d}"
            c.execute("INSERT INTO checkins VALUES (NULL,?,?,?,?,?,?,?,?)", (
                random.choice(users),
                random.choice(areas),
                d, "09:00",
                random.choice(emojis),
                random.randint(1,10),
                random.randint(1,10),
                ""
            ))
    except:
        pass
    conn.commit()
    conn.close()

def login(usuario, password):
    conn = sqlite3.connect("psywork.db")
    c = conn.cursor()
    c.execute("SELECT rol, area FROM usuarios WHERE usuario=? AND password=?", (usuario, password))
    row = c.fetchone()
    conn.close()
    return row

def guardar_checkin(usuario, area, emoji, estres, motivacion, nota):
    conn = sqlite3.connect("psywork.db")
    c = conn.cursor()
    hoy = date.today().isoformat()
    hora = datetime.now().strftime("%H:%M")
    c.execute("INSERT INTO checkins VALUES (NULL,?,?,?,?,?,?,?,?)",
              (usuario, area, hoy, hora, emoji, estres, motivacion, nota))
    conn.commit()
    conn.close()

def get_historial(usuario):
    conn = sqlite3.connect("psywork.db")
    df = pd.read_sql("SELECT * FROM checkins WHERE usuario=? ORDER BY fecha DESC, hora DESC LIMIT 14",
                     conn, params=(usuario,))
    conn.close()
    return df

def get_datos_org():
    conn = sqlite3.connect("psywork.db")
    df = pd.read_sql("SELECT * FROM checkins", conn)
    conn.close()
    return df

# ─── SEMÁFORO ─────────────────────────────────────────────────────────────────
def calcular_semaforo(estres, motivacion):
    score = (motivacion - estres) / 2 + 5
    if score >= 6:
        return "🟢", "Bienestar adecuado", "#22c55e"
    elif score >= 3:
        return "🟡", "Atención preventiva", "#f59e0b"
    else:
        return "🔴", "Riesgo elevado", "#ef4444"

# ─── KIT ANTIESTRÉS ───────────────────────────────────────────────────────────
KITS = {
    "respiracion": {
        "titulo": "🌬️ Respiración 4-7-8",
        "desc": "Inhala 4 seg · Retén 7 seg · Exhala 8 seg. Repite 3 veces.",
        "duracion": "3 min"
    },
    "mindfulness": {
        "titulo": "🧘 Escaneo corporal",
        "desc": "Cierra los ojos. Lleva tu atención de los pies a la cabeza, nota las sensaciones sin juzgar.",
        "duracion": "5 min"
    },
    "pausa": {
        "titulo": "👀 Regla 20-20-20",
        "desc": "Cada 20 min, mira a 20 pies (6 m) de distancia durante 20 segundos. Descansa tu vista.",
        "duracion": "20 seg"
    },
    "estiramiento": {
        "titulo": "🤸 Micro estiramiento",
        "desc": "Gira el cuello suavemente, estira los brazos arriba, haz círculos con los hombros.",
        "duracion": "2 min"
    },
    "reencuadre": {
        "titulo": "💭 Reencuadre cognitivo",
        "desc": "Escribe 3 cosas que salieron bien hoy, por pequeñas que sean.",
        "duracion": "5 min"
    },
}

def recomendar_kit(estres, motivacion):
    if estres >= 7:
        return ["respiracion", "reencuadre"]
    elif motivacion <= 4:
        return ["mindfulness", "pausa"]
    else:
        return ["pausa", "estiramiento"]

# ─── INIT ─────────────────────────────────────────────────────────────────────
init_db()

# ─── SESSION ──────────────────────────────────────────────────────────────────
if "logueado" not in st.session_state:
    st.session_state.logueado = False
    st.session_state.usuario = ""
    st.session_state.rol = ""
    st.session_state.area = ""
if "checkin_hecho" not in st.session_state:
    st.session_state.checkin_hecho = False

# ─── LOGIN ────────────────────────────────────────────────────────────────────
if not st.session_state.logueado:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("## 🧠 PsyWork")
        st.markdown("*Bienestar psicológico organizacional*")
        st.divider()
        usuario = st.text_input("Usuario")
        password = st.text_input("Contraseña", type="password")
        if st.button("Ingresar", use_container_width=True, type="primary"):
            resultado = login(usuario, password)
            if resultado:
                st.session_state.logueado = True
                st.session_state.usuario = usuario
                st.session_state.rol = resultado[0]
                st.session_state.area = resultado[1]
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")
        st.caption("**Usuarios demo:** ana / carlos / lucia / pedro · contraseña: `1234`")
        st.caption("**RR.HH.:** rrhh · contraseña: `admin`")
    st.stop()

# ─── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"### 🧠 PsyWork")
    st.caption(f"👤 {st.session_state.usuario.capitalize()} · {st.session_state.area}")
    st.divider()
    if st.session_state.rol == "colaborador":
        pagina = st.radio("Navegación", ["Check-in emocional", "Mi bienestar", "Kit antiestrés", "Mi historial"])
    else:
        pagina = st.radio("Navegación", ["Termómetro organizacional", "Mapa de energía", "Datos por área"])
    st.divider()
    if st.button("Cerrar sesión"):
        st.session_state.logueado = False
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# COLABORADOR
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.rol == "colaborador":

    # ── CHECK-IN ──────────────────────────────────────────────────────────────
    if pagina == "Check-in emocional":
        st.title("😊 Check-in emocional")
        st.caption(f"Hoy: {date.today().strftime('%A %d de %B de %Y')}")

        if st.session_state.checkin_hecho:
            st.success("✅ Ya completaste tu check-in de hoy. ¡Gracias!")
            st.info("Revisa tu **Semáforo personal** o tu **Kit antiestrés** en el menú lateral.")
        else:
            with st.form("form_checkin"):
                st.markdown("**¿Cómo te sientes hoy?**")
                col1, col2, col3, col4, col5 = st.columns(5)
                emojis = {"😊 Genial": "😊", "😐 Normal": "😐", "😟 Mal": "😟",
                          "😴 Agotado": "😴", "😤 Estresado": "😤"}
                emoji_sel = st.selectbox("Estado emocional", list(emojis.keys()))

                st.markdown("**Nivel de estrés** *(1 = sin estrés · 10 = estrés extremo)*")
                estres = st.slider("Estrés", 1, 10, 5, label_visibility="collapsed")

                st.markdown("**Nivel de motivación** *(1 = sin motivación · 10 = muy motivado)*")
                motivacion = st.slider("Motivación", 1, 10, 5, label_visibility="collapsed")

                nota = st.text_area("Nota opcional (solo la ves tú)", placeholder="¿Algo que quieras registrar?", max_chars=300)

                submitted = st.form_submit_button("Registrar mi estado 🚀", use_container_width=True, type="primary")
                if submitted:
                    guardar_checkin(
                        st.session_state.usuario,
                        st.session_state.area,
                        emojis[emoji_sel],
                        estres, motivacion, nota
                    )
                    st.session_state.checkin_hecho = True
                    st.session_state.ultimo_estres = estres
                    st.session_state.ultimo_motivacion = motivacion
                    st.rerun()

    # ── MI BIENESTAR ─────────────────────────────────────────────────────────
    elif pagina == "Mi bienestar":
        st.title("🚦 Mi semáforo personal")
        df = get_historial(st.session_state.usuario)
        if df.empty:
            st.info("Aún no tienes registros. Completa tu check-in diario.")
        else:
            ult = df.iloc[0]
            semaforo, label, color = calcular_semaforo(ult.nivel_estres, ult.motivacion)
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.markdown(f"<div style='text-align:center; padding:2rem; background:{color}20; border-radius:16px; border:2px solid {color}'>",
                            unsafe_allow_html=True)
                st.markdown(f"<div style='font-size:4rem; text-align:center'>{semaforo}</div>", unsafe_allow_html=True)
                st.markdown(f"<h3 style='text-align:center; color:{color}'>{label}</h3>", unsafe_allow_html=True)
                st.markdown(f"<p style='text-align:center; color:gray'>Último registro: {ult.fecha} · Estrés {ult.nivel_estres}/10 · Motivación {ult.motivacion}/10</p>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            if ult.nivel_estres >= 8:
                st.warning("⚠️ Hemos detectado niveles altos de estrés. ¿Te gustaría hablar con un psicólogo? Puedes solicitarlo a tu área de RR.HH.")

            if len(df) >= 3:
                st.subheader("Tendencia reciente")
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=df.fecha[::-1], y=df.nivel_estres[::-1],
                                         mode='lines+markers', name='Estrés',
                                         line=dict(color='#ef4444')))
                fig.add_trace(go.Scatter(x=df.fecha[::-1], y=df.motivacion[::-1],
                                         mode='lines+markers', name='Motivación',
                                         line=dict(color='#22c55e')))
                fig.update_layout(yaxis=dict(range=[0, 10]), height=280,
                                  margin=dict(t=10, b=10), legend=dict(orientation="h"))
                st.plotly_chart(fig, use_container_width=True)

    # ── KIT ANTIESTRÉS ────────────────────────────────────────────────────────
    elif pagina == "Kit antiestrés":
        st.title("🎒 Kit antiestrés personalizado")
        df = get_historial(st.session_state.usuario)
        if df.empty:
            estres, motivacion = 5, 5
        else:
            estres = int(df.iloc[0].nivel_estres)
            motivacion = int(df.iloc[0].motivacion)

        st.caption(f"Basado en tu último registro · Estrés: {estres}/10 · Motivación: {motivacion}/10")
        recomendados = recomendar_kit(estres, motivacion)

        st.subheader("Recomendados para ti")
        for key in recomendados:
            k = KITS[key]
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**{k['titulo']}**")
                    st.write(k["desc"])
                with col2:
                    st.metric("Duración", k["duracion"])

        st.divider()
        st.subheader("Todos los recursos")
        for key, k in KITS.items():
            if key not in recomendados:
                with st.expander(k["titulo"]):
                    st.write(k["desc"])
                    st.caption(f"⏱ {k['duracion']}")

    # ── HISTORIAL ─────────────────────────────────────────────────────────────
    elif pagina == "Mi historial":
        st.title("📅 Mi historial")
        df = get_historial(st.session_state.usuario)
        if df.empty:
            st.info("Aún no tienes registros.")
        else:
            df_show = df[["fecha", "hora", "estado_emoji", "nivel_estres", "motivacion"]].copy()
            df_show.columns = ["Fecha", "Hora", "Estado", "Estrés (1-10)", "Motivación (1-10)"]
            st.dataframe(df_show, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════════════════════
# RECURSOS HUMANOS
# ══════════════════════════════════════════════════════════════════════════════
else:
    df = get_datos_org()

    if pagina == "Termómetro organizacional":
        st.title("🌡️ Termómetro organizacional")
        st.caption("Todos los datos son anónimos y agregados.")

        if df.empty:
            st.info("Aún no hay datos.")
        else:
            avg_estres = df.nivel_estres.mean()
            avg_motiv = df.motivacion.mean()
            total = len(df)
            riesgo = len(df[df.nivel_estres >= 7])

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Check-ins totales", total)
            col2.metric("Estrés promedio", f"{avg_estres:.1f}/10",
                        delta=f"{'↑' if avg_estres > 5 else '↓'} vs neutral",
                        delta_color="inverse")
            col3.metric("Motivación promedio", f"{avg_motiv:.1f}/10")
            col4.metric("En riesgo elevado", riesgo,
                        delta=f"{riesgo/total*100:.0f}% del total",
                        delta_color="inverse")

            st.divider()
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Estrés por área")
                by_area = df.groupby("area")["nivel_estres"].mean().reset_index()
                by_area.columns = ["Área", "Estrés promedio"]
                fig = px.bar(by_area, x="Área", y="Estrés promedio",
                             color="Estrés promedio",
                             color_continuous_scale=["#22c55e", "#f59e0b", "#ef4444"],
                             range_color=[1, 10])
                fig.update_layout(height=300, margin=dict(t=10))
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.subheader("Motivación por área")
                by_mot = df.groupby("area")["motivacion"].mean().reset_index()
                by_mot.columns = ["Área", "Motivación promedio"]
                fig2 = px.bar(by_mot, x="Área", y="Motivación promedio",
                              color="Motivación promedio",
                              color_continuous_scale=["#ef4444", "#f59e0b", "#22c55e"],
                              range_color=[1, 10])
                fig2.update_layout(height=300, margin=dict(t=10))
                st.plotly_chart(fig2, use_container_width=True)

            st.subheader("Tendencia mensual de bienestar")
            df["fecha"] = pd.to_datetime(df["fecha"])
            df["mes"] = df["fecha"].dt.to_period("M").astype(str)
            by_mes = df.groupby("mes")[["nivel_estres", "motivacion"]].mean().reset_index()
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(x=by_mes.mes, y=by_mes.nivel_estres,
                                      name="Estrés", line=dict(color="#ef4444")))
            fig3.add_trace(go.Scatter(x=by_mes.mes, y=by_mes.motivacion,
                                      name="Motivación", line=dict(color="#22c55e")))
            fig3.update_layout(height=260, margin=dict(t=10), yaxis=dict(range=[0, 10]),
                               legend=dict(orientation="h"))
            st.plotly_chart(fig3, use_container_width=True)

    elif pagina == "Mapa de energía":
        st.title("🌳 Mapa de energía organizacional")
        st.caption("Visualización del ecosistema de bienestar por área. Datos anónimos.")

        if df.empty:
            st.info("Aún no hay datos.")
        else:
            by_area = df.groupby("area").agg(
                estres=("nivel_estres", "mean"),
                motivacion=("motivacion", "mean"),
                registros=("id", "count")
            ).reset_index()

            def estado_area(estres, motiv):
                score = (motiv - estres) / 2 + 5
                if score >= 6:
                    return "🌳 Saludable", "#22c55e"
                elif score >= 3:
                    return "🌿 Moderado", "#f59e0b"
                else:
                    return "🥀 En riesgo", "#ef4444"

            cols = st.columns(len(by_area))
            for i, row in by_area.iterrows():
                estado, color = estado_area(row.estres, row.motivacion)
                with cols[i]:
                    st.markdown(
                        f"""<div style='text-align:center; padding:1.5rem 1rem;
                        background:{color}15; border-radius:16px; border:2px solid {color}'>
                        <div style='font-size:3rem'>{estado.split()[0]}</div>
                        <p style='font-weight:600; margin:8px 0 4px; color:{color}'>{row.area}</p>
                        <p style='font-size:13px; color:gray; margin:0'>{estado.split()[1]}</p>
                        <p style='font-size:12px; color:gray; margin:4px 0 0'>
                        Estrés {row.estres:.1f} · Motiv. {row.motivacion:.1f}</p>
                        </div>""",
                        unsafe_allow_html=True
                    )

            st.divider()
            fig = px.scatter(by_area, x="estres", y="motivacion",
                             size="registros", color="area",
                             labels={"estres": "Estrés promedio", "motivacion": "Motivación promedio"},
                             title="Posición de cada área: menor estrés + mayor motivación = mejor bienestar")
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)

    elif pagina == "Datos por área":
        st.title("📊 Datos por área")
        st.caption("Datos agregados y anónimos.")
        if df.empty:
            st.info("Aún no hay datos.")
        else:
            area_sel = st.selectbox("Selecciona un área", df.area.unique())
            df_area = df[df.area == area_sel]

            col1, col2, col3 = st.columns(3)
            col1.metric("Check-ins", len(df_area))
            col2.metric("Estrés promedio", f"{df_area.nivel_estres.mean():.1f}/10")
            col3.metric("Motivación promedio", f"{df_area.motivacion.mean():.1f}/10")

            fig = px.histogram(df_area, x="nivel_estres", nbins=10,
                               title=f"Distribución de estrés en {area_sel}",
                               color_discrete_sequence=["#6366f1"])
            fig.update_layout(height=280, margin=dict(t=30))
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Distribución de estados emocionales")
            emoji_counts = df_area.estado_emoji.value_counts().reset_index()
            emoji_counts.columns = ["Emoji", "Cantidad"]
            fig2 = px.pie(emoji_counts, names="Emoji", values="Cantidad",
                          color_discrete_sequence=px.colors.qualitative.Pastel)
            fig2.update_layout(height=300)
            st.plotly_chart(fig2, use_container_width=True)
