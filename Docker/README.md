# RD53A Framework — Docker multiplataforma

Imagen única (AlmaLinux 9) para el laboratorio (Linux) y para desarrollo (Windows). Solo cambia el script de arranque.

## Ficheros

```
Docker/
├── Dockerfile            # Imagen AlmaLinux 9 con ROOT, uHAL/IPbus, PyQt5 y dependencias de Ph2_ACF
├── requirements.txt      # Dependencias Python
├── run_docker_linux.sh   # Arranque en el laboratorio (Linux, con acceso a hardware)
└── run_windows.bat       # Arranque en Windows (Docker Desktop + VcXsrv, sin hardware)
```

Lo que se versiona y reproduce es la **imagen**. Los scripts de arranque son ejemplos de cómo lanzarla en cada equipo: montan el directorio desde el que se ejecutan como `/app`, así que hay que adaptarlos a la estructura de carpetas de cada máquina (dónde están Ph2_ACF y este framework). La ruta de Ph2_ACF y del XML se indica después en la pestaña Config de la GUI.

---

## 1. Prerrequisito: Protobuf

El Dockerfile compila Protobuf 3.21.12 a partir del tarball, que debe estar en la carpeta `Docker/`:

```bash
cd Docker
wget https://github.com/protocolbuffers/protobuf/releases/download/v21.12/protobuf-3.21.12.tar.gz
```

Sin `protobuf-3.21.12.tar.gz` en esta carpeta, la construcción falla. No lo subas al repositorio.

## 2. Construir la imagen

Desde la carpeta `Docker/`:

```bash
docker build -t lab-framework:latest .
```

## 3. Ph2_ACF

Ph2_ACF **v6-02** (`https://gitlab.cern.ch/cms_tk_ph2/Ph2_ACF.git`) va en `Ph2_ACF/` y se compila dentro del contenedor la primera vez. Instrucciones oficiales: <https://ph2acf.docs.cern.ch/general/ph2acf_install/>.

---

## 4. Uso en Linux (laboratorio)

Desde la carpeta que contiene el `setup.sh` de Ph2_ACF (el script hace `source setup.sh` en `/app`):

```bash
chmod +x Docker/run_docker_linux.sh
./Docker/run_docker_linux.sh                    # imagen por defecto: lab-framework:latest
./Docker/run_docker_linux.sh mi-imagen:tag      # otra imagen
```

El script:
- Ejecuta `xhost +local:docker` para que el contenedor pueda abrir ventanas.
- Usa `--privileged`, monta `/dev/bus/usb` y `--network host` para acceder al hardware (FC7 por IPbus).
- Monta `/home/usuario/.rd53a_gui` como `/config` (preferencias de la GUI y caché de matplotlib). **Ajusta esa ruta** al usuario del equipo.
- Carga el entorno de Ph2_ACF (`source setup.sh`) y abre una shell en `/app`.

## 5. Uso en Windows (Docker Desktop)

Docker Desktop **no expone USB** al contenedor: en Windows se puede usar la GUI y el análisis offline, pero no el DAQ con hardware real.

### Servidor X11

Instala **VcXsrv**: <https://sourceforge.net/projects/vcxsrv/> y lánzalo con:
1. **Multiple windows**
2. Display number: **0**
3. Start no client
4. ✅ **Disable access control** ← imprescindible

### Arrancar el contenedor

Desde la carpeta del proyecto, en PowerShell:

```powershell
.\Docker\run_windows.bat
```

---

## 6. Lanzar la GUI

Dentro del contenedor:

```bash
cd /app
python3 -m src.gui.app
```

---

## Variables de entorno de la imagen

| Variable | Valor | Propósito |
|---|---|---|
| `ROOTSYS` | `/usr` | FindROOT.cmake |
| `CACTUSROOT` | `/opt/cactus` | FindCACTUS.cmake |
| `CMAKE_PREFIX_PATH` | `$CACTUSROOT:$ROOTSYS` | CMake genérico |
| `PYTHONPATH` | `/usr/lib64/root` | PyROOT |
| `QT_X11_NO_MITSHM` | `1` | Compatibilidad PyQt5 en Docker |
| `LIBGL_ALWAYS_INDIRECT` | `1` | OpenGL por X11 remoto |
| `DISPLAY` | Se pasa al arrancar | GUI X11 |

## Usuario dentro del contenedor

La imagen crea el usuario `labuser` (sin contraseña, con sudo). En Linux el script arranca con el UID/GID del usuario del host (`--user $(id -u):$(id -g)`) para que los ficheros creados en `/app` no queden como root. Si necesitas root para el hardware, comenta el bloque `useradd` del Dockerfile.
