# 🎯 Transcribir Fast - Python Multiplataforma

Script de transcripción de audio/video usando Faster-Whisper.

## ✨ Características

- 🌍 **Multiplataforma:** Windows, Linux, macOS
- ⚡ **Súper rápido:** 4-10x más rápido que Whisper original
- 📺 **YouTube integrado:** Descarga automática de videos
- 📄 **Múltiples formatos:** TXT, SRT, VTT, JSON
- 🎯 **Timestamps precisos:** Por segmento o por palabra
- 📁 **Organización automática:** Carpetas con fecha y nombre
- 🤖 **Modelos flexibles:** Desde tiny (rápido) hasta large (preciso)

## 🚀 Instalación Rápida

### Dependencias del Sistema
```bash
# Ubuntu/Debian
sudo apt install python3 python3-pip python3-venv ffmpeg

# macOS
brew install python ffmpeg

# Windows: Instalar Python desde python.org y FFmpeg desde ffmpeg.org

# 1. Clonar repositorio
git clone https://github.com/TU_USUARIO/transcribir-fast.git
cd transcribir-fast

# 2. Crear entorno virtual
python3 -m venv transcriptor-env

# 3. Activar entorno
# Linux/macOS:
source transcriptor-env/bin/activate
# Windows:
transcriptor-env\Scripts\activate

# 4. Instalar dependencias
pip install -r requirements.txt

# Transcribir video de YouTube
python3 transcribir_fast.py "https://youtube.com/watch?v=ejemplo"

# Transcribir archivo local
python3 transcribir_fast.py mi_video.mp4

# Con opciones avanzadas
python3 transcribir_fast.py -m medium -w -d cuda video.mp4

📋 Opciones Disponibles
OpciónDescripciónEjemplo-m, --modelModelo (tiny/base/small/medium/large)-m medium-l, --langIdioma de transcripción-l en-s, --startTiempo de inicio-s 00:02:00-e, --endTiempo de fin-e 00:10:00-w, --wordsTimestamps por palabra-w-d, --deviceDispositivo (cpu/cuda/auto)-d cuda
📁 Formatos de Salida
Cada transcripción genera una carpeta con:

transcripcion.txt - Texto plano
transcripcion.srt - Subtítulos estándar
transcripcion.vtt - Subtítulos web
transcripcion.json - Datos estructurados con timestamps
audio_original.mp3 - Audio procesado
info.txt - Metadatos de la transcripción

🔧 Solución de Problemas
Dependencias Faltantes
bash# Verificar instalación
ffmpeg -version
yt-dlp --version
python3 -c "import faster_whisper; print('OK')"
📚 Documentación Completa
Para más detalles, ver MANUAL.md
📄 Licencia
MIT License
🙏 Agradecimientos

Faster-Whisper
yt-dlp
OpenAI Whisper