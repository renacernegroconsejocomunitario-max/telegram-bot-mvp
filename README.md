# RecetasLowCarb Pro - Bot de Telegram MVP

Bot de Telegram para envío diario de recetas low-carb.

## Instalación rápida

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ejecutar el bot
python bot.py
```

## Estructura del flujo

1. Usuario envía `/start`
2. Bot pregunta objetivo (4 opciones con botones)
3. Bot pregunta porciones (4 opciones con botones)
4. Bot pide email (texto libre o "no")
5. Guarda en `suscriptores.json`
6. Envía 3 recetas de bienvenida inmediatamente
7. Usuario recibe 1 receta diaria a las 8 AM (simulado - en MVP manual)

## Comandos disponibles

- `/start` - Iniciar registro
- `/receta` - Receta aleatoria
- `/estadisticas` - Ver progreso
- `/ayuda` - Ayuda
- `/cancel` - Cancelar registro

## Próximos pasos para producción

1. Agregar envío automático diario (cron o scheduled jobs)
2. Conectar con Google Sheets para backup
3. Integrar lista de compras con formato enviable por email
4. Agregar sistema de pago (Stripe/PayU) para versión premium
5. Crear panel de admin para ver suscriptores

## Nota legal

Incluir siempre disclaimer: información educacional, no reemplaza consejo médico.
