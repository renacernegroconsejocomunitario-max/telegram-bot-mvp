#!/usr/bin/env python3
"""
RecetasLowCarb Pro - Bot de Telegram MVP
Validación: 48h para primeros suscriptores
Compatible con python-telegram-bot 22.x
"""

import json
import logging
import os
import asyncio
from datetime import datetime
from pathlib import Path
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

# Fix encoding for Windows
os.environ['PYTHONIOENCODING'] = 'utf-8'

# Configuración
TOKEN = os.environ.get('TOKEN', '8673342256:AAGFeV_7pGTlQ_Cx-9eKWoWsLvGMFolgux8')
DB_FILE = Path("suscriptores.json")

# Estados del conversation handler
OBJETIVO, PERSONAS, EMAIL = range(3)

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Base de datos simple
def load_suscriptores():
    if DB_FILE.exists():
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_suscriptores(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def add_suscriptor(user_id, user_data):
    data = load_suscriptores()
    data[str(user_id)] = {
        **user_data,
        "fecha_registro": datetime.now().isoformat(),
        "recetas_enviadas": 0,
        "activo": True
    }
    save_suscriptores(data)

# Mensajes del bot
WELCOME_MESSAGE = """Bienvenido a *RecetasLowCarb Pro*!

Recibes recetas diarias bajas en carbohidratos, perfectas si cuidas tu glucosa o sigues una alimentación keto.

*Que incluye:*
- 1 receta nueva cada día a las 8:00 AM
- Lista de compras automática
- Macros calculados (calorías + carbs netos)
- Opciones de 15-30 minutos

*Nota:* Esta información es educacional. Consulta a tu médico antes de cambios significativos en tu alimentación.

*Empecemos con 3 preguntas rápidas...*"""

OBJETIVO_MESSAGE = """*Cual es tu objetivo principal?*

Elige la opción que mejor te describa:"""

PERSONAS_MESSAGE = """*Para cuántas personas cocinas?*

Esto me ayuda a ajustar las porciones:"""

EMAIL_MESSAGE = """*Último paso:*

Dime tu email para enviarte:
- La lista de compras semanal
- Recetas guardadas
- Tips exclusivos

Responde con tu email o escribe "no" si prefieres solo Telegram:"""

CONFIRMACION_TEMPLATE = """✅ *Listo! Tu perfil está creado.*

*Resumen:*
- Objetivo: {objetivo}
- Porciones: {personas}
- Email: {email}

*Tus 3 recetas de bienvenida:*
(Enviadas en los siguientes mensajes)

Recibirás tu primera receta mañana a las 8:00 AM.

*Consejo:* Guarda este chat. Aquí llega todo el contenido."""

# Recetas de bienvenida
RECETAS_BIENVENIDA = [
    {
        "nombre": "Tacos de Jicama con Huevo",
        "tiempo": "15 min",
        "porciones": "2",
        "calorias": "280",
        "carbs": "12g netos",
        "ingredientes": "- 2 láminas de jicama\n- 4 huevos\n- 1/4 taza cebolla\n- 1 tomate\n- Cilantro, aceite de oliva",
        "preparacion": "1. Sofríe cebolla\n2. Cocina huevos revueltos\n3. Sirve sobre jicama\n4. Agrega tomate y cilantro",
        "beneficio": "La jicama tiene 86% menos carbohidratos que tortilla. Rica en fibra que regula glucosa.",
        "tips": "Puedes preparar la jicama el día anterior y guardarla en agua con limón."
    },
    {
        "nombre": "Bowl de Salmón y Aguacate",
        "tiempo": "20 min",
        "porciones": "1",
        "calorias": "420",
        "carbs": "8g netos",
        "ingredientes": "- 150g salmón\n- 1/2 aguacate\n- 2 tazas espinacas\n- 1/4 pepino\n- Semillas de chia, limón",
        "preparacion": "1. Sella salmón 3 min por lado\n2. Prepara base de espinacas\n3. Agrega salmón y vegetales\n4. Riega aceite de oliva y limón",
        "beneficio": "Omega-3 mejora sensibilidad a la insulina. Aguacate ralentiza absorcion de glucosa.",
        "tips": "Si no consigues salmón fresco, el congelado funciona igual. Descongela en agua fría."
    },
    {
        "nombre": "Zoodles de Calabacin con Pollo",
        "tiempo": "25 min",
        "porciones": "2",
        "calorias": "320",
        "carbs": "9g netos",
        "ingredientes": "- 2 calabacines medianos\n- 300g pechuga de pollo\n- 2 dientes ajo\n- 1/4 taza tomates cherry\n- Queso parmesano",
        "preparacion": "1. Crea fideos de calabacin\n2. Cocina pollo dorado\n3. Saltea zoodles 2-3 min\n4. Agrega tomates y parmesano",
        "beneficio": "Reemplaza pasta (70g carbs) por calabacin (6g). Mismo volumen, 90% menos carbohidratos.",
        "tips": "No cocines los zoodles mas de 3 min o quedarán aguados. Deben estar 'al dente'."
    }
]

def format_receta(receta):
    return f"""*{receta['nombre']}*

⏱️ {receta['tiempo']} | 👥 {receta['porciones']} porciones
🔥 {receta['calorias']} cal | 🥖 {receta['carbs']}

*Ingredientes:*
{receta['ingredientes']}

*Preparacion:*
{receta['preparacion']}

*Beneficio:*
{receta['beneficio']}

💡 {receta['tips']}

----------------"""

# Handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia la conversación"""
    keyboard = [
        [InlineKeyboardButton("Controlar glucosa", callback_data='glucosa')],
        [InlineKeyboardButton("Mas energia", callback_data='energia')],
        [InlineKeyboardButton("Perder peso", callback_data='peso')],
        [InlineKeyboardButton("Comer mas sano", callback_data='salud')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        WELCOME_MESSAGE,
        parse_mode='Markdown'
    )
    
    await update.message.reply_text(
        OBJETIVO_MESSAGE,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    
    return OBJETIVO

async def objetivo_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja la seleccion de objetivo"""
    query = update.callback_query
    await query.answer()
    
    context.user_data['objetivo'] = query.data
    
    keyboard = [
        [InlineKeyboardButton("Solo yo", callback_data='1')],
        [InlineKeyboardButton("2 personas", callback_data='2')],
        [InlineKeyboardButton("Familia (3-4)", callback_data='3-4')],
        [InlineKeyboardButton("Familia grande (5+)", callback_data='5+')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        PERSONAS_MESSAGE,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    
    return PERSONAS

async def personas_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja la seleccion de personas"""
    query = update.callback_query
    await query.answer()
    
    context.user_data['personas'] = query.data
    
    await query.edit_message_text(
        EMAIL_MESSAGE,
        parse_mode='Markdown'
    )
    
    return EMAIL

async def email_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja el email ingresado"""
    email = update.message.text
    context.user_data['email'] = email if email.lower() != 'no' else 'Solo Telegram'
    
    # Guardar en base de datos
    user_id = update.effective_user.id
    add_suscriptor(user_id, context.user_data)
    
    # Enviar confirmacion
    confirmacion = CONFIRMACION_TEMPLATE.format(
        objetivo=context.user_data['objetivo'].replace('_', ' ').title(),
        personas=context.user_data['personas'],
        email=context.user_data['email']
    )
    
    await update.message.reply_text(
        confirmacion,
        parse_mode='Markdown'
    )
    
    # Enviar 3 recetas de bienvenida
    await update.message.reply_text(
        "Tus 3 recetas de bienvenida:\n\nReceta 1 de 3",
        parse_mode='Markdown'
    )
    
    for receta in RECETAS_BIENVENIDA:
        await update.message.reply_text(
            format_receta(receta),
            parse_mode='Markdown'
        )
        await asyncio.sleep(0.5)
    
    # Mensaje final
    await update.message.reply_text(
        "Y ahora que?\n\n"
        "- Mañana a las 8:00 AM recibes tu primera receta del plan diario\n"
        "- Cada receta incluye lista de compras\n"
        "- Puedes escribirme cualquier momento\n\n"
        "Comandos disponibles:\n"
        "/receta - Receta aleatoria\n"
        "/ayuda - Ayuda",
        parse_mode='Markdown'
    )
    
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela la conversacion"""
    await update.message.reply_text(
        "Registro cancelado. Escribe /start para intentar de nuevo.",
        parse_mode='Markdown'
    )
    return ConversationHandler.END

async def receta_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Envia una receta aleatoria"""
    import random
    receta = random.choice(RECETAS_BIENVENIDA)
    await update.message.reply_text(
        format_receta(receta),
        parse_mode='Markdown'
    )

async def ayuda_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra ayuda"""
    await update.message.reply_text(
        "Comandos disponibles:\n\n"
        "/start - Registro o reinicio\n"
        "/receta - Receta aleatoria\n"
        "/ayuda - Este mensaje\n\n"
        "Escribe cualquier mensaje para hablar con soporte.",
        parse_mode='Markdown'
    )

async def estadisticas_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra estadisticas del usuario"""
    user_id = str(update.effective_user.id)
    data = load_suscriptores()
    
    if user_id in data:
        user = data[user_id]
        await update.message.reply_text(
            f"Tu progreso:\n\n"
            f"Registrado: {user.get('fecha_registro', 'N/A')[:10]}\n"
            f"Recetas recibidas: {user.get('recetas_enviadas', 0)}\n"
            f"Estado: {'Activo' if user.get('activo') else 'Pausado'}\n\n"
            f"Tu perfil:\n"
            f"Objetivo: {user.get('objetivo', 'N/A')}\n"
            f"Porciones: {user.get('personas', 'N/A')}",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            "No estas registrado. Escribe /start para registrarte.",
            parse_mode='Markdown'
        )

async def mensaje_default(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja mensajes no reconocidos"""
    await update.message.reply_text(
        "Hola! Escribe /start para registrarte o /receta para una receta aleatoria.",
        parse_mode='Markdown'
    )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja errores"""
    logger.error(f"Error: {context.error}")
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "Ups, algo salio mal. Intenta de nuevo o escribe /start"
        )

def main():
    """Inicia el bot"""
    print("[OK] Iniciando RecetasLowCarb Pro...")
    
    # Crear aplicación
    application = Application.builder().token(TOKEN).build()
    
    # Conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            OBJETIVO: [CallbackQueryHandler(objetivo_callback, pattern='^(glucosa|energia|peso|salud)$')],
            PERSONAS: [CallbackQueryHandler(personas_callback, pattern=r'^(1|2|3-4|5\+)$')],
            EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, email_message)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    
    # Añadir handlers
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler('receta', receta_command))
    application.add_handler(CommandHandler('ayuda', ayuda_command))
    application.add_handler(CommandHandler('estadisticas', estadisticas_command))
    # application.add_handler(CommandHandler('estadísticas', estadisticas_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensaje_default))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    print("[OK] Bot listo. Presiona Ctrl+C para detener.")
    print("[INFO] Busca @recetaslowcarb_bot en Telegram")
    
    # Iniciar
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
