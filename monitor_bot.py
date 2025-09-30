# ---------------- INICIA EL CÓDIGO MULTIGRUPO ----------------

import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from collections import Counter
import datetime

# --- CONFIGURACIÓN IMPORTANTE ---
TOKEN = "8293128163:AAFnbjVzpWWlCiqVh0p66aw3DWLsf6vn2wQ"  # Pon tu token
USUARIOS_A_MONITOREAR = [6343789445, 5966689412, 1826768067, 5403061386, 2017345355, 7091434693, 7236521492, 6808393745, 5355085063] # Pon aquí la lista final de IDs

# --- PERSONALIZA TU FILTRO AQUÍ ---
MINIMO_PALABRAS = 3 # Elige el mínimo de palabras para que un mensaje sea válido

# ------------------------------------------------------------------

# ¡ESTRUCTURA DE DATOS MEJORADA!
# Ahora guardamos los datos en un diccionario, donde cada clave es el ID de un grupo.
# Ejemplo: {id_grupo_A: {id_usuario_1: [mensajes...]}, id_grupo_B: {id_usuario_1: [mensajes...]}}
datos_por_grupo = {}

# --- FUNCIÓN DE REGISTRO MEJORADA PARA MULTIGRUPO ---
async def registrar_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    chat_id = update.message.chat_id # Obtenemos el ID del grupo
    user_id = update.message.from_user.id
    texto_del_mensaje = update.message.text
    
    # Filtro de calidad
    if texto_del_mensaje.startswith('/') or len(texto_del_mensaje.split()) < MINIMO_PALABRAS:
        return
        
    # Si es la primera vez que vemos un mensaje de este grupo, creamos su "libreta"
    if chat_id not in datos_por_grupo:
        datos_por_grupo[chat_id] = {uid: [] for uid in USUARIOS_A_MONITOREAR}

    # Registramos el mensaje solo si el usuario está en la lista de ese grupo
    if user_id in datos_por_grupo[chat_id]:
        datos_por_grupo[chat_id][user_id].append(update.message.date)
        print(f"✅ Mensaje REGISTRADO del usuario {user_id} en el grupo {chat_id}.")

# --- FUNCIONES DE ESTADÍSTICAS MEJORADAS PARA MULTIGRUPO ---
async def horas_pico(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.message.chat_id
    marcas_de_tiempo = datos_por_grupo.get(chat_id, {}) # Obtenemos la libreta solo de este grupo
    
    horas_pico_texto = "--- ⏰ Horarios de Mayor Actividad (en este grupo) ---\n"
    if not marcas_de_tiempo:
        await update.message.reply_text(horas_pico_texto + "No hay datos registrados para este grupo.")
        return

    for user_id, timestamps in marcas_de_tiempo.items():
        if not timestamps: horas_pico_texto += f"\n👤 Usuario {user_id}: Sin datos."; continue
        contador_horas = Counter(dt.hour for dt in timestamps)
        hora_mas_activa = contador_horas.most_common(1)[0]
        horas_pico_texto += f"\n👤 Usuario {user_id}:\n  - Mayor actividad a las: {hora_mas_activa[0]}:00 con {hora_mas_activa[1]} mensajes.\n"
    await update.message.reply_text(horas_pico_texto)

async def horas_valle(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.message.chat_id
    marcas_de_tiempo = datos_por_grupo.get(chat_id, {})
    
    horas_valle_texto = "--- 😴 Horarios de Menor Actividad (en este grupo) ---\n"
    if not marcas_de_tiempo:
        await update.message.reply_text(horas_valle_texto + "No hay datos registrados para este grupo.")
        return

    for user_id, timestamps in marcas_de_tiempo.items():
        if not timestamps: horas_valle_texto += f"\n👤 Usuario {user_id}: Sin datos."; continue
        contador_horas = Counter(dt.hour for dt in timestamps)
        horas_del_dia, horas_registradas = set(range(24)), set(contador_horas.keys())
        horas_inactivas = sorted(list(horas_del_dia - horas_registradas))
        horas_valle_texto += f"\n👤 Usuario {user_id}:\n"
        if horas_inactivas: horas_valle_texto += f"  - No se registraron mensajes en estas horas: {', '.join(map(str, horas_inactivas))}\n"
        else:
            hora_menos_activa = contador_horas.most_common()[-1]
            horas_valle_texto += f"  - Menor actividad a las: {hora_menos_activa[0]}:00 con {hora_menos_activa[1]} mensajes.\n"
    await update.message.reply_text(horas_valle_texto)

async def ranking(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.message.chat_id
    marcas_de_tiempo = datos_por_grupo.get(chat_id, {})
    
    ranking_texto = "--- 🏆 Ranking de Participación (en este grupo) ---\n"
    conteo_mensajes = [(user_id, len(timestamps)) for user_id, timestamps in marcas_de_tiempo.items()]
    
    if not any(count > 0 for _, count in conteo_mensajes):
        await update.message.reply_text(ranking_texto + "\nTodavía no hay datos para mostrar en este grupo."); return
        
    conteo_mensajes.sort(key=lambda item: item[1], reverse=True)
    for i, (user_id, count) in enumerate(conteo_mensajes):
        emoji = ""
        if i == 0: emoji = "🥇"
        elif i == 1: emoji = "🥈"
        elif i == 2: emoji = "🥉"
        ranking_texto += f"\n{emoji} Usuario {user_id}: {count} mensajes."
    await update.message.reply_text(ranking_texto)


def main() -> None:
    """Inicia el bot."""
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("horaspico", horas_pico))
    application.add_handler(CommandHandler("horasvalle", horas_valle))
    application.add_handler(CommandHandler("ranking", ranking))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, registrar_mensaje))
    print("Bot Multigrupo funcionando. Presiona Ctrl+C para detenerlo.")
    application.run_polling()

if __name__ == '__main__':
    main()

# ---------------- FIN DEL CÓDIGO MULTIGRUPO ----------------