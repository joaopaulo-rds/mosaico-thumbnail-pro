import os
import sys
import json
import time
import shutil
import tempfile
import subprocess
import queue
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from PySide6.QtCore import QThread, Signal, QMutex, QWaitCondition
from PIL import Image, ImageDraw, ImageFont

class VideoSkippedException(Exception):
    """Exceção levantada quando o usuário solicita pular o vídeo atual."""
    pass

from utils import (
    get_file_dates,
    restore_file_dates,
    format_bytes,
    format_seconds,
    get_performance_profile,
    get_process_creation_flags,
    apply_process_priority,
    detect_hardware_encoder,
    get_nvidia_gpu_stats,
    get_low_priority_creation_flags,
    apply_low_priority_to_current_process,
    get_ffmpeg_cmd,
    get_ffprobe_cmd,
    get_optimal_ffmpeg_threads,
    refresh_windows_thumbnail_cache,
    get_free_disk_space_bytes,
    cleanup_leftover_temp_files,
    get_resource_path
)
from i18n import t

def probe_video(video_path):
    flags = get_low_priority_creation_flags()
    cmd = [
        get_ffprobe_cmd(),
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        video_path
    ]
    
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=flags,
            timeout=25,
            check=True
        )
        data = json.loads(result.stdout)
        
        format_info = data.get("format", {})
        try:
            duration = float(format_info.get("duration") or 0)
        except (ValueError, TypeError):
            duration = 0.0
        size = int(format_info.get("size", os.path.getsize(video_path)))
        
        tags = format_info.get("tags", {})
        comment_tag = str(tags.get("comment", "")).lower()
        encoder_tag = str(tags.get("encoder", "")).lower()
        title_tag = str(tags.get("title", "")).lower()
        
        is_already_compressed = (
            "mosaicothumbnailpro" in comment_tag or
            "mosaicothumbnailpro" in encoder_tag or
            "mosaicothumbnailpro" in title_tag
        )
        
        width = 0
        height = 0
        fps = 30.0
        vcodec = t("unknown")
        acodec = t("none")
        has_invalid_color = False
        
        def _parse_fps(rate_str):
            try:
                if not rate_str or rate_str in ("0/0", "N/A"):
                    return None
                if "/" in rate_str:
                    n, d = rate_str.split("/", 1)
                    d_f = float(d)
                    if d_f <= 0:
                        return None
                    val = float(n) / d_f
                else:
                    val = float(rate_str)
                if 1.0 <= val <= 240.0:
                    return val
            except Exception:
                pass
            return None

        for stream in data.get("streams", []):
            codec_type = stream.get("codec_type")
            if codec_type == "video" and width == 0:
                width = int(stream.get("width", 0))
                height = int(stream.get("height", 0))
                vcodec = stream.get("codec_name", "h264").upper()
                parsed = _parse_fps(stream.get("avg_frame_rate")) or _parse_fps(stream.get("r_frame_rate"))
                if parsed:
                    fps = parsed
                c_fields = (
                    str(stream.get("color_space", "")).lower(),
                    str(stream.get("color_transfer", "")).lower(),
                    str(stream.get("color_primaries", "")).lower(),
                    str(stream.get("color_range", "")).lower(),
                )
                has_invalid_color = any(v == "reserved" for v in c_fields)
            elif codec_type == "audio" and acodec == t("none"):
                acodec = stream.get("codec_name", "aac").upper()
                
        return {
            "duration": duration,
            "size": size,
            "width": width,
            "height": height,
            "fps": fps,
            "vcodec": vcodec,
            "acodec": acodec,
            "is_already_compressed": is_already_compressed,
            "has_invalid_color": has_invalid_color
        }
    except Exception as e:
        print(f"Erro no probe do vídeo {video_path}: {e}")
        file_size = os.path.getsize(video_path) if os.path.exists(video_path) else 0
        return {
            "duration": 0,
            "size": file_size,
            "width": 1920,
            "height": 1080,
            "fps": 30.0,
            "vcodec": "N/A",
            "acodec": "N/A",
            "is_already_compressed": False,
            "has_invalid_color": False
        }

def _get_color_fix_bsf(meta_info):
    """
    Corrige metadados VUI inválidos (ex.: color_space/transfer/primaries='reserved',
    comuns em vídeos HLS/videojs) que fazem o FFmpeg 7+ falhar com 'Invalid color range'.
    """
    if not meta_info or not meta_info.get("has_invalid_color"):
        return None
    vcodec = str(meta_info.get("vcodec", "")).lower()
    if vcodec in ("h264", "avc", "avc1"):
        return "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0"
    if vcodec in ("hevc", "h265"):
        return "hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0"
    return None

def _extract_frame_task(task_args):
    i, ts, video_path, frame_path, flags = task_args[:5]
    color_bsf = task_args[5] if len(task_args) > 5 else None
    # Adicionado -threads 1 para evitar picos de 100% de CPU quando vários quadros são extraídos em paralelo
    cmd = [
        get_ffmpeg_cmd(),
        "-err_detect", "ignore_err",
        "-fflags", "+genpts+discardcorrupt",
        "-ss", str(ts),
        "-threads", "1",
    ]
    if color_bsf:
        cmd.extend(["-bsf:v", color_bsf])
    cmd.extend([
        "-i", video_path,
        "-vframes", "1",
        "-q:v", "2",
        "-y",
        frame_path
    ])
    try:
        subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=flags,
            timeout=30
        )
    except Exception:
        pass
    if os.path.exists(frame_path) and os.path.getsize(frame_path) > 0:
        return (i, frame_path, ts)
    return None

def get_unique_mosaic_path(base_dir, base_name, ext, on_conflict="overwrite"):
    """
    Gera o caminho de saída da imagem mosaico.
    Se on_conflict == 'overwrite': sempre salva como 'Nome_mosaico.ext'.
    Se on_conflict == 'number': se já existir, busca 'Nome_mosaico_1.ext', 'Nome_mosaico_2.ext', etc.
    """
    clean_ext = ext.lstrip(".").lower()
    candidate = os.path.join(base_dir, f"{base_name}_mosaico.{clean_ext}")
    if on_conflict != "number" or not os.path.exists(candidate):
        return candidate
    counter = 1
    while True:
        candidate = os.path.join(base_dir, f"{base_name}_mosaico_{counter}.{clean_ext}")
        if not os.path.exists(candidate):
            return candidate
        counter += 1

def generate_mosaic(video_path, output_jpg_path, rows, cols, meta_info, progress_callback=None, cancel_checker=None, image_format="jpg", quality=95, progress_range=(0, 25), speed_mode="normal"):
    # Detecção automática de vídeo vertical (altura > largura):
    # Se o vídeo for vertical e a grade tiver mais linhas que colunas,
    # inverte automaticamente linhas e colunas para estender o mosaico na horizontal (Paisagem),
    # mantendo exatamente o mesmo número total de miniaturas escolhido pelo usuário:
    is_vertical = meta_info.get("height", 0) > meta_info.get("width", 0)
    if is_vertical and rows > cols:
        rows, cols = cols, rows

    total_frames = rows * cols
    duration = meta_info.get("duration", 0)
    
    if duration <= 0:
        duration = 60
        
    interval = duration / (total_frames + 1)
    timestamps = [(i + 1) * interval for i in range(total_frames)]
    
    profile = get_performance_profile(speed_mode)
    temp_dir = tempfile.mkdtemp(prefix="thumb_frames_")
    flags = get_process_creation_flags(profile["priority_class"])
    
    p_start, p_end = progress_range
    p_span = max(1, p_end - p_start)
    p_extract = int(p_span * 0.7)
    p_stitch = p_span - p_extract
    
    try:
        color_bsf = _get_color_fix_bsf(meta_info)
        tasks = []
        for i, ts in enumerate(timestamps):
            frame_path = os.path.join(temp_dir, f"frame_{i:03d}.jpg")
            tasks.append((i, ts, video_path, frame_path, flags, color_bsf))

        frame_results = [None] * total_frames
        completed_count = 0
        
        with ThreadPoolExecutor(max_workers=profile["mosaic_workers"]) as executor:
            future_to_idx = {executor.submit(_extract_frame_task, t): t[0] for t in tasks}
            for future in as_completed(future_to_idx):
                if cancel_checker and cancel_checker():
                    executor.shutdown(wait=False, cancel_futures=True)
                    raise InterruptedError(t("err_cancelled"))
                res = future.result()
                if res:
                    idx, f_path, ts = res
                    frame_results[idx] = (f_path, ts)
                completed_count += 1
                if progress_callback:
                    pct = p_start + int((completed_count / total_frames) * p_extract)
                    progress_callback(pct, t("proc_extracting", curr=completed_count, total=total_frames))

        frame_files = [f for f in frame_results if f is not None]
        if not frame_files:
            raise RuntimeError(t("err_no_frames"))

        aspect_ratio = meta_info["height"] / meta_info["width"] if meta_info.get("width", 0) > 0 else (16 / 9 if is_vertical else 9 / 16)
        
        if is_vertical:
            # Em vídeos verticais (9:16), limitamos a altura para evitar mosaicos de 7000px de altura
            thumb_height = 360
            thumb_width = max(120, int(thumb_height / aspect_ratio))
        else:
            thumb_width = 380
            thumb_height = max(120, int(thumb_width * aspect_ratio))
        
        padding = 12
        header_height = 135
        
        calculated_width = (cols * thumb_width) + ((cols + 1) * padding)
        calculated_height = header_height + (rows * thumb_height) + ((rows + 1) * padding)
        
        # GARANTIA ABSOLUTA DE FORMATO PAISAGEM (Largura > Altura):
        if calculated_width <= calculated_height:
            canvas_width = int(calculated_height * 1.15)
            canvas_height = calculated_height
        else:
            canvas_width = calculated_width
            canvas_height = calculated_height
            
        offset_x = (canvas_width - calculated_width) // 2
        
        canvas = Image.new("RGB", (canvas_width, canvas_height), color=(24, 27, 34))
        draw = ImageDraw.Draw(canvas)
        
        try:
            font_title = ImageFont.truetype("arial.ttf", 29)
            font_info = ImageFont.truetype("arial.ttf", 20)
        except IOError:
            font_title = ImageFont.load_default()
            font_info = ImageFont.load_default()

        # Tamanho do carimbo de tempo calculado proporcionalmente à altura da miniatura,
        # garantindo visibilidade grande, nítida e idêntica tanto em vídeos verticais quanto horizontais:
        target_font_size = max(31, int(thumb_height * 0.1455))
        roboto_font_path = get_resource_path("Roboto-BoldItalic.ttf")
        try:
            if os.path.exists(roboto_font_path):
                font_time = ImageFont.truetype(roboto_font_path, target_font_size)
            else:
                font_time = ImageFont.truetype("arialbi.ttf", target_font_size)
        except IOError:
            try:
                font_time = ImageFont.truetype("arial.ttf", target_font_size)
            except IOError:
                font_time = ImageFont.load_default()

        filename = os.path.basename(video_path)
        size_str = format_bytes(meta_info["size"])
        duration_str = format_seconds(meta_info["duration"])
        res_str = f'{meta_info["width"]}x{meta_info["height"]}'
        
        draw.rectangle([(0, 0), (canvas_width, header_height)], fill=(32, 36, 46))
        draw.line([(0, header_height), (canvas_width, header_height)], fill=(50, 56, 70), width=2)
        
        draw.text((padding, 15), t("mosaic_file", name=filename), fill=(255, 255, 255), font=font_title)
        draw.text((padding, 56), t("mosaic_info", size=size_str, dur=duration_str, res=res_str), fill=(180, 190, 205), font=font_info)
        draw.text((padding, 92), t("mosaic_codecs", vcodec=meta_info["vcodec"], acodec=meta_info["acodec"]), fill=(140, 150, 165), font=font_info)

        placed_idx = 0
        total_extracted = len(frame_files)
        for item_idx, (f_path, ts) in enumerate(frame_files):
            if cancel_checker and cancel_checker():
                raise InterruptedError(t("err_cancelled"))

            try:
                with Image.open(f_path) as img:
                    img.load()
                    img_resized = img.resize((thumb_width, thumb_height), Image.Resampling.LANCZOS)
            except Exception:
                if progress_callback:
                    progress_pct = p_start + p_extract + int(((item_idx + 1) / total_extracted) * p_stitch)
                    progress_callback(progress_pct, t("proc_stitching", curr=item_idx + 1, total=total_frames))
                continue

            row_idx = placed_idx // cols
            col_idx = placed_idx % cols
            placed_idx += 1

            x = offset_x + padding + col_idx * (thumb_width + padding)
            y = header_height + padding + row_idx * (thumb_height + padding)

            canvas.paste(img_resized, (x, y))
            draw.rectangle([(x, y), (x + thumb_width, y + thumb_height)], outline=(60, 66, 80), width=1)
            
            ts_text = format_seconds(ts)
            bbox = font_time.getbbox(ts_text)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            
            # Carimbo de tempo posicionado no canto inferior direito, branco com contorno preto e SEM fundo preto
            margin_right = 8
            margin_bottom = 8
            ts_x = x + thumb_width - tw - bbox[0] - margin_right
            ts_y = y + thumb_height - th - bbox[1] - margin_bottom
            
            stroke_w = max(2, int(target_font_size * 0.07))
            draw.text(
                (ts_x, ts_y),
                ts_text,
                fill=(255, 255, 255),
                font=font_time,
                stroke_width=stroke_w,
                stroke_fill=(0, 0, 0)
            )
            
            if progress_callback:
                progress_pct = p_start + p_extract + int(((item_idx + 1) / total_extracted) * p_stitch)
                progress_callback(progress_pct, t("proc_stitching", curr=item_idx + 1, total=total_frames))

        if placed_idx == 0:
            raise RuntimeError(t("err_no_frames"))

        clean_fmt = str(image_format).lower().replace(".", "").strip()
        if clean_fmt == "png":
            canvas.save(output_jpg_path, "PNG", optimize=True)
        else:
            canvas.save(output_jpg_path, "JPEG", quality=quality)
        return output_jpg_path
        
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

def _clean_ffmpeg_error(raw_stderr: str) -> str:
    """Extrai apenas as linhas finais e relevantes do log do FFmpeg, removendo o cabeçalho técnico de compilação."""
    if not raw_stderr:
        return t("err_ffmpeg_unknown")
    lines = [line.strip() for line in raw_stderr.splitlines() if line.strip()]
    meaningful = [
        l for l in lines
        if not l.startswith("ffmpeg version")
        and not l.startswith("configuration:")
        and not l.startswith("lib")
        and not l.startswith("built with")
    ]
    if meaningful:
        return "\n".join(meaningful[-10:])
    return "\n".join(lines[-10:])

def _kill_process_tree(process):
    """Mata o processo e toda a sua árvore no Windows de forma imediata e forçada."""
    if process is None:
        return
    try:
        process.kill()
    except Exception:
        pass
    try:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(process.pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000 # CREATE_NO_WINDOW
        )
    except Exception:
        pass

def compute_scale_filter(width, height, max_resolution="original"):
    """
    Calcula o filtro de escala seguro apenas quando o lado menor do vídeo excede
    o limite escolhido (preserva proporção e funciona tanto em vídeos horizontais quanto verticais).
    Retorna None se não for necessário redimensionar.
    """
    res = str(max_resolution or "original").lower().strip()
    max_dim = 1080 if res == "1080p" else (720 if res == "720p" else 0)
    if not max_dim or width <= 0 or height <= 0:
        return None
    short_side = min(width, height)
    if short_side <= max_dim:
        return None
    if width >= height:
        return f"scale=-2:{max_dim}"
    return f"scale={max_dim}:-2"


def embed_cover_and_process_video(
    video_path, mosaic_jpg_path, meta_info=None, compress=None,
    progress_callback=None, cancel_checker=None, process_holder=None,
    target_format="mp4", speed_mode="normal", use_gpu=False, hw_encoder=None,
    compression_level="balanced", video_codec="h264", max_resolution="original",
    hw_encoders=None, audio_mode="reencode"
):
    total_duration = meta_info.get("duration", 0) if meta_info else 0
    is_already_compressed = meta_info.get("is_already_compressed", False) if meta_info else False
    atime, mtime = get_file_dates(video_path)
    
    if compress is not None and compression_level == "balanced":
        compression_level = "balanced" if compress else "off"
    compression_level = str(compression_level or "balanced").lower().strip()
    if compression_level not in ("off", "balanced", "strong", "max"):
        compression_level = "balanced"

    video_codec = str(video_codec or "h264").lower().strip()
    if video_codec not in ("h264", "h265"):
        video_codec = "h264"

    max_resolution = str(max_resolution or "original").lower().strip()
    if max_resolution not in ("original", "1080p", "720p"):
        max_resolution = "original"

    if hw_encoders is None and hw_encoder:
        hw_encoders = {"h264": hw_encoder, "h265": None}

    target_format = target_format.lower().strip()
    target_ext = f".{target_format}"
    fmt_upper = target_format.upper()
    
    dir_name, full_name = os.path.split(video_path)
    base_name, ext = os.path.splitext(full_name)
    is_target_format = ext.lower() == target_ext
    
    file_size = meta_info.get("size", os.path.getsize(video_path)) if meta_info else os.path.getsize(video_path)
    free_disk = get_free_disk_space_bytes(video_path)
    required_space = max(2 * 1024 * 1024 * 1024, int(file_size * 1.3))
    
    if free_disk < required_space:
        raise RuntimeError(
            t("err_disk_space", free=format_bytes(free_disk), req=format_bytes(required_space))
        )
    
    tid = threading.get_ident()
    temp_output = os.path.join(dir_name, f"__tmp_{int(time.time() * 1000)}_{tid}{target_ext}")
    final_video_path = os.path.join(dir_name, f"{base_name}{target_ext}")
    
    width = meta_info.get("width", 0) if meta_info else 0
    height = meta_info.get("height", 0) if meta_info else 0
    vf_scale = compute_scale_filter(width, height, max_resolution)
    needs_scale = vf_scale is not None

    cur_vcodec = str(meta_info.get("vcodec", "")).lower() if meta_info else ""
    codec_matches = (
        cur_vcodec in ("hevc", "h265") if video_codec == "h265"
        else cur_vcodec in ("h264", "avc", "avc1")
    )
    can_copy = (
        is_target_format
        and not needs_scale
        and (
            compression_level == "off"
            or (is_already_compressed and codec_matches and compression_level == "balanced")
        )
    )

    profile = get_performance_profile(speed_mode)
    flags = get_process_creation_flags(profile["priority_class"])
    threads = profile["ffmpeg_threads"]
    selected_hw = (hw_encoders or {}).get(video_codec)
    effective_gpu_enc = selected_hw if (use_gpu and profile["allow_gpu"] and selected_hw) else None
    
    stderr_log_path = os.path.join(tempfile.gettempdir(), f"ffmpeg_log_{int(time.time())}_{tid}.txt")
    
    color_bsf = _get_color_fix_bsf(meta_info)
    try:
        if target_format == "mkv":
            cmd = [
                get_ffmpeg_cmd(), "-y",
                "-err_detect", "ignore_err",
                "-fflags", "+genpts+discardcorrupt",
                "-max_error_rate", "1.0",
                "-progress", "pipe:1",
            ]
            if color_bsf:
                cmd.extend(["-bsf:v", color_bsf])
            cmd.extend([
                "-i", video_path,
                "-attach", mosaic_jpg_path,
                "-metadata:s:t", "mimetype=image/jpeg",
                "-metadata:s:t", "filename=cover.jpg",
                "-map", "0:v:0?", "-map", "0:a?",
                "-dn",
                "-avoid_negative_ts", "make_zero",
                "-max_muxing_queue_size", "1024",
                "-metadata", "encoder=MosaicoThumbnailPro",
                "-metadata", "comment=MosaicoThumbnailPro_Compressed",
                "-threads", str(threads)
            ])
        else: # mp4 padrão
            cmd = [
                get_ffmpeg_cmd(), "-y",
                "-err_detect", "ignore_err",
                "-fflags", "+genpts+discardcorrupt",
                "-max_error_rate", "1.0",
                "-progress", "pipe:1",
            ]
            if color_bsf:
                cmd.extend(["-bsf:v", color_bsf])
            cmd.extend([
                "-i", video_path,
                "-i", mosaic_jpg_path
            ])
            cmd.extend(["-map", "0:v:0?", "-map", "0:a?", "-map", "1:v:0"])
            cmd.extend(["-c:v:1", "copy", "-disposition:v:1", "attached_pic"])
            cmd.extend(["-dn"])
            cmd.extend(["-avoid_negative_ts", "make_zero", "-max_muxing_queue_size", "1024"])
            cmd.extend(["-metadata", "encoder=MosaicoThumbnailPro"])
            cmd.extend(["-metadata", "comment=MosaicoThumbnailPro_Compressed"])
            cmd.extend(["-threads", str(threads)])
        
        if can_copy:
            cmd.extend(["-c:v:0", "copy", "-c:a", "copy"])
            if progress_callback:
                progress_callback(30, t("proc_fast_copy_start", fmt=fmt_upper))
        else:
            if target_format == "mp4":
                # Evita 'Packet duration is out of range' / 'Error writing trailer' em vídeos de live com timescale irregular
                cmd.extend(["-video_track_timescale", "90000"])

            if needs_scale:
                cmd.extend(["-filter:v:0", vf_scale])

            if effective_gpu_enc in ("h264_nvenc", "hevc_nvenc"):
                nv_map = {
                    "h264": {"off": ("p4", "22"), "balanced": ("p4", "26"), "strong": ("p6", "28"), "max": ("p7", "31")},
                    "h265": {"off": ("p4", "24"), "balanced": ("p4", "28"), "strong": ("p6", "30"), "max": ("p7", "33")},
                }
                preset, cq = nv_map[video_codec][compression_level]
                cmd.extend([
                    "-c:v:0", effective_gpu_enc,
                    "-preset", preset,
                    "-rc", "vbr",
                    "-cq", cq,
                    "-b:v:0", "0",
                    "-pix_fmt", "yuv420p",
                    "-fps_mode", "vfr"
                ])
            elif effective_gpu_enc in ("h264_qsv", "hevc_qsv"):
                qsv_map = {
                    "h264": {"off": "22", "balanced": "26", "strong": "28", "max": "31"},
                    "h265": {"off": "24", "balanced": "28", "strong": "30", "max": "33"},
                }
                q_val = qsv_map[video_codec][compression_level]
                cmd.extend([
                    "-c:v:0", effective_gpu_enc,
                    "-global_quality", q_val,
                    "-pix_fmt", "yuv420p",
                    "-fps_mode", "vfr"
                ])
            elif effective_gpu_enc in ("h264_amf", "hevc_amf"):
                amf_map = {
                    "h264": {"off": ("balanced", "22"), "balanced": ("speed", "26"), "strong": ("balanced", "28"), "max": ("quality", "31")},
                    "h265": {"off": ("balanced", "24"), "balanced": ("speed", "28"), "strong": ("balanced", "30"), "max": ("quality", "33")},
                }
                qual, qp_val = amf_map[video_codec][compression_level]
                cmd.extend([
                    "-c:v:0", effective_gpu_enc,
                    "-quality", qual,
                    "-rc", "cqp",
                    "-qp_i", qp_val,
                    "-qp_p", qp_val,
                    "-pix_fmt", "yuv420p",
                    "-fps_mode", "vfr"
                ])
            elif video_codec == "h265":
                x265_map = {
                    "off": ("fast", "22"),
                    "balanced": ("fast", "26"),
                    "strong": ("medium", "28"),
                    "max": ("medium", "30"),
                }
                preset, crf_val = x265_map[compression_level]
                cmd.extend([
                    "-c:v:0", "libx265",
                    "-crf", crf_val,
                    "-preset", preset,
                    "-x265-params", f"pools={threads}:log-level=error",
                    "-pix_fmt", "yuv420p",
                    "-fps_mode", "vfr"
                ])
            else:
                x264_map = {
                    "off": ("superfast", "20"),
                    "balanced": ("superfast", "24"),
                    "strong": ("fast", "26"),
                    "max": ("medium", "28"),
                }
                preset, crf_val = x264_map[compression_level]
                cmd.extend([
                    "-c:v:0", "libx264",
                    "-crf", crf_val,
                    "-preset", preset,
                    "-pix_fmt", "yuv420p",
                    "-fps_mode", "vfr"
                ])

            if audio_mode == "copy":
                cmd.extend(["-c:a", "copy"])
            else:
                cmd.extend(["-c:a", "aac", "-af", "aresample=async=1"])

            if target_format == "mp4" and video_codec == "h265":
                cmd.extend(["-tag:v:0", "hvc1"])
                
        cmd.append(temp_output)
        
        with open(stderr_log_path, "w", encoding="utf-8", errors="ignore") as log_file:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=log_file,
                text=True,
                creationflags=flags,
                bufsize=1
            )
            if process_holder:
                process_holder(process)
            
            raw_out_time_us = 0
            max_out_time_us = 0
            frame_count = 0
            total_size_bytes = 0
            speed_val = 1.0
            input_fps = float(meta_info.get("fps", 30.0)) if meta_info else 30.0
            if not (1.0 <= input_fps <= 240.0):
                input_fps = 30.0
            encode_start_time = time.time()
            
            stdout_queue = queue.Queue()
            
            def _reader_thread(pipe, q):
                try:
                    for l in iter(pipe.readline, ''):
                        q.put(l)
                except Exception:
                    pass
                finally:
                    try:
                        pipe.close()
                    except Exception:
                        pass

            reader = threading.Thread(
                target=_reader_thread,
                args=(process.stdout, stdout_queue),
                daemon=True
            )
            reader.start()

            last_heartbeat_time = time.time()
            last_window_time = time.time()
            last_window_out_time_us = 0
            last_window_frames = 0
            last_window_size = 0
            CHECK_WINDOW_SECONDS = 20 # Janela de 20s para aferir progresso real

            while True:
                if cancel_checker:
                    t_before_check = time.time()
                    check_res = cancel_checker()
                    if check_res == "cancel" or check_res is True:
                        _kill_process_tree(process)
                        raise InterruptedError(t("err_cancelled"))
                    elif check_res == "skip":
                        _kill_process_tree(process)
                        raise VideoSkippedException(t("err_skipped"))
                        
                    # Se cancel_checker demorou mais de 0.5s (ex: usuário pausou o app),
                    # reseta os relógios para não disparar o watchdog indevidamente ao despausar:
                    if time.time() - t_before_check > 0.5:
                        last_heartbeat_time = time.time()
                        last_window_time = time.time()
                        last_window_out_time_us = max_out_time_us
                        last_window_frames = frame_count
                        last_window_size = total_size_bytes
                
                ret_code = process.poll()
                
                try:
                    line = stdout_queue.get(timeout=0.5)
                except queue.Empty:
                    line = None
                    
                curr_clock = time.time()
                
                if line is not None:
                    line = line.strip()
                    last_heartbeat_time = curr_clock
                    
                    if line.startswith("frame="):
                        try:
                            frame_count = int(line.split("=")[1].strip())
                        except ValueError:
                            pass
                    elif line.startswith("total_size="):
                        try:
                            total_size_bytes = int(line.split("=")[1].strip())
                        except ValueError:
                            pass
                    elif line.startswith("out_time_us="):
                        try:
                            raw_out_time_us = int(line.split("=")[1].strip())
                            if raw_out_time_us > max_out_time_us:
                                max_out_time_us = raw_out_time_us
                        except ValueError:
                            pass
                    elif line.startswith("speed="):
                        speed_str = line.split("=")[1].replace("x", "").strip()
                        try:
                            speed_val = float(speed_str)
                        except ValueError:
                            pass
                    elif line.startswith("progress="):
                        # Contorna bug do FFmpeg com attached_pic onde out_time_us volta para 40000 (0.04s)
                        if raw_out_time_us <= 100000 and frame_count > 30:
                            est_sec_from_frames = frame_count / input_fps
                            curr_sec = max(max_out_time_us / 1000000.0, est_sec_from_frames)
                            disp_speed_val = curr_sec / max(0.5, curr_clock - encode_start_time)
                        else:
                            curr_sec = max_out_time_us / 1000000.0
                            disp_speed_val = speed_val

                        if total_duration > 0:
                            enc_ratio = min(1.0, max(0.0, curr_sec / total_duration))
                            pct = 25 + int(enc_ratio * 70)
                            
                            rem_sec = max(0.0, total_duration - curr_sec)
                            if disp_speed_val > 0.05:
                                item_eta = int(rem_sec / disp_speed_val)
                            else:
                                item_eta = int(rem_sec)
                                
                            if progress_callback:
                                speed_disp = f"{disp_speed_val:.1f}x"
                                pct_disp = int(enc_ratio * 100)
                                status_msg = t("proc_fast_copy") if (can_copy) else t("proc_converting", fmt=fmt_upper, pct=pct_disp, speed=speed_disp)
                                progress_callback(pct, status_msg, item_eta)
                else:
                    if ret_code is not None and stdout_queue.empty():
                        break

                # === CÃO DE GUARDA DE TEMPO REAL (WATCHDOG INTELIGENTE) ===
                # 1. Se o FFmpeg parar de responder por completo (silêncio total no pipe por > 35s)
                if (curr_clock - last_heartbeat_time) > 35:
                    _kill_process_tree(process)
                    raise RuntimeError(t("err_watchdog_silence"))

                # 2. Só considera travado se TODOS os indicadores pararem por 20s
                #    (tempo, quadros e tamanho em bytes gravados)
                if (curr_clock - last_window_time) >= CHECK_WINDOW_SECONDS:
                    video_advanced_us = max_out_time_us - last_window_out_time_us
                    frames_advanced = frame_count - last_window_frames
                    size_advanced = total_size_bytes - last_window_size
                    if frames_advanced < 10 and size_advanced < 32768 and video_advanced_us < 800000 and speed_val < 0.2:
                        _kill_process_tree(process)
                        raise RuntimeError(
                            t("err_watchdog_stalled", speed=speed_val, secs=CHECK_WINDOW_SECONDS)
                        )
                    last_window_time = curr_clock
                    last_window_out_time_us = max_out_time_us
                    last_window_frames = frame_count
                    last_window_size = total_size_bytes
            
        if process.returncode != 0:
            stderr_out = ""
            if os.path.exists(stderr_log_path):
                with open(stderr_log_path, "r", encoding="utf-8", errors="ignore") as log_file:
                    stderr_out = log_file.read()

            is_audio_filter_or_decode_err = any(
                marker in stderr_out
                for marker in (
                    "Parsed_aresample",
                    "Rematrix is needed",
                    "[af#",
                    "[dec:aac",
                    "Error submitting packet to decoder",
                    "Reconfiguring filter graph because audio parameters changed",
                )
            )
            cur_acodec = str(meta_info.get("acodec", "")).lower() if meta_info else ""
            audio_copy_compatible = (
                target_format == "mkv"
                or cur_acodec in ("aac", "mp3", "ac3", "eac3", "alac", "opus", "flac", "mp2", "none", "n/a", "")
            )
            if not can_copy and audio_mode != "copy" and is_audio_filter_or_decode_err and audio_copy_compatible:
                print(f"Aviso: erro no decodificador/filtro de áudio em {video_path}. Tentando novamente com cópia direta do áudio (-c:a copy)...")
                if os.path.exists(temp_output):
                    try:
                        os.remove(temp_output)
                    except Exception:
                        pass
                return embed_cover_and_process_video(
                    video_path=video_path,
                    mosaic_jpg_path=mosaic_jpg_path,
                    meta_info=meta_info,
                    compress=None,
                    progress_callback=progress_callback,
                    cancel_checker=cancel_checker,
                    process_holder=process_holder,
                    target_format=target_format,
                    speed_mode=speed_mode,
                    use_gpu=use_gpu,
                    hw_encoder=hw_encoder,
                    compression_level=compression_level,
                    video_codec=video_codec,
                    max_resolution=max_resolution,
                    hw_encoders=hw_encoders,
                    audio_mode="copy",
                )

            is_mux_or_disk_err = any(
                marker in stderr_out
                for marker in ("Error writing trailer", "Packet duration", "No space left", "Error muxing", "Error opening output")
            )
            if effective_gpu_enc and not is_mux_or_disk_err:
                # Fallback automático para CPU apenas se o erro for do encoder da GPU (nunca em erros de mux MP4/disco)
                print(f"Aviso: falha ao usar GPU ({effective_gpu_enc}) em {video_path}. Tentando novamente via CPU...")
                if os.path.exists(temp_output):
                    try:
                        os.remove(temp_output)
                    except Exception:
                        pass
                return embed_cover_and_process_video(
                    video_path=video_path,
                    mosaic_jpg_path=mosaic_jpg_path,
                    meta_info=meta_info,
                    compress=None,
                    progress_callback=progress_callback,
                    cancel_checker=cancel_checker,
                    process_holder=process_holder,
                    target_format=target_format,
                    speed_mode=speed_mode,
                    use_gpu=False,
                    hw_encoder=None,
                    compression_level=compression_level,
                    video_codec=video_codec,
                    max_resolution=max_resolution,
                    hw_encoders=None,
                    audio_mode=audio_mode,
                )
            clean_err = _clean_ffmpeg_error(stderr_out)
            raise RuntimeError(t("err_ffmpeg_convert", err=clean_err))

        if not os.path.exists(temp_output) or os.path.getsize(temp_output) == 0:
            raise RuntimeError(t("err_temp_missing", fmt=fmt_upper))

        if progress_callback:
            progress_callback(95, t("proc_finalizing", fmt=fmt_upper), 1)

        if not is_target_format and os.path.exists(video_path) and os.path.abspath(video_path) != os.path.abspath(final_video_path):
            try:
                os.remove(video_path)
            except Exception as e:
                print(f"Aviso ao remover arquivo original ({video_path}): {e}")

        if os.path.exists(final_video_path):
            os.replace(temp_output, final_video_path)
        else:
            os.replace(temp_output, final_video_path)

        restore_file_dates(final_video_path, atime, mtime)
        refresh_windows_thumbnail_cache(final_video_path)
        
        if progress_callback:
            progress_callback(100, t("proc_done"), 0)

        return final_video_path
        
    finally:
        if process_holder:
            try:
                process_holder(None)
            except Exception:
                pass
        if os.path.exists(temp_output):
            try:
                os.remove(temp_output)
            except Exception:
                pass
        if os.path.exists(stderr_log_path):
            try:
                os.remove(stderr_log_path)
            except Exception:
                pass

class WorkerThread(QThread):
    item_started = Signal(str)
    item_progress = Signal(str, int, str, int, int, int, int)
    item_finished = Signal(str, bool, str)
    queue_completed = Signal(dict)
    
    def __init__(self, queue_items, settings, parent=None):
        super().__init__(parent)
        self.queue_items = queue_items
        self.settings = settings
        self.is_paused = False
        self.is_cancelled = False
        self.is_skipped = False
        self.skip_targets = set()
        self.active_processes = set()
        self.current_process = None
        self.speed_mode = settings.get("speed_mode", "normal")
        self.use_gpu = bool(settings.get("use_gpu", False))
        raw_hw_encoders = settings.get("hw_encoders", None)
        if isinstance(raw_hw_encoders, dict):
            self.hw_encoders = dict(raw_hw_encoders)
        else:
            single_hw = settings.get("hw_encoder", None)
            self.hw_encoders = {"h264": single_hw, "h265": None}
        self.mutex = QMutex()
        self.pause_condition = QWaitCondition()
        self.stats_lock = threading.Lock()

    def update_performance_settings(self, speed_mode, use_gpu, hw_encoders=None):
        self.mutex.lock()
        self.speed_mode = str(speed_mode or "normal").lower().strip()
        self.use_gpu = bool(use_gpu)
        if isinstance(hw_encoders, dict):
            self.hw_encoders = dict(hw_encoders)
        elif hw_encoders is not None:
            self.hw_encoders = {"h264": hw_encoders, "h265": None}
        procs = list(self.active_processes)
        cur_speed = self.speed_mode
        self.mutex.unlock()

        profile = get_performance_profile(cur_speed)
        apply_process_priority(profile["priority_class"])
        for proc in procs:
            if proc and proc.poll() is None:
                apply_process_priority(profile["priority_class"], pid=proc.pid)

    def get_performance_settings(self):
        self.mutex.lock()
        res = (self.speed_mode, self.use_gpu, dict(self.hw_encoders))
        self.mutex.unlock()
        return res

    def _make_process_holder(self, holder_state):
        def _holder(proc):
            self.mutex.lock()
            prev = holder_state.get("proc")
            if prev is not None and prev is not proc:
                self.active_processes.discard(prev)
            holder_state["proc"] = proc
            if proc is not None:
                self.active_processes.add(proc)
            self.current_process = proc
            self.mutex.unlock()
        return _holder

    def set_current_process(self, proc):
        self.mutex.lock()
        if proc is not None:
            self.active_processes.add(proc)
        elif self.current_process is not None:
            self.active_processes.discard(self.current_process)
        self.current_process = proc
        self.mutex.unlock()

    def pause(self):
        self.mutex.lock()
        self.is_paused = True
        self.mutex.unlock()

    def resume(self):
        self.mutex.lock()
        self.is_paused = False
        self.pause_condition.wakeAll()
        self.mutex.unlock()

    def cancel(self):
        self.mutex.lock()
        self.is_cancelled = True
        procs = list(self.active_processes)
        if self.is_paused:
            self.is_paused = False
            self.pause_condition.wakeAll()
        self.mutex.unlock()
        for proc in procs:
            _kill_process_tree(proc)

    def skip_current(self):
        self.mutex.lock()
        self.is_skipped = True
        procs = list(self.active_processes)
        if self.is_paused:
            self.is_paused = False
            self.pause_condition.wakeAll()
        self.mutex.unlock()
        for proc in procs:
            _kill_process_tree(proc)

    def check_pause_or_cancel(self, video_path=None):
        self.mutex.lock()
        while self.is_paused:
            self.pause_condition.wait(self.mutex)
        cancelled = self.is_cancelled
        skipped = self.is_skipped or (video_path is not None and video_path in self.skip_targets)
        self.mutex.unlock()
        if cancelled:
            return "cancel"
        if skipped:
            return "skip"
        return "continue"

    @staticmethod
    def _get_desired_concurrency(mode, speed_mode, use_gpu, hw_encoders, video_codec, gpu_temp_c=None):
        """
        Retorna 2 vídeos em paralelo apenas no Turbo + GPU (MP4/MKV) com placa compatível
        e temperatura abaixo de 80°C (proteção térmica automática).
        """
        if mode not in ("mp4", "mkv"):
            return 1
        if str(speed_mode).lower() != "turbo" or not use_gpu:
            return 1
        if not (hw_encoders or {}).get(video_codec):
            return 1
        if gpu_temp_c is not None and gpu_temp_c >= 80:
            return 1
        return 2

    @staticmethod
    def _compute_queue_eta(active_etas, not_started_durations, recent_samples, active_concurrency=1, mode="mp4", default_avg=30):
        """
        Calcula o tempo restante real da fila considerando paralelismo (1 ou 2 slots)
        e ponderando pela duração real dos vídeos pendentes.
        """
        slots = max(1, int(active_concurrency))
        etas = [max(0.0, float(e)) for e in (active_etas or [])]
        max_active = max(etas) if etas else 0.0
        sum_active = sum(etas)
        n_pending = len(not_started_durations)
        recent = list(recent_samples[-25:]) if recent_samples else []

        if mode in ("mp4", "mkv"):
            valid = [(float(m), float(w)) for m, w in recent if m and m > 0 and w and w > 0]
            has_pending_dur = any((d or 0) > 0 for d in not_started_durations)
            if valid and has_pending_dur:
                avg_media = sum(m for m, _ in valid) / len(valid)
                total_media = sum(m for m, _ in valid)
                total_wall = sum(w for _, w in valid)
                sec_per_media_sec = total_wall / total_media if total_media > 0 else (default_avg / max(1.0, avg_media))
                pending_media_sec = sum((float(d) if (d and d > 0) else avg_media) for d in not_started_durations)
                pending_work_sec = pending_media_sec * sec_per_media_sec
            else:
                avg_item_sec = (sum(w for _, w in recent) / len(recent)) if recent else float(default_avg)
                pending_work_sec = n_pending * avg_item_sec
        else:
            avg_item_sec = (sum(w for _, w in recent) / len(recent)) if recent else float(default_avg)
            pending_work_sec = n_pending * avg_item_sec

        return int(round(max(max_active, (sum_active + pending_work_sec) / slots)))

    def _build_done_tooltip(self, mode, target_fmt, elapsed_sec, initial_size, final_size):
        elapsed_str = format_seconds(elapsed_sec)
        if mode == "mosaic_only":
            return t("tip_done_mosaic", elapsed=elapsed_str, size=format_bytes(final_size))
        diff = initial_size - final_size
        init_str = format_bytes(initial_size)
        final_str = format_bytes(final_size)
        if initial_size > 0 and diff > 0:
            pct = (diff / initial_size) * 100
            return t("tip_done_convert_saved", fmt=target_fmt.upper(), elapsed=elapsed_str, init=init_str, final=final_str, diff=format_bytes(diff), pct=pct)
        if initial_size > 0 and diff < 0:
            inc = abs(diff)
            pct = (inc / initial_size) * 100
            return t("tip_done_convert_inc", fmt=target_fmt.upper(), elapsed=elapsed_str, init=init_str, final=final_str, diff=format_bytes(inc), pct=pct)
        return t("tip_done_convert_same", fmt=target_fmt.upper(), elapsed=elapsed_str, init=init_str, final=final_str)

    def run(self):
        apply_low_priority_to_current_process()
        cleanup_leftover_temp_files()
        
        mode = self.settings.get("mode", "mp4").lower()
        rows = self.settings.get("rows", 6)
        cols = self.settings.get("cols", 4)
        compress = self.settings.get("compress", True)
        compression_level = self.settings.get("compression_level", "balanced" if compress else "off")
        video_codec = self.settings.get("video_codec", "h264")
        max_resolution = self.settings.get("max_resolution", "original")
        save_mosaic_separately = self.settings.get("save_mosaic", False)
        custom_mosaic_dir = self.settings.get("mosaic_dir", None)
        image_fmt = self.settings.get("image_format", "jpg").lower()
        on_conflict = self.settings.get("on_conflict", "overwrite").lower()
        quality = self.settings.get("quality", 95)
        
        total_items = len(self.queue_items)
        completed_times = []
        recent_samples = []  # lista de (media_duration_sec, item_wall_sec)
        active_etas = {}     # {video_path: est_remaining_sec}
        started_indices = set()
        eta_smoother = {"val": None, "slots": 1}
        
        queue_start_time = time.time()
        stats = {
            "total_initial_bytes": 0,
            "total_final_bytes": 0,
            "success_count": 0,
            "error_count": 0,
            "error_list": [],
        }

        def _calc_smoothed_queue_eta(video_path, item_eta, slots_hint=1):
            default_avg = 4 if mode == "mosaic_only" else 30
            with self.stats_lock:
                active_etas[video_path] = max(0.0, float(item_eta))
                not_started_durs = [
                    float(self.queue_items[i].get("duration", 0) or 0)
                    for i in range(total_items)
                    if i not in started_indices
                ]
                slots = max(1, len(active_etas), int(slots_hint))
                raw_eta = self._compute_queue_eta(
                    active_etas.values(), not_started_durs, recent_samples, slots, mode, default_avg
                )
                if eta_smoother["val"] is None or eta_smoother["slots"] != slots:
                    eta_smoother["val"] = float(raw_eta)
                    eta_smoother["slots"] = slots
                else:
                    eta_smoother["val"] = 0.75 * eta_smoother["val"] + 0.25 * float(raw_eta)
                return int(round(eta_smoother["val"]))

        def _process_single_item(idx_item, item, cur_speed, cur_gpu, cur_hw, slots_hint=1):
            video_path = item["path"]
            item_num = idx_item + 1
            holder_state = {"proc": None}
            item_holder = self._make_process_holder(holder_state)
            item_cancel_check = lambda: self.check_pause_or_cancel(video_path)

            chk_status = item_cancel_check()
            if chk_status == "cancel":
                return "cancel"
            if chk_status == "skip":
                self.item_finished.emit(video_path, False, t("status_skipped"))
                return "skip"

            item_start_time = time.time()
            self.item_started.emit(video_path)

            default_avg = 4 if mode == "mosaic_only" else 30
            with self.stats_lock:
                avg_time = (sum(completed_times) / len(completed_times)) if completed_times else default_avg
            est_item_eta = int(avg_time)
            est_queue_eta = _calc_smoothed_queue_eta(video_path, est_item_eta, slots_hint)

            self.item_progress.emit(video_path, 2, t("proc_analyzing"), est_item_eta, est_queue_eta, item_num, total_items)

            mosaic_target_path = None
            temp_cover_path = None
            try:
                meta_info = probe_video(video_path)
                media_duration = float(meta_info.get("duration", 0) or item.get("duration", 0) or 0)
                initial_size = meta_info.get("size", os.path.getsize(video_path))

                chk_status = item_cancel_check()
                if chk_status == "cancel":
                    return "cancel"
                if chk_status == "skip":
                    self.item_finished.emit(video_path, False, t("status_skipped"))
                    return "skip"

                dir_name, full_name = os.path.split(video_path)
                base_name, _ = os.path.splitext(full_name)
                target_dir = custom_mosaic_dir if (custom_mosaic_dir and os.path.exists(custom_mosaic_dir)) else dir_name

                def progress_cb(pct, status, override_item_eta=None):
                    elapsed_so_far = time.time() - item_start_time
                    if override_item_eta is not None:
                        calc_item_eta = override_item_eta
                    elif pct > 5:
                        calc_item_eta = max(1, int((elapsed_so_far / (pct / 100.0)) - elapsed_so_far))
                    else:
                        calc_item_eta = est_item_eta
                    calc_queue_eta = _calc_smoothed_queue_eta(video_path, calc_item_eta, slots_hint)
                    self.item_progress.emit(video_path, pct, status, calc_item_eta, calc_queue_eta, item_num, total_items)

                # MODO 1: APENAS IMAGEM MOSAICO
                if mode == "mosaic_only":
                    mosaic_target_path = get_unique_mosaic_path(target_dir, base_name, image_fmt, on_conflict)
                    generate_mosaic(
                        video_path=video_path,
                        output_jpg_path=mosaic_target_path,
                        rows=rows,
                        cols=cols,
                        meta_info=meta_info,
                        progress_callback=progress_cb,
                        cancel_checker=lambda: item_cancel_check() != "continue",
                        image_format=image_fmt,
                        quality=quality,
                        progress_range=(5, 95),
                        speed_mode=cur_speed
                    )
                    item_duration = time.time() - item_start_time
                    mosaic_size = os.path.getsize(mosaic_target_path) if os.path.exists(mosaic_target_path) else 0
                    done_tip = self._build_done_tooltip(mode, image_fmt, item_duration, initial_size, mosaic_size)
                    progress_cb(100, t("proc_done_mosaic"), 0)
                    with self.stats_lock:
                        stats["success_count"] += 1
                        completed_times.append(item_duration)
                        recent_samples.append((media_duration, item_duration))
                        if len(recent_samples) > 25:
                            del recent_samples[:-25]
                    self.item_finished.emit(mosaic_target_path, True, done_tip)
                    return "done"

                # MODO 2: CONVERSÃO DE VÍDEO (MP4 OU MKV) COM CAPA EMBUTIDA
                temp_cover_path = os.path.join(
                    tempfile.gettempdir(),
                    f"cover_emb_{int(time.time())}_{os.getpid()}_{idx_item}_{threading.get_ident()}.jpg"
                )
                generate_mosaic(
                    video_path=video_path,
                    output_jpg_path=temp_cover_path,
                    rows=rows,
                    cols=cols,
                    meta_info=meta_info,
                    progress_callback=progress_cb,
                    cancel_checker=lambda: item_cancel_check() != "continue",
                    image_format="jpg",
                    quality=92,
                    progress_range=(0, 25),
                    speed_mode=cur_speed
                )

                if save_mosaic_separately:
                    user_mosaic_path = os.path.join(target_dir, f"{base_name}_mosaico.jpg")
                    try:
                        shutil.copy2(temp_cover_path, user_mosaic_path)
                    except Exception as e:
                        print(f"Aviso ao salvar cópia avulsa do mosaico: {e}")

                chk_status = item_cancel_check()
                if chk_status == "cancel":
                    return "cancel"
                if chk_status == "skip":
                    self.item_finished.emit(video_path, False, t("status_skipped"))
                    return "skip"

                target_fmt = "mkv" if mode == "mkv" else "mp4"
                final_video_path = embed_cover_and_process_video(
                    video_path=video_path,
                    mosaic_jpg_path=temp_cover_path,
                    meta_info=meta_info,
                    compress=None,
                    progress_callback=progress_cb,
                    cancel_checker=item_cancel_check,
                    process_holder=item_holder,
                    target_format=target_fmt,
                    speed_mode=cur_speed,
                    use_gpu=cur_gpu,
                    hw_encoder=None,
                    compression_level=compression_level,
                    video_codec=video_codec,
                    max_resolution=max_resolution,
                    hw_encoders=cur_hw
                )

                final_size = os.path.getsize(final_video_path) if os.path.exists(final_video_path) else initial_size
                item_duration = time.time() - item_start_time
                done_tip = self._build_done_tooltip(mode, target_fmt, item_duration, initial_size, final_size)
                with self.stats_lock:
                    stats["total_initial_bytes"] += initial_size
                    stats["total_final_bytes"] += final_size
                    stats["success_count"] += 1
                    completed_times.append(item_duration)
                    recent_samples.append((media_duration, item_duration))
                    if len(recent_samples) > 25:
                        del recent_samples[:-25]
                self.item_finished.emit(final_video_path, True, done_tip)
                return "done"

            except InterruptedError:
                self.item_finished.emit(video_path, False, t("status_cancelled"))
                return "cancel"
            except VideoSkippedException:
                self.item_finished.emit(video_path, False, t("status_skipped"))
                return "skip"
            except Exception as e:
                with self.stats_lock:
                    stats["error_count"] += 1
                    stats["error_list"].append((os.path.basename(video_path), str(e)))
                self.item_finished.emit(video_path, False, str(e))
                return "error"
            finally:
                with self.stats_lock:
                    active_etas.pop(video_path, None)
                if temp_cover_path and os.path.exists(temp_cover_path):
                    try:
                        os.remove(temp_cover_path)
                    except Exception:
                        pass
                item_holder(None)

        next_idx = 0
        active_futures = {}
        with ThreadPoolExecutor(max_workers=2) as pool:
            while next_idx < total_items or active_futures:
                # Limpa futures concluídas
                done_futs = [f for f in active_futures if f.done()]
                for f in done_futs:
                    active_futures.pop(f, None)
                    try:
                        f.result()
                    except Exception:
                        pass

                chk_status = self.check_pause_or_cancel()
                if chk_status == "cancel":
                    break
                if chk_status == "skip" and not active_futures:
                    self.mutex.lock()
                    self.is_skipped = False
                    self.mutex.unlock()

                cur_speed, cur_gpu, cur_hw = self.get_performance_settings()
                cur_profile = get_performance_profile(cur_speed)
                apply_process_priority(cur_profile["priority_class"])

                gpu_stats = get_nvidia_gpu_stats() if (cur_gpu and mode in ("mp4", "mkv")) else None
                gpu_temp = gpu_stats["temp_c"] if gpu_stats else None

                # Pausa de resfriamento térmico caso a GPU ultrapasse 84°C
                if cur_gpu and gpu_temp is not None and gpu_temp >= 84 and not active_futures:
                    cooldown_start = time.time()
                    while (time.time() - cooldown_start) < 45:
                        if self.check_pause_or_cancel() == "cancel":
                            break
                        g_now = get_nvidia_gpu_stats()
                        t_now = g_now["temp_c"] if g_now else 0
                        if self.queue_items and next_idx < total_items:
                            vpath = self.queue_items[next_idx]["path"]
                            self.item_progress.emit(vpath, 0, t("msg_gpu_cooling", temp=t_now), 10, 10, next_idx + 1, total_items)
                        if t_now <= 76:
                            break
                        time.sleep(1.0)
                    continue

                desired = self._get_desired_concurrency(mode, cur_speed, cur_gpu, cur_hw, video_codec, gpu_temp)

                while next_idx < total_items and len(active_futures) < desired:
                    if self.check_pause_or_cancel() == "cancel":
                        break
                    self.mutex.lock()
                    self.is_skipped = False
                    self.mutex.unlock()

                    item = self.queue_items[next_idx]
                    with self.stats_lock:
                        started_indices.add(next_idx)
                    fut = pool.submit(_process_single_item, next_idx, item, cur_speed, cur_gpu, cur_hw, desired)
                    active_futures[fut] = item["path"]
                    next_idx += 1

                if active_futures:
                    time.sleep(0.25)

        summary_data = {
            "mode": mode,
            "total_items": total_items,
            "success_count": stats["success_count"],
            "error_count": stats["error_count"],
            "total_elapsed_sec": int(time.time() - queue_start_time),
            "total_initial_bytes": stats["total_initial_bytes"],
            "total_final_bytes": stats["total_final_bytes"],
            "error_list": stats["error_list"],
            "was_cancelled": bool(self.is_cancelled)
        }
        
        self.queue_completed.emit(summary_data)
