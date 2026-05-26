# PotionBot — La Tienda del Caldero Azul

Bienvenido al mostrador más mágico del reino. **PotionBot** es tu aprendiz de alquimista digital: toma pedidos de pociones, ingredientes raros y bebidas encantadas, te pregunta si recoges en la torre o prefieres entrega por búho, y al cerrar el pedido puede devolverte un resumen en JSON con todo lo que pediste (y cuánto oro debes).

Impulsado por **Google Gemini** y una interfaz de chat en **Panel**.

## Qué puedes hacer

- Chatear con un bot con personalidad fantasy y menú completo de pociones.
- Pedir tamaños (vial, frasco, caldero), extras y acompañamientos.
- Elegir recogida en torre o entrega por búho (con dirección).
- Generar un **resumen JSON** del pedido al terminar la conversación.

## Antes de empezar

Necesitas:

- **Python 3.9+**
- Una **API key de Gemini** (gratis en [Google AI Studio](https://aistudio.google.com/apikey))

## Invocación del entorno (setup)

```bash
cd /Users/your-user/Desktop/ChatBot_OpenAI
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Abre `.env` y graba tu llave mágica:

```bash
GEMINI_API_KEY=tu_api_key_aqui
```

## Abrir el mostrador (script)

```bash
panel serve potion_bot.py --show --autoreload
```

Se abrirá el chat en el navegador. Escribe tu mensaje, pulsa **Chat!** y deja que PotionBot te guíe.

## Grimorio interactivo (notebook)

```bash
jupyter notebook potion_bot.ipynb
```

Ejecuta las celdas en orden. La última muestra el dashboard; la celda final imprime el JSON del pedido cuando ya hay conversación.

## Resumen JSON del pedido

En el notebook, la última celda genera el JSON automáticamente.

Si usas el script, después de chatear puedes llamar en Python:

```python
from potion_bot import print_json_order_summary
print_json_order_summary()
```

## Modelo por defecto

Por defecto se prueba `gemini-2.0-flash-lite` y, si falla, otros modelos del plan gratuito.

Puedes fijar uno en `.env`:

```bash
GEMINI_MODEL=gemini-2.5-flash
```

## Error 429 (cuota agotada)

Si al pulsar **Chat!** ves `RESOURCE_EXHAUSTED` o `429`:

1. Espera 1–2 minutos (Google pide reintentar).
2. Revisa límites en [ai.dev/rate-limit](https://ai.dev/rate-limit).
3. Cambia `GEMINI_MODEL` en `.env` a otro modelo disponible en tu cuenta.
4. Reinicia el kernel del notebook y vuelve a ejecutar las celdas.

## Archivos del proyecto

| Archivo | Para qué sirve |
|---------|----------------|
| `potion_bot.py` | App Panel lista para `panel serve` |
| `potion_bot.ipynb` | Misma experiencia en Jupyter |
| `.env.example` | Plantilla de variables de entorno |
| `requirements.txt` | Dependencias del proyecto |

---

Que tus pociones no exploten en el camino.
