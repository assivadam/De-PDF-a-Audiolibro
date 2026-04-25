#!/usr/bin/env python3
"""
PDF → MP3 con edge-tts
======================
Convierte cualquier PDF a audio MP3 con 3 voces en español a elegir.

Instalación (una sola vez):
    pip install edge-tts pymupdf

Uso:
    python pdf_a_mp3.py mi_libro.pdf
    python pdf_a_mp3.py mi_libro.pdf --voz 2
    python pdf_a_mp3.py mi_libro.pdf --voz 3 --velocidad 1.2
"""

import sys
import asyncio
import argparse
import re
from pathlib import Path

try:
    import fitz          # PyMuPDF
except ImportError:
    sys.exit("❌ Falta PyMuPDF. Instalá con:  pip install pymupdf")

try:
    import edge_tts
except ImportError:
    sys.exit("❌ Falta edge-tts. Instalá con:  pip install edge-tts")


# ─── VOCES DISPONIBLES ────────────────────────────────────────────────────────
VOCES = {
    1: {
        "nombre":      "Elvira (España, mujer)",
        "id":          "es-ES-ElviraNeural",
        "descripcion": "Voz femenina natural de España. Muy clara y fluida.",
    },
    2: {
        "nombre":      "Álvaro (España, hombre)",
        "id":          "es-ES-AlvaroNeural",
        "descripcion": "Voz masculina profunda y pausada. Ideal para textos académicos.",
    },
    3: {
        "nombre":      "Valentina (Argentina, mujer)",
        "id":          "es-AR-ElenaNeural",
        "descripcion": "Voz femenina con acento rioplatense. Cálida y expresiva.",
    },
}
# ──────────────────────────────────────────────────────────────────────────────


def mostrar_voces():
    print("\n🎙️  Voces disponibles:\n")
    for num, v in VOCES.items():
        print(f"  [{num}] {v['nombre']}")
        print(f"       {v['descripcion']}\n")


def extraer_texto_pdf(ruta_pdf: Path) -> str:
    """Extrae y limpia el texto de todas las páginas del PDF."""
    doc = fitz.open(str(ruta_pdf))
    paginas = []

    for num, pagina in enumerate(doc, 1):
        texto = pagina.get_text("text")
        if texto.strip():
            paginas.append(texto)

    doc.close()

    texto_completo = "\n".join(paginas)

    # Limpieza básica
    texto_completo = re.sub(r'\n{3,}', '\n\n', texto_completo)   # múltiples saltos
    texto_completo = re.sub(r'[ \t]+', ' ', texto_completo)       # espacios extra
    texto_completo = re.sub(r'\f', '\n', texto_completo)          # form feeds
    texto_completo = texto_completo.strip()

    return texto_completo


def dividir_en_fragmentos(texto: str, max_chars: int = 4000) -> list[str]:
    """
    Divide el texto en fragmentos para no saturar la API de edge-tts.
    Respeta párrafos y oraciones cuando es posible.
    """
    if len(texto) <= max_chars:
        return [texto]

    fragmentos = []
    while len(texto) > max_chars:
        # Buscar el último punto dentro del límite
        corte = texto.rfind('. ', 0, max_chars)
        if corte == -1:
            # Si no hay punto, cortar en el último salto de línea
            corte = texto.rfind('\n', 0, max_chars)
        if corte == -1:
            # Si tampoco hay salto, cortar en el último espacio
            corte = texto.rfind(' ', 0, max_chars)
        if corte == -1:
            corte = max_chars

        fragmentos.append(texto[:corte + 1].strip())
        texto = texto[corte + 1:].strip()

    if texto:
        fragmentos.append(texto)

    return fragmentos


async def convertir_a_mp3(
    texto: str,
    voz_id: str,
    ruta_salida: Path,
    velocidad: float = 1.0,
):
    """Llama a edge-tts y guarda el resultado como MP3."""

    # edge-tts usa el parámetro rate como porcentaje relativo
    if velocidad == 1.0:
        rate = "+0%"
    elif velocidad > 1.0:
        pct = int((velocidad - 1.0) * 100)
        rate = f"+{pct}%"
    else:
        pct = int((1.0 - velocidad) * 100)
        rate = f"-{pct}%"

    fragmentos = dividir_en_fragmentos(texto)
    total = len(fragmentos)

    # Si hay un solo fragmento, guardamos directo
    if total == 1:
        communicate = edge_tts.Communicate(texto, voz_id, rate=rate)
        await communicate.save(str(ruta_salida))
        return

    # Si hay varios fragmentos, guardamos cada uno y los concatenamos
    import tempfile, os

    archivos_temp = []
    with tempfile.TemporaryDirectory() as tmpdir:
        for i, fragmento in enumerate(fragmentos, 1):
            print(f"  Procesando fragmento {i}/{total}...", end="\r")
            tmp_path = Path(tmpdir) / f"parte_{i:04d}.mp3"
            communicate = edge_tts.Communicate(fragmento, voz_id, rate=rate)
            await communicate.save(str(tmp_path))
            archivos_temp.append(tmp_path)

        print(f"  Uniendo {total} fragmentos...        ")
        # Concatenar los MP3 en binario (válido para MP3 sin encabezados especiales)
        with open(ruta_salida, "wb") as salida:
            for tmp in archivos_temp:
                with open(tmp, "rb") as f:
                    salida.write(f.read())


def main():
    parser = argparse.ArgumentParser(
        description="Convierte un PDF a MP3 usando voces de Microsoft Edge TTS.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python pdf_a_mp3.py libro.pdf
  python pdf_a_mp3.py libro.pdf --voz 2
  python pdf_a_mp3.py libro.pdf --voz 3 --velocidad 1.3
  python pdf_a_mp3.py libro.pdf --voces          (muestra las voces disponibles)
        """,
    )
    parser.add_argument("pdf", nargs="?", help="Ruta al archivo PDF")
    parser.add_argument(
        "--voz", type=int, choices=[1, 2, 3], default=1,
        help="Número de voz (1=Elvira, 2=Álvaro, 3=Valentina). Default: 1"
    )
    parser.add_argument(
        "--velocidad", type=float, default=1.0,
        help="Velocidad de lectura (0.5 = lento, 1.0 = normal, 2.0 = rápido). Default: 1.0"
    )
    parser.add_argument(
        "--voces", action="store_true",
        help="Mostrar las voces disponibles y salir"
    )
    parser.add_argument(
        "--salida", type=str, default=None,
        help="Nombre del archivo de salida (opcional). Default: mismo nombre que el PDF"
    )

    args = parser.parse_args()

    if args.voces:
        mostrar_voces()
        return

    if not args.pdf:
        parser.print_help()
        print("\n⚠️  Tenés que indicar un archivo PDF.")
        mostrar_voces()
        return

    ruta_pdf = Path(args.pdf)
    if not ruta_pdf.exists():
        sys.exit(f"❌ No se encontró el archivo: {ruta_pdf}")
    if ruta_pdf.suffix.lower() != ".pdf":
        sys.exit("❌ El archivo debe ser un PDF.")

    # Ruta de salida
    if args.salida:
        ruta_mp3 = Path(args.salida)
        if ruta_mp3.suffix.lower() != ".mp3":
            ruta_mp3 = ruta_mp3.with_suffix(".mp3")
    else:
        ruta_mp3 = ruta_pdf.with_suffix(".mp3")

    voz = VOCES[args.voz]

    print(f"\n📄 PDF:        {ruta_pdf.name}")
    print(f"🎙️  Voz:        {voz['nombre']}")
    print(f"⚡ Velocidad:  {args.velocidad}×")
    print(f"💾 Salida:     {ruta_mp3.name}\n")

    # Extraer texto
    print("📖 Extrayendo texto del PDF...")
    texto = extraer_texto_pdf(ruta_pdf)

    if not texto.strip():
        sys.exit("❌ No se pudo extraer texto del PDF. Puede ser un PDF escaneado (imagen).")

    palabras = len(texto.split())
    chars = len(texto)
    minutos_estimados = round(palabras / (150 * args.velocidad))
    print(f"   {palabras:,} palabras · {chars:,} caracteres · ~{minutos_estimados} min de audio\n")

    # Convertir
    print("🔊 Convirtiendo a audio (requiere internet)...")
    try:
        asyncio.run(convertir_a_mp3(texto, voz["id"], ruta_mp3, args.velocidad))
    except Exception as e:
        sys.exit(f"\n❌ Error al generar el audio: {e}")

    tamano_mb = ruta_mp3.stat().st_size / (1024 * 1024)
    print(f"\n✅ ¡Listo! Archivo guardado: {ruta_mp3}")
    print(f"   Tamaño: {tamano_mb:.1f} MB\n")


if __name__ == "__main__":
    main()
