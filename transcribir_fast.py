#!/usr/bin/env python3
"""
Transcripción de audio/video usando Faster-Whisper
Versión Python multiplataforma (Windows/Linux/macOS)
Mantiene todas las funcionalidades del script bash original
"""

import os
import sys
import argparse
import subprocess
import tempfile
import shutil
import json
import time
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
import platform

# Colores para terminal (compatible con Windows)
class Colors:
    if platform.system() == "Windows":
        # En Windows, intentar habilitar colores ANSI
        try:
            import colorama
            colorama.init()
            RESET = '\033[0m'
            BOLD = '\033[1m'
            RED = '\033[91m'
            GREEN = '\033[92m'
            YELLOW = '\033[93m'
            BLUE = '\033[94m'
            MAGENTA = '\033[95m'
            CYAN = '\033[96m'
        except ImportError:
            RESET = BOLD = RED = GREEN = YELLOW = BLUE = MAGENTA = CYAN = ''
    else:
        RESET = '\033[0m'
        BOLD = '\033[1m'
        RED = '\033[91m'
        GREEN = '\033[92m'
        YELLOW = '\033[93m'
        BLUE = '\033[94m'
        MAGENTA = '\033[95m'
        CYAN = '\033[96m'

def print_colored(text, color=""):
    """Imprime texto con color"""
    print(f"{color}{text}{Colors.RESET}")

def show_progress(step, total, message):
    """Muestra barra de progreso similar al bash original"""
    percentage = (step * 100) // total
    completed = (step * 20) // total
    remaining = 20 - completed
    
    bar = "█" * completed + "░" * remaining
    print(f"\r[{step}/{total}] {message} [{bar}] {percentage}%", end="", flush=True)

def clean_filename(filename):
    """Limpia nombre de archivo para que sea válido en todos los SO"""
    # Eliminar caracteres no válidos
    cleaned = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Eliminar caracteres especiales adicionales
    cleaned = re.sub(r'[^\w\s\-_\.]', '_', cleaned)
    # Reemplazar múltiples guiones bajos
    cleaned = re.sub(r'_+', '_', cleaned)
    # Eliminar guiones bajos al inicio y final
    cleaned = cleaned.strip('_')
    # Limitar longitud
    return cleaned[:50] if cleaned else "archivo"

def get_youtube_title(url):
    """Obtiene el título de un video de YouTube"""
    try:
        print("🎬 Obteniendo título del video...")
        result = subprocess.run([
            "yt-dlp", "--get-title", url
        ], capture_output=True, text=True, check=True)
        
        title = result.stdout.strip().split('\n')[0][:50]
        return clean_filename(title) if title else "youtube_video"
    except subprocess.CalledProcessError:
        print_colored("⚠️  No se pudo obtener el título, usando nombre genérico", Colors.YELLOW)
        return "youtube_video"
    except Exception as e:
        print_colored(f"⚠️  Error obteniendo título: {e}", Colors.YELLOW)
        return "youtube_video"

def check_dependencies():
    """Verifica que las dependencias estén instaladas"""
    print("🔍 Verificando dependencias...")
    
    dependencies = ["ffmpeg", "yt-dlp"]
    missing = []
    
    for dep in dependencies:
        try:
            # Intentar con rutas comunes en Linux
            possible_paths = [dep, f"/usr/bin/{dep}", f"/usr/local/bin/{dep}"]
            found = False
            
            for path in possible_paths:
                try:
                    subprocess.run([path, "--version"], 
                                 capture_output=True, check=True)
                    found = True
                    break
                except (subprocess.CalledProcessError, FileNotFoundError):
                    continue
            
            if not found:
                missing.append(dep)
        except Exception:
            missing.append(dep)
    
    if missing:
        print_colored(f"❌ Dependencias faltantes: {', '.join(missing)}", Colors.RED)
        print("\n📋 Instrucciones de instalación:")
        for dep in missing:
            if dep == "ffmpeg":
                if platform.system() == "Windows":
                    print("   • ffmpeg: Descargar desde https://ffmpeg.org/download.html")
                else:
                    print("   • ffmpeg: sudo apt install ffmpeg (Ubuntu) o brew install ffmpeg (macOS)")
            elif dep == "yt-dlp":
                print("   • yt-dlp: pip install yt-dlp")
        sys.exit(1)
    def check_dependencies():
        """Verifica que las dependencias estén instaladas"""
    print("🔍 Verificando dependencias...")
    
    dependencies = {
        "ffmpeg": ["/usr/bin/ffmpeg", "ffmpeg"],
        "yt-dlp": ["yt-dlp"]
    }
    missing = []
    
    for dep, paths in dependencies.items():
        found = False
        for path in paths:
            try:
                result = subprocess.run([path, "--version"], 
                                     capture_output=True, check=True, timeout=5)
                found = True
                break
            except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
                continue
        
        if not found:
            missing.append(dep)
    
    if missing:
        print_colored(f"❌ Dependencias faltantes: {', '.join(missing)}", Colors.RED)
        print("\n📋 Instrucciones de instalación:")
        for dep in missing:
            if dep == "ffmpeg":
                print("   • ffmpeg: sudo apt install ffmpeg (Ubuntu)")
            elif dep == "yt-dlp":
                print("   • yt-dlp: pip install yt-dlp")
        sys.exit(1)

def setup_faster_whisper():
    """Configura el entorno de Faster-Whisper"""
    try:
        import faster_whisper
        return True
    except ImportError:
        print_colored("📦 Faster-Whisper no encontrado. Instalando...", Colors.YELLOW)
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", "faster-whisper"
            ], check=True)
            print_colored("✅ Faster-Whisper instalado correctamente", Colors.GREEN)
            return True
        except subprocess.CalledProcessError:
            print_colored("❌ Error instalando Faster-Whisper", Colors.RED)
            print("Intenta manualmente: pip install faster-whisper")
            return False

def download_audio(url, output_path):
    """Descarga audio desde YouTube"""
    print("⬇️  Descargando audio desde YouTube...")
    
    # Configurar argumentos de yt-dlp
    cmd = [
        "yt-dlp",
        "-x", "--audio-format", "mp3",
        "--audio-quality", "0",
        "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "--extractor-retries", "3",
        "--fragment-retries", "3",
        "-o", str(output_path / "in.%(ext)s"),
        url
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError:
        # Intentar con formato alternativo
        print("⚠️  Reintentando con formato alternativo...")
        cmd = [
            "yt-dlp",
            "-f", "bestaudio/best",
            "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "-o", str(output_path / "in.%(ext)s"),
            url
        ]
        subprocess.run(cmd, check=True)
    
    # Buscar archivo descargado
    downloaded_files = list(output_path.glob("in.*"))
    if not downloaded_files:
        raise FileNotFoundError("No se pudo descargar el archivo")
    
    return downloaded_files[0]

def convert_to_mp3(input_file, output_file):
    """Convierte archivo de audio a MP3"""
    print("🔄 Convirtiendo a MP3...")
    
    cmd = [
        "ffmpeg", "-y",
        "-i", str(input_file),
        "-vn", "-c:a", "libmp3lame", "-q:a", "0",
        str(output_file)
    ]
    
    subprocess.run(cmd, check=True, capture_output=True, 
                  stdin=subprocess.DEVNULL)

def trim_audio(input_file, output_file, start_time=None, end_time=None):
    """Recorta audio según los tiempos especificados"""
    if not start_time and not end_time:
        return input_file
    
    print(f"✂️  Aplicando recorte {start_time or '00:00:00'} - {end_time or 'fin'}...")
    
    cmd = ["ffmpeg", "-y", "-i", str(input_file)]
    
    if start_time:
        cmd.extend(["-ss", start_time])
    if end_time:
        cmd.extend(["-to", end_time])
    
    cmd.extend(["-c", "copy", str(output_file)])
    
    subprocess.run(cmd, check=True, capture_output=True,
                  stdin=subprocess.DEVNULL)
    
    return output_file

def transcribe_audio(audio_file, model_size, language, device, word_timestamps, output_dir):
    """Transcribe audio usando Faster-Whisper"""
    from faster_whisper import WhisperModel
    
    print(f"🤖 Cargando modelo {model_size} en {device}...")
    
    # Configurar compute_type según el dispositivo
    if device == "cuda":
        compute_type = "float16"
    else:
        compute_type = "int8"
    
    try:
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
    except Exception as e:
        print_colored(f"⚠️  Error cargando modelo en {device}, probando con CPU...", Colors.YELLOW)
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        device = "cpu"
    
    print("🎵 Analizando audio...")
    
    # Obtener duración del audio
    try:
        result = subprocess.run([
            'ffprobe', '-v', 'quiet', '-show_entries', 
            'format=duration', '-of', 'csv=p=0', str(audio_file)
        ], capture_output=True, text=True)
        duration = float(result.stdout.strip())
        print(f"⏱️  Duración detectada: {duration:.1f} segundos")
    except:
        duration = 0
    
    print("🚀 Iniciando transcripción...")
    
    # Transcribir
    segments, info = model.transcribe(
        str(audio_file),
        language=language,
        word_timestamps=word_timestamps
    )
    
    # Procesar segmentos
    segments_list = list(segments)
    total_segments = len(segments_list)
    
    print(f"\n📝 Procesando {total_segments} segmentos...")
    
    # Inicializar contenidos
    transcript_text = ""
    srt_content = ""
    vtt_content = "WEBVTT\n\n"
    json_data = {
        "text": "",
        "segments": [],
        "language": info.language,
        "language_probability": info.language_probability,
        "duration": info.duration,
        "model": model_size,
        "word_timestamps": word_timestamps
    }
    
    # Procesar cada segmento
    for i, segment in enumerate(segments_list):
        # Mostrar progreso cada 5 segmentos
        if i % 5 == 0 or i == total_segments - 1:
            percentage = ((i + 1) * 100) // total_segments
            completed = ((i + 1) * 20) // total_segments
            remaining = 20 - completed
            bar = "█" * completed + "░" * remaining
            print(f"\rTranscribiendo: [{bar}] {percentage}% ({i+1}/{total_segments})", 
                  end="", flush=True)
        
        start_time = segment.start
        end_time = segment.end
        text = segment.text.strip()
        
        # Texto plano
        transcript_text += text + " "
        
        # SRT
        start_srt = format_time_srt(start_time)
        end_srt = format_time_srt(end_time)
        srt_content += f"{i+1}\n{start_srt} --> {end_srt}\n{text}\n\n"
        
        # VTT
        start_vtt = format_time_vtt(start_time)
        end_vtt = format_time_vtt(end_time)
        vtt_content += f"{start_vtt} --> {end_vtt}\n{text}\n\n"
        
        # JSON - Preparar datos del segmento
        segment_data = {
            "id": i,
            "start": start_time,
            "end": end_time,
            "text": text,
            "duration": end_time - start_time
        }
        
        # Agregar palabras si están disponibles
        if word_timestamps and hasattr(segment, 'words') and segment.words:
            segment_data["words"] = []
            for word in segment.words:
                segment_data["words"].append({
                    "word": word.word,
                    "start": word.start,
                    "end": word.end,
                    "probability": word.probability
                })
        
        json_data["segments"].append(segment_data)
    
    print()  # Nueva línea después de la barra de progreso
    
    # Completar texto en JSON
    json_data["text"] = transcript_text.strip()
    
    print("💾 Guardando archivos...")
    
    # Guardar archivos
    base_name = "transcripcion"
    
    with open(output_dir / f"{base_name}.txt", "w", encoding="utf-8") as f:
        f.write(transcript_text.strip())
    
    with open(output_dir / f"{base_name}.srt", "w", encoding="utf-8") as f:
        f.write(srt_content)
    
    with open(output_dir / f"{base_name}.vtt", "w", encoding="utf-8") as f:
        f.write(vtt_content)
    
    with open(output_dir / f"{base_name}.json", "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
    
    print_colored("✅ Transcripción completada!", Colors.GREEN)
    print(f"🗣️  Idioma detectado: {info.language} (confianza: {info.language_probability:.1%})")
    print(f"⏱️  Duración procesada: {info.duration:.1f} segundos")
    print(f"📊 Total de segmentos: {total_segments}")
    
    return info

def format_time_srt(seconds):
    """Formatea tiempo para subtítulos SRT"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millisecs = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"

def format_time_vtt(seconds):
    """Formatea tiempo para subtítulos VTT"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"

def create_info_file(output_dir, input_source, model, language, device, 
                    word_timestamps, folder_name, start_time=None, end_time=None):
    """Crea archivo de información con metadatos"""
    info_file = output_dir / "info.txt"
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    with open(info_file, 'w', encoding='utf-8') as f:
        f.write("INFORMACIÓN DE TRANSCRIPCIÓN\n")
        f.write("==========================\n\n")
        f.write(f"📅 Fecha: {timestamp}\n")
        f.write(f"🎯 Fuente: {input_source}\n")
        f.write(f"🤖 Modelo: {model}\n")
        f.write(f"🗣️  Idioma: {language}\n")
        f.write(f"💻 Dispositivo: {device}\n")
        f.write(f"⏱️  Timestamps por palabra: {word_timestamps}\n")
        f.write(f"📁 Carpeta: {folder_name}\n\n")
        
        f.write("ARCHIVOS GENERADOS:\n")
        f.write("📄 transcripcion.txt - Texto plano\n")
        f.write("🎬 transcripcion.srt - Subtítulos estándar\n")
        f.write("🌐 transcripcion.vtt - Subtítulos web\n")
        f.write("📊 transcripcion.json - Datos estructurados con timestamps\n")
        f.write("🎵 audio_original.mp3 - Audio procesado\n")
        f.write("📋 info.txt - Este archivo de metadatos\n\n")
        
        if start_time or end_time:
            f.write(f"✂️  Recorte aplicado: {start_time or '00:00:00'} - {end_time or 'fin'}\n\n")
        
        f.write("TAMAÑOS DE ARCHIVO:\n")
        for file_pattern in ["*.txt", "*.srt", "*.vtt", "*.json"]:
            for file_path in output_dir.glob(file_pattern):
                size = file_path.stat().st_size
                if size < 1024:
                    size_str = f"{size}B"
                elif size < 1024*1024:
                    size_str = f"{size/1024:.1f}KB"
                else:
                    size_str = f"{size/(1024*1024):.1f}MB"
                f.write(f"{file_path.name}: {size_str}\n")

def main():
    parser = argparse.ArgumentParser(
        description="Transcripción de audio/video usando Faster-Whisper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python transcribir_fast.py "https://www.youtube.com/watch?v=v1SrD2cqj6o"
  python transcribir_fast.py -m base -o ~/mis_transcripciones entrevista.mp4
  python transcribir_fast.py -s 00:00:30 -e 00:02:30 charla.mp3
  python transcribir_fast.py -d cuda video.mp4  # Para usar GPU
        """
    )
    
    parser.add_argument("input", help="URL de YouTube o archivo local")
    parser.add_argument("-m", "--model", default="small", 
                       choices=["tiny", "base", "small", "medium", "large"],
                       help="Modelo Whisper (por defecto: small)")
    parser.add_argument("-l", "--lang", default="es",
                       help="Idioma (por defecto: es)")
    parser.add_argument("-o", "--outdir", type=Path,
                       default=Path.home() / "transcripciones",
                       help="Carpeta base de salida")
    parser.add_argument("-s", "--start", help="Tiempo de inicio (HH:MM:SS)")
    parser.add_argument("-e", "--end", help="Tiempo de fin (HH:MM:SS)")
    parser.add_argument("-w", "--words", action="store_true",
                       help="Timestamps por palabra (más lento)")
    parser.add_argument("-d", "--device", default="auto",
                       choices=["cpu", "cuda", "auto"],
                       help="Dispositivo (por defecto: auto)")
    
    args = parser.parse_args()
    
    # Verificar dependencias
    # check_dependencies() # Bypass temporal
    print("🔍 Saltando verificación...") 
    
    # Configurar Faster-Whisper
    if not setup_faster_whisper():
        sys.exit(1)
    
    # Determinar dispositivo
    device = args.device
    if device == "auto":
        try:
            import torch
            device = "cuda" if torch.cuda.is_available() else "cpu"
        except ImportError:
            device = "cpu"
    
    # Crear nombre de carpeta con timestamp
    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    
    # Determinar nombre del archivo/video
    input_path = args.input
    if input_path.startswith(('http://', 'https://')):
        video_name = get_youtube_title(input_path)
        folder_name = f"{timestamp}_{video_name}"
    else:
        file_path = Path(input_path)
        if not file_path.exists():
            print_colored(f"❌ Archivo no encontrado: {input_path}", Colors.RED)
            sys.exit(1)
        
        clean_name = clean_filename(file_path.stem)
        folder_name = f"{timestamp}_{clean_name}"
    
    # Crear directorio de salida
    output_dir = args.outdir / folder_name
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📁 Carpeta de trabajo: {output_dir}")
    
    # Crear directorio temporal
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        
        # Paso 1: Descargar/Convertir audio
        show_progress(1, 4, "Procesando entrada...")
        print()
        
        if input_path.startswith(('http://', 'https://')):
            # Descargar desde YouTube
            audio_file = download_audio(input_path, tmp_path)
            # Copiar audio original
            shutil.copy2(audio_file, output_dir / "audio_original.mp3")
        else:
            # Archivo local
            input_file = Path(input_path)
            audio_file = tmp_path / "in.mp3"
            
            if input_file.suffix.lower() == '.mp3':
                shutil.copy2(input_file, audio_file)
            else:
                convert_to_mp3(input_file, audio_file)
            
            # Copiar archivo original
            shutil.copy2(input_file, output_dir / input_file.name)
        
        # Paso 2: Recorte opcional
        audio_to_transcribe = audio_file
        if args.start or args.end:
            show_progress(2, 4, f"Aplicando recorte {args.start or '00:00:00'} - {args.end or 'fin'}...")
            print()
            
            cut_file = tmp_path / "cut.mp3"
            audio_to_transcribe = trim_audio(audio_file, cut_file, args.start, args.end)
        
        # Paso 3: Transcripción
        show_progress(3, 4, "Preparando transcripción...")
        print()
        
        info = transcribe_audio(
            audio_to_transcribe, args.model, args.lang, 
            device, args.words, output_dir
        )
        
        # Paso 4: Generar archivo de información
        show_progress(4, 4, "Generando metadatos...")
        print()
        
        create_info_file(
            output_dir, input_path, args.model, args.lang,
            device, args.words, folder_name, args.start, args.end
        )
    
    print()
    print_colored("🎉 ¡TRANSCRIPCIÓN COMPLETADA!", Colors.GREEN)
    print(f"📁 Todos los archivos están en: {output_dir}")
    print(f"📋 Ver metadatos: {output_dir / 'info.txt'}")
    print()
    print_colored("📊 Velocidad mejorada con Faster-Whisper (4-10x más rápido)", Colors.CYAN)
    print_colored("🚀 Organización automática por fecha y nombre", Colors.CYAN)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_colored("\n\n❌ Transcripción cancelada por el usuario", Colors.YELLOW)
        sys.exit(1)
    except Exception as e:
        print_colored(f"\n\n❌ Error inesperado: {e}", Colors.RED)
        sys.exit(1)
