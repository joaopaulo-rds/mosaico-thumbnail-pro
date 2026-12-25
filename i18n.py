import math
import os
import sys
from PySide6.QtCore import QSettings

from utils import get_resource_path

LANGUAGES = [
    {"code": "pt_BR", "name": "Português (Brasil)", "flag": "br.png"},
    {"code": "en", "name": "English", "flag": "us.png"},
    {"code": "es", "name": "Español", "flag": "es.png"},
    {"code": "fr", "name": "Français", "flag": "fr.png"},
    {"code": "it", "name": "Italiano", "flag": "it.png"},
    {"code": "de", "name": "Deutsch", "flag": "de.png"},
    {"code": "ru", "name": "Русский", "flag": "ru.png"},
]

DEFAULT_LANGUAGE = "en"
_VALID_CODES = {lang["code"] for lang in LANGUAGES}
_current_language = DEFAULT_LANGUAGE


TRANSLATIONS = {
    "pt_BR": {
        # Window & Header
        "window_title": "Mosaico Thumbnail Pro - Conversor MP4/MKV & Gerador de Mosaicos",
        "header_subtitle": "Gere mosaicos de miniaturas, converta vídeos para MP4/MKV com capa embutida ou crie folhas de contato em alta resolução.",
        "lang_tooltip": "Selecionar idioma",
        # Tabs
        "tab_mp4": "🎬 Converter para MP4",
        "tab_mkv": "🎞️ Converter para MKV",
        "tab_mosaic": "🖼️ Apenas Imagem Mosaico",
        "tab_name_mp4": "MP4",
        "tab_name_mkv": "MKV",
        "tab_name_mosaic": "Apenas Mosaico",
        # Settings Groups
        "group_mp4": "⚙️ Configurações de Conversão para MP4 (H.264 / H.265 / AAC + Capa Embutida)",
        "group_mkv": "⚙️ Configurações de Conversão para MKV (H.264 / H.265 / AAC + Capa Embutida)",
        "group_mosaic": "⚙️ Configurações da Folha de Mosaico (Gera apenas a imagem - Sem alterar os vídeos)",
        "lbl_grid": "Grade:",
        "lbl_cols": "Colunas:",
        "lbl_rows": "Linhas:",
        "tip_cols": "Número de colunas de miniaturas (1 a 15)",
        "tip_rows": "Número de linhas de miniaturas (1 a 25)",
        "grid_item": "{r} x {c} ({n} miniaturas)",
        "grid_item_default": "{r} x {c} ({n} miniaturas - Padrão)",
        "grid_custom": "Personalizada (Definir ao lado)",
        # Format / Conflict / Conversion options
        "cb_jpg": "JPEG (.jpg)",
        "tip_jpg": "Gera imagem mosaico no formato JPEG (Recomendado, menor tamanho de arquivo).",
        "cb_png": "PNG (.png)",
        "tip_png": "Gera imagem mosaico no formato PNG (Sem perdas de compressão).",
        "cb_overwrite": "Sobrescrever",
        "tip_overwrite": "Se já existir uma imagem com o mesmo nome na pasta, sobrescreve o arquivo.",
        "cb_number": "Numerar",
        "tip_number": "Se já existir uma imagem com o mesmo nome, cria cópia numerada (ex: _1, _2).",
        "cb_compress": "Compressão Adicional (CRF 24)",
        "tip_compress": "Aplica compactação inteligente reduzindo o tamanho em disco mantendo excelente qualidade visual.",
        "cb_save_jpg": "Salvar Imagem Mosaico (.jpg)",
        "tip_save_jpg": "Salva uma cópia da imagem do mosaico junto ao vídeo na pasta, além de embutir no arquivo.",
        # Output Directory
        "btn_dir_image_same": "Pasta da Imagem: (Mesma do vídeo)",
        "btn_dir_mosaic_same": "Pasta do Mosaico: (Mesma do vídeo)",
        "btn_dir_custom": "Pasta: {path}",
        "dlg_select_output_dir": "Selecionar Pasta de Destino",
        # Action Buttons
        "btn_add_files": "📁 Adicionar Arquivos",
        "btn_add_folder": "📂 Adicionar Pasta",
        "btn_start_mp4": "▶️ Iniciar Fila (MP4)",
        "btn_start_mkv": "▶️ Iniciar Fila (MKV)",
        "btn_start_mosaic": "🖼️ Gerar Mosaicos",
        "btn_pause": "⏸️ Pausar",
        "btn_resume": "▶️ Retomar",
        "btn_skip": "⏭️ Pular Vídeo",
        "tip_skip": "Pula imediatamente o vídeo atual que estiver travado ou demorando e avança para o próximo da fila.",
        "btn_cancel": "🛑 Cancelar",
        "btn_remove": "🗑️ Remover Selecionados",
        "tip_remove": "Remove os vídeos selecionados da fila (você também pode usar a tecla Delete).",
        "btn_clear": "🧹 Limpar Fila",
        # Generic Buttons
        "btn_ok": "OK",
        "btn_yes": "Sim",
        "btn_no": "Não",
        "btn_cancel_plain": "Cancelar",
        # Table Headers
        "col_status": "Status / ETA",
        "col_filename": "Nome do Arquivo",
        "col_duration": "Duração",
        "col_resolution": "Resolução",
        "col_size": "Tamanho",
        "col_progress": "Progresso",
        # Item Statuses
        "status_pending": "⏳ Pendente",
        "status_processing": "🔄 Processando...",
        "status_processing_eta": "🔄 Processando ({eta})",
        "status_done": "✅ Concluído",
        "status_skipped": "⏭️ Pulado",
        "status_error": "❌ Erro",
        "status_cancelled": "🛑 Cancelado",
        "tip_skipped": "Vídeo pulado pelo usuário",
        # Context Menu
        "ctx_remove": "🗑️ Remover da Lista (Del)",
        "ctx_open_folder": "📂 Abrir Pasta do Vídeo",
        # File Dialogs
        "dlg_select_videos": "Selecionar Vídeos",
        "dlg_videos_filter": "Vídeos",
        "dlg_select_folder": "Selecionar Pasta com Vídeos",
        # Loading Progress Dialog
        "dlg_loading_title": "Carregando Vídeos na Lista",
        "dlg_loading_init": "Analisando metadados dos vídeos...",
        "dlg_loading_label": "Lendo metadados: {curr} de {total} ({pct}%)\nArquivo: {name}",
        # Status Bar Messages
        "msg_idle": "Arraste e solte vídeos (.ts, .mp4, .mkv, .avi, etc) para começar.",
        "msg_added_one": "Adicionado 1 vídeo à fila.",
        "msg_added_many": "✅ {count} vídeo(s) carregado(s) na fila com sucesso.",
        "msg_removed": "🗑️ {count} vídeo(s) removido(s) da fila.",
        "msg_queue_processing": "Processando fila em segundo plano...",
        "msg_progress_line": "📊 Vídeos: {curr}/{total}  |  ⏱️ Restante do Vídeo: {item_eta}  |  ⏳ Restante da Fila: {queue_eta}  |  [{name}] {status}",
        "msg_queue_summary_bar": "📊 Concluídos: {done}/{total} ({pct:.1f}%)  |  ⚡ Ativos: {active}  |  ⏳ Restante da Fila: {queue_eta}",
        "msg_active_video_line": "🎬 #{num} [{name}] {status}  •  ⏱️ Restante: {item_eta}",
        "msg_resumed": "Processamento retomado.",
        "msg_paused": "Processamento pausado.",
        "msg_skipping": "⏭️ Pulando vídeo atual e avançando para o próximo...",
        "msg_cancelling": "Cancelando operação...",
        "msg_cleared": "Fila limpa com sucesso.",
        "msg_done_mosaic": "Mosaicos concluídos! ({ok}/{total} imagens geradas com sucesso)",
        "msg_done_convert": "Processamento concluído! ({ok}/{total} vídeos convertidos para {fmt})",
        # Summary Dialog
        "summary_title": "Resumo Geral da Fila",
        "summary_errors_header": "⚠️ Itens com Erro ou Pulados ({count}):",
        "btn_copy_errors": "📋 Copiar Erros",
        "tip_copy_errors": "Copia toda a lista de itens com erro ou pulados para a área de transferência.",
        "btn_copied": "✅ Copiado!",
        "summary_mosaic_header": "🖼️ Geração de Imagens Mosaico Concluída!\n",
        "summary_mosaic_total": "• Total de Vídeos Selecionados: {total}",
        "summary_mosaic_ok": "• Mosaicos Gerados com Sucesso: {ok}",
        "summary_errors": "• Vídeos com Erro / Falha: {err}",
        "summary_elapsed": "• Tempo Total Decorrido: {elapsed}\n",
        "summary_conv_header": "🎬 Processamento da Fila ({fmt}) Concluído!\n",
        "summary_conv_total": "• Total de Vídeos na Lista: {total}",
        "summary_conv_ok": "• Concluídos com Sucesso: {ok} vídeo(s)",
        "summary_space_header": "💽 Comparativo de Espaço em Disco:",
        "summary_space_init": "• Tamanho Total Inicial: {size}",
        "summary_space_final": "• Tamanho Total Final: {size}",
        "summary_space_saved": "🎉 Economia Total de Espaço: {diff} ({pct:.1f}% de redução de tamanho)",
        "summary_space_inc": "📈 Aumento Total no Tamanho: {diff} (+{pct:.1f}% devido à conversão para {fmt})",
        "summary_space_same": "⚖️ Tamanho em disco permaneceu praticamente idêntico.",
        "summary_space_na": "⚖️ Estatísticas de tamanho indisponíveis.",
        # Message Boxes
        "msg_no_videos_title": "Nenhum Vídeo Encontrado",
        "msg_no_videos_body": "Nenhum arquivo de vídeo suportado foi encontrado nesta pasta.",
        "msg_empty_queue_title": "Fila Vazia",
        "msg_empty_queue_body": "Não há vídeos pendentes para processar nesta fila.",
        "msg_ffmpeg_req_title": "Motor FFmpeg Necessário",
        "msg_ffmpeg_req_body": "O FFmpeg e FFprobe não foram encontrados na pasta do aplicativo.\n\nDeseja fazer o download automático agora (cerca de 30MB)?",
        "msg_ffmpeg_dl_label": "Baixando e configurando motor FFmpeg portátil...",
        "msg_ffmpeg_dl_ok_title": "Sucesso",
        "msg_ffmpeg_dl_fail_title": "Falha no Download",
        "msg_ffmpeg_dl_fail_body": "Erro: {msg}\nBaixe o FFmpeg manualmente e coloque ffmpeg.exe e ffprobe.exe na pasta do aplicativo.",
        "msg_ffmpeg_extract_fail": "Não foi possível extrair os executáveis do FFmpeg.",
        "msg_close_busy_title": "⚠️ Processamento em Andamento",
        "msg_close_busy_body": "O aplicativo ainda não terminou de processar todos os vídeos da fila.\n\n• Abas ativas: {tabs}\n• Vídeos restantes: {count} vídeo(s) ainda não concluído(s)\n\nSe você fechar agora, a conversão em andamento será interrompida (sem corromper seus arquivos originais) e os vídeos restantes não serão processados.\n\nTem certeza que deseja fechar o aplicativo?",
        "msg_close_pending_title": "⚠️ Vídeos Pendentes na Fila",
        "msg_close_pending_body": "Ainda existem {count} vídeo(s) na fila que não foram processados (abas: {tabs}).\n\nSe você fechar agora, a lista será perdida e precisará adicionar os vídeos novamente depois.\n\nDeseja realmente fechar o aplicativo?",
        "btn_yes_close": "Sim, fechar",
        "btn_no_keep_processing": "Não, continuar processando",
        "btn_no_go_back": "Não, voltar",
        # Processor & Mosaic Image Header
        "unknown": "Desconhecido",
        "none": "Nenhum",
        "mosaic_file": "Arquivo: {name}",
        "mosaic_info": "Tamanho: {size}  |  Duração: {dur}  |  Resolução: {res}",
        "mosaic_codecs": "Formatos / Codecs: Vídeo: {vcodec} | Áudio: {acodec}",
        "proc_extracting": "Capturando quadros {curr}/{total}",
        "proc_stitching": "Montando mosaico {curr}/{total}",
        "proc_analyzing": "Iniciando análise...",
        "proc_fast_copy_start": "Vídeo já comprimido anteriormente! Copiando para {fmt} ultra-rápido...",
        "proc_fast_copy": "Processando Capa (Rápido)",
        "proc_converting": "Convertendo para {fmt} ({pct}% - Vel. {speed})",
        "proc_finalizing": "Finalizando arquivo {fmt} e restaurando datas...",
        "proc_done": "Concluído com sucesso!",
        "proc_done_mosaic": "Mosaico gerado com sucesso!",
        "proc_done_fmt": "Concluído com sucesso ({fmt})",
        "err_cancelled": "Operação cancelada pelo usuário.",
        "err_skipped": "Vídeo pulado pelo usuário.",
        "err_no_frames": "Não foi possível extrair quadros deste vídeo. Arquivo pode estar corrompido.",
        "err_ffmpeg_unknown": "Erro desconhecido retornado pelo motor FFmpeg.",
        "err_disk_space": "Espaço insuficiente no HD ({free} livres). Necessário pelo menos {req} para processar este vídeo de forma segura.",
        "err_watchdog_silence": "Vídeo corrompido: FFmpeg travou e parou de responder por mais de 25s (Silêncio total). Abortado automaticamente para proteger a fila.",
        "err_watchdog_stalled": "Vídeo corrompido: velocidade travada em {speed:.2f}x (vídeo não avança há {secs}s). Abortado automaticamente para proteger a fila.",
        "err_ffmpeg_convert": "Erro no FFmpeg ao converter/embutir capa:\n{err}",
        "err_temp_missing": "O arquivo temporário {fmt} não foi gerado pelo FFmpeg.",
        # Utils FFmpeg Downloader
        "dl_connecting": "Conectando ao servidor para baixar o FFmpeg...",
        "dl_downloading": "Baixando FFmpeg: {downloaded:.1f} MB de {total:.1f} MB",
        "dl_extracting": "Extraindo arquivos do FFmpeg...",
        "dl_done": "FFmpeg instalado e configurado com sucesso!",
        # Speed Mode & GPU
        "lbl_speed": "Velocidade:",
        "speed_normal": "🐢 Normal",
        "speed_fast": "⚡ Rápido",
        "speed_turbo": "🚀 Turbo",
        "tip_speed": "Normal: seguro para jogos e trabalho pesado (~50% CPU).\nRápido: mais agilidade (~75% CPU).\nTurbo: velocidade máxima deixando núcleos livres para o Windows.",
        "cb_use_gpu": "🎮 Usar GPU",
        "tip_gpu_normal_disabled": "No modo Normal a placa de vídeo (GPU) fica desativada para não atrapalhar jogos. Selecione Rápido ou Turbo para usar.",
        "tip_gpu_available": "Usa a placa de vídeo ({gpu}) para converter 3x a 5x mais rápido (o arquivo final costuma ficar um pouco maior).",
        "tip_gpu_detecting": "Detectando placa de vídeo compatível...",
        "tip_gpu_unavailable": "Nenhuma placa de vídeo compatível (NVIDIA, Intel ou AMD) foi detectada neste computador.",
        "warn_speed_title": "Aviso de Desempenho",
        "warn_speed_body": "Os modos Rápido e Turbo utilizam mais recursos do processador (CPU).\n\nNão é indicado usar esses modos enquanto você estiver jogando videogame ou realizando trabalho pesado.\n\nSe houver uma fila em andamento, a alteração será aplicada a partir do próximo vídeo.",
        "warn_gpu_title": "Aviso sobre Uso da Placa de Vídeo (GPU)",
        "warn_gpu_body": "Com a GPU ativada, a conversão costuma ser 3x a 5x mais rápida, mas o arquivo final pode ficar um pouco maior.\n\nO uso da GPU também não é indicado caso você esteja jogando videogame ou realizando trabalho pesado.\n\nSe houver uma fila em andamento, a alteração será aplicada a partir do próximo vídeo.",
        "cb_dont_show_again": "Não mostrar este aviso novamente",
        "msg_perf_next_video": "⚙️ Modo {mode} selecionado — será aplicado a partir do próximo vídeo.",
        "lbl_compression": "Compressão:",
        "comp_off": "Desligada",
        "comp_balanced": "Equilibrada (Padrão)",
        "comp_strong": "Forte (Menor)",
        "comp_max": "Máxima (Economia Total)",
        "tip_compression": "Escolha o nível de compressão do vídeo.\nForte e Máxima reduzem mais o tamanho do arquivo, levando um pouco mais de tempo.",
        "lbl_codec": "Codec:",
        "codec_h264": "H.264 (Padrão - Universal)",
        "codec_h265": "H.265 / HEVC (30–50% Menor)",
        "tip_codec": "H.264: compatível com qualquer TV, celular e computador.\nH.265 / HEVC: arquivos 30% a 50% menores mantendo a mesma nitidez.",
        "lbl_resolution": "Resolução:",
        "res_original": "Original (Padrão)",
        "res_1080p": "Máx. 1080p (Full HD)",
        "res_720p": "Máx. 720p (HD)",
        "tip_resolution": "Reduz apenas vídeos maiores que o limite selecionado (nunca amplia vídeos menores).",
        "warn_comp_title": "Aviso de Compressão Forte / Máxima",
        "warn_comp_body": "Os níveis Forte e Máxima geram arquivos bem menores, mas a conversão demora um pouco mais.\n\nNo nível Máxima pode haver uma leve perda de detalhes em cenas muito escuras ou com muito movimento.",
        "warn_h265_title": "Aviso sobre Codec H.265 (HEVC)",
        "warn_h265_body": "O codec H.265 (HEVC) gera arquivos 30% a 50% menores mantendo a mesma qualidade visual.\n\nPorém, TVs e aparelhos muito antigos podem não reproduzir H.265 nativamente (no computador, players como o VLC abrem normalmente).",
        "warn_res_title": "Aviso de Redução de Resolução",
        "warn_res_body": "Vídeos com resolução maior que o limite escolhido serão reduzidos para economizar bastante espaço em disco.\n\nEm telas grandes (como TVs), isso pode diminuir um pouco a nitidez da imagem.",
        "btn_options_guide": "ℹ️ Guia das Opções",
        "lbl_when_done": "Quando terminar:",
        "tip_when_done": "Executa a ação selecionada automaticamente quando todas as abas ativas terminarem (com contagem de 30s para cancelar).",
        "when_done_none": "Não fazer nada",
        "when_done_shutdown": "Desligar o computador",
        "when_done_sleep": "Suspender (Modo de espera)",
        "when_done_hibernate": "Hibernar",
        "when_done_lock": "Bloquear o computador",
        "when_done_close_app": "Fechar o aplicativo",
        "countdown_title": "Ação Programada",
        "countdown_msg": "Todas as filas foram concluídas!\n\nAção programada: {action}\nExecutando automaticamente em {secs} segundo(s)...",
        "btn_run_now": "▶️ Executar Agora",
        "msg_post_action_cancelled": "Ação programada cancelada pelo usuário.",
        "tip_done_convert_saved": "✅ Concluído ({fmt})\n⏱️ Tempo: {elapsed}\n📦 Tamanho: {init} → {final}\n🎉 Economia: {diff} (-{pct:.1f}%)",
        "tip_done_convert_inc": "✅ Concluído ({fmt})\n⏱️ Tempo: {elapsed}\n📦 Tamanho: {init} → {final}\n📈 Aumento: {diff} (+{pct:.1f}%)",
        "tip_done_convert_same": "✅ Concluído ({fmt})\n⏱️ Tempo: {elapsed}\n📦 Tamanho: {init} → {final}\n⚖️ Tamanho praticamente idêntico",
        "tip_done_mosaic": "✅ Mosaico gerado com sucesso!\n⏱️ Tempo: {elapsed}\n🖼️ Tamanho da imagem: {size}",
        "gpu_monitor_label": "🌡️ GPU: {temp}°C  |  Encode: {enc}%",
        "gpu_monitor_thermal": "🔥 GPU: {temp}°C (Proteção térmica ativa)  |  Encode: {enc}%",
        "msg_gpu_cooling": "🌡️ Resfriando GPU ({temp}°C)...",
        "tip_options_guide": "Abre um guia rápido explicando Compressão, Codec (H.264 / H.265), Resolução, Velocidade e GPU.",
        "guide_title": "Guia das Opções de Conversão e Desempenho",
        "guide_html": (
            "<h2 style='color:#89B4FA; margin-top:0;'>ℹ️ Guia das Opções de Conversão e Desempenho</h2>"
            "<p>Use este guia rápido para escolher a melhor combinação entre <b>tamanho do arquivo</b>, "
            "<b>qualidade de imagem</b>, <b>compatibilidade</b> e <b>velocidade</b>.</p>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>1. Compressão <span style='color:#A6ADC8; font-weight:normal;'>(Tamanho vs. Tempo)</span></h3>"
            "<ul>"
            "<li><b>Desligada:</b> não recomprime o vídeo (quando o formato já for MP4/MKV e a resolução/codec forem os mesmos). É a opção mais rápida e mantém o tamanho original.</li>"
            "<li><b>Equilibrada (Padrão):</b> ótimo equilíbrio entre nitidez, velocidade e economia de espaço em disco.</li>"
            "<li><b>Forte (Menor):</b> aplica uma compressão mais cuidadosa, deixando o arquivo <b>~20% a 35% menor</b> quase sem diferença visual. Demora um pouco mais para converter.</li>"
            "<li><b>Máxima (Economia Total):</b> foca em gerar o menor arquivo possível para economizar o máximo de espaço no HD. Leva um pouco mais de tempo e pode haver uma leve perda de detalhes finos em cenas muito escuras ou com movimento muito rápido.</li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>2. Codec <span style='color:#A6ADC8; font-weight:normal;'>(Formato de vídeo e compatibilidade)</span></h3>"
            "<ul>"
            "<li><b>H.264 (Padrão - Universal):</b> funciona em praticamente qualquer aparelho do mundo (TVs antigas e novas, celulares, Windows, Mac e players).</li>"
            "<li><b>H.265 / HEVC (30% a 50% Menor):</b> formato mais moderno que corta o tamanho do arquivo quase pela metade <b>mantendo a mesma nitidez</b> do H.264. Funciona tanto no processador (CPU) quanto em placas de vídeo (GPU) modernas.<br>"
            "<span style='color:#FAB387;'><b>Atenção:</b> TVs ou aparelhos muito antigos podem não reproduzir H.265 nativamente. No computador, players gratuitos como o <b>VLC</b> abrem normalmente.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>3. Resolução <span style='color:#A6ADC8; font-weight:normal;'>(Redução inteligente)</span></h3>"
            "<ul>"
            "<li><b>Original (Padrão):</b> mantém exatamente a resolução original do vídeo.</li>"
            "<li><b>Máx. 1080p (Full HD):</b> reduz apenas vídeos maiores que 1080p (ex.: vídeos 4K passam para Full HD). Vídeos que já são 1080p ou menores <b>não são alterados</b>.</li>"
            "<li><b>Máx. 720p (HD):</b> reduz apenas vídeos maiores que 720p para economizar bastante espaço.<br>"
            "<span style='color:#FAB387;'><b>Atenção:</b> reduzir a resolução diminui um pouco a nitidez quando assistido em telas grandes (como TVs de 40&quot; ou 4K).</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>4. Velocidade e Placa de Vídeo (GPU)</h3>"
            "<ul>"
            "<li><b>🐢 Normal (Padrão):</b> usa cerca de 50% do processador em prioridade baixa e mantém a GPU desligada. Ideal para deixar convertendo enquanto você <b>joga videogame ou trabalha pesado</b> sem travar o computador.</li>"
            "<li><b>⚡ Rápido:</b> usa ~75% do processador. Indicado para quando você está apenas navegando ou em tarefas leves.</li>"
            "<li><b>🚀 Turbo:</b> usa ~85% a 90% do processador (sempre reservando núcleos livres para o Windows não travar). Com GPU ativa, processa até <b>2 vídeos em paralelo</b> (com proteção térmica automática a 80&deg;C).</li>"
            "<li><b>🎮 Usar GPU (disponível nos modos Rápido e Turbo):</b> usa a placa de vídeo (NVIDIA, Intel ou AMD) para converter <b>3x a 5x mais rápido</b>.<br>"
            "<span style='color:#FAB387;'><b>Atenção:</b> arquivos convertidos pela GPU costumam ficar um pouco maiores (~10% a 25%) do que pela CPU na mesma qualidade, e não é indicado usar a GPU enquanto joga.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#A6E3A1;'>💡 Resumo Rápido — Qual escolher?</h3>"
            "<ul>"
            "<li><b>Compatível com tudo + ótima qualidade:</b> Equilibrada + H.264 + Original <i>(Padrão do app)</i></li>"
            "<li><b>Arquivos bem menores compatíveis com tudo:</b> Forte + H.264 + Original</li>"
            "<li><b>Máxima economia de HD mantendo alta nitidez:</b> Equilibrada ou Forte + H.265 / HEVC + Original</li>"
            "<li><b>Conversão ultra-rápida:</b> Modo Rápido ou Turbo + 🎮 Usar GPU</li>"
            "</ul>"
        ),
    },
    "en": {
        "window_title": "Mosaico Thumbnail Pro - MP4/MKV Converter & Mosaic Generator",
        "header_subtitle": "Generate thumbnail mosaics, convert videos to MP4/MKV with embedded cover art, or create high-resolution contact sheets.",
        "lang_tooltip": "Select language",
        "tab_mp4": "🎬 Convert to MP4",
        "tab_mkv": "🎞️ Convert to MKV",
        "tab_mosaic": "🖼️ Mosaic Image Only",
        "tab_name_mp4": "MP4",
        "tab_name_mkv": "MKV",
        "tab_name_mosaic": "Mosaic Only",
        "group_mp4": "⚙️ MP4 Conversion Settings (H.264 / H.265 / AAC + Embedded Cover)",
        "group_mkv": "⚙️ MKV Conversion Settings (H.264 / H.265 / AAC + Embedded Cover)",
        "group_mosaic": "⚙️ Mosaic Sheet Settings (Generates image only - Without altering videos)",
        "lbl_grid": "Grid:",
        "lbl_cols": "Columns:",
        "lbl_rows": "Rows:",
        "tip_cols": "Number of thumbnail columns (1 to 15)",
        "tip_rows": "Number of thumbnail rows (1 to 25)",
        "grid_item": "{r} x {c} ({n} thumbnails)",
        "grid_item_default": "{r} x {c} ({n} thumbnails - Default)",
        "grid_custom": "Custom (Set beside)",
        "cb_jpg": "JPEG (.jpg)",
        "tip_jpg": "Generates mosaic image in JPEG format (Recommended, smaller file size).",
        "cb_png": "PNG (.png)",
        "tip_png": "Generates mosaic image in PNG format (Lossless compression).",
        "cb_overwrite": "Overwrite",
        "tip_overwrite": "If an image with the same name already exists in the folder, overwrites it.",
        "cb_number": "Number",
        "tip_number": "If an image with the same name already exists, creates a numbered copy (e.g., _1, _2).",
        "cb_compress": "Extra Compression (CRF 24)",
        "tip_compress": "Applies smart compression to reduce disk size while keeping excellent visual quality.",
        "cb_save_jpg": "Save Mosaic Image (.jpg)",
        "tip_save_jpg": "Saves a copy of the mosaic image next to the video in addition to embedding it.",
        "btn_dir_image_same": "Image Folder: (Same as video)",
        "btn_dir_mosaic_same": "Mosaic Folder: (Same as video)",
        "btn_dir_custom": "Folder: {path}",
        "dlg_select_output_dir": "Select Output Folder",
        "btn_add_files": "📁 Add Files",
        "btn_add_folder": "📂 Add Folder",
        "btn_start_mp4": "▶️ Start Queue (MP4)",
        "btn_start_mkv": "▶️ Start Queue (MKV)",
        "btn_start_mosaic": "🖼️ Generate Mosaics",
        "btn_pause": "⏸️ Pause",
        "btn_resume": "▶️ Resume",
        "btn_skip": "⏭️ Skip Video",
        "tip_skip": "Immediately skips the current stuck or slow video and moves to the next in queue.",
        "btn_cancel": "🛑 Cancel",
        "btn_remove": "🗑️ Remove Selected",
        "tip_remove": "Removes the selected videos from the queue (you can also press the Delete key).",
        "btn_clear": "🧹 Clear Queue",
        "btn_ok": "OK",
        "btn_yes": "Yes",
        "btn_no": "No",
        "btn_cancel_plain": "Cancel",
        "col_status": "Status / ETA",
        "col_filename": "File Name",
        "col_duration": "Duration",
        "col_resolution": "Resolution",
        "col_size": "Size",
        "col_progress": "Progress",
        "status_pending": "⏳ Pending",
        "status_processing": "🔄 Processing...",
        "status_processing_eta": "🔄 Processing ({eta})",
        "status_done": "✅ Done",
        "status_skipped": "⏭️ Skipped",
        "status_error": "❌ Error",
        "status_cancelled": "🛑 Cancelled",
        "tip_skipped": "Video skipped by user",
        "ctx_remove": "🗑️ Remove from List (Del)",
        "ctx_open_folder": "📂 Open Video Folder",
        "dlg_select_videos": "Select Videos",
        "dlg_videos_filter": "Videos",
        "dlg_select_folder": "Select Folder with Videos",
        "dlg_loading_title": "Loading Videos into List",
        "dlg_loading_init": "Analyzing video metadata...",
        "dlg_loading_label": "Reading metadata: {curr} of {total} ({pct}%)\nFile: {name}",
        "msg_idle": "Drag and drop videos (.ts, .mp4, .mkv, .avi, etc.) to get started.",
        "msg_added_one": "Added 1 video to the queue.",
        "msg_added_many": "✅ {count} video(s) loaded into the queue successfully.",
        "msg_removed": "🗑️ {count} video(s) removed from the queue.",
        "msg_queue_processing": "Processing queue in the background...",
        "msg_progress_line": "📊 Videos: {curr}/{total}  |  ⏱️ Video ETA: {item_eta}  |  ⏳ Queue ETA: {queue_eta}  |  [{name}] {status}",
        "msg_queue_summary_bar": "📊 Completed: {done}/{total} ({pct:.1f}%)  |  ⚡ Active: {active}  |  ⏳ Queue ETA: {queue_eta}",
        "msg_active_video_line": "🎬 #{num} [{name}] {status}  •  ⏱️ ETA: {item_eta}",
        "msg_resumed": "Processing resumed.",
        "msg_paused": "Processing paused.",
        "msg_skipping": "⏭️ Skipping current video and moving to the next...",
        "msg_cancelling": "Cancelling operation...",
        "msg_cleared": "Queue cleared successfully.",
        "msg_done_mosaic": "Mosaics completed! ({ok}/{total} images generated successfully)",
        "msg_done_convert": "Processing completed! ({ok}/{total} videos converted to {fmt})",
        "summary_title": "Queue Summary",
        "summary_errors_header": "⚠️ Items with Errors or Skipped ({count}):",
        "btn_copy_errors": "📋 Copy Errors",
        "tip_copy_errors": "Copies the entire list of failed or skipped items to the clipboard.",
        "btn_copied": "✅ Copied!",
        "summary_mosaic_header": "🖼️ Mosaic Image Generation Completed!\n",
        "summary_mosaic_total": "• Total Videos Selected: {total}",
        "summary_mosaic_ok": "• Mosaics Generated Successfully: {ok}",
        "summary_errors": "• Videos with Errors / Failed: {err}",
        "summary_elapsed": "• Total Elapsed Time: {elapsed}\n",
        "summary_conv_header": "🎬 Queue Processing ({fmt}) Completed!\n",
        "summary_conv_total": "• Total Videos in List: {total}",
        "summary_conv_ok": "• Completed Successfully: {ok} video(s)",
        "summary_space_header": "💽 Disk Space Comparison:",
        "summary_space_init": "• Initial Total Size: {size}",
        "summary_space_final": "• Final Total Size: {size}",
        "summary_space_saved": "🎉 Total Space Saved: {diff} ({pct:.1f}% size reduction)",
        "summary_space_inc": "📈 Total Size Increase: {diff} (+{pct:.1f}% due to {fmt} conversion)",
        "summary_space_same": "⚖️ Disk size remained practically identical.",
        "summary_space_na": "⚖️ Size statistics unavailable.",
        "msg_no_videos_title": "No Videos Found",
        "msg_no_videos_body": "No supported video files were found in this folder.",
        "msg_empty_queue_title": "Empty Queue",
        "msg_empty_queue_body": "There are no pending videos to process in this queue.",
        "msg_ffmpeg_req_title": "FFmpeg Engine Required",
        "msg_ffmpeg_req_body": "FFmpeg and FFprobe were not found in the application folder.\n\nWould you like to download them automatically now (about 30MB)?",
        "msg_ffmpeg_dl_label": "Downloading and setting up portable FFmpeg engine...",
        "msg_ffmpeg_dl_ok_title": "Success",
        "msg_ffmpeg_dl_fail_title": "Download Failed",
        "msg_ffmpeg_dl_fail_body": "Error: {msg}\nDownload FFmpeg manually and place ffmpeg.exe and ffprobe.exe in the application folder.",
        "msg_ffmpeg_extract_fail": "Could not extract FFmpeg executables.",
        "msg_close_busy_title": "⚠️ Processing in Progress",
        "msg_close_busy_body": "The application has not finished processing all videos in the queue yet.\n\n• Active tabs: {tabs}\n• Remaining videos: {count} unfinished video(s)\n\nIf you close now, the current conversion will be stopped (your original files remain safe) and the remaining videos will not be processed.\n\nAre you sure you want to close the application?",
        "msg_close_pending_title": "⚠️ Pending Videos in Queue",
        "msg_close_pending_body": "There are still {count} video(s) in the queue that have not been processed yet (tabs: {tabs}).\n\nIf you close now, the queue list will be lost and you will need to add the videos again later.\n\nDo you really want to close the application?",
        "btn_yes_close": "Yes, close",
        "btn_no_keep_processing": "No, keep processing",
        "btn_no_go_back": "No, go back",
        "unknown": "Unknown",
        "none": "None",
        "mosaic_file": "File: {name}",
        "mosaic_info": "Size: {size}  |  Duration: {dur}  |  Resolution: {res}",
        "mosaic_codecs": "Formats / Codecs: Video: {vcodec} | Audio: {acodec}",
        "proc_extracting": "Capturing frames {curr}/{total}",
        "proc_stitching": "Building mosaic {curr}/{total}",
        "proc_analyzing": "Starting analysis...",
        "proc_fast_copy_start": "Video already compressed! Ultra-fast copying to {fmt}...",
        "proc_fast_copy": "Processing Cover (Fast)",
        "proc_converting": "Converting to {fmt} ({pct}% - Speed {speed})",
        "proc_finalizing": "Finalizing {fmt} file and restoring dates...",
        "proc_done": "Completed successfully!",
        "proc_done_mosaic": "Mosaic generated successfully!",
        "proc_done_fmt": "Completed successfully ({fmt})",
        "err_cancelled": "Operation cancelled by user.",
        "err_skipped": "Video skipped by user.",
        "err_no_frames": "Could not extract frames from this video. The file may be corrupted.",
        "err_ffmpeg_unknown": "Unknown error returned by FFmpeg engine.",
        "err_disk_space": "Insufficient disk space ({free} free). At least {req} is required to safely process this video.",
        "err_watchdog_silence": "Corrupted video: FFmpeg froze and stopped responding for over 25s (complete silence). Automatically aborted to protect the queue.",
        "err_watchdog_stalled": "Corrupted video: speed stuck at {speed:.2f}x (video has not progressed for {secs}s). Automatically aborted to protect the queue.",
        "err_ffmpeg_convert": "FFmpeg error while converting/embedding cover:\n{err}",
        "err_temp_missing": "The temporary {fmt} file was not generated by FFmpeg.",
        "dl_connecting": "Connecting to server to download FFmpeg...",
        "dl_downloading": "Downloading FFmpeg: {downloaded:.1f} MB of {total:.1f} MB",
        "dl_extracting": "Extracting FFmpeg files...",
        "dl_done": "FFmpeg installed and configured successfully!",
        "lbl_speed": "Speed:",
        "speed_normal": "🐢 Normal",
        "speed_fast": "⚡ Fast",
        "speed_turbo": "🚀 Turbo",
        "tip_speed": "Normal: safe for gaming and heavy work (~50% CPU).\nFast: quicker processing (~75% CPU).\nTurbo: maximum speed while keeping cores free for Windows.",
        "cb_use_gpu": "🎮 Use GPU",
        "tip_gpu_normal_disabled": "In Normal mode, GPU acceleration is disabled to avoid affecting games. Select Fast or Turbo to enable it.",
        "tip_gpu_available": "Uses your graphics card ({gpu}) to convert 3x to 5x faster (output file may be slightly larger).",
        "tip_gpu_detecting": "Detecting compatible graphics card...",
        "tip_gpu_unavailable": "No compatible graphics card (NVIDIA, Intel, or AMD) was detected on this computer.",
        "warn_speed_title": "Performance Warning",
        "warn_speed_body": "Fast and Turbo modes use more processor (CPU) resources.\n\nThese modes are not recommended while playing video games or doing heavy work.\n\nIf a queue is currently running, the change will apply starting from the next video.",
        "warn_gpu_title": "Graphics Card (GPU) Warning",
        "warn_gpu_body": "With GPU enabled, conversion is usually 3x to 5x faster, but the final file is typically slightly larger.\n\nUsing the GPU is also not recommended while playing video games or doing heavy work.\n\nIf a queue is currently running, the change will apply starting from the next video.",
        "cb_dont_show_again": "Don't show this warning again",
        "msg_perf_next_video": "⚙️ {mode} mode selected — will apply starting from the next video.",
        "lbl_compression": "Compression:",
        "comp_off": "Off",
        "comp_balanced": "Balanced (Default)",
        "comp_strong": "Strong (Smaller)",
        "comp_max": "Maximum (Max Savings)",
        "tip_compression": "Choose the video compression level.\nStrong and Maximum produce smaller files and take slightly longer.",
        "lbl_codec": "Codec:",
        "codec_h264": "H.264 (Default - Universal)",
        "codec_h265": "H.265 / HEVC (30–50% Smaller)",
        "tip_codec": "H.264: compatible with any TV, phone, and PC.\nH.265 / HEVC: 30% to 50% smaller files with similar sharpness.",
        "lbl_resolution": "Resolution:",
        "res_original": "Original (Default)",
        "res_1080p": "Max 1080p (Full HD)",
        "res_720p": "Max 720p (HD)",
        "tip_resolution": "Only downscales videos larger than the selected limit (never upscales smaller videos).",
        "warn_comp_title": "Strong / Maximum Compression Warning",
        "warn_comp_body": "Strong and Maximum levels create significantly smaller files, but conversion takes slightly longer.\n\nMaximum may introduce minor detail loss in very dark or fast-motion scenes.",
        "warn_h265_title": "H.265 (HEVC) Codec Warning",
        "warn_h265_body": "H.265 (HEVC) creates files 30% to 50% smaller with the same visual quality.\n\nHowever, very old TVs or devices may not play H.265 natively (on PCs, players like VLC open it normally).",
        "warn_res_title": "Resolution Downscale Warning",
        "warn_res_body": "Videos larger than the chosen limit will be downscaled to save significant disk space.\n\nOn large screens (such as TVs), this may slightly reduce sharpness.",
        "btn_options_guide": "ℹ️ Options Guide",
        "lbl_when_done": "When done:",
        "tip_when_done": "Automatically runs the selected action when all active tabs finish (with a 30-second countdown to cancel).",
        "when_done_none": "Do nothing",
        "when_done_shutdown": "Shut down computer",
        "when_done_sleep": "Sleep",
        "when_done_hibernate": "Hibernate",
        "when_done_lock": "Lock computer",
        "when_done_close_app": "Close application",
        "countdown_title": "Scheduled Action",
        "countdown_msg": "All queues have completed!\n\nScheduled action: {action}\nRunning automatically in {secs} second(s)...",
        "btn_run_now": "▶️ Run Now",
        "msg_post_action_cancelled": "Scheduled action cancelled by user.",
        "tip_done_convert_saved": "✅ Done ({fmt})\n⏱️ Time: {elapsed}\n📦 Size: {init} → {final}\n🎉 Saved: {diff} (-{pct:.1f}%)",
        "tip_done_convert_inc": "✅ Done ({fmt})\n⏱️ Time: {elapsed}\n📦 Size: {init} → {final}\n📈 Increased: {diff} (+{pct:.1f}%)",
        "tip_done_convert_same": "✅ Done ({fmt})\n⏱️ Time: {elapsed}\n📦 Size: {init} → {final}\n⚖️ Virtually unchanged size",
        "tip_done_mosaic": "✅ Mosaic generated successfully!\n⏱️ Time: {elapsed}\n🖼️ Image size: {size}",
        "gpu_monitor_label": "🌡️ GPU: {temp}°C  |  Encode: {enc}%",
        "gpu_monitor_thermal": "🔥 GPU: {temp}°C (Thermal protection active)  |  Encode: {enc}%",
        "msg_gpu_cooling": "🌡️ Cooling GPU ({temp}°C)...",
        "tip_options_guide": "Opens a quick guide explaining Compression, Codec (H.264 / H.265), Resolution, Speed Modes, and GPU.",
        "guide_title": "Conversion & Performance Options Guide",
        "guide_html": (
            "<h2 style='color:#89B4FA; margin-top:0;'>ℹ️ Conversion &amp; Performance Options Guide</h2>"
            "<p>Use this quick guide to choose the best balance between <b>file size</b>, "
            "<b>image quality</b>, <b>compatibility</b>, and <b>speed</b>.</p>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>1. Compression <span style='color:#A6ADC8; font-weight:normal;'>(File size vs. Time)</span></h3>"
            "<ul>"
            "<li><b>Off:</b> skips re-encoding when the video is already MP4/MKV with the same codec and resolution. Fastest option and keeps the original size.</li>"
            "<li><b>Balanced (Default):</b> great balance between sharpness, speed, and disk space savings.</li>"
            "<li><b>Strong (Smaller):</b> uses more careful compression, making files <b>~20% to 35% smaller</b> with virtually no visible difference. Takes slightly longer.</li>"
            "<li><b>Maximum (Max Savings):</b> focuses on the smallest possible file size to maximize free disk space. Takes longer and may introduce minor detail loss in very dark or fast-motion scenes.</li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>2. Codec <span style='color:#A6ADC8; font-weight:normal;'>(Video format &amp; compatibility)</span></h3>"
            "<ul>"
            "<li><b>H.264 (Default - Universal):</b> plays on virtually every device (old and new TVs, phones, Windows, Mac, and media players).</li>"
            "<li><b>H.265 / HEVC (30% to 50% Smaller):</b> modern format that cuts file size nearly in half while <b>keeping the same sharpness</b> as H.264. Works on both CPU and modern GPUs.<br>"
            "<span style='color:#FAB387;'><b>Note:</b> very old TVs or devices may not play H.265 natively. On PC, free players like <b>VLC</b> open it normally.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>3. Resolution <span style='color:#A6ADC8; font-weight:normal;'>(Smart downscaling)</span></h3>"
            "<ul>"
            "<li><b>Original (Default):</b> keeps the exact original resolution.</li>"
            "<li><b>Max 1080p (Full HD):</b> only downscales videos larger than 1080p (e.g., 4K becomes Full HD). Videos at 1080p or smaller are <b>not changed</b>.</li>"
            "<li><b>Max 720p (HD):</b> only downscales videos larger than 720p to save significant space.<br>"
            "<span style='color:#FAB387;'><b>Note:</b> reducing resolution slightly lowers sharpness on large screens (such as 40&quot; or 4K TVs).</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>4. Speed &amp; Graphics Card (GPU)</h3>"
            "<ul>"
            "<li><b>🐢 Normal (Default):</b> uses ~50% CPU at low priority and keeps GPU disabled. Ideal while <b>gaming or doing heavy work</b> without freezing the PC.</li>"
            "<li><b>⚡ Fast:</b> uses ~75% CPU. Best for browsing or light tasks.</li>"
            "<li><b>🚀 Turbo:</b> uses ~85% to 90% CPU (always leaving free cores so Windows stays responsive). With GPU enabled, processes up to <b>2 videos in parallel</b> (with automatic 80&deg;C thermal protection).</li>"
            "<li><b>🎮 Use GPU (available in Fast and Turbo):</b> uses your graphics card (NVIDIA, Intel, or AMD) to convert <b>3x to 5x faster</b>.<br>"
            "<span style='color:#FAB387;'><b>Note:</b> GPU-encoded files are usually slightly larger (~10% to 25%) than CPU at the same quality, and GPU encoding is not recommended while gaming.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#A6E3A1;'>💡 Quick Summary — Which should I pick?</h3>"
            "<ul>"
            "<li><b>Universal compatibility + great quality:</b> Balanced + H.264 + Original <i>(App default)</i></li>"
            "<li><b>Much smaller universal files:</b> Strong + H.264 + Original</li>"
            "<li><b>Maximum disk savings with high sharpness:</b> Balanced or Strong + H.265 / HEVC + Original</li>"
            "<li><b>Ultra-fast conversion:</b> Fast or Turbo mode + 🎮 Use GPU</li>"
            "</ul>"
        ),
    },
    "es": {
        "window_title": "Mosaico Thumbnail Pro - Conversor MP4/MKV y Generador de Mosaicos",
        "header_subtitle": "Genera mosaicos de miniaturas, convierte videos a MP4/MKV con portada incrustada o crea hojas de contacto en alta resolución.",
        "lang_tooltip": "Seleccionar idioma",
        "tab_mp4": "🎬 Convertir a MP4",
        "tab_mkv": "🎞️ Convertir a MKV",
        "tab_mosaic": "🖼️ Solo Imagen Mosaico",
        "tab_name_mp4": "MP4",
        "tab_name_mkv": "MKV",
        "tab_name_mosaic": "Solo Mosaico",
        "group_mp4": "⚙️ Configuración de Conversión a MP4 (H.264 / H.265 / AAC + Portada Incrustada)",
        "group_mkv": "⚙️ Configuración de Conversión a MKV (H.264 / H.265 / AAC + Portada Incrustada)",
        "group_mosaic": "⚙️ Configuración de la Hoja de Mosaico (Solo genera la imagen - Sin alterar los videos)",
        "lbl_grid": "Cuadrícula:",
        "lbl_cols": "Columnas:",
        "lbl_rows": "Filas:",
        "tip_cols": "Número de columnas de miniaturas (1 a 15)",
        "tip_rows": "Número de filas de miniaturas (1 a 25)",
        "grid_item": "{r} x {c} ({n} miniaturas)",
        "grid_item_default": "{r} x {c} ({n} miniaturas - Predeterminado)",
        "grid_custom": "Personalizada (Definir al lado)",
        "cb_jpg": "JPEG (.jpg)",
        "tip_jpg": "Genera imagen mosaico en formato JPEG (Recomendado, menor tamaño de archivo).",
        "cb_png": "PNG (.png)",
        "tip_png": "Genera imagen mosaico en formato PNG (Sin pérdida de compresión).",
        "cb_overwrite": "Sobrescribir",
        "tip_overwrite": "Si ya existe una imagen con el mismo nombre en la carpeta, sobrescribe el archivo.",
        "cb_number": "Numerar",
        "tip_number": "Si ya existe una imagen con el mismo nombre, crea una copia numerada (ej.: _1, _2).",
        "cb_compress": "Compresión Adicional (CRF 24)",
        "tip_compress": "Aplica compresión inteligente reduciendo el tamaño en disco manteniendo excelente calidad visual.",
        "cb_save_jpg": "Guardar Imagen Mosaico (.jpg)",
        "tip_save_jpg": "Guarda una copia de la imagen del mosaico junto al video además de incrustarla.",
        "btn_dir_image_same": "Carpeta de Imagen: (Misma del video)",
        "btn_dir_mosaic_same": "Carpeta del Mosaico: (Misma del video)",
        "btn_dir_custom": "Carpeta: {path}",
        "dlg_select_output_dir": "Seleccionar Carpeta de Destino",
        "btn_add_files": "📁 Agregar Archivos",
        "btn_add_folder": "📂 Agregar Carpeta",
        "btn_start_mp4": "▶️ Iniciar Cola (MP4)",
        "btn_start_mkv": "▶️ Iniciar Cola (MKV)",
        "btn_start_mosaic": "🖼️ Generar Mosaicos",
        "btn_pause": "⏸️ Pausar",
        "btn_resume": "▶️ Reanudar",
        "btn_skip": "⏭️ Saltar Video",
        "tip_skip": "Salta inmediatamente el video actual si está bloqueado o lento y avanza al siguiente.",
        "btn_cancel": "🛑 Cancelar",
        "btn_remove": "🗑️ Eliminar Seleccionados",
        "tip_remove": "Elimina los videos seleccionados de la cola (también puedes usar la tecla Supr).",
        "btn_clear": "🧹 Limpiar Cola",
        "btn_ok": "Aceptar",
        "btn_yes": "Sí",
        "btn_no": "No",
        "btn_cancel_plain": "Cancelar",
        "col_status": "Estado / ETA",
        "col_filename": "Nombre del Archivo",
        "col_duration": "Duración",
        "col_resolution": "Resolución",
        "col_size": "Tamaño",
        "col_progress": "Progreso",
        "status_pending": "⏳ Pendiente",
        "status_processing": "🔄 Procesando...",
        "status_processing_eta": "🔄 Procesando ({eta})",
        "status_done": "✅ Completado",
        "status_skipped": "⏭️ Saltado",
        "status_error": "❌ Error",
        "status_cancelled": "🛑 Cancelado",
        "tip_skipped": "Video saltado por el usuario",
        "ctx_remove": "🗑️ Eliminar de la Lista (Supr)",
        "ctx_open_folder": "📂 Abrir Carpeta del Video",
        "dlg_select_videos": "Seleccionar Videos",
        "dlg_videos_filter": "Videos",
        "dlg_select_folder": "Seleccionar Carpeta con Videos",
        "dlg_loading_title": "Cargando Videos en la Lista",
        "dlg_loading_init": "Analizando metadatos de los videos...",
        "dlg_loading_label": "Leyendo metadatos: {curr} de {total} ({pct}%)\nArchivo: {name}",
        "msg_idle": "Arrastra y suelta videos (.ts, .mp4, .mkv, .avi, etc.) para comenzar.",
        "msg_added_one": "1 video agregado a la cola.",
        "msg_added_many": "✅ {count} video(s) cargado(s) en la cola correctamente.",
        "msg_removed": "🗑️ {count} video(s) eliminado(s) de la cola.",
        "msg_queue_processing": "Procesando cola en segundo plano...",
        "msg_progress_line": "📊 Videos: {curr}/{total}  |  ⏱️ Restante del Video: {item_eta}  |  ⏳ Restante de la Cola: {queue_eta}  |  [{name}] {status}",
        "msg_queue_summary_bar": "📊 Completados: {done}/{total} ({pct:.1f}%)  |  ⚡ Activos: {active}  |  ⏳ Restante de la Cola: {queue_eta}",
        "msg_active_video_line": "🎬 #{num} [{name}] {status}  •  ⏱️ Restante: {item_eta}",
        "msg_resumed": "Procesamiento reanudado.",
        "msg_paused": "Procesamiento en pausa.",
        "msg_skipping": "⏭️ Saltando video actual y avanzando al siguiente...",
        "msg_cancelling": "Cancelando operación...",
        "msg_cleared": "Cola limpiada correctamente.",
        "msg_done_mosaic": "¡Mosaicos completados! ({ok}/{total} imágenes generadas correctamente)",
        "msg_done_convert": "¡Procesamiento completado! ({ok}/{total} videos convertidos a {fmt})",
        "summary_title": "Resumen General de la Cola",
        "summary_errors_header": "⚠️ Elementos con Error o Saltados ({count}):",
        "btn_copy_errors": "📋 Copiar Errores",
        "tip_copy_errors": "Copia toda la lista de elementos con error o saltados al portapapeles.",
        "btn_copied": "✅ ¡Copiado!",
        "summary_mosaic_header": "🖼️ ¡Generación de Imágenes Mosaico Completada!\n",
        "summary_mosaic_total": "• Total de Videos Seleccionados: {total}",
        "summary_mosaic_ok": "• Mosaicos Generados con Éxito: {ok}",
        "summary_errors": "• Videos con Error / Fallo: {err}",
        "summary_elapsed": "• Tiempo Total Transcurrido: {elapsed}\n",
        "summary_conv_header": "🎬 ¡Procesamiento de la Cola ({fmt}) Completado!\n",
        "summary_conv_total": "• Total de Videos en la Lista: {total}",
        "summary_conv_ok": "• Completados con Éxito: {ok} video(s)",
        "summary_space_header": "💽 Comparación de Espacio en Disco:",
        "summary_space_init": "• Tamaño Total Inicial: {size}",
        "summary_space_final": "• Tamaño Total Final: {size}",
        "summary_space_saved": "🎉 Ahorro Total de Espacio: {diff} ({pct:.1f}% de reducción)",
        "summary_space_inc": "📈 Aumento Total de Tamaño: {diff} (+{pct:.1f}% debido a la conversión a {fmt})",
        "summary_space_same": "⚖️ El tamaño en disco permaneció prácticamente idéntico.",
        "summary_space_na": "⚖️ Estadísticas de tamaño no disponibles.",
        "msg_no_videos_title": "No se Encontraron Videos",
        "msg_no_videos_body": "No se encontraron archivos de video compatibles en esta carpeta.",
        "msg_empty_queue_title": "Cola Vacía",
        "msg_empty_queue_body": "No hay videos pendientes para procesar en esta cola.",
        "msg_ffmpeg_req_title": "Motor FFmpeg Necesario",
        "msg_ffmpeg_req_body": "No se encontraron FFmpeg y FFprobe en la carpeta de la aplicación.\n\n¿Deseas descargarlos automáticamente ahora (aprox. 30 MB)?",
        "msg_ffmpeg_dl_label": "Descargando y configurando el motor FFmpeg portátil...",
        "msg_ffmpeg_dl_ok_title": "Éxito",
        "msg_ffmpeg_dl_fail_title": "Error en la Descarga",
        "msg_ffmpeg_dl_fail_body": "Error: {msg}\nDescarga FFmpeg manualmente y coloca ffmpeg.exe y ffprobe.exe en la carpeta de la aplicación.",
        "msg_ffmpeg_extract_fail": "No se pudieron extraer los ejecutables de FFmpeg.",
        "msg_close_busy_title": "⚠️ Procesamiento en Curso",
        "msg_close_busy_body": "La aplicación aún no ha terminado de procesar todos los videos de la cola.\n\n• Pestañas activas: {tabs}\n• Videos restantes: {count} video(s) sin terminar\n\nSi cierras ahora, la conversión actual se detendrá (tus archivos originales permanecerán seguros) y los videos restantes no se procesarán.\n\n¿Seguro que deseas cerrar la aplicación?",
        "msg_close_pending_title": "⚠️ Videos Pendientes en la Cola",
        "msg_close_pending_body": "Todavía hay {count} video(s) en la cola que no se han procesado (pestañas: {tabs}).\n\nSi cierras ahora, la lista se perderá y tendrás que agregar los videos nuevamente.\n\n¿Realmente deseas cerrar la aplicación?",
        "btn_yes_close": "Sí, cerrar",
        "btn_no_keep_processing": "No, seguir procesando",
        "btn_no_go_back": "No, volver",
        "unknown": "Desconocido",
        "none": "Ninguno",
        "mosaic_file": "Archivo: {name}",
        "mosaic_info": "Tamaño: {size}  |  Duración: {dur}  |  Resolución: {res}",
        "mosaic_codecs": "Formatos / Códecs: Video: {vcodec} | Audio: {acodec}",
        "proc_extracting": "Capturando fotogramas {curr}/{total}",
        "proc_stitching": "Creando mosaico {curr}/{total}",
        "proc_analyzing": "Iniciando análisis...",
        "proc_fast_copy_start": "¡Video ya comprimido! Copiando a {fmt} ultra rápido...",
        "proc_fast_copy": "Procesando Portada (Rápido)",
        "proc_converting": "Convirtiendo a {fmt} ({pct}% - Vel. {speed})",
        "proc_finalizing": "Finalizando archivo {fmt} y restaurando fechas...",
        "proc_done": "¡Completado con éxito!",
        "proc_done_mosaic": "¡Mosaico generado con éxito!",
        "proc_done_fmt": "Completado con éxito ({fmt})",
        "err_cancelled": "Operación cancelada por el usuario.",
        "err_skipped": "Video saltado por el usuario.",
        "err_no_frames": "No se pudieron extraer fotogramas de este video. El archivo podría estar dañado.",
        "err_ffmpeg_unknown": "Error desconocido devuelto por el motor FFmpeg.",
        "err_disk_space": "Espacio insuficiente en disco ({free} libres). Se necesitan al menos {req} para procesar este video de forma segura.",
        "err_watchdog_silence": "Video dañado: FFmpeg se congeló y dejó de responder durante más de 25 s (silencio total). Abortado automáticamente para proteger la cola.",
        "err_watchdog_stalled": "Video dañado: velocidad bloqueada en {speed:.2f}x (el video no avanza desde hace {secs} s). Abortado automáticamente para proteger la cola.",
        "err_ffmpeg_convert": "Error de FFmpeg al convertir/incrustar portada:\n{err}",
        "err_temp_missing": "El archivo temporal {fmt} no fue generado por FFmpeg.",
        "dl_connecting": "Conectando al servidor para descargar FFmpeg...",
        "dl_downloading": "Descargando FFmpeg: {downloaded:.1f} MB de {total:.1f} MB",
        "dl_extracting": "Extrayendo archivos de FFmpeg...",
        "dl_done": "¡FFmpeg instalado y configurado correctamente!",
        "lbl_speed": "Velocidad:",
        "speed_normal": "🐢 Normal",
        "speed_fast": "⚡ Rápido",
        "speed_turbo": "🚀 Turbo",
        "tip_speed": "Normal: seguro para juegos y trabajo pesado (~50% CPU).\nRápido: mayor agilidad (~75% CPU).\nTurbo: velocidad máxima dejando núcleos libres para Windows.",
        "cb_use_gpu": "🎮 Usar GPU",
        "tip_gpu_normal_disabled": "En modo Normal la tarjeta gráfica (GPU) permanece desactivada para no afectar los juegos. Selecciona Rápido o Turbo para usarla.",
        "tip_gpu_available": "Usa la tarjeta gráfica ({gpu}) para convertir de 3x a 5x más rápido (el archivo final suele ser un poco más grande).",
        "tip_gpu_detecting": "Detectando tarjeta gráfica compatible...",
        "tip_gpu_unavailable": "No se detectó ninguna tarjeta gráfica compatible (NVIDIA, Intel o AMD) en este equipo.",
        "warn_speed_title": "Aviso de Rendimiento",
        "warn_speed_body": "Los modos Rápido y Turbo usan más recursos del procesador (CPU).\n\nNo se recomienda usar estos modos mientras juegas videojuegos o realizas trabajo pesado.\n\nSi hay una cola en curso, el cambio se aplicará a partir del próximo video.",
        "warn_gpu_title": "Aviso sobre Uso de la GPU",
        "warn_gpu_body": "Con la GPU activada, la conversión suele ser de 3x a 5x más rápida, pero el archivo final suele quedar un poco más grande.\n\nEl uso de la GPU tampoco se recomienda mientras juegas videojuegos o realizas trabajo pesado.\n\nSi hay una cola en curso, el cambio se aplicará a partir del próximo video.",
        "cb_dont_show_again": "No mostrar este aviso de nuevo",
        "msg_perf_next_video": "⚙️ Modo {mode} seleccionado — se aplicará a partir del próximo video.",
        "lbl_compression": "Compresión:",
        "comp_off": "Desactivada",
        "comp_balanced": "Equilibrada (Predet.)",
        "comp_strong": "Fuerte (Menor)",
        "comp_max": "Máxima (Ahorro Total)",
        "tip_compression": "Elige el nivel de compresión del video.\nFuerte y Máxima reducen más el tamaño, tardando un poco más.",
        "lbl_codec": "Códec:",
        "codec_h264": "H.264 (Predet. - Universal)",
        "codec_h265": "H.265 / HEVC (30–50% Menor)",
        "tip_codec": "H.264: compatible con cualquier TV, móvil y PC.\nH.265 / HEVC: archivos 30% a 50% más pequeños con la misma nitidez.",
        "lbl_resolution": "Resolución:",
        "res_original": "Original (Predet.)",
        "res_1080p": "Máx. 1080p (Full HD)",
        "res_720p": "Máx. 720p (HD)",
        "tip_resolution": "Solo reduce videos más grandes que el límite elegido (nunca amplía videos pequeños).",
        "warn_comp_title": "Aviso de Compresión Fuerte / Máxima",
        "warn_comp_body": "Los niveles Fuerte y Máxima generan archivos mucho más pequeños, pero la conversión tarda un poco más.\n\nEn el nivel Máxima puede haber una ligera pérdida de detalle en escenas muy oscuras o rápidas.",
        "warn_h265_title": "Aviso sobre Códec H.265 (HEVC)",
        "warn_h265_body": "El códec H.265 (HEVC) crea archivos 30% a 50% más pequeños con la misma calidad visual.\n\nSin embargo, televisores o dispositivos muy antiguos podrían no reproducir H.265 de forma nativa (en PC, reproductores como VLC funcionan bien).",
        "warn_res_title": "Aviso de Reducción de Resolución",
        "warn_res_body": "Los videos con resolución mayor al límite elegido se reducirán para ahorrar bastante espacio en disco.\n\nEn pantallas grandes (como TV), esto puede reducir ligeramente la nitidez.",
        "btn_options_guide": "ℹ️ Guía de Opciones",
        "lbl_when_done": "Al terminar:",
        "tip_when_done": "Ejecuta automáticamente la acción seleccionada cuando terminen todas las pestañas activas (con cuenta atrás de 30 s para cancelar).",
        "when_done_none": "No hacer nada",
        "when_done_shutdown": "Apagar el equipo",
        "when_done_sleep": "Suspender",
        "when_done_hibernate": "Hibernar",
        "when_done_lock": "Bloquear el equipo",
        "when_done_close_app": "Cerrar la aplicación",
        "countdown_title": "Acción Programada",
        "countdown_msg": "¡Todas las colas han terminado!\n\nAcción programada: {action}\nEjecutando automáticamente en {secs} segundo(s)...",
        "btn_run_now": "▶️ Ejecutar Ahora",
        "msg_post_action_cancelled": "Acción programada cancelada por el usuario.",
        "tip_done_convert_saved": "✅ Completado ({fmt})\n⏱️ Tiempo: {elapsed}\n📦 Tamaño: {init} → {final}\n🎉 Ahorro: {diff} (-{pct:.1f}%)",
        "tip_done_convert_inc": "✅ Completado ({fmt})\n⏱️ Tiempo: {elapsed}\n📦 Tamaño: {init} → {final}\n📈 Aumento: {diff} (+{pct:.1f}%)",
        "tip_done_convert_same": "✅ Completado ({fmt})\n⏱️ Tiempo: {elapsed}\n📦 Tamaño: {init} → {final}\n⚖️ Tamaño prácticamente idéntico",
        "tip_done_mosaic": "✅ ¡Mosaico generado con éxito!\n⏱️ Tiempo: {elapsed}\n🖼️ Tamaño de imagen: {size}",
        "gpu_monitor_label": "🌡️ GPU: {temp}°C  |  Encode: {enc}%",
        "gpu_monitor_thermal": "🔥 GPU: {temp}°C (Protección térmica activa)  |  Encode: {enc}%",
        "msg_gpu_cooling": "🌡️ Enfriando GPU ({temp}°C)...",
        "tip_options_guide": "Abre una guía rápida que explica Compresión, Códec (H.264 / H.265), Resolución, Velocidad y GPU.",
        "guide_title": "Guía de Opciones de Conversión y Rendimiento",
        "guide_html": (
            "<h2 style='color:#89B4FA; margin-top:0;'>ℹ️ Guía de Opciones de Conversión y Rendimiento</h2>"
            "<p>Usa esta guía rápida para elegir el mejor equilibrio entre <b>tamaño de archivo</b>, "
            "<b>calidad de imagen</b>, <b>compatibilidad</b> y <b>velocidad</b>.</p>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>1. Compresión <span style='color:#A6ADC8; font-weight:normal;'>(Tamaño vs. Tiempo)</span></h3>"
            "<ul>"
            "<li><b>Desactivada:</b> no recomprime el video (si ya es MP4/MKV con el mismo códec y resolución). Es la más rápida y conserva el tamaño original.</li>"
            "<li><b>Equilibrada (Predet.):</b> excelente equilibrio entre nitidez, velocidad y ahorro de espacio.</li>"
            "<li><b>Fuerte (Menor):</b> compresión más cuidadosa, archivos <b>~20% a 35% más pequeños</b> casi sin diferencia visual. Tarda un poco más.</li>"
            "<li><b>Máxima (Ahorro Total):</b> busca el menor archivo posible. Tarda más y puede haber ligera pérdida de detalle en escenas muy oscuras o rápidas.</li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>2. Códec <span style='color:#A6ADC8; font-weight:normal;'>(Formato y compatibilidad)</span></h3>"
            "<ul>"
            "<li><b>H.264 (Predet. - Universal):</b> compatible con prácticamente cualquier TV, móvil, Windows, Mac y reproductor.</li>"
            "<li><b>H.265 / HEVC (30% a 50% Menor):</b> reduce el tamaño casi a la mitad <b>manteniendo la misma nitidez</b>. Funciona en CPU y GPU modernas.<br>"
            "<span style='color:#FAB387;'><b>Atención:</b> televisores muy antiguos pueden no reproducir H.265 de forma nativa. En PC, <b>VLC</b> lo abre normalmente.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>3. Resolución <span style='color:#A6ADC8; font-weight:normal;'>(Reducción inteligente)</span></h3>"
            "<ul>"
            "<li><b>Original (Predet.):</b> conserva la resolución exacta.</li>"
            "<li><b>Máx. 1080p (Full HD):</b> solo reduce videos mayores a 1080p (ej.: 4K pasa a Full HD). Los menores o iguales a 1080p <b>no se alteran</b>.</li>"
            "<li><b>Máx. 720p (HD):</b> solo reduce videos mayores a 720p.<br>"
            "<span style='color:#FAB387;'><b>Atención:</b> reducir la resolución disminuye un poco la nitidez en pantallas grandes (TV de 40&quot; o 4K).</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>4. Velocidad y Tarjeta Gráfica (GPU)</h3>"
            "<ul>"
            "<li><b>🐢 Normal (Predet.):</b> ~50% CPU en prioridad baja y GPU desactivada. Ideal mientras <b>juegas o trabajas pesado</b>.</li>"
            "<li><b>⚡ Rápido:</b> ~75% CPU. Recomendado para tareas ligeras.</li>"
            "<li><b>🚀 Turbo:</b> ~85% a 90% CPU (siempre deja núcleos libres para Windows). Con GPU activa, procesa hasta <b>2 videos en paralelo</b> (con protección térmica automática a 80&deg;C).</li>"
            "<li><b>🎮 Usar GPU (en Rápido y Turbo):</b> convierte <b>3x a 5x más rápido</b> usando NVIDIA, Intel o AMD.<br>"
            "<span style='color:#FAB387;'><b>Atención:</b> los archivos con GPU suelen quedar ~10% a 25% más grandes que con CPU y no se recomienda mientras juegas.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#A6E3A1;'>💡 Resumen Rápido — ¿Cuál elegir?</h3>"
            "<ul>"
            "<li><b>Compatible con todo + gran calidad:</b> Equilibrada + H.264 + Original <i>(Predeterminado)</i></li>"
            "<li><b>Archivos más pequeños y universales:</b> Fuerte + H.264 + Original</li>"
            "<li><b>Máximo ahorro con gran nitidez:</b> Equilibrada o Fuerte + H.265 / HEVC + Original</li>"
            "<li><b>Conversión ultra rápida:</b> Rápido o Turbo + 🎮 Usar GPU</li>"
            "</ul>"
        ),
    },
    "fr": {
        "window_title": "Mosaico Thumbnail Pro - Convertisseur MP4/MKV et Générateur de Mosaïques",
        "header_subtitle": "Générez des mosaïques de miniatures, convertissez des vidéos en MP4/MKV avec pochette intégrée ou créez des planches contact haute résolution.",
        "lang_tooltip": "Choisir la langue",
        "tab_mp4": "🎬 Convertir en MP4",
        "tab_mkv": "🎞️ Convertir en MKV",
        "tab_mosaic": "🖼️ Image Mosaïque Seule",
        "tab_name_mp4": "MP4",
        "tab_name_mkv": "MKV",
        "tab_name_mosaic": "Mosaïque Seule",
        "group_mp4": "⚙️ Paramètres de Conversion MP4 (H.264 / H.265 / AAC + Pochette Intégrée)",
        "group_mkv": "⚙️ Paramètres de Conversion MKV (H.264 / H.265 / AAC + Pochette Intégrée)",
        "group_mosaic": "⚙️ Paramètres de la Planche Mosaïque (Génère uniquement l'image - Sans modifier les vidéos)",
        "lbl_grid": "Grille :",
        "lbl_cols": "Colonnes :",
        "lbl_rows": "Lignes :",
        "tip_cols": "Nombre de colonnes de miniatures (1 à 15)",
        "tip_rows": "Nombre de lignes de miniatures (1 à 25)",
        "grid_item": "{r} x {c} ({n} miniatures)",
        "grid_item_default": "{r} x {c} ({n} miniatures - Défaut)",
        "grid_custom": "Personnalisée (À côté)",
        "cb_jpg": "JPEG (.jpg)",
        "tip_jpg": "Génère l'image mosaïque au format JPEG (Recommandé, fichier plus léger).",
        "cb_png": "PNG (.png)",
        "tip_png": "Génère l'image mosaïque au format PNG (Compression sans perte).",
        "cb_overwrite": "Écraser",
        "tip_overwrite": "Si une image du même nom existe déjà dans le dossier, elle est remplacée.",
        "cb_number": "Numéroter",
        "tip_number": "Si une image du même nom existe déjà, crée une copie numérotée (ex. : _1, _2).",
        "cb_compress": "Compression Suppl. (CRF 24)",
        "tip_compress": "Applique une compression intelligente pour réduire la taille tout en gardant une excellente qualité.",
        "cb_save_jpg": "Enregistrer Mosaïque (.jpg)",
        "tip_save_jpg": "Enregistre une copie de la mosaïque à côté de la vidéo en plus de l'intégrer.",
        "btn_dir_image_same": "Dossier Image : (Même que vidéo)",
        "btn_dir_mosaic_same": "Dossier Mosaïque : (Même que vidéo)",
        "btn_dir_custom": "Dossier : {path}",
        "dlg_select_output_dir": "Sélectionner le Dossier de Destination",
        "btn_add_files": "📁 Ajouter Fichiers",
        "btn_add_folder": "📂 Ajouter Dossier",
        "btn_start_mp4": "▶️ Démarrer (MP4)",
        "btn_start_mkv": "▶️ Démarrer (MKV)",
        "btn_start_mosaic": "🖼️ Générer Mosaïques",
        "btn_pause": "⏸️ Pause",
        "btn_resume": "▶️ Reprendre",
        "btn_skip": "⏭️ Passer",
        "tip_skip": "Passe immédiatement la vidéo en cours si elle est bloquée ou lente et passe à la suivante.",
        "btn_cancel": "🛑 Annuler",
        "btn_remove": "🗑️ Retirer Sélection",
        "tip_remove": "Retire les vidéos sélectionnées de la file (vous pouvez aussi utiliser la touche Suppr).",
        "btn_clear": "🧹 Vider la File",
        "btn_ok": "OK",
        "btn_yes": "Oui",
        "btn_no": "Non",
        "btn_cancel_plain": "Annuler",
        "col_status": "Statut / ETA",
        "col_filename": "Nom du Fichier",
        "col_duration": "Durée",
        "col_resolution": "Résolution",
        "col_size": "Taille",
        "col_progress": "Progression",
        "status_pending": "⏳ En attente",
        "status_processing": "🔄 Traitement...",
        "status_processing_eta": "🔄 Traitement ({eta})",
        "status_done": "✅ Terminé",
        "status_skipped": "⏭️ Passé",
        "status_error": "❌ Erreur",
        "status_cancelled": "🛑 Annulé",
        "tip_skipped": "Vidéo passée par l'utilisateur",
        "ctx_remove": "🗑️ Retirer de la Liste (Suppr)",
        "ctx_open_folder": "📂 Ouvrir le Dossier",
        "dlg_select_videos": "Sélectionner des Vidéos",
        "dlg_videos_filter": "Vidéos",
        "dlg_select_folder": "Sélectionner un Dossier de Vidéos",
        "dlg_loading_title": "Chargement des Vidéos",
        "dlg_loading_init": "Analyse des métadonnées vidéo...",
        "dlg_loading_label": "Lecture des métadonnées : {curr} sur {total} ({pct}%)\nFichier : {name}",
        "msg_idle": "Glissez-déposez des vidéos (.ts, .mp4, .mkv, .avi, etc.) pour commencer.",
        "msg_added_one": "1 vidéo ajoutée à la file.",
        "msg_added_many": "✅ {count} vidéo(s) chargée(s) dans la file avec succès.",
        "msg_removed": "🗑️ {count} vidéo(s) retirée(s) de la file.",
        "msg_queue_processing": "Traitement de la file en arrière-plan...",
        "msg_progress_line": "📊 Vidéos : {curr}/{total}  |  ⏱️ Restant Vidéo : {item_eta}  |  ⏳ Restant File : {queue_eta}  |  [{name}] {status}",
        "msg_queue_summary_bar": "📊 Terminés : {done}/{total} ({pct:.1f}%)  |  ⚡ Actifs : {active}  |  ⏳ Restant File : {queue_eta}",
        "msg_active_video_line": "🎬 #{num} [{name}] {status}  •  ⏱️ Restant : {item_eta}",
        "msg_resumed": "Traitement repris.",
        "msg_paused": "Traitement en pause.",
        "msg_skipping": "⏭️ Passage à la vidéo suivante...",
        "msg_cancelling": "Annulation en cours...",
        "msg_cleared": "File vidée avec succès.",
        "msg_done_mosaic": "Mosaïques terminées ! ({ok}/{total} images générées avec succès)",
        "msg_done_convert": "Traitement terminé ! ({ok}/{total} vidéos converties en {fmt})",
        "summary_title": "Résumé de la File",
        "summary_errors_header": "⚠️ Éléments en Erreur ou Passés ({count}) :",
        "btn_copy_errors": "📋 Copier les Erreurs",
        "tip_copy_errors": "Copie toute la liste des éléments en erreur ou passés dans le presse-papiers.",
        "btn_copied": "✅ Copié !",
        "summary_mosaic_header": "🖼️ Génération des Mosaïques Terminée !\n",
        "summary_mosaic_total": "• Total de Vidéos Sélectionnées : {total}",
        "summary_mosaic_ok": "• Mosaïques Générées avec Succès : {ok}",
        "summary_errors": "• Vidéos en Erreur / Échec : {err}",
        "summary_elapsed": "• Temps Total Écoulé : {elapsed}\n",
        "summary_conv_header": "🎬 Traitement de la File ({fmt}) Terminé !\n",
        "summary_conv_total": "• Total de Vidéos dans la Liste : {total}",
        "summary_conv_ok": "• Terminées avec Succès : {ok} vidéo(s)",
        "summary_space_header": "💽 Comparaison de l'Espace Disque :",
        "summary_space_init": "• Taille Totale Initiale : {size}",
        "summary_space_final": "• Taille Totale Finale : {size}",
        "summary_space_saved": "🎉 Espace Total Économisé : {diff} ({pct:.1f}% de réduction)",
        "summary_space_inc": "📈 Augmentation Totale de Taille : {diff} (+{pct:.1f}% due à la conversion {fmt})",
        "summary_space_same": "⚖️ La taille sur disque est restée pratiquement identique.",
        "summary_space_na": "⚖️ Statistiques de taille indisponibles.",
        "msg_no_videos_title": "Aucune Vidéo Trouvée",
        "msg_no_videos_body": "Aucun fichier vidéo pris en charge n'a été trouvé dans ce dossier.",
        "msg_empty_queue_title": "File Vide",
        "msg_empty_queue_body": "Il n'y a aucune vidéo en attente à traiter dans cette file.",
        "msg_ffmpeg_req_title": "Moteur FFmpeg Requis",
        "msg_ffmpeg_req_body": "FFmpeg et FFprobe sont introuvables dans le dossier de l'application.\n\nSouhaitez-vous les télécharger automatiquement maintenant (environ 30 Mo) ?",
        "msg_ffmpeg_dl_label": "Téléchargement et configuration de FFmpeg portable...",
        "msg_ffmpeg_dl_ok_title": "Succès",
        "msg_ffmpeg_dl_fail_title": "Échec du Téléchargement",
        "msg_ffmpeg_dl_fail_body": "Erreur : {msg}\nTéléchargez FFmpeg manuellement et placez ffmpeg.exe et ffprobe.exe dans le dossier de l'application.",
        "msg_ffmpeg_extract_fail": "Impossible d'extraire les exécutables FFmpeg.",
        "msg_close_busy_title": "⚠️ Traitement en Cours",
        "msg_close_busy_body": "L'application n'a pas encore fini de traiter toutes les vidéos de la file.\n\n• Onglets actifs : {tabs}\n• Vidéos restantes : {count} vidéo(s) non terminée(s)\n\nSi vous fermez maintenant, la conversion en cours sera arrêtée (vos fichiers d'origine restent intacts) et les vidéos restantes ne seront pas traitées.\n\nVoulez-vous vraiment fermer l'application ?",
        "msg_close_pending_title": "⚠️ Vidéos en Attente dans la File",
        "msg_close_pending_body": "Il reste encore {count} vidéo(s) non traitée(s) dans la file (onglets : {tabs}).\n\nSi vous fermez maintenant, la liste sera perdue et vous devrez ajouter les vidéos à nouveau.\n\nVoulez-vous vraiment fermer l'application ?",
        "btn_yes_close": "Oui, fermer",
        "btn_no_keep_processing": "Non, continuer",
        "btn_no_go_back": "Non, revenir",
        "unknown": "Inconnu",
        "none": "Aucun",
        "mosaic_file": "Fichier : {name}",
        "mosaic_info": "Taille : {size}  |  Durée : {dur}  |  Résolution : {res}",
        "mosaic_codecs": "Formats / Codecs : Vidéo : {vcodec} | Audio : {acodec}",
        "proc_extracting": "Capture d'images {curr}/{total}",
        "proc_stitching": "Assemblage mosaïque {curr}/{total}",
        "proc_analyzing": "Démarrage de l'analyse...",
        "proc_fast_copy_start": "Vidéo déjà compressée ! Copie ultra-rapide vers {fmt}...",
        "proc_fast_copy": "Traitement Pochette (Rapide)",
        "proc_converting": "Conversion en {fmt} ({pct}% - Vit. {speed})",
        "proc_finalizing": "Finalisation du fichier {fmt} et restauration des dates...",
        "proc_done": "Terminé avec succès !",
        "proc_done_mosaic": "Mosaïque générée avec succès !",
        "proc_done_fmt": "Terminé avec succès ({fmt})",
        "err_cancelled": "Opération annulée par l'utilisateur.",
        "err_skipped": "Vidéo passée par l'utilisateur.",
        "err_no_frames": "Impossible d'extraire des images de cette vidéo. Le fichier est peut-être corrompu.",
        "err_ffmpeg_unknown": "Erreur inconnue renvoyée par FFmpeg.",
        "err_disk_space": "Espace disque insuffisant ({free} libres). Au moins {req} sont nécessaires pour traiter cette vidéo en toute sécurité.",
        "err_watchdog_silence": "Vidéo corrompue : FFmpeg s'est figé pendant plus de 25 s (silence total). Interrompu automatiquement pour protéger la file.",
        "err_watchdog_stalled": "Vidéo corrompue : vitesse bloquée à {speed:.2f}x (aucune progression depuis {secs} s). Interrompu automatiquement pour protéger la file.",
        "err_ffmpeg_convert": "Erreur FFmpeg lors de la conversion/intégration de la pochette :\n{err}",
        "err_temp_missing": "Le fichier temporaire {fmt} n'a pas été généré par FFmpeg.",
        "dl_connecting": "Connexion au serveur pour télécharger FFmpeg...",
        "dl_downloading": "Téléchargement de FFmpeg : {downloaded:.1f} Mo sur {total:.1f} Mo",
        "dl_extracting": "Extraction des fichiers FFmpeg...",
        "dl_done": "FFmpeg installé et configuré avec succès !",
        "lbl_speed": "Vitesse :",
        "speed_normal": "🐢 Normal",
        "speed_fast": "⚡ Rapide",
        "speed_turbo": "🚀 Turbo",
        "tip_speed": "Normal : sûr pour les jeux et les tâches lourdes (~50% CPU).\nRapide : plus agile (~75% CPU).\nTurbo : vitesse maximale en gardant des cœurs libres pour Windows.",
        "cb_use_gpu": "🎮 Utiliser GPU",
        "tip_gpu_normal_disabled": "En mode Normal, la carte graphique (GPU) est désactivée pour ne pas gêner les jeux. Choisissez Rapide ou Turbo.",
        "tip_gpu_available": "Utilise la carte graphique ({gpu}) pour convertir 3x à 5x plus vite (le fichier final peut être un peu plus grand).",
        "tip_gpu_detecting": "Détection d'une carte graphique compatible...",
        "tip_gpu_unavailable": "Aucune carte graphique compatible (NVIDIA, Intel ou AMD) n'a été détectée.",
        "warn_speed_title": "Avertissement de Performances",
        "warn_speed_body": "Les modes Rapide et Turbo utilisent davantage de ressources processeur (CPU).\n\nIls ne sont pas recommandés pendant les jeux vidéo ou les travaux lourds.\n\nSi une file est en cours, le changement s'appliquera dès la vidéo suivante.",
        "warn_gpu_title": "Avertissement GPU",
        "warn_gpu_body": "Avec le GPU activé, la conversion est 3x à 5x plus rapide, mais le fichier final est généralement un peu plus volumineux.\n\nL'utilisation du GPU est également déconseillée pendant les jeux vidéo ou les travaux lourds.\n\nSi une file est en cours, le changement s'appliquera dès la vidéo suivante.",
        "cb_dont_show_again": "Ne plus afficher cet avertissement",
        "msg_perf_next_video": "⚙️ Mode {mode} sélectionné — appliqué dès la vidéo suivante.",
        "lbl_compression": "Compression :",
        "comp_off": "Désactivée",
        "comp_balanced": "Équilibrée (Défaut)",
        "comp_strong": "Forte (Plus léger)",
        "comp_max": "Maximale (Économie max.)",
        "tip_compression": "Choisissez le niveau de compression vidéo.\nForte et Maximale réduisent davantage la taille mais prennent un peu plus de temps.",
        "lbl_codec": "Codec :",
        "codec_h264": "H.264 (Défaut - Universel)",
        "codec_h265": "H.265 / HEVC (30–50% moins)",
        "tip_codec": "H.264 : compatible avec tous les téléviseurs, téléphones et PC.\nH.265 / HEVC : fichiers 30% à 50% plus légers à qualité égale.",
        "lbl_resolution": "Résolution :",
        "res_original": "Originale (Défaut)",
        "res_1080p": "Max 1080p (Full HD)",
        "res_720p": "Max 720p (HD)",
        "tip_resolution": "Réduit uniquement les vidéos dépassant la limite choisie (n'agrandit jamais).",
        "warn_comp_title": "Avertissement Compression Forte / Maximale",
        "warn_comp_body": "Les niveaux Forte et Maximale produisent des fichiers beaucoup plus petits, mais la conversion est un peu plus longue.\n\nLe niveau Maximale peut entraîner une légère perte de détails dans les scènes très sombres ou rapides.",
        "warn_h265_title": "Avertissement Codec H.265 (HEVC)",
        "warn_h265_body": "Le codec H.265 (HEVC) génère des fichiers 30% à 50% plus petits à qualité visuelle équivalente.\n\nCependant, les très anciens téléviseurs peuvent ne pas le lire nativement (sur PC, VLC fonctionne normalement).",
        "warn_res_title": "Avertissement Réduction de Résolution",
        "warn_res_body": "Les vidéos plus grandes que la limite choisie seront réduites pour économiser de l'espace disque.\n\nSur les grands écrans (TV), cela peut réduire légèrement la netteté.",
        "btn_options_guide": "ℹ️ Guide des Options",
        "lbl_when_done": "Une fois terminé :",
        "tip_when_done": "Exécute automatiquement l'action choisie lorsque tous les onglets actifs sont terminés (compte à rebours de 30 s pour annuler).",
        "when_done_none": "Ne rien faire",
        "when_done_shutdown": "Éteindre l'ordinateur",
        "when_done_sleep": "Mettre en veille",
        "when_done_hibernate": "Veille prolongée",
        "when_done_lock": "Verrouiller l'ordinateur",
        "when_done_close_app": "Fermer l'application",
        "countdown_title": "Action Programmée",
        "countdown_msg": "Toutes les files sont terminées !\n\nAction programmée : {action}\nExécution automatique dans {secs} seconde(s)...",
        "btn_run_now": "▶️ Exécuter Maintenant",
        "msg_post_action_cancelled": "Action programmée annulée par l'utilisateur.",
        "tip_done_convert_saved": "✅ Terminé ({fmt})\n⏱️ Temps : {elapsed}\n📦 Taille : {init} → {final}\n🎉 Économie : {diff} (-{pct:.1f}%)",
        "tip_done_convert_inc": "✅ Terminé ({fmt})\n⏱️ Temps : {elapsed}\n📦 Taille : {init} → {final}\n📈 Augmentation : {diff} (+{pct:.1f}%)",
        "tip_done_convert_same": "✅ Terminé ({fmt})\n⏱️ Temps : {elapsed}\n📦 Taille : {init} → {final}\n⚖️ Taille quasi identique",
        "tip_done_mosaic": "✅ Mosaïque générée avec succès !\n⏱️ Temps : {elapsed}\n🖼️ Taille de l'image : {size}",
        "gpu_monitor_label": "🌡️ GPU : {temp}°C  |  Encode : {enc}%",
        "gpu_monitor_thermal": "🔥 GPU : {temp}°C (Protection thermique active)  |  Encode : {enc}%",
        "msg_gpu_cooling": "🌡️ Refroidissement GPU ({temp}°C)...",
        "tip_options_guide": "Ouvre un guide rapide expliquant Compression, Codec (H.264 / H.265), Résolution, Vitesse et GPU.",
        "guide_title": "Guide des Options de Conversion et de Performances",
        "guide_html": (
            "<h2 style='color:#89B4FA; margin-top:0;'>ℹ️ Guide des Options de Conversion et de Performances</h2>"
            "<p>Utilisez ce guide rapide pour choisir le meilleur équilibre entre <b>taille</b>, "
            "<b>qualité d'image</b>, <b>compatibilité</b> et <b>vitesse</b>.</p>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>1. Compression <span style='color:#A6ADC8; font-weight:normal;'>(Taille vs. Temps)</span></h3>"
            "<ul>"
            "<li><b>Désactivée :</b> pas de réencodage si la vidéo est déjà en MP4/MKV avec le même codec et résolution.</li>"
            "<li><b>Équilibrée (Défaut) :</b> excellent équilibre entre netteté, vitesse et gain de place.</li>"
            "<li><b>Forte (Plus léger) :</b> compression plus poussée, fichiers <b>~20% à 35% plus petits</b> sans différence visible.</li>"
            "<li><b>Maximale (Économie max.) :</b> taille minimale au prix d'un temps plus long et d'une légère perte dans les scènes sombres/rapides.</li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>2. Codec <span style='color:#A6ADC8; font-weight:normal;'>(Format et compatibilité)</span></h3>"
            "<ul>"
            "<li><b>H.264 (Défaut - Universel) :</b> compatible avec tous les téléviseurs, téléphones, Windows et Mac.</li>"
            "<li><b>H.265 / HEVC (30% à 50% moins) :</b> réduit la taille presque de moitié à netteté égale (CPU et GPU modernes).<br>"
            "<span style='color:#FAB387;'><b>Attention :</b> les très anciens téléviseurs peuvent ne pas le lire nativement. Sur PC, <b>VLC</b> l'ouvre sans problème.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>3. Résolution <span style='color:#A6ADC8; font-weight:normal;'>(Réduction intelligente)</span></h3>"
            "<ul>"
            "<li><b>Originale (Défaut) :</b> conserve la résolution d'origine.</li>"
            "<li><b>Max 1080p (Full HD) :</b> réduit uniquement les vidéos au-dessus de 1080p.</li>"
            "<li><b>Max 720p (HD) :</b> réduit uniquement les vidéos au-dessus de 720p.<br>"
            "<span style='color:#FAB387;'><b>Attention :</b> réduit légèrement la netteté sur les grands écrans (TV 40&quot; ou 4K).</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>4. Vitesse et Carte Graphique (GPU)</h3>"
            "<ul>"
            "<li><b>🐢 Normal (Défaut) :</b> ~50% CPU en priorité basse, GPU désactivé. Idéal en <b>jouant ou travaillant</b>.</li>"
            "<li><b>⚡ Rapide :</b> ~75% CPU pour les tâches légères.</li>"
            "<li><b>🚀 Turbo :</b> ~85% à 90% CPU (garde des cœurs libres pour Windows). Avec GPU actif, traite jusqu'à <b>2 vidéos en parallèle</b> (protection thermique automatique à 80&deg;C).</li>"
            "<li><b>🎮 Utiliser GPU (Rapide / Turbo) :</b> conversion <b>3x à 5x plus rapide</b> via NVIDIA, Intel ou AMD.<br>"
            "<span style='color:#FAB387;'><b>Attention :</b> fichiers ~10% à 25% plus gros qu'avec le CPU, déconseillé en jeu.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#A6E3A1;'>💡 Résumé Rapide</h3>"
            "<ul>"
            "<li><b>Universel + bonne qualité :</b> Équilibrée + H.264 + Originale</li>"
            "<li><b>Plus léger et universel :</b> Forte + H.264 + Originale</li>"
            "<li><b>Économie maximale :</b> Équilibrée ou Forte + H.265 / HEVC + Originale</li>"
            "<li><b>Ultra-rapide :</b> Rapide ou Turbo + 🎮 Utiliser GPU</li>"
            "</ul>"
        ),
    },
    "it": {
        "window_title": "Mosaico Thumbnail Pro - Convertitore MP4/MKV e Generatore di Mosaici",
        "header_subtitle": "Genera mosaici di miniature, converti video in MP4/MKV con copertina incorporata o crea fogli di contatto ad alta risoluzione.",
        "lang_tooltip": "Seleziona lingua",
        "tab_mp4": "🎬 Converti in MP4",
        "tab_mkv": "🎞️ Converti in MKV",
        "tab_mosaic": "🖼️ Solo Immagine Mosaico",
        "tab_name_mp4": "MP4",
        "tab_name_mkv": "MKV",
        "tab_name_mosaic": "Solo Mosaico",
        "group_mp4": "⚙️ Impostazioni Conversione MP4 (H.264 / H.265 / AAC + Copertina Incorporata)",
        "group_mkv": "⚙️ Impostazioni Conversione MKV (H.264 / H.265 / AAC + Copertina Incorporata)",
        "group_mosaic": "⚙️ Impostazioni Foglio Mosaico (Genera solo l'immagine - Senza alterare i video)",
        "lbl_grid": "Griglia:",
        "lbl_cols": "Colonne:",
        "lbl_rows": "Righe:",
        "tip_cols": "Numero di colonne di miniature (1 a 15)",
        "tip_rows": "Numero di righe di miniature (1 a 25)",
        "grid_item": "{r} x {c} ({n} miniature)",
        "grid_item_default": "{r} x {c} ({n} miniature - Predefinita)",
        "grid_custom": "Personalizzata (A lato)",
        "cb_jpg": "JPEG (.jpg)",
        "tip_jpg": "Genera immagine mosaico in formato JPEG (Consigliato, file più leggero).",
        "cb_png": "PNG (.png)",
        "tip_png": "Genera immagine mosaico in formato PNG (Compressione senza perdita).",
        "cb_overwrite": "Sovrascrivi",
        "tip_overwrite": "Se esiste già un'immagine con lo stesso nome nella cartella, la sovrascrive.",
        "cb_number": "Numera",
        "tip_number": "Se esiste già un'immagine con lo stesso nome, crea una copia numerata (es.: _1, _2).",
        "cb_compress": "Compressione Extra (CRF 24)",
        "tip_compress": "Applica compressione intelligente riducendo lo spazio su disco con ottima qualità visiva.",
        "cb_save_jpg": "Salva Mosaico (.jpg)",
        "tip_save_jpg": "Salva una copia dell'immagine mosaico accanto al video oltre a incorporarla.",
        "btn_dir_image_same": "Cartella Immagine: (Stessa del video)",
        "btn_dir_mosaic_same": "Cartella Mosaico: (Stessa del video)",
        "btn_dir_custom": "Cartella: {path}",
        "dlg_select_output_dir": "Seleziona Cartella di Destinazione",
        "btn_add_files": "📁 Aggiungi File",
        "btn_add_folder": "📂 Aggiungi Cartella",
        "btn_start_mp4": "▶️ Avvia Coda (MP4)",
        "btn_start_mkv": "▶️ Avvia Coda (MKV)",
        "btn_start_mosaic": "🖼️ Genera Mosaici",
        "btn_pause": "⏸️ Pausa",
        "btn_resume": "▶️ Riprendi",
        "btn_skip": "⏭️ Salta Video",
        "tip_skip": "Salta immediatamente il video corrente bloccato o lento e passa al successivo.",
        "btn_cancel": "🛑 Annulla",
        "btn_remove": "🗑️ Rimuovi Selezionati",
        "tip_remove": "Rimuove i video selezionati dalla coda (puoi usare anche il tasto Canc).",
        "btn_clear": "🧹 Svuota Coda",
        "btn_ok": "OK",
        "btn_yes": "Sì",
        "btn_no": "No",
        "btn_cancel_plain": "Annulla",
        "col_status": "Stato / ETA",
        "col_filename": "Nome File",
        "col_duration": "Durata",
        "col_resolution": "Risoluzione",
        "col_size": "Dimensione",
        "col_progress": "Avanzamento",
        "status_pending": "⏳ In attesa",
        "status_processing": "🔄 Elaborazione...",
        "status_processing_eta": "🔄 Elaborazione ({eta})",
        "status_done": "✅ Completato",
        "status_skipped": "⏭️ Saltato",
        "status_error": "❌ Errore",
        "status_cancelled": "🛑 Annullato",
        "tip_skipped": "Video saltato dall'utente",
        "ctx_remove": "🗑️ Rimuovi dalla Lista (Canc)",
        "ctx_open_folder": "📂 Apri Cartella Video",
        "dlg_select_videos": "Seleziona Video",
        "dlg_videos_filter": "Video",
        "dlg_select_folder": "Seleziona Cartella con Video",
        "dlg_loading_title": "Caricamento Video nella Lista",
        "dlg_loading_init": "Analisi dei metadati video...",
        "dlg_loading_label": "Lettura metadati: {curr} di {total} ({pct}%)\nFile: {name}",
        "msg_idle": "Trascina e rilascia i video (.ts, .mp4, .mkv, .avi, ecc.) per iniziare.",
        "msg_added_one": "Aggiunto 1 video alla coda.",
        "msg_added_many": "✅ {count} video caricati nella coda con successo.",
        "msg_removed": "🗑️ {count} video rimossi dalla coda.",
        "msg_queue_processing": "Elaborazione della coda in background...",
        "msg_progress_line": "📊 Video: {curr}/{total}  |  ⏱️ Tempo Video: {item_eta}  |  ⏳ Tempo Coda: {queue_eta}  |  [{name}] {status}",
        "msg_queue_summary_bar": "📊 Completati: {done}/{total} ({pct:.1f}%)  |  ⚡ Attivi: {active}  |  ⏳ Tempo Coda: {queue_eta}",
        "msg_active_video_line": "🎬 #{num} [{name}] {status}  •  ⏱️ Rimasto: {item_eta}",
        "msg_resumed": "Elaborazione ripresa.",
        "msg_paused": "Elaborazione in pausa.",
        "msg_skipping": "⏭️ Salto del video corrente e passaggio al successivo...",
        "msg_cancelling": "Annullamento operazione...",
        "msg_cleared": "Coda svuotata con successo.",
        "msg_done_mosaic": "Mosaici completati! ({ok}/{total} immagini generate con successo)",
        "msg_done_convert": "Elaborazione completata! ({ok}/{total} video convertiti in {fmt})",
        "summary_title": "Riepilogo Generale della Coda",
        "summary_errors_header": "⚠️ Elementi con Errore o Saltati ({count}):",
        "btn_copy_errors": "📋 Copia Errori",
        "tip_copy_errors": "Copia l'intero elenco degli elementi con errore o saltati negli appunti.",
        "btn_copied": "✅ Copiato!",
        "summary_mosaic_header": "🖼️ Generazione Immagini Mosaico Completata!\n",
        "summary_mosaic_total": "• Totale Video Selezionati: {total}",
        "summary_mosaic_ok": "• Mosaici Generati con Successo: {ok}",
        "summary_errors": "• Video con Errore / Falliti: {err}",
        "summary_elapsed": "• Tempo Totale Trascorso: {elapsed}\n",
        "summary_conv_header": "🎬 Elaborazione Coda ({fmt}) Completata!\n",
        "summary_conv_total": "• Totale Video nella Lista: {total}",
        "summary_conv_ok": "• Completati con Successo: {ok} video",
        "summary_space_header": "💽 Confronto Spazio su Disco:",
        "summary_space_init": "• Dimensione Totale Iniziale: {size}",
        "summary_space_final": "• Dimensione Totale Finale: {size}",
        "summary_space_saved": "🎉 Risparmio Totale di Spazio: {diff} ({pct:.1f}% di riduzione)",
        "summary_space_inc": "📈 Aumento Totale Dimensione: {diff} (+{pct:.1f}% dovuto alla conversione in {fmt})",
        "summary_space_same": "⚖️ La dimensione su disco è rimasta praticamente identica.",
        "summary_space_na": "⚖️ Statistiche sulla dimensione non disponibili.",
        "msg_no_videos_title": "Nessun Video Trovato",
        "msg_no_videos_body": "Nessun file video supportato trovato in questa cartella.",
        "msg_empty_queue_title": "Coda Vuota",
        "msg_empty_queue_body": "Non ci sono video in attesa da elaborare in questa coda.",
        "msg_ffmpeg_req_title": "Motore FFmpeg Richiesto",
        "msg_ffmpeg_req_body": "FFmpeg e FFprobe non sono stati trovati nella cartella dell'app.\n\nVuoi scaricarli automaticamente ora (circa 30 MB)?",
        "msg_ffmpeg_dl_label": "Download e configurazione di FFmpeg portatile...",
        "msg_ffmpeg_dl_ok_title": "Successo",
        "msg_ffmpeg_dl_fail_title": "Download Fallito",
        "msg_ffmpeg_dl_fail_body": "Errore: {msg}\nScarica FFmpeg manualmente e inserisci ffmpeg.exe e ffprobe.exe nella cartella dell'app.",
        "msg_ffmpeg_extract_fail": "Impossibile estrarre gli eseguibili di FFmpeg.",
        "msg_close_busy_title": "⚠️ Elaborazione in Corso",
        "msg_close_busy_body": "L'applicazione non ha ancora terminato di elaborare tutti i video in coda.\n\n• Schede attive: {tabs}\n• Video rimanenti: {count} video non completato/i\n\nSe chiudi ora, la conversione corrente verrà interrotta (i file originali resteranno al sicuro) e i video rimanenti non verranno elaborati.\n\nSei sicuro di voler chiudere l'applicazione?",
        "msg_close_pending_title": "⚠️ Video in Attesa nella Coda",
        "msg_close_pending_body": "Ci sono ancora {count} video nella coda che non sono stati elaborati (schede: {tabs}).\n\nSe chiudi ora, la lista andrà persa e dovrai aggiungere nuovamente i video.\n\nVuoi davvero chiudere l'applicazione?",
        "btn_yes_close": "Sì, chiudi",
        "btn_no_keep_processing": "No, continua",
        "btn_no_go_back": "No, torna indietro",
        "unknown": "Sconosciuto",
        "none": "Nessuno",
        "mosaic_file": "File: {name}",
        "mosaic_info": "Dimensione: {size}  |  Durata: {dur}  |  Risoluzione: {res}",
        "mosaic_codecs": "Formati / Codec: Video: {vcodec} | Audio: {acodec}",
        "proc_extracting": "Cattura fotogrammi {curr}/{total}",
        "proc_stitching": "Creazione mosaico {curr}/{total}",
        "proc_analyzing": "Avvio analisi...",
        "proc_fast_copy_start": "Video già compresso! Copia ultra-rapida in {fmt}...",
        "proc_fast_copy": "Elaborazione Copertina (Rapido)",
        "proc_converting": "Conversione in {fmt} ({pct}% - Vel. {speed})",
        "proc_finalizing": "Finalizzazione file {fmt} e ripristino date...",
        "proc_done": "Completato con successo!",
        "proc_done_mosaic": "Mosaico generato con successo!",
        "proc_done_fmt": "Completato con successo ({fmt})",
        "err_cancelled": "Operazione annullata dall'utente.",
        "err_skipped": "Video saltato dall'utente.",
        "err_no_frames": "Impossibile estrarre fotogrammi da questo video. Il file potrebbe essere danneggiato.",
        "err_ffmpeg_unknown": "Errore sconosciuto restituito da FFmpeg.",
        "err_disk_space": "Spazio su disco insufficiente ({free} liberi). Servono almeno {req} per elaborare questo video in sicurezza.",
        "err_watchdog_silence": "Video danneggiato: FFmpeg si è bloccato per oltre 25s (silenzio totale). Interrotto automaticamente per proteggere la coda.",
        "err_watchdog_stalled": "Video danneggiato: velocità bloccata a {speed:.2f}x (nessun avanzamento per {secs}s). Interrotto automaticamente per proteggere la coda.",
        "err_ffmpeg_convert": "Errore FFmpeg durante la conversione/incorporazione della copertina:\n{err}",
        "err_temp_missing": "Il file temporaneo {fmt} non è stato generato da FFmpeg.",
        "dl_connecting": "Connessione al server per scaricare FFmpeg...",
        "dl_downloading": "Download di FFmpeg: {downloaded:.1f} MB di {total:.1f} MB",
        "dl_extracting": "Estrazione dei file di FFmpeg...",
        "dl_done": "FFmpeg installato e configurato con successo!",
        "lbl_speed": "Velocità:",
        "speed_normal": "🐢 Normale",
        "speed_fast": "⚡ Rapida",
        "speed_turbo": "🚀 Turbo",
        "tip_speed": "Normale: sicuro per giochi e lavoro pesante (~50% CPU).\nRapida: più veloce (~75% CPU).\nTurbo: massima velocità lasciando core liberi per Windows.",
        "cb_use_gpu": "🎮 Usa GPU",
        "tip_gpu_normal_disabled": "In modalità Normale la GPU è disattivata per non disturbare i giochi. Seleziona Rapida o Turbo per usarla.",
        "tip_gpu_available": "Usa la scheda video ({gpu}) per convertire 3x–5x più velocemente (il file finale potrebbe essere leggermente più grande).",
        "tip_gpu_detecting": "Rilevamento scheda video compatibile...",
        "tip_gpu_unavailable": "Nessuna scheda video compatibile (NVIDIA, Intel o AMD) rilevata su questo PC.",
        "warn_speed_title": "Avviso sulle Prestazioni",
        "warn_speed_body": "Le modalità Rapida e Turbo utilizzano più risorse del processore (CPU).\n\nNon sono consigliate mentre giochi ai videogiochi o svolgi lavori pesanti.\n\nSe una coda è in corso, la modifica verrà applicata dal prossimo video.",
        "warn_gpu_title": "Avviso Uso Scheda Video (GPU)",
        "warn_gpu_body": "Con la GPU attiva la conversione è 3x–5x più veloce, ma il file finale tende a essere leggermente più grande.\n\nL'uso della GPU non è consigliato mentre giochi o svolgi lavori pesanti.\n\nSe una coda è in corso, la modifica verrà applicata dal prossimo video.",
        "cb_dont_show_again": "Non mostrare più questo avviso",
        "msg_perf_next_video": "⚙️ Modalità {mode} selezionata — verrà applicata dal prossimo video.",
        "lbl_compression": "Compressione:",
        "comp_off": "Disattivata",
        "comp_balanced": "Bilanciata (Predef.)",
        "comp_strong": "Forte (Più piccolo)",
        "comp_max": "Massima (Risparmio max.)",
        "tip_compression": "Scegli il livello di compressione video.\nForte e Massima riducono di più la dimensione impiegando un po' più di tempo.",
        "lbl_codec": "Codec:",
        "codec_h264": "H.264 (Predef. - Universale)",
        "codec_h265": "H.265 / HEVC (30–50% meno)",
        "tip_codec": "H.264: compatibile con qualsiasi TV, telefono e PC.\nH.265 / HEVC: file dal 30% al 50% più piccoli a parità di nitidezza.",
        "lbl_resolution": "Risoluzione:",
        "res_original": "Originale (Predef.)",
        "res_1080p": "Max 1080p (Full HD)",
        "res_720p": "Max 720p (HD)",
        "tip_resolution": "Riduce solo i video più grandi del limite scelto (non ingrandisce mai).",
        "warn_comp_title": "Avviso Compressione Forte / Massima",
        "warn_comp_body": "I livelli Forte e Massima creano file molto più piccoli, ma la conversione richiede un po' più di tempo.\n\nCon Massima può verificarsi una lieve perdita di dettagli nelle scene molto scure o veloci.",
        "warn_h265_title": "Avviso Codec H.265 (HEVC)",
        "warn_h265_body": "Il codec H.265 (HEVC) crea file dal 30% al 50% più piccoli mantenendo la stessa qualità visiva.\n\nTuttavia, TV o dispositivi molto vecchi potrebbero non riprodurlo nativamente (su PC, player come VLC funzionano bene).",
        "warn_res_title": "Avviso Riduzione Risoluzione",
        "warn_res_body": "I video più grandi del limite scelto saranno ridimensionati per risparmiare spazio su disco.\n\nSu schermi grandi (come TV), questo può ridurre leggermente la nitidezza.",
        "btn_options_guide": "ℹ️ Guida alle Opzioni",
        "lbl_when_done": "Al termine:",
        "tip_when_done": "Esegue automaticamente l'azione scelta al termine di tutte le schede attive (con conto alla rovescia di 30 s per annullare).",
        "when_done_none": "Non fare nulla",
        "when_done_shutdown": "Spegni il computer",
        "when_done_sleep": "Sospendi",
        "when_done_hibernate": "Iberna",
        "when_done_lock": "Blocca il computer",
        "when_done_close_app": "Chiudi l'applicazione",
        "countdown_title": "Azione Programmata",
        "countdown_msg": "Tutte le code sono terminate!\n\nAzione programmata: {action}\nEsecuzione automatica tra {secs} secondo/i...",
        "btn_run_now": "▶️ Esegui Ora",
        "msg_post_action_cancelled": "Azione programmata annullata dall'utente.",
        "tip_done_convert_saved": "✅ Completato ({fmt})\n⏱️ Tempo: {elapsed}\n📦 Dimensione: {init} → {final}\n🎉 Risparmio: {diff} (-{pct:.1f}%)",
        "tip_done_convert_inc": "✅ Completato ({fmt})\n⏱️ Tempo: {elapsed}\n📦 Dimensione: {init} → {final}\n📈 Aumento: {diff} (+{pct:.1f}%)",
        "tip_done_convert_same": "✅ Completato ({fmt})\n⏱️ Tempo: {elapsed}\n📦 Dimensione: {init} → {final}\n⚖️ Dimensione pressoché identica",
        "tip_done_mosaic": "✅ Mosaico generato con successo!\n⏱️ Tempo: {elapsed}\n🖼️ Dimensione immagine: {size}",
        "gpu_monitor_label": "🌡️ GPU: {temp}°C  |  Encode: {enc}%",
        "gpu_monitor_thermal": "🔥 GPU: {temp}°C (Protezione termica attiva)  |  Encode: {enc}%",
        "msg_gpu_cooling": "🌡️ Raffreddamento GPU ({temp}°C)...",
        "tip_options_guide": "Apre una guida rapida su Compressione, Codec (H.264 / H.265), Risoluzione, Velocità e GPU.",
        "guide_title": "Guida alle Opzioni di Conversione e Prestazioni",
        "guide_html": (
            "<h2 style='color:#89B4FA; margin-top:0;'>ℹ️ Guida alle Opzioni di Conversione e Prestazioni</h2>"
            "<p>Usa questa guida rapida per scegliere il miglior equilibrio tra <b>dimensione</b>, "
            "<b>qualità</b>, <b>compatibilità</b> e <b>velocità</b>.</p>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>1. Compressione <span style='color:#A6ADC8; font-weight:normal;'>(Dimensione vs. Tempo)</span></h3>"
            "<ul>"
            "<li><b>Disattivata:</b> nessuna ricompressione se già MP4/MKV con stesso codec e risoluzione.</li>"
            "<li><b>Bilanciata (Predef.):</b> ottimo equilibrio tra nitidezza, velocità e spazio.</li>"
            "<li><b>Forte (Più piccolo):</b> compressione più accurata, file <b>~20%–35% più piccoli</b> senza differenza visibile.</li>"
            "<li><b>Massima (Risparmio max.):</b> minima dimensione possibile; può ridurre leggermente i dettagli nelle scene scure o veloci.</li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>2. Codec <span style='color:#A6ADC8; font-weight:normal;'>(Formato e compatibilità)</span></h3>"
            "<ul>"
            "<li><b>H.264 (Predef. - Universale):</b> compatibile con quasi ogni TV, telefono e PC.</li>"
            "<li><b>H.265 / HEVC (30%–50% meno):</b> riduce la dimensione quasi della metà a parità di nitidezza (CPU e GPU moderne).<br>"
            "<span style='color:#FAB387;'><b>Attenzione:</b> TV molto vecchie potrebbero non supportare H.265. Su PC, <b>VLC</b> lo apre normalmente.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>3. Risoluzione <span style='color:#A6ADC8; font-weight:normal;'>(Riduzione intelligente)</span></h3>"
            "<ul>"
            "<li><b>Originale (Predef.):</b> mantiene la risoluzione esatta.</li>"
            "<li><b>Max 1080p (Full HD):</b> riduce solo i video più grandi di 1080p.</li>"
            "<li><b>Max 720p (HD):</b> riduce solo i video più grandi di 720p.<br>"
            "<span style='color:#FAB387;'><b>Attenzione:</b> può ridurre leggermente la nitidezza su TV grandi (40&quot; o 4K).</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>4. Velocità e Scheda Video (GPU)</h3>"
            "<ul>"
            "<li><b>🐢 Normale (Predef.):</b> ~50% CPU a priorità bassa, GPU spenta. Ideale mentre <b>giochi o lavori</b>.</li>"
            "<li><b>⚡ Rapida:</b> ~75% CPU per attività leggere.</li>"
            "<li><b>🚀 Turbo:</b> ~85%–90% CPU lasciando core liberi per Windows. Con GPU attiva elabora fino a <b>2 video in parallelo</b> (protezione termica automatica a 80&deg;C).</li>"
            "<li><b>🎮 Usa GPU (Rapida / Turbo):</b> converte <b>3x–5x più velocemente</b> con NVIDIA, Intel o AMD.<br>"
            "<span style='color:#FAB387;'><b>Attenzione:</b> file ~10%–25% più grandi rispetto alla CPU; sconsigliato mentre si gioca.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#A6E3A1;'>💡 Riepilogo Rapido</h3>"
            "<ul>"
            "<li><b>Universale + ottima qualità:</b> Bilanciata + H.264 + Originale</li>"
            "<li><b>File più piccoli universali:</b> Forte + H.264 + Originale</li>"
            "<li><b>Massimo risparmio con nitidezza:</b> Bilanciata o Forte + H.265 / HEVC + Originale</li>"
            "<li><b>Conversione ultra-rapida:</b> Rapida o Turbo + 🎮 Usa GPU</li>"
            "</ul>"
        ),
    },
    "de": {
        "window_title": "Mosaico Thumbnail Pro - MP4/MKV-Konverter & Mosaik-Generator",
        "header_subtitle": "Erstellen Sie Vorschaubild-Mosaike, konvertieren Sie Videos in MP4/MKV mit eingebettetem Cover oder hochauflösende Kontaktbögen.",
        "lang_tooltip": "Sprache auswählen",
        "tab_mp4": "🎬 In MP4 konvertieren",
        "tab_mkv": "🎞️ In MKV konvertieren",
        "tab_mosaic": "🖼️ Nur Mosaikbild",
        "tab_name_mp4": "MP4",
        "tab_name_mkv": "MKV",
        "tab_name_mosaic": "Nur Mosaik",
        "group_mp4": "⚙️ MP4-Konvertierungseinstellungen (H.264 / H.265 / AAC + Eingebettetes Cover)",
        "group_mkv": "⚙️ MKV-Konvertierungseinstellungen (H.264 / H.265 / AAC + Eingebettetes Cover)",
        "group_mosaic": "⚙️ Mosaikbogen-Einstellungen (Erstellt nur das Bild - Videos bleiben unverändert)",
        "lbl_grid": "Raster:",
        "lbl_cols": "Spalten:",
        "lbl_rows": "Zeilen:",
        "tip_cols": "Anzahl der Vorschaubild-Spalten (1 bis 15)",
        "tip_rows": "Anzahl der Vorschaubild-Zeilen (1 bis 25)",
        "grid_item": "{r} x {c} ({n} Miniaturbilder)",
        "grid_item_default": "{r} x {c} ({n} Miniaturbilder - Standard)",
        "grid_custom": "Benutzerdefiniert (Daneben)",
        "cb_jpg": "JPEG (.jpg)",
        "tip_jpg": "Erstellt das Mosaikbild im JPEG-Format (Empfohlen, kleinere Dateigröße).",
        "cb_png": "PNG (.png)",
        "tip_png": "Erstellt das Mosaikbild im PNG-Format (Verlustfreie Komprimierung).",
        "cb_overwrite": "Überschreiben",
        "tip_overwrite": "Überschreibt die Datei, wenn bereits ein Bild mit demselben Namen existiert.",
        "cb_number": "Nummerieren",
        "tip_number": "Erstellt eine nummerierte Kopie (z. B. _1, _2), wenn der Name bereits existiert.",
        "cb_compress": "Extra-Komprimierung (CRF 24)",
        "tip_compress": "Reduziert die Dateigröße intelligent bei sehr guter Bildqualität.",
        "cb_save_jpg": "Mosaikbild speichern (.jpg)",
        "tip_save_jpg": "Speichert eine Kopie des Mosaikbildes neben dem Video zusätzlich zur Einbettung.",
        "btn_dir_image_same": "Bildordner: (Wie Video)",
        "btn_dir_mosaic_same": "Mosaikordner: (Wie Video)",
        "btn_dir_custom": "Ordner: {path}",
        "dlg_select_output_dir": "Zielordner auswählen",
        "btn_add_files": "📁 Dateien",
        "btn_add_folder": "📂 Ordner",
        "btn_start_mp4": "▶️ Starten (MP4)",
        "btn_start_mkv": "▶️ Starten (MKV)",
        "btn_start_mosaic": "🖼️ Mosaike erstellen",
        "btn_pause": "⏸️ Pause",
        "btn_resume": "▶️ Fortsetzen",
        "btn_skip": "⏭️ Überspringen",
        "tip_skip": "Überspringt das aktuelle hängende oder langsame Video sofort.",
        "btn_cancel": "🛑 Abbrechen",
        "btn_remove": "🗑️ Auswahl entfernen",
        "tip_remove": "Entfernt ausgewählte Videos aus der Warteschlange (auch per Entf-Taste).",
        "btn_clear": "🧹 Leeren",
        "btn_ok": "OK",
        "btn_yes": "Ja",
        "btn_no": "Nein",
        "btn_cancel_plain": "Abbrechen",
        "col_status": "Status / ETA",
        "col_filename": "Dateiname",
        "col_duration": "Dauer",
        "col_resolution": "Auflösung",
        "col_size": "Größe",
        "col_progress": "Fortschritt",
        "status_pending": "⏳ Ausstehend",
        "status_processing": "🔄 Läuft...",
        "status_processing_eta": "🔄 Läuft ({eta})",
        "status_done": "✅ Fertig",
        "status_skipped": "⏭️ Übersprungen",
        "status_error": "❌ Fehler",
        "status_cancelled": "🛑 Abgebrochen",
        "tip_skipped": "Video vom Benutzer übersprungen",
        "ctx_remove": "🗑️ Aus Liste entfernen (Entf)",
        "ctx_open_folder": "📂 Video-Ordner öffnen",
        "dlg_select_videos": "Videos auswählen",
        "dlg_videos_filter": "Videos",
        "dlg_select_folder": "Ordner mit Videos auswählen",
        "dlg_loading_title": "Videos werden geladen",
        "dlg_loading_init": "Video-Metadaten werden analysiert...",
        "dlg_loading_label": "Lese Metadaten: {curr} von {total} ({pct}%)\nDatei: {name}",
        "msg_idle": "Videos (.ts, .mp4, .mkv, .avi usw.) per Drag & Drop hierher ziehen.",
        "msg_added_one": "1 Video zur Warteschlange hinzugefügt.",
        "msg_added_many": "✅ {count} Video(s) erfolgreich in die Warteschlange geladen.",
        "msg_removed": "🗑️ {count} Video(s) aus der Warteschlange entfernt.",
        "msg_queue_processing": "Warteschlange wird im Hintergrund verarbeitet...",
        "msg_progress_line": "📊 Videos: {curr}/{total}  |  ⏱️ Video-ETA: {item_eta}  |  ⏳ Gesamt-ETA: {queue_eta}  |  [{name}] {status}",
        "msg_queue_summary_bar": "📊 Fertig: {done}/{total} ({pct:.1f}%)  |  ⚡ Aktiv: {active}  |  ⏳ Gesamt-ETA: {queue_eta}",
        "msg_active_video_line": "🎬 #{num} [{name}] {status}  •  ⏱️ Verbleibend: {item_eta}",
        "msg_resumed": "Verarbeitung fortgesetzt.",
        "msg_paused": "Verarbeitung pausiert.",
        "msg_skipping": "⏭️ Aktuelles Video wird übersprungen...",
        "msg_cancelling": "Vorgang wird abgebrochen...",
        "msg_cleared": "Warteschlange erfolgreich geleert.",
        "msg_done_mosaic": "Mosaike fertig! ({ok}/{total} Bilder erfolgreich erstellt)",
        "msg_done_convert": "Verarbeitung abgeschlossen! ({ok}/{total} Videos nach {fmt} konvertiert)",
        "summary_title": "Zusammenfassung der Warteschlange",
        "summary_errors_header": "⚠️ Fehlerhafte oder übersprungene Elemente ({count}):",
        "btn_copy_errors": "📋 Fehler kopieren",
        "tip_copy_errors": "Kopiert die gesamte Liste der fehlerhaften oder übersprungenen Elemente in die Zwischenablage.",
        "btn_copied": "✅ Kopiert!",
        "summary_mosaic_header": "🖼️ Mosaikbilderstellung abgeschlossen!\n",
        "summary_mosaic_total": "• Ausgewählte Videos gesamt: {total}",
        "summary_mosaic_ok": "• Erfolgreich erstellte Mosaike: {ok}",
        "summary_errors": "• Videos mit Fehler: {err}",
        "summary_elapsed": "• Gesamtdauer: {elapsed}\n",
        "summary_conv_header": "🎬 Warteschlange ({fmt}) abgeschlossen!\n",
        "summary_conv_total": "• Videos in der Liste gesamt: {total}",
        "summary_conv_ok": "• Erfolgreich abgeschlossen: {ok} Video(s)",
        "summary_space_header": "💽 Speicherplatz-Vergleich:",
        "summary_space_init": "• Ursprüngliche Gesamtgröße: {size}",
        "summary_space_final": "• Finale Gesamtgröße: {size}",
        "summary_space_saved": "🎉 Gesparter Speicherplatz: {diff} ({pct:.1f}% kleiner)",
        "summary_space_inc": "📈 Größenzunahme gesamt: {diff} (+{pct:.1f}% durch {fmt}-Konvertierung)",
        "summary_space_same": "⚖️ Die Dateigröße blieb nahezu unverändert.",
        "summary_space_na": "⚖️ Größenstatistiken nicht verfügbar.",
        "msg_no_videos_title": "Keine Videos gefunden",
        "msg_no_videos_body": "In diesem Ordner wurden keine unterstützten Videodateien gefunden.",
        "msg_empty_queue_title": "Warteschlange leer",
        "msg_empty_queue_body": "Es sind keine ausstehenden Videos in dieser Warteschlange vorhanden.",
        "msg_ffmpeg_req_title": "FFmpeg erforderlich",
        "msg_ffmpeg_req_body": "FFmpeg und FFprobe wurden im Programmordner nicht gefunden.\n\nMöchten Sie sie jetzt automatisch herunterladen (ca. 30 MB)?",
        "msg_ffmpeg_dl_label": "Portables FFmpeg wird heruntergeladen und eingerichtet...",
        "msg_ffmpeg_dl_ok_title": "Erfolg",
        "msg_ffmpeg_dl_fail_title": "Download fehlgeschlagen",
        "msg_ffmpeg_dl_fail_body": "Fehler: {msg}\nLaden Sie FFmpeg manuell herunter und legen Sie ffmpeg.exe und ffprobe.exe in den Programmordner.",
        "msg_ffmpeg_extract_fail": "FFmpeg-Dateien konnten nicht entpackt werden.",
        "msg_close_busy_title": "⚠️ Verarbeitung läuft",
        "msg_close_busy_body": "Die Anwendung hat noch nicht alle Videos in der Warteschlange verarbeitet.\n\n• Aktive Tabs: {tabs}\n• Verbleibende Videos: {count} noch nicht abgeschlossen\n\nWenn Sie jetzt schließen, wird die laufende Konvertierung gestoppt (Ihre Originaldateien bleiben sicher) und die restlichen Videos werden nicht verarbeitet.\n\nMöchten Sie die Anwendung wirklich schließen?",
        "msg_close_pending_title": "⚠️ Ausstehende Videos in der Warteschlange",
        "msg_close_pending_body": "Es befinden sich noch {count} unverarbeitete Video(s) in der Warteschlange (Tabs: {tabs}).\n\nWenn Sie jetzt schließen, geht die Liste verloren und Sie müssen die Videos später erneut hinzufügen.\n\nMöchten Sie die Anwendung wirklich schließen?",
        "btn_yes_close": "Ja, schließen",
        "btn_no_keep_processing": "Nein, weiterarbeiten",
        "btn_no_go_back": "Nein, zurück",
        "unknown": "Unbekannt",
        "none": "Keine",
        "mosaic_file": "Datei: {name}",
        "mosaic_info": "Größe: {size}  |  Dauer: {dur}  |  Auflösung: {res}",
        "mosaic_codecs": "Formate / Codecs: Video: {vcodec} | Audio: {acodec}",
        "proc_extracting": "Frames erfassen {curr}/{total}",
        "proc_stitching": "Mosaik erstellen {curr}/{total}",
        "proc_analyzing": "Analyse wird gestartet...",
        "proc_fast_copy_start": "Video bereits komprimiert! Ultraschnelles Kopieren nach {fmt}...",
        "proc_fast_copy": "Cover verarbeiten (Schnell)",
        "proc_converting": "Konvertiere nach {fmt} ({pct}% - Geschw. {speed})",
        "proc_finalizing": "{fmt}-Datei wird finalisiert und Datum wiederhergestellt...",
        "proc_done": "Erfolgreich abgeschlossen!",
        "proc_done_mosaic": "Mosaik erfolgreich erstellt!",
        "proc_done_fmt": "Erfolgreich abgeschlossen ({fmt})",
        "err_cancelled": "Vorgang vom Benutzer abgebrochen.",
        "err_skipped": "Video vom Benutzer übersprungen.",
        "err_no_frames": "Aus diesem Video konnten keine Frames extrahiert werden. Die Datei ist möglicherweise beschädigt.",
        "err_ffmpeg_unknown": "Unbekannter Fehler von FFmpeg.",
        "err_disk_space": "Nicht genügend Speicherplatz ({free} frei). Mindestens {req} erforderlich.",
        "err_watchdog_silence": "Beschädigtes Video: FFmpeg hat über 25s nicht reagiert. Automatisch abgebrochen, um die Warteschlange zu schützen.",
        "err_watchdog_stalled": "Beschädigtes Video: Geschwindigkeit hing bei {speed:.2f}x ({secs}s ohne Fortschritt). Automatisch abgebrochen.",
        "err_ffmpeg_convert": "FFmpeg-Fehler beim Konvertieren/Einbetten des Covers:\n{err}",
        "err_temp_missing": "Die temporäre {fmt}-Datei wurde von FFmpeg nicht erstellt.",
        "dl_connecting": "Verbindung zum Server für FFmpeg-Download...",
        "dl_downloading": "FFmpeg wird heruntergeladen: {downloaded:.1f} MB von {total:.1f} MB",
        "dl_extracting": "FFmpeg-Dateien werden entpackt...",
        "dl_done": "FFmpeg erfolgreich installiert und eingerichtet!",
        "lbl_speed": "Tempo:",
        "speed_normal": "🐢 Normal",
        "speed_fast": "⚡ Schnell",
        "speed_turbo": "🚀 Turbo",
        "tip_speed": "Normal: sicher für Spiele und schwere Arbeit (~50% CPU).\nSchnell: zügiger (~75% CPU).\nTurbo: maximales Tempo mit freien Kernen für Windows.",
        "cb_use_gpu": "🎮 GPU nutzen",
        "tip_gpu_normal_disabled": "Im Modus Normal ist die GPU deaktiviert, um Spiele nicht zu beeinträchtigen. Wählen Sie Schnell oder Turbo.",
        "tip_gpu_available": "Nutzt die Grafikkarte ({gpu}) für 3x–5x schnellere Konvertierung (Datei kann etwas größer werden).",
        "tip_gpu_detecting": "Kompatible Grafikkarte wird gesucht...",
        "tip_gpu_unavailable": "Keine kompatible Grafikkarte (NVIDIA, Intel oder AMD) auf diesem PC gefunden.",
        "warn_speed_title": "Leistungshinweis",
        "warn_speed_body": "Die Modi Schnell und Turbo beanspruchen mehr Prozessorleistung (CPU).\n\nNicht empfohlen, während Sie Videospiele spielen oder rechenintensive Arbeit erledigen.\n\nFalls eine Warteschlange läuft, gilt die Änderung ab dem nächsten Video.",
        "warn_gpu_title": "Hinweis zur GPU-Nutzung",
        "warn_gpu_body": "Mit aktiver GPU ist die Konvertierung 3x–5x schneller, aber die Ausgabedatei ist meist etwas größer.\n\nDie GPU-Nutzung wird während Spielen oder schwerer Arbeit ebenfalls nicht empfohlen.\n\nFalls eine Warteschlange läuft, gilt die Änderung ab dem nächsten Video.",
        "cb_dont_show_again": "Diesen Hinweis nicht mehr anzeigen",
        "msg_perf_next_video": "⚙️ Modus {mode} gewählt — gilt ab dem nächsten Video.",
        "lbl_compression": "Komprimierung:",
        "comp_off": "Aus",
        "comp_balanced": "Ausgewogen (Standard)",
        "comp_strong": "Stark (Kleiner)",
        "comp_max": "Maximal (Max. Ersparnis)",
        "tip_compression": "Wählen Sie die Komprimierungsstufe.\nStark und Maximal erzeugen kleinere Dateien, dauern aber etwas länger.",
        "lbl_codec": "Codec:",
        "codec_h264": "H.264 (Standard - Universal)",
        "codec_h265": "H.265 / HEVC (30–50% kleiner)",
        "tip_codec": "H.264: kompatibel mit jedem TV, Handy und PC.\nH.265 / HEVC: 30–50% kleinere Dateien bei gleicher Schärfe.",
        "lbl_resolution": "Auflösung:",
        "res_original": "Original (Standard)",
        "res_1080p": "Max. 1080p (Full HD)",
        "res_720p": "Max. 720p (HD)",
        "tip_resolution": "Verkleinert nur Videos oberhalb des gewählten Limits (vergrößert niemals).",
        "warn_comp_title": "Hinweis: Starke / Maximale Komprimierung",
        "warn_comp_body": "Die Stufen Stark und Maximal erzeugen deutlich kleinere Dateien, benötigen aber etwas mehr Zeit.\n\nBei Maximal kann es in sehr dunklen oder schnellen Szenen zu leichtem Detailverlust kommen.",
        "warn_h265_title": "Hinweis zum Codec H.265 (HEVC)",
        "warn_h265_body": "H.265 (HEVC) erzeugt 30–50% kleinere Dateien bei gleicher Bildqualität.\n\nSehr alte Fernseher oder Geräte spielen H.265 eventuell nicht nativ ab (auf dem PC öffnet VLC es problemlos).",
        "warn_res_title": "Hinweis zur Auflösungsreduzierung",
        "warn_res_body": "Videos über dem gewählten Limit werden verkleinert, um viel Speicherplatz zu sparen.\n\nAuf großen Bildschirmen (z. B. TV) kann die Schärfe leicht abnehmen.",
        "btn_options_guide": "ℹ️ Optionshilfe",
        "lbl_when_done": "Nach Abschluss:",
        "tip_when_done": "Führt die gewählte Aktion automatisch aus, sobald alle aktiven Tabs fertig sind (30 s Countdown zum Abbrechen).",
        "when_done_none": "Nichts tun",
        "when_done_shutdown": "Computer herunterfahren",
        "when_done_sleep": "Energie sparen",
        "when_done_hibernate": "Ruhezustand",
        "when_done_lock": "Computer sperren",
        "when_done_close_app": "Anwendung schließen",
        "countdown_title": "Geplante Aktion",
        "countdown_msg": "Alle Warteschlangen wurden abgeschlossen!\n\nGeplante Aktion: {action}\nAutomatische Ausführung in {secs} Sekunde(n)...",
        "btn_run_now": "▶️ Jetzt ausführen",
        "msg_post_action_cancelled": "Geplante Aktion vom Benutzer abgebrochen.",
        "tip_done_convert_saved": "✅ Fertig ({fmt})\n⏱️ Dauer: {elapsed}\n📦 Größe: {init} → {final}\n🎉 Ersparnis: {diff} (-{pct:.1f}%)",
        "tip_done_convert_inc": "✅ Fertig ({fmt})\n⏱️ Dauer: {elapsed}\n📦 Größe: {init} → {final}\n📈 Zunahme: {diff} (+{pct:.1f}%)",
        "tip_done_convert_same": "✅ Fertig ({fmt})\n⏱️ Dauer: {elapsed}\n📦 Größe: {init} → {final}\n⚖️ Größe nahezu unverändert",
        "tip_done_mosaic": "✅ Mosaik erfolgreich erstellt!\n⏱️ Dauer: {elapsed}\n🖼️ Bildgröße: {size}",
        "gpu_monitor_label": "🌡️ GPU: {temp}°C  |  Encode: {enc}%",
        "gpu_monitor_thermal": "🔥 GPU: {temp}°C (Hitzeschutz aktiv)  |  Encode: {enc}%",
        "msg_gpu_cooling": "🌡️ GPU kühlt ab ({temp}°C)...",
        "tip_options_guide": "Öffnet eine kurze Anleitung zu Komprimierung, Codec (H.264 / H.265), Auflösung, Tempo und GPU.",
        "guide_title": "Anleitung: Konvertierungs- und Leistungsoptionen",
        "guide_html": (
            "<h2 style='color:#89B4FA; margin-top:0;'>ℹ️ Anleitung: Konvertierungs- und Leistungsoptionen</h2>"
            "<p>Diese Übersicht hilft bei der Wahl zwischen <b>Dateigröße</b>, <b>Bildqualität</b>, "
            "<b>Kompatibilität</b> und <b>Geschwindigkeit</b>.</p>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>1. Komprimierung <span style='color:#A6ADC8; font-weight:normal;'>(Größe vs. Zeit)</span></h3>"
            "<ul>"
            "<li><b>Aus:</b> keine Neukodierung, wenn Format, Codec und Auflösung bereits passen.</li>"
            "<li><b>Ausgewogen (Standard):</b> optimale Balance aus Schärfe, Tempo und Platzersparnis.</li>"
            "<li><b>Stark (Kleiner):</b> sorgfältigere Komprimierung, <b>~20%–35% kleinere Dateien</b> ohne sichtbaren Verlust.</li>"
            "<li><b>Maximal (Max. Ersparnis):</b> kleinstmögliche Datei; kann in dunklen/schnellen Szenen leichte Detailverluste zeigen.</li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>2. Codec <span style='color:#A6ADC8; font-weight:normal;'>(Format &amp; Kompatibilität)</span></h3>"
            "<ul>"
            "<li><b>H.264 (Standard - Universal):</b> läuft auf praktisch jedem Fernseher, Handy und PC.</li>"
            "<li><b>H.265 / HEVC (30%–50% kleiner):</b> halbiert die Dateigröße fast bei gleicher Schärfe (CPU &amp; moderne GPU).<br>"
            "<span style='color:#FAB387;'><b>Hinweis:</b> sehr alte Geräte unterstützen H.265 teils nicht. Auf dem PC spielt <b>VLC</b> es problemlos ab.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>3. Auflösung <span style='color:#A6ADC8; font-weight:normal;'>(Intelligente Verkleinerung)</span></h3>"
            "<ul>"
            "<li><b>Original (Standard):</b> behält die Originalauflösung bei.</li>"
            "<li><b>Max. 1080p (Full HD):</b> verkleinert nur Videos über 1080p.</li>"
            "<li><b>Max. 720p (HD):</b> verkleinert nur Videos über 720p.<br>"
            "<span style='color:#FAB387;'><b>Hinweis:</b> auf großen TV-Geräten (40&quot;/4K) kann die Schärfe leicht sinken.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>4. Tempo &amp; Grafikkarte (GPU)</h3>"
            "<ul>"
            "<li><b>🐢 Normal (Standard):</b> ~50% CPU, niedrige Priorität, GPU aus. Sicher beim <b>Spielen &amp; Arbeiten</b>.</li>"
            "<li><b>⚡ Schnell:</b> ~75% CPU für leichte Aufgaben.</li>"
            "<li><b>🚀 Turbo:</b> ~85%–90% CPU (lässt Kerne für Windows frei). Mit GPU verarbeitet es bis zu <b>2 Videos parallel</b> (automatischer Hitzeschutz bei 80&deg;C).</li>"
            "<li><b>🎮 GPU nutzen (Schnell / Turbo):</b> <b>3x–5x schneller</b> via NVIDIA, Intel oder AMD.<br>"
            "<span style='color:#FAB387;'><b>Hinweis:</b> GPU-Dateien sind meist ~10%–25% größer als CPU-Dateien; nicht empfohlen beim Spielen.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#A6E3A1;'>💡 Kurzübersicht</h3>"
            "<ul>"
            "<li><b>Universell + gute Qualität:</b> Ausgewogen + H.264 + Original</li>"
            "<li><b>Kleiner &amp; universell:</b> Stark + H.264 + Original</li>"
            "<li><b>Maximale Ersparnis + Schärfe:</b> Ausgewogen/Stark + H.265 / HEVC + Original</li>"
            "<li><b>Ultra-schnell:</b> Schnell oder Turbo + 🎮 GPU nutzen</li>"
            "</ul>"
        ),
    },
    "ru": {
        "window_title": "Mosaico Thumbnail Pro - Конвертер MP4/MKV и генератор мозаики",
        "header_subtitle": "Создавайте мозаики миниатюр, конвертируйте видео в MP4/MKV со встроенной обложкой или делайте контактные листы высокого разрешения.",
        "lang_tooltip": "Выбрать язык",
        "tab_mp4": "🎬 Конвертировать в MP4",
        "tab_mkv": "🎞️ Конвертировать в MKV",
        "tab_mosaic": "🖼️ Только мозаика",
        "tab_name_mp4": "MP4",
        "tab_name_mkv": "MKV",
        "tab_name_mosaic": "Только мозаика",
        "group_mp4": "⚙️ Настройки конвертации в MP4 (H.264 / H.265 / AAC + обложка)",
        "group_mkv": "⚙️ Настройки конвертации в MKV (H.264 / H.265 / AAC + обложка)",
        "group_mosaic": "⚙️ Настройки мозаики (Создаётся только изображение - видео не изменяются)",
        "lbl_grid": "Сетка:",
        "lbl_cols": "Столбцы:",
        "lbl_rows": "Строки:",
        "tip_cols": "Количество столбцов миниатюр (от 1 до 15)",
        "tip_rows": "Количество строк миниатюр (от 1 до 25)",
        "grid_item": "{r} x {c} ({n} миниатюр)",
        "grid_item_default": "{r} x {c} ({n} миниатюр - по умолч.)",
        "grid_custom": "Своя (указать рядом)",
        "cb_jpg": "JPEG (.jpg)",
        "tip_jpg": "Создаёт мозаику в формате JPEG (рекомендуется, меньший размер файла).",
        "cb_png": "PNG (.png)",
        "tip_png": "Создаёт мозаику в формате PNG (без потерь качества).",
        "cb_overwrite": "Перезаписать",
        "tip_overwrite": "Если файл с таким именем уже есть в папке, он будет перезаписан.",
        "cb_number": "Нумеровать",
        "tip_number": "Если файл с таким именем уже есть, создаётся копия с номером (например, _1, _2).",
        "cb_compress": "Доп. сжатие (CRF 24)",
        "tip_compress": "Умное сжатие уменьшает размер файла при отличном качестве изображения.",
        "cb_save_jpg": "Сохранить мозаику (.jpg)",
        "tip_save_jpg": "Сохраняет копию изображения мозаики рядом с видео помимо встраивания.",
        "btn_dir_image_same": "Папка изображения: (как у видео)",
        "btn_dir_mosaic_same": "Папка мозаики: (как у видео)",
        "btn_dir_custom": "Папка: {path}",
        "dlg_select_output_dir": "Выберите папку назначения",
        "btn_add_files": "📁 Добавить файлы",
        "btn_add_folder": "📂 Добавить папку",
        "btn_start_mp4": "▶️ Запустить (MP4)",
        "btn_start_mkv": "▶️ Запустить (MKV)",
        "btn_start_mosaic": "🖼️ Создать мозаики",
        "btn_pause": "⏸️ Пауза",
        "btn_resume": "▶️ Продолжить",
        "btn_skip": "⏭️ Пропустить",
        "tip_skip": "Немедленно пропускает текущее зависшее или медленное видео и переходит к следующему.",
        "btn_cancel": "🛑 Отмена",
        "btn_remove": "🗑️ Удалить выбранные",
        "tip_remove": "Удаляет выбранные видео из очереди (также можно нажать клавишу Delete).",
        "btn_clear": "🧹 Очистить",
        "btn_ok": "ОК",
        "btn_yes": "Да",
        "btn_no": "Нет",
        "btn_cancel_plain": "Отмена",
        "col_status": "Статус / ETA",
        "col_filename": "Имя файла",
        "col_duration": "Длительность",
        "col_resolution": "Разрешение",
        "col_size": "Размер",
        "col_progress": "Прогресс",
        "status_pending": "⏳ Ожидание",
        "status_processing": "🔄 Обработка...",
        "status_processing_eta": "🔄 Обработка ({eta})",
        "status_done": "✅ Готово",
        "status_skipped": "⏭️ Пропущено",
        "status_error": "❌ Ошибка",
        "status_cancelled": "🛑 Отменено",
        "tip_skipped": "Видео пропущено пользователем",
        "ctx_remove": "🗑️ Удалить из списка (Del)",
        "ctx_open_folder": "📂 Открыть папку с видео",
        "dlg_select_videos": "Выберите видео",
        "dlg_videos_filter": "Видео",
        "dlg_select_folder": "Выберите папку с видео",
        "dlg_loading_title": "Загрузка видео в список",
        "dlg_loading_init": "Анализ метаданных видео...",
        "dlg_loading_label": "Чтение метаданных: {curr} из {total} ({pct}%)\nФайл: {name}",
        "msg_idle": "Перетащите видео (.ts, .mp4, .mkv, .avi и др.), чтобы начать.",
        "msg_added_one": "В очередь добавлено 1 видео.",
        "msg_added_many": "✅ Успешно загружено видео в очередь: {count}.",
        "msg_removed": "🗑️ Удалено видео из очереди: {count}.",
        "msg_queue_processing": "Обработка очереди в фоновом режиме...",
        "msg_progress_line": "📊 Видео: {curr}/{total}  |  ⏱️ Осталось (видео): {item_eta}  |  ⏳ Осталось (очередь): {queue_eta}  |  [{name}] {status}",
        "msg_queue_summary_bar": "📊 Готово: {done}/{total} ({pct:.1f}%)  |  ⚡ Активно: {active}  |  ⏳ Осталось (очередь): {queue_eta}",
        "msg_active_video_line": "🎬 #{num} [{name}] {status}  •  ⏱️ Осталось: {item_eta}",
        "msg_resumed": "Обработка возобновлена.",
        "msg_paused": "Обработка приостановлена.",
        "msg_skipping": "⏭️ Пропуск текущего видео и переход к следующему...",
        "msg_cancelling": "Отмена операции...",
        "msg_cleared": "Очередь успешно очищена.",
        "msg_done_mosaic": "Мозаики готовы! ({ok}/{total} изображений успешно создано)",
        "msg_done_convert": "Обработка завершена! ({ok}/{total} видео конвертировано в {fmt})",
        "summary_title": "Сводка очереди",
        "summary_errors_header": "⚠️ Элементы с ошибками или пропущенные ({count}):",
        "btn_copy_errors": "📋 Копировать ошибки",
        "tip_copy_errors": "Копирует весь список элементов с ошибками или пропущенных в буфер обмена.",
        "btn_copied": "✅ Скопировано!",
        "summary_mosaic_header": "🖼️ Создание мозаик завершено!\n",
        "summary_mosaic_total": "• Всего выбрано видео: {total}",
        "summary_mosaic_ok": "• Успешно создано мозаик: {ok}",
        "summary_errors": "• Видео с ошибками: {err}",
        "summary_elapsed": "• Затрачено времени: {elapsed}\n",
        "summary_conv_header": "🎬 Обработка очереди ({fmt}) завершена!\n",
        "summary_conv_total": "• Всего видео в списке: {total}",
        "summary_conv_ok": "• Успешно завершено: {ok} видео",
        "summary_space_header": "💽 Сравнение дискового пространства:",
        "summary_space_init": "• Исходный общий размер: {size}",
        "summary_space_final": "• Итоговый общий размер: {size}",
        "summary_space_saved": "🎉 Общая экономия места: {diff} (уменьшение на {pct:.1f}%)",
        "summary_space_inc": "📈 Общее увеличение размера: {diff} (+{pct:.1f}% из-за конвертации в {fmt})",
        "summary_space_same": "⚖️ Размер на диске практически не изменился.",
        "summary_space_na": "⚖️ Статистика размера недоступна.",
        "msg_no_videos_title": "Видео не найдены",
        "msg_no_videos_body": "В этой папке не найдено поддерживаемых видеофайлов.",
        "msg_empty_queue_title": "Очередь пуста",
        "msg_empty_queue_body": "В этой очереди нет ожидающих обработки видео.",
        "msg_ffmpeg_req_title": "Требуется FFmpeg",
        "msg_ffmpeg_req_body": "FFmpeg и FFprobe не найдены в папке приложения.\n\nСкачать их автоматически сейчас (около 30 МБ)?",
        "msg_ffmpeg_dl_label": "Загрузка и настройка портативного FFmpeg...",
        "msg_ffmpeg_dl_ok_title": "Успешно",
        "msg_ffmpeg_dl_fail_title": "Ошибка загрузки",
        "msg_ffmpeg_dl_fail_body": "Ошибка: {msg}\nСкачайте FFmpeg вручную и поместите ffmpeg.exe и ffprobe.exe в папку приложения.",
        "msg_ffmpeg_extract_fail": "Не удалось извлечь исполняемые файлы FFmpeg.",
        "msg_close_busy_title": "⚠️ Выполняется обработка",
        "msg_close_busy_body": "Приложение ещё не завершило обработку всех видео в очереди.\n\n• Активные вкладки: {tabs}\n• Осталось видео: {count} ещё не завершено\n\nЕсли закрыть сейчас, текущая конвертация будет остановлена (исходные файлы останутся в безопасности), а оставшиеся видео не будут обработаны.\n\nВы уверены, что хотите закрыть приложение?",
        "msg_close_pending_title": "⚠️ Есть ожидающие видео в очереди",
        "msg_close_pending_body": "В очереди осталось {count} необработанных видео (вкладки: {tabs}).\n\nЕсли закрыть сейчас, список будет потерян и видео придётся добавить заново.\n\nВы действительно хотите закрыть приложение?",
        "btn_yes_close": "Да, закрыть",
        "btn_no_keep_processing": "Нет, продолжить",
        "btn_no_go_back": "Нет, вернуться",
        "unknown": "Неизвестно",
        "none": "Нет",
        "mosaic_file": "Файл: {name}",
        "mosaic_info": "Размер: {size}  |  Длительность: {dur}  |  Разрешение: {res}",
        "mosaic_codecs": "Форматы / Кодеки: Видео: {vcodec} | Аудио: {acodec}",
        "proc_extracting": "Извлечение кадров {curr}/{total}",
        "proc_stitching": "Сборка мозаики {curr}/{total}",
        "proc_analyzing": "Начало анализа...",
        "proc_fast_copy_start": "Видео уже сжато! Сверхбыстрое копирование в {fmt}...",
        "proc_fast_copy": "Обработка обложки (быстро)",
        "proc_converting": "Конвертация в {fmt} ({pct}% - Скор. {speed})",
        "proc_finalizing": "Завершение файла {fmt} и восстановление дат...",
        "proc_done": "Успешно завершено!",
        "proc_done_mosaic": "Мозаика успешно создана!",
        "proc_done_fmt": "Успешно завершено ({fmt})",
        "err_cancelled": "Операция отменена пользователем.",
        "err_skipped": "Видео пропущено пользователем.",
        "err_no_frames": "Не удалось извлечь кадры из этого видео. Файл может быть повреждён.",
        "err_ffmpeg_unknown": "Неизвестная ошибка движка FFmpeg.",
        "err_disk_space": "Недостаточно места на диске (свободно {free}). Требуется не менее {req} для безопасной обработки.",
        "err_watchdog_silence": "Повреждённое видео: FFmpeg не отвечает более 25с (полное зависание). Автоматически прервано для защиты очереди.",
        "err_watchdog_stalled": "Повреждённое видео: скорость застряла на {speed:.2f}x (нет прогресса {secs}с). Автоматически прервано для защиты очереди.",
        "err_ffmpeg_convert": "Ошибка FFmpeg при конвертации/встраивании обложки:\n{err}",
        "err_temp_missing": "Временный файл {fmt} не был создан FFmpeg.",
        "dl_connecting": "Подключение к серверу для загрузки FFmpeg...",
        "dl_downloading": "Загрузка FFmpeg: {downloaded:.1f} МБ из {total:.1f} МБ",
        "dl_extracting": "Распаковка файлов FFmpeg...",
        "dl_done": "FFmpeg успешно установлен и настроен!",
        "lbl_speed": "Скорость:",
        "speed_normal": "🐢 Обычный",
        "speed_fast": "⚡ Быстрый",
        "speed_turbo": "🚀 Турбо",
        "tip_speed": "Обычный: безопасно для игр и тяжёлой работы (~50% CPU).\nБыстрый: ускоренная обработка (~75% CPU).\nТурбо: максимум скорости, оставляя ядра для Windows.",
        "cb_use_gpu": "🎮 Исп. GPU",
        "tip_gpu_normal_disabled": "В обычном режиме видеокарта (GPU) отключена, чтобы не мешать играм. Выберите Быстрый или Турбо.",
        "tip_gpu_available": "Использует видеокарту ({gpu}) для ускорения конвертации в 3–5 раз (итоговый файл может быть чуть больше).",
        "tip_gpu_detecting": "Поиск совместимой видеокарты...",
        "tip_gpu_unavailable": "Совместимая видеокарта (NVIDIA, Intel или AMD) не обнаружена на этом ПК.",
        "warn_speed_title": "Предупреждение о производительности",
        "warn_speed_body": "Режимы «Быстрый» и «Турбо» используют больше ресурсов процессора (CPU).\n\nНе рекомендуется включать их во время игр или тяжёлой работы.\n\nЕсли очередь уже запущена, изменение применится со следующего видео.",
        "warn_gpu_title": "Предупреждение об использовании GPU",
        "warn_gpu_body": "При включённом GPU конвертация в 3–5 раз быстрее, но итоговый файл обычно немного больше по размеру.\n\nИспользование GPU также не рекомендуется во время игр или тяжёлой работы.\n\nЕсли очередь уже запущена, изменение применится со следующего видео.",
        "cb_dont_show_again": "Больше не показывать это предупреждение",
        "msg_perf_next_video": "⚙️ Выбран режим «{mode}» — применится со следующего видео.",
        "lbl_compression": "Сжатие:",
        "comp_off": "Выкл.",
        "comp_balanced": "Баланс (по умолч.)",
        "comp_strong": "Сильное (меньше)",
        "comp_max": "Максимум (экономия)",
        "tip_compression": "Выберите уровень сжатия видео.\nСильное и Максимум уменьшают размер файла, но занимают чуть больше времени.",
        "lbl_codec": "Кодек:",
        "codec_h264": "H.264 (по умолч. - универсал.)",
        "codec_h265": "H.265 / HEVC (на 30–50% меньше)",
        "tip_codec": "H.264: работает на любом ТВ, телефоне и ПК.\nH.265 / HEVC: файлы на 30–50% меньше при той же чёткости.",
        "lbl_resolution": "Разрешение:",
        "res_original": "Исходное (по умолч.)",
        "res_1080p": "Макс. 1080p (Full HD)",
        "res_720p": "Макс. 720p (HD)",
        "tip_resolution": "Уменьшает только видео больше выбранного предела (не увеличивает маленькие).",
        "warn_comp_title": "Предупреждение о сильном сжатии",
        "warn_comp_body": "Уровни «Сильное» и «Максимум» делают файлы заметно меньше, но конвертация занимает немного больше времени.\n\nНа уровне «Максимум» возможна лёгкая потеря деталей в очень тёмных или динамичных сценах.",
        "warn_h265_title": "Предупреждение о кодеке H.265 (HEVC)",
        "warn_h265_body": "Кодек H.265 (HEVC) уменьшает размер файлов на 30–50% при том же качестве изображения.\n\nОднако очень старые ТВ или устройства могут не поддерживать H.265 (на ПК плееры вроде VLC открывают его без проблем).",
        "warn_res_title": "Предупреждение об уменьшении разрешения",
        "warn_res_body": "Видео с разрешением выше выбранного предела будут уменьшены для экономии места на диске.\n\nНа больших экранах (например, ТВ) чёткость может слегка снизиться.",
        "btn_options_guide": "ℹ️ Справка по опциям",
        "lbl_when_done": "По завершении:",
        "tip_when_done": "Автоматически выполняет выбранное действие после завершения всех активных вкладок (отсчёт 30 с для отмены).",
        "when_done_none": "Ничего не делать",
        "when_done_shutdown": "Выключить компьютер",
        "when_done_sleep": "Спящий режим",
        "when_done_hibernate": "Гибернация",
        "when_done_lock": "Заблокировать компьютер",
        "when_done_close_app": "Закрыть приложение",
        "countdown_title": "Запланированное действие",
        "countdown_msg": "Все очереди завершены!\n\nДействие: {action}\nАвтовыполнение через {secs} сек...",
        "btn_run_now": "▶️ Выполнить сейчас",
        "msg_post_action_cancelled": "Запланированное действие отменено пользователем.",
        "tip_done_convert_saved": "✅ Готово ({fmt})\n⏱️ Время: {elapsed}\n📦 Размер: {init} → {final}\n🎉 Экономия: {diff} (-{pct:.1f}%)",
        "tip_done_convert_inc": "✅ Готово ({fmt})\n⏱️ Время: {elapsed}\n📦 Размер: {init} → {final}\n📈 Увеличение: {diff} (+{pct:.1f}%)",
        "tip_done_convert_same": "✅ Готово ({fmt})\n⏱️ Время: {elapsed}\n📦 Размер: {init} → {final}\n⚖️ Размер почти не изменился",
        "tip_done_mosaic": "✅ Мозаика успешно создана!\n⏱️ Время: {elapsed}\n🖼️ Размер изображения: {size}",
        "gpu_monitor_label": "🌡️ GPU: {temp}°C  |  Encode: {enc}%",
        "gpu_monitor_thermal": "🔥 GPU: {temp}°C (Термозащита активна)  |  Encode: {enc}%",
        "msg_gpu_cooling": "🌡️ Охлаждение GPU ({temp}°C)...",
        "tip_options_guide": "Открывает краткую справку о сжатии, кодеках (H.264 / H.265), разрешении, скорости и GPU.",
        "guide_title": "Справка по настройкам конвертации и скорости",
        "guide_html": (
            "<h2 style='color:#89B4FA; margin-top:0;'>ℹ️ Справка по настройкам конвертации и скорости</h2>"
            "<p>Используйте это руководство, чтобы выбрать лучший баланс между <b>размером файла</b>, "
            "<b>качеством</b>, <b>совместимостью</b> и <b>скоростью</b>.</p>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>1. Сжатие <span style='color:#A6ADC8; font-weight:normal;'>(Размер vs. Время)</span></h3>"
            "<ul>"
            "<li><b>Выкл.:</b> без перекодирования, если файл уже MP4/MKV с тем же кодеком и разрешением.</li>"
            "<li><b>Баланс (по умолч.):</b> оптимальное сочетание чёткости, скорости и экономии места.</li>"
            "<li><b>Сильное (меньше):</b> более тщательное сжатие, файлы <b>на ~20%–35% меньше</b> почти без потери качества.</li>"
            "<li><b>Максимум (экономия):</b> минимальный размер файла; возможна лёгкая потеря деталей в тёмных или быстрых сценах.</li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>2. Кодек <span style='color:#A6ADC8; font-weight:normal;'>(Формат и совместимость)</span></h3>"
            "<ul>"
            "<li><b>H.264 (по умолч. - универсал.):</b> работает практически на любом ТВ, смартфоне и ПК.</li>"
            "<li><b>H.265 / HEVC (на 30%–50% меньше):</b> уменьшает файл почти вдвое при той же чёткости (CPU и современные GPU).<br>"
            "<span style='color:#FAB387;'><b>Внимание:</b> очень старые устройства могут не поддерживать H.265. На ПК его без проблем открывает <b>VLC</b>.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>3. Разрешение <span style='color:#A6ADC8; font-weight:normal;'>(Умное уменьшение)</span></h3>"
            "<ul>"
            "<li><b>Исходное (по умолч.):</b> сохраняет оригинальное разрешение.</li>"
            "<li><b>Макс. 1080p (Full HD):</b> уменьшает только видео больше 1080p.</li>"
            "<li><b>Макс. 720p (HD):</b> уменьшает только видео больше 720p.<br>"
            "<span style='color:#FAB387;'><b>Внимание:</b> на больших экранах (ТВ 40&quot; / 4K) чёткость может немного снизиться.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#89B4FA;'>4. Скорость и видеокарта (GPU)</h3>"
            "<ul>"
            "<li><b>🐢 Обычный (по умолч.):</b> ~50% CPU, низкий приоритет, GPU выкл. Безопасно для <b>игр и работы</b>.</li>"
            "<li><b>⚡ Быстрый:</b> ~75% CPU для лёгких задач.</li>"
            "<li><b>🚀 Турбо:</b> ~85%–90% CPU (оставляет ядра для Windows). С GPU обрабатывает до <b>2 видео параллельно</b> (автоматическая термозащита при 80&deg;C).</li>"
            "<li><b>🎮 Исп. GPU (Быстрый / Турбо):</b> конвертация <b>в 3–5 раз быстрее</b> на NVIDIA, Intel или AMD.<br>"
            "<span style='color:#FAB387;'><b>Внимание:</b> файлы через GPU обычно на ~10%–25% больше, чем через CPU; не рекомендуется во время игр.</span></li>"
            "</ul>"
            "<hr style='border:1px solid #45475A;'>"
            "<h3 style='color:#A6E3A1;'>💡 Кратко — что выбрать?</h3>"
            "<ul>"
            "<li><b>Универсально + качество:</b> Баланс + H.264 + Исходное</li>"
            "<li><b>Меньше размер + совместимость:</b> Сильное + H.264 + Исходное</li>"
            "<li><b>Макс. экономия с чёткостью:</b> Баланс/Сильное + H.265 / HEVC + Исходное</li>"
            "<li><b>Максимальная скорость:</b> Быстрый или Турбо + 🎮 Исп. GPU</li>"
            "</ul>"
        ),
    },
}


def _get_settings():
    return QSettings("MosaicoThumbnailPro", "MosaicoThumbnailPro")


def load_saved_language():
    global _current_language
    try:
        saved = _get_settings().value("language", DEFAULT_LANGUAGE)
        if saved in _VALID_CODES:
            _current_language = saved
        else:
            _current_language = DEFAULT_LANGUAGE
    except Exception:
        _current_language = DEFAULT_LANGUAGE
    return _current_language


def get_language():
    return _current_language


def set_language(code, persist=True):
    global _current_language
    if code not in _VALID_CODES:
        code = DEFAULT_LANGUAGE
    _current_language = code
    if persist:
        try:
            settings = _get_settings()
            settings.setValue("language", code)
            settings.sync()
        except Exception as e:
            print(f"Aviso ao salvar idioma: {e}")
    return _current_language


def t(key, **kwargs):
    lang_dict = TRANSLATIONS.get(_current_language, TRANSLATIONS[DEFAULT_LANGUAGE])
    text = lang_dict.get(key)
    if text is None:
        text = TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


def _draw_flag(code, width=256, height=176):
    """Gera uma imagem RGBA nítida da bandeira em alta resolução para supersampling."""
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (width, height), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)

    if code == "pt_BR":
        # Brasil: verde, losango amarelo, círculo azul, faixa branca curvada
        d.rectangle([0, 0, width, height], fill=(0, 156, 59, 255))
        mx, my = width / 2, height / 2
        diamond = [(mx, height * 0.12), (width * 0.90, my), (mx, height * 0.88), (width * 0.10, my)]
        d.polygon(diamond, fill=(255, 223, 0, 255))
        r = height * 0.27
        d.ellipse([mx - r, my - r, mx + r, my + r], fill=(0, 39, 118, 255))
        # Faixa branca curvada dentro do círculo azul
        pts_top = []
        pts_bot = []
        for i in range(41):
            ang = math.radians(-18 + (i / 40) * 36)
            x = mx - r * 1.02 + (i / 40) * (r * 2.04)
            # Leve arco suave inclinado
            dx = (i / 40) - 0.5
            y_center = my + (dx * r * 0.30) - (0.25 - dx * dx) * r * 0.55
            pts_top.append((x, y_center - r * 0.085))
            pts_bot.append((x, y_center + r * 0.085))
        # Clipa a faixa no círculo usando máscara
        band_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        bd = ImageDraw.Draw(band_layer)
        bd.polygon(pts_top + list(reversed(pts_bot)), fill=(255, 255, 255, 255))
        circle_mask = Image.new("L", (width, height), 0)
        cm = ImageDraw.Draw(circle_mask)
        cm.ellipse([mx - r, my - r, mx + r, my + r], fill=255)
        img.paste(band_layer, (0, 0), circle_mask)
        # Re-desenha pontinhos de estrelas abaixo da faixa para charme visual
        d = ImageDraw.Draw(img)
        for sx, sy in [(-0.42, 0.25), (-0.18, 0.42), (0.0, 0.18), (0.25, 0.32), (0.45, 0.22), (0.12, -0.35), (-0.08, 0.58)]:
            px = mx + sx * r
            py = my + sy * r
            d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=(255, 255, 255, 235))

    elif code == "en":
        # EUA: 13 listras vermelhas e brancas, cantão azul com estrelas
        stripe_h = height / 13.0
        for i in range(13):
            color = (178, 34, 52, 255) if i % 2 == 0 else (255, 255, 255, 255)
            d.rectangle([0, i * stripe_h, width, (i + 1) * stripe_h + 1], fill=color)
        canton_w = int(width * 0.44)
        canton_h = int(stripe_h * 7)
        d.rectangle([0, 0, canton_w, canton_h], fill=(60, 59, 110, 255))
        # Grade de estrelas brancas
        rows, cols = 5, 6
        for ry in range(rows):
            for cx in range(cols):
                px = (cx + 0.5) * (canton_w / cols)
                py = (ry + 0.5) * (canton_h / rows)
                sr = 3.2
                d.ellipse([px - sr, py - sr, px + sr, py + sr], fill=(255, 255, 255, 255))

    elif code == "es":
        # Espanha: vermelho 25%, amarelo 50%, vermelho 25% + brasão estilizado
        d.rectangle([0, 0, width, height * 0.25], fill=(170, 21, 27, 255))
        d.rectangle([0, height * 0.25, width, height * 0.75], fill=(241, 191, 0, 255))
        d.rectangle([0, height * 0.75, width, height], fill=(170, 21, 27, 255))
        # Brasão estilizado à esquerda-centro
        cx, cy = width * 0.30, height * 0.50
        sw, sh = width * 0.12, height * 0.24
        d.rectangle([cx - sw * 0.75, cy - sh * 0.45, cx - sw * 0.56, cy + sh * 0.45], fill=(215, 215, 215, 255))
        d.rectangle([cx + sw * 0.56, cy - sh * 0.45, cx + sw * 0.75, cy + sh * 0.45], fill=(215, 215, 215, 255))
        d.rounded_rectangle([cx - sw * 0.5, cy - sh * 0.42, cx + sw * 0.5, cy + sh * 0.5], radius=10, fill=(170, 21, 27, 255), outline=(120, 75, 10, 255), width=2)
        d.rectangle([cx, cy - sh * 0.40, cx + sw * 0.48, cy + sh * 0.05], fill=(240, 240, 240, 255))
        d.rectangle([cx - sw * 0.48, cy + sh * 0.05, cx, cy + sh * 0.46], fill=(241, 191, 0, 255))
        # Coroa simples acima do escudo
        d.polygon([
            (cx - sw * 0.36, cy - sh * 0.44),
            (cx - sw * 0.40, cy - sh * 0.68),
            (cx, cy - sh * 0.78),
            (cx + sw * 0.40, cy - sh * 0.68),
            (cx + sw * 0.36, cy - sh * 0.44),
        ], fill=(200, 145, 20, 255))

    elif code == "fr":
        # França: azul, branco, vermelho (vertical)
        tw = width / 3.0
        d.rectangle([0, 0, tw + 1, height], fill=(0, 35, 149, 255))
        d.rectangle([tw, 0, tw * 2 + 1, height], fill=(255, 255, 255, 255))
        d.rectangle([tw * 2, 0, width, height], fill=(237, 41, 57, 255))

    elif code == "it":
        # Itália: verde, branco, vermelho (vertical)
        tw = width / 3.0
        d.rectangle([0, 0, tw + 1, height], fill=(0, 146, 70, 255))
        d.rectangle([tw, 0, tw * 2 + 1, height], fill=(255, 255, 255, 255))
        d.rectangle([tw * 2, 0, width, height], fill=(206, 43, 55, 255))

    elif code == "de":
        # Alemanha: preto, vermelho, dourado (horizontal)
        th = height / 3.0
        d.rectangle([0, 0, width, th + 1], fill=(0, 0, 0, 255))
        d.rectangle([0, th, width, th * 2 + 1], fill=(221, 0, 0, 255))
        d.rectangle([0, th * 2, width, height], fill=(255, 206, 0, 255))

    elif code == "ru":
        # Rússia: branco, azul, vermelho (horizontal)
        th = height / 3.0
        d.rectangle([0, 0, width, th + 1], fill=(255, 255, 255, 255))
        d.rectangle([0, th, width, th * 2 + 1], fill=(0, 57, 166, 255))
        d.rectangle([0, th * 2, width, height], fill=(213, 43, 30, 255))

    from PIL import Image as _Img
    small = img.resize((64, 44), _Img.Resampling.LANCZOS)
    # Borda sutil para destacar cores escuras/claras no tema escuro
    bd = ImageDraw.Draw(small)
    bd.rectangle([0, 0, 63, 43], outline=(110, 118, 145, 200), width=1)
    return small


def ensure_flag_icons():
    """Garante a existência dos ícones de bandeira em assets/flags/ e retorna {code: path}."""
    paths = {}
    for lang in LANGUAGES:
        code = lang["code"]
        flag_rel = os.path.join("assets", "flags", lang["flag"])
        flag_path = get_resource_path(flag_rel)
        if not os.path.exists(flag_path) and not getattr(sys, "frozen", False):
            try:
                os.makedirs(os.path.dirname(flag_path), exist_ok=True)
                img = _draw_flag(code)
                img.save(flag_path, "PNG")
            except Exception as e:
                print(f"Aviso ao gerar bandeira {code}: {e}")
        paths[code] = flag_path
    return paths
