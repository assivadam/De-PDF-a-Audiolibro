# pdf_a_mp3 🎙️

Convertí cualquier PDF a un audiolibro en MP3 con voces en español de alta calidad, usando Microsoft Edge TTS (gratuito).

## Características

- 📄 Acepta cualquier archivo PDF como input
- 🎙️ 3 voces en español a elegir (mujer España, hombre España, mujer Argentina)
- ⚡ Control de velocidad de lectura
- 🔗 Maneja PDFs largos dividiéndolos automáticamente en fragmentos
- 💾 Exporta directamente a MP3

## Instalación

```bash
pip install edge-tts pymupdf
```

## Uso

```bash
# Ver voces disponibles
python pdf_a_mp3.py --voces

# Conversión básica
python pdf_a_mp3.py mi_libro.pdf

# Elegir voz y velocidad
python pdf_a_mp3.py mi_libro.pdf --voz 2 --velocidad 1.2

# Especificar archivo de salida
python pdf_a_mp3.py mi_libro.pdf --voz 3 --salida audiolibro.mp3
```

<img width="853" height="290" alt="image" src="https://github.com/user-attachments/assets/8a740c71-faa0-4ea6-a825-14414d2a7671" />


## Voces disponibles

| # | Nombre | Acento | Género |
|---|--------|--------|--------|
| 1 | Elvira | España | Mujer |
| 2 | Álvaro | España | Hombre |
| 3 | Valentina | Argentina | Mujer |

## Notas

- Requiere conexión a internet (usa los servidores de Microsoft Edge TTS de forma no oficial)
- Compatible con Python 3.10+
- No funciona con PDFs escaneados (imágenes sin texto seleccionable)

## Licencia

MIT
