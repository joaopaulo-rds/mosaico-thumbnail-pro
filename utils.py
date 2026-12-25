import os
import sys
import shutil
import subprocess
import urllib.request
import zipfile
import tempfile
import psutil
import ctypes
import glob

FFMPEG_DOWNLOAD_URL = "https://github.com/GyanD/codexffmpeg/releases/download/7.0.2/ffmpeg-7.0.2-essentials_build.zip"

SUPPORTED_EXTENSIONS = (
    '.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm',
    '.m4v', '.ts', '.m2ts', '.mts', '.vob', '.3gp', '.mpg',
    '.mpeg', '.divx', '.asf', '.ogv'
)

def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def get_resource_path(relative_path):
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(get_app_dir(), relative_path)

def get_ffmpeg_cmd():
    app_dir = get_app_dir()
    local = os.path.join(app_dir, "ffmpeg.exe")
    if os.path.exists(local):
        return local
    return "ffmpeg"

def get_ffprobe_cmd():
    app_dir = get_app_dir()
    local = os.path.join(app_dir, "ffprobe.exe")
    if os.path.exists(local):
        return local
    return "ffprobe"

def check_ffmpeg_installed():
    app_dir = get_app_dir()
    local_ffmpeg = os.path.join(app_dir, "ffmpeg.exe")
    local_ffprobe = os.path.join(app_dir, "ffprobe.exe")
    
    if os.path.exists(local_ffmpeg) and os.path.exists(local_ffprobe):
        return True

    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    return bool(ffmpeg_path and ffprobe_path)

_HW_UNCHECKED = object()
_cached_hw_encoders = _HW_UNCHECKED
_nvidia_smi_unavailable = False


def get_nvidia_gpu_stats():
    """
    Lê temperatura (°C) e uso do encoder de vídeo (%) da GPU NVIDIA via nvidia-smi.
    Retorna {"temp_c": int, "enc_pct": int} ou None se não disponível.
    """
    global _nvidia_smi_unavailable
    if _nvidia_smi_unavailable:
        return None
    try:
        flags = 0x08000000 if sys.platform == "win32" else 0
        res = subprocess.run(
            ["nvidia-smi", "--query-gpu=temperature.gpu,utilization.encoder", "--format=csv,noheader,nounits"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            creationflags=flags,
            timeout=2,
        )
        if res.returncode != 0 or not res.stdout.strip():
            return None
        first_line = res.stdout.strip().splitlines()[0]
        parts = [p.strip() for p in first_line.split(",")]
        if len(parts) < 2:
            return None
        return {"temp_c": int(float(parts[0])), "enc_pct": int(float(parts[1]))}
    except FileNotFoundError:
        _nvidia_smi_unavailable = True
        return None
    except Exception:
        return None


def get_performance_profile(speed_mode="normal"):
    """
    Retorna o perfil de desempenho seguro para o modo escolhido:
    - normal: ~50% CPU, prioridade abaixo do normal, 4 workers de mosaico, sem GPU
    - fast:   ~75% CPU (reserva >=1 núcleo), prioridade normal, até 8 workers, GPU permitida
    - turbo:  ~85-90% CPU (reserva 1-2 núcleos), prioridade normal, até 12 workers, GPU permitida
    """
    mode = str(speed_mode or "normal").lower().strip()
    total_cores = os.cpu_count() or 4

    if mode == "fast":
        ffmpeg_threads = max(2, min(total_cores - 1, int(round(total_cores * 0.75))))
        mosaic_workers = min(8, max(4, total_cores - 1))
        return {
            "mode": "fast",
            "ffmpeg_threads": ffmpeg_threads,
            "mosaic_workers": mosaic_workers,
            "priority_class": "normal",
            "allow_gpu": True,
        }
    elif mode == "turbo":
        reserve = 2 if total_cores >= 8 else 1
        ffmpeg_threads = max(2, total_cores - reserve)
        mosaic_workers = min(8, max(6, total_cores - reserve))
        return {
            "mode": "turbo",
            "ffmpeg_threads": ffmpeg_threads,
            "mosaic_workers": mosaic_workers,
            "priority_class": "normal",
            "allow_gpu": True,
        }

    return {
        "mode": "normal",
        "ffmpeg_threads": max(2, total_cores // 2),
        "mosaic_workers": 4,
        "priority_class": "below_normal",
        "allow_gpu": False,
    }


def get_optimal_ffmpeg_threads():
    return get_performance_profile("normal")["ffmpeg_threads"]

def get_free_disk_space_bytes(path):
    """
    Retorna o espaço livre em bytes na unidade de disco onde o caminho está localizado.
    """
    try:
        target_dir = os.path.dirname(os.path.abspath(path))
        if not os.path.exists(target_dir):
            target_dir = get_app_dir()
        _, _, free = shutil.disk_usage(target_dir)
        return free
    except Exception:
        return 10 * 1024 * 1024 * 1024

def cleanup_leftover_temp_files():
    """
    Remove arquivos temporários residuais (%TEMP%/thumb_frames_* e ffmpeg_log_*)
    para garantir que o disco não fique poluído com o tempo.
    """
    temp_root = tempfile.gettempdir()
    try:
        for p in glob.glob(os.path.join(temp_root, "thumb_frames_*")):
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
        for f in glob.glob(os.path.join(temp_root, "ffmpeg_log_*.txt")):
            if os.path.isfile(f):
                try:
                    os.remove(f)
                except Exception:
                    pass
    except Exception as e:
        print(f"Aviso na limpeza de temporários: {e}")

def get_hardware_encoder_display_name(encoder_name):
    mapping = {
        "h264_nvenc": "NVIDIA NVENC",
        "hevc_nvenc": "NVIDIA NVENC",
        "h264_qsv": "Intel QuickSync",
        "hevc_qsv": "Intel QuickSync",
        "h264_amf": "AMD AMF",
        "hevc_amf": "AMD AMF",
    }
    return mapping.get(encoder_name, "")


def detect_hardware_encoders(force_refresh=False):
    """Detecta encoders GPU funcionais para H.264 e H.265 (HEVC)."""
    global _cached_hw_encoders
    if not force_refresh and _cached_hw_encoders is not _HW_UNCHECKED:
        return dict(_cached_hw_encoders)

    result = {"h264": None, "h265": None}
    if not check_ffmpeg_installed():
        _cached_hw_encoders = dict(result)
        return result

    ffmpeg = get_ffmpeg_cmd()
    flags = get_process_creation_flags("below_normal")

    try:
        res = subprocess.run(
            [ffmpeg, "-encoders"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=flags,
            timeout=10,
        )
        out = res.stdout.lower()
    except Exception:
        _cached_hw_encoders = dict(result)
        return result

    candidates = {
        "h264": ("h264_nvenc", "h264_qsv", "h264_amf"),
        "h265": ("hevc_nvenc", "hevc_qsv", "hevc_amf"),
    }
    for codec_key, enc_list in candidates.items():
        for enc in enc_list:
            if enc not in out:
                continue
            try:
                test_cmd = [
                    ffmpeg, "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.1",
                    "-frames:v", "1", "-pix_fmt", "yuv420p",
                    "-c:v", enc, "-f", "null", "-",
                ]
                test_res = subprocess.run(
                    test_cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=flags,
                    timeout=8,
                )
                if test_res.returncode == 0:
                    result[codec_key] = enc
                    break
            except Exception:
                continue

    _cached_hw_encoders = dict(result)
    return dict(result)


def detect_hardware_encoder(force_refresh=False):
    return detect_hardware_encoders(force_refresh).get("h264")

def refresh_windows_thumbnail_cache(file_path):
    if sys.platform == "win32":
        try:
            SHCNE_UPDATEITEM = 0x00002000
            SHCNE_ASSOCCHANGED = 0x08000000
            SHFMT_PATHW = 0x0005
            abs_path = os.path.abspath(file_path)
            ctypes.windll.shell32.SHChangeNotify(SHCNE_UPDATEITEM, SHFMT_PATHW, abs_path, None)
            ctypes.windll.shell32.SHChangeNotify(SHCNE_ASSOCCHANGED, 0, None, None)
        except Exception as e:
            print(f"Erro ao notificar o Windows Shell: {e}")

def download_and_extract_ffmpeg(progress_callback=None):
    from i18n import t
    app_dir = get_app_dir()
    zip_temp_path = os.path.join(tempfile.gettempdir(), "ffmpeg_download.zip")
    
    try:
        if progress_callback:
            progress_callback(10, t("dl_connecting"))

        def _reporthook(blocknum, blocksize, totalsize):
            if totalsize > 0 and progress_callback:
                downloaded = blocknum * blocksize
                percent = int(10 + (downloaded / totalsize) * 70)
                percent = min(percent, 80)
                mb_downloaded = downloaded / (1024 * 1024)
                mb_total = totalsize / (1024 * 1024)
                progress_callback(percent, t("dl_downloading", downloaded=mb_downloaded, total=mb_total))

        urllib.request.urlretrieve(FFMPEG_DOWNLOAD_URL, zip_temp_path, reporthook=_reporthook)

        if progress_callback:
            progress_callback(85, t("dl_extracting"))

        extracted_count = 0
        with zipfile.ZipFile(zip_temp_path, 'r') as zip_ref:
            for file_info in zip_ref.infolist():
                filename = os.path.basename(file_info.filename)
                if filename.lower() in ("ffmpeg.exe", "ffprobe.exe"):
                    target_path = os.path.join(app_dir, filename)
                    with zip_ref.open(file_info) as source, open(target_path, "wb") as target:
                        shutil.copyfileobj(source, target)
                    extracted_count += 1

        if progress_callback:
            progress_callback(100, t("dl_done"))

        return extracted_count >= 2
    except Exception as e:
        print(f"Erro ao baixar/extrair FFmpeg: {e}")
        raise e
    finally:
        if os.path.exists(zip_temp_path):
            try:
                os.remove(zip_temp_path)
            except Exception:
                pass

def get_file_dates(file_path):
    stat_info = os.stat(file_path)
    return stat_info.st_atime, stat_info.st_mtime

def restore_file_dates(file_path, atime, mtime):
    try:
        os.utime(file_path, (atime, mtime))
        return True
    except Exception as e:
        print(f"Erro ao restaurar datas em {file_path}: {e}")
        return False

def format_bytes(size_in_bytes):
    if size_in_bytes is None or size_in_bytes < 0:
        return "0 B"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_in_bytes < 1024.0:
            return f"{size_in_bytes:.2f} {unit}"
        size_in_bytes /= 1024.0
    return f"{size_in_bytes:.2f} PB"

def format_seconds(seconds):
    if seconds is None or seconds < 0:
        return "00:00"
    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"

def get_process_creation_flags(priority_class="below_normal"):
    flags = 0
    if sys.platform == "win32":
        CREATE_NO_WINDOW = 0x08000000
        if priority_class == "normal":
            flags = 0x00000020 | CREATE_NO_WINDOW  # NORMAL_PRIORITY_CLASS
        else:
            flags = 0x00004000 | CREATE_NO_WINDOW  # BELOW_NORMAL_PRIORITY_CLASS
    return flags


def get_low_priority_creation_flags():
    return get_process_creation_flags("below_normal")


def apply_process_priority(priority_class="below_normal", pid=None):
    try:
        p = psutil.Process(pid or os.getpid())
        if sys.platform == "win32":
            if priority_class == "normal":
                p.nice(psutil.NORMAL_PRIORITY_CLASS)
            else:
                p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        else:
            p.nice(0 if priority_class == "normal" else 10)
    except Exception as e:
        print(f"Não foi possível ajustar prioridade do processo: {e}")


def apply_low_priority_to_current_process():
    apply_process_priority("below_normal")


def execute_system_post_action(action):
    """Executa uma ação de energia/sessão do sistema ao concluir todas as filas."""
    act = str(action or "none").lower().strip()
    if sys.platform != "win32":
        return False
    try:
        CREATE_NO_WINDOW = 0x08000000
        if act == "shutdown":
            subprocess.Popen(["shutdown", "/s", "/t", "0"], creationflags=CREATE_NO_WINDOW)
            return True
        if act == "sleep":
            ctypes.windll.powrprof.SetSuspendState(False, False, False)
            return True
        if act == "hibernate":
            subprocess.Popen(["shutdown", "/h"], creationflags=CREATE_NO_WINDOW)
            return True
        if act == "lock":
            ctypes.windll.user32.LockWorkStation()
            return True
    except Exception as e:
        print(f"Erro ao executar ação pós-fila ({act}): {e}")
        return False
    return False
