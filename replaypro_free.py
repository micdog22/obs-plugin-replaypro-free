
# ReplayPro Free — OBS Replay Buffer helper
# Instalar: OBS > Tools > Scripts > + > este arquivo
# Defina atalhos em Settings > Hotkeys (Script: ReplayPro Free)

import obspython as obs
import os, datetime

# settings
out_dir = ""
filename_pattern = "{date}_{time}_{scene}_{marker}.mp4"
markers_csv_name = "markers.csv"

# state
last_clip_path = ""

def script_description():
    return "Gerencia o Replay Buffer: salva clipes com nome customizado e registra marcadores em CSV."

def script_properties():
    p = obs.obs_properties_create()
    obs.obs_properties_add_path(p, "out_dir", "Pasta de saída dos clipes",
                                obs.OBS_PATH_DIRECTORY, "", None)
    obs.obs_properties_add_text(p, "filename_pattern", "Padrão de nome do arquivo",
                                obs.OBS_TEXT_DEFAULT)
    obs.obs_properties_add_text(p, "markers_csv_name", "Nome do arquivo CSV de marcadores",
                                obs.OBS_TEXT_DEFAULT)
    obs.obs_properties_add_button(p, "save_clip_btn", "Salvar Clip agora", save_clip_button)
    obs.obs_properties_add_button(p, "mark_btn", "Marcar Evento", mark_button)
    return p

def script_defaults(s):
    obs.obs_data_set_default_string(s, "filename_pattern", "{date}_{time}_{scene}_{marker}.mp4")
    obs.obs_data_set_default_string(s, "markers_csv_name", "markers.csv")

def script_update(settings):
    global out_dir, filename_pattern, markers_csv_name
    out_dir = obs.obs_data_get_string(settings, "out_dir")
    filename_pattern = obs.obs_data_get_string(settings, "filename_pattern")
    markers_csv_name = obs.obs_data_get_string(settings, "markers_csv_name")

def get_current_scene_name():
    scn = obs.obs_frontend_get_current_scene()
    name = obs.obs_source_get_name(scn) if scn else "scene"
    if scn: obs.obs_source_release(scn)
    return name

def ensure_out_dir():
    d = out_dir.strip()
    if not d:
        d = os.path.join(os.path.expanduser("~"), "OBS-Replays")
    os.makedirs(d, exist_ok=True)
    return d

def build_filename(marker="clip"):
    now = datetime.datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H-%M-%S")
    scene = sanitize(get_current_scene_name())
    base = filename_pattern.format(date=date, time=time, scene=scene, marker=sanitize(marker))
    return os.path.join(ensure_out_dir(), base)

def sanitize(s):
    return "".join(c for c in s if c.isalnum() or c in ("-","_",".")).strip() or "clip"

def save_clip_button(props, prop):
    save_clip()

def mark_button(props, prop):
    mark_event("marker")

def save_clip():
    global last_clip_path
    if not obs.obs_frontend_replay_buffer_active():
        obs.script_log(obs.LOG_WARNING, "Replay Buffer não está ativo.")
        return
    # OBS salva com o nome padrão configurado. Após salvar, movemos/renomeamos.
    before = list_files(ensure_out_dir())
    obs.obs_frontend_replay_buffer_save()
    obs.script_log(obs.LOG_INFO, "Solicitado salvar replay...")
    # não há callback oficial; tentamos identificar o novo arquivo após alguns ciclos
    obs.timer_add(scan_for_new_file, 500)

def scan_for_new_file():
    # tentativa de encontrar arquivo mais recente na pasta e renomear
    global last_clip_path
    dirp = ensure_out_dir()
    files = list_files(dirp)
    if not files:
        return
    latest = max(files, key=lambda p: os.path.getmtime(os.path.join(dirp, p)))
    src = os.path.join(dirp, latest)
    # renomear apenas se ainda não renomeado por nós (heurística)
    base, ext = os.path.splitext(latest)
    if base.startswith("OBS_") or base.startswith("Replay") or base.lower().startswith("untitled"):
        dst = build_filename("clip")
        try:
            os.replace(src, dst)
            last_clip_path = dst
            obs.script_log(obs.LOG_INFO, f"Clip salvo: {dst}")
        except Exception as e:
            obs.script_log(obs.LOG_WARNING, f"Falha ao renomear clip: {e}")
        finally:
            obs.timer_remove(scan_for_new_file)
    else:
        # já tem um nome customizado; apenas registra
        last_clip_path = src
        obs.timer_remove(scan_for_new_file)

def list_files(d):
    try:
        return [f for f in os.listdir(d) if os.path.isfile(os.path.join(d,f))]
    except Exception:
        return []

def mark_event(default_marker):
    # cria/append CSV
    d = ensure_out_dir()
    path = os.path.join(d, markers_csv_name or "markers.csv")
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    scene = get_current_scene_name()
    marker = default_marker
    line = f"\"{now}\",\"{scene}\",\"{marker}\",\"{last_clip_path}\"\n"
    try:
        with open(path, "a", encoding="utf-8") as f:
            # cabeçalho se novo
            if f.tell() == 0:
                f.write("datetime,scene,marker,clip_path\n")
            f.write(line)
        obs.script_log(obs.LOG_INFO, f"Marcador salvo em {path}")
    except Exception as e:
        obs.script_log(obs.LOG_ERROR, f"Falha ao salvar marcador: {e}")
