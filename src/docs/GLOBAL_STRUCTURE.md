# GLOBAL STRUCTURE - RD53 API
**Última actualización: 30 de noviembre de 2026 (versión v2.0-tfm)**

---

rd53_api/
│
├── __init__.py
│
├── acquisition/
│   ├── __init__.py
│   ├── maps/
│   │   ├── __init__.py
│   │   ├── base_map.py
│   │   │   └── """Clase abstracta base para mapas de adquisición extendiendo interfaz BaseMap (entrada: ninguna, salida: SettingsDict)"""
│   │   ├── acquisition_map.py
│   │   │   └── """Mapa de adquisición con disparo por Hit-OR (trigger source 6, HitOr habilitado), binary save, cero inyección, clock delay 180, LATENCY_CONFIG (por defecto 33, 9 bits) y nTRIGxEvent (por defecto 5, máx. 32) configurables (entrada: latency, ntriggers, salida: dict de ajustes de adquisición)"""
│   │   └── physics_map.py
│   │       └── """Mapa de adquisición de física con número de triggers configurable y Vthreshold_LIN opcional (entrada: ninguna, salida: PhysicsMap con parámetros)"""
│   └── scans/
│       ├── __init__.py
│       ├── acquisition_scan.py
│       │   └── """Clase abstracta base para escaneos multi-chip de adquisición con ejecución en Terminal y configuración XML (entrada: lista de chips, timeout, scan_time, salida: output del comando DAQ)"""
│       └── physics.py
│           └── """Escaneo de adquisición de datos de física para detección de partículas reales usando PhysicsMap en chips configurados (entrada: lista de chips, scan_time, salida: datos de adquisición y output del comando)"""
│
├── analysis/
│   ├── __init__.py
│   ├── analysis_base.py
│   │   └── """Clase abstracta base filtrando eventos vacíos y extrayendo chips activos de datos de detectores, con utilidades comunes (hits por chip, ventanas de trigger, claves de píxel) (entrada: RootManager con datos, salida: clean_data con arrays de eventos/hits)"""
│   ├── analysis_hit.py
│   │   └── """Agrupa los BX de cada trigger en un evento, quita píxeles ruidosos, aplica filtro de trigger, ToT y coincidencia entre planos, y extrae un track por ventana con el hit de máximo ToT por plano en coordenadas globales (entrada: RootManager, salida: hits filtrados y plot_coord)"""
│   ├── analysis_latency.py
│   │   └── """Analiza la posición de los hits dentro de la ventana de nTRIGxEvent BX y calcula el LATENCY_CONFIG que los centra (entrada: RootManager + nTRIGxEvent, salida: estadísticas de posición y latencia recomendada)"""
│   ├── analysis_noise.py
│   │   └── """Detecta píxeles ruidosos con dos criterios que se suman: eventos multi-hit con ToT bajo y píxeles que se repiten con ToT sospechoso (bajo o saturado) (entrada: RootManager, salida: lista de píxeles ruidosos por chip)"""
│   ├── analysis_energy.py
│   │   └── """Energía depositada por cluster en cada plano de los tracks de HitAnalysis: cluster de 8-vecindad alrededor del hit de máximo ToT, carga con GainCalibration y energía = carga · W_Si; marca clusters saturados (entrada: HitAnalysis + GainCalibration, salida: energías y estadísticas por chip)"""
│   ├── gain_calibration.py
│   │   └── """Conversión ToT → carga → energía a partir del .root del Gain scan de Ph2_ACF (recta ToT = intercept + slope·ΔVCal por píxel; píxeles sin ajuste válido usan la recta mediana) (entrada: .root del Gain scan, salida: GainCalibration por chip)"""
│   └── analysis_runner.py
│       └── """Orquesta ejecución de análisis basado en estado del sistema (CALIBRATION ejecuta NoiseAnalysis, ACQUISITION ejecuta HitAnalysis+NoiseAnalysis) (entrada: RootManager + estado del sistema, salida: AnalysisResult con análisis)"""
│
├── calibration/
│   ├── __init__.py
│   ├── maps/
│   │   ├── __init__.py
│   │   ├── base_map.py
│   │   │   └── """Clase abstracta base para mapas de configuración con interfaz to_dict() devolviendo diccionarios de ajustes (entrada: ninguna, salida: SettingsDict con mapeos)"""
│   │   ├── calibration_map.py
│   │   │   └── """Mapa de calibración base con latencia 139, clock delay 280, trigger source 2, HitOr deshabilitado, reset TDAC y sin binary save (entrada: ninguna, salida: dict de ajustes de calibración base)"""
│   │   ├── latency_map.py
│   │   │   └── """Configuración de escaneo de latencia con eventos (100), triggers (10), rango de latencia (100-140), rango de columnas (128-263) (entrada: ninguna, salida: LatencyScanMap con parámetros validados)"""
│   │   ├── noisescan_map.py
│   │   │   └── """Mapa de escaneo de ruido con eventos (1e6), burst size (1e4), triggers (10), cero inyección y ocupancia por píxel (2e-5) (entrada: ninguna, salida: NoiseScanMap con ajustes de escaneo)"""
│   │   ├── pixelalive_map.py
│   │   │   └── """Mapa de calibración pixel alive con eventos (100), ajustes VCAL (med=100, high=600), rango de columnas (128-263), ocupancia (0.9) (entrada: ninguna, salida: PixelAliveMap con parámetros)"""
│   │   ├── scurve_map.py
│   │   │   └── """Mapa de escaneo S-curve con eventos (100), triggers (10), inyección habilitada y barrido de VCAL (inicio, fin, nº de pasos) opcional (entrada: ninguna, salida: SCurveMap con parámetros de barrido)"""
│   │   ├── threqu_map.py
│   │   │   └── """Mapa de ecualización de umbral con eventos (100), triggers (10), inyección habilitada y rango VCAL opcional (entrada: ninguna, salida: ThresholdEqualizationMap con ajustes)"""
│   │   ├── thrmin_map.py
│   │   │   └── """Mapa de minimización de umbral con eventos (1e7), rango de umbral (350-400), target ToT (2000), ocupancia target (1e-6) (entrada: ninguna, salida: ThresholdMinimizationMap)"""
│   │   ├── gain_map.py
│   │   │   └── """Mapa del Gain scan con eventos (100), triggers (10), inyección habilitada y barrido de VCAL_HIGH (100-1100, 50 pasos, DAC de 12 bits) (entrada: ninguna, salida: GainScanMap)"""
│   │   └── gainopt_map.py
│   │       └── """Mapa de Gain optimization: búsqueda binaria de KRUM_CURR_LIN (0-127) con el barrido de GainScanMap para que TargetCharge (10000 e⁻ por defecto) dé el ToT máximo (entrada: ninguna, salida: GainOptimizationMap)"""
│   ├── procedures/
│   │   ├── __init__.py
│   │   └── noisemaskcal.py
│   │       └── """Aplica los píxeles ruidosos de NoiseAnalysis a la máscara del TXT de cada chip, convirtiendo (hybrid_id, chip_lane) a (hybrid_id, rd53_id) (entrada: resultado de NoiseAnalysis, salida: TXT de máscara actualizados)"""
│   └── scans/
│       ├── __init__.py
│       ├── calibration_scan.py
│       │   └── """Clase abstracta base ejecutando escaneos de calibración a través de Terminal con configuración XML (entrada: hybrid_id, rd53_id, map settings, salida: output del comando DAQ)"""
│       ├── latency.py
│       │   └── """Ejecuta escaneo de calibración de latencia usando configuración LatencyScanMap (entrada: parámetros de escaneo, salida: resultados de escaneo de latencia)"""
│       ├── noise.py
│       │   └── """Ejecuta escaneo de ruido usando NoiseScanMap para identificar píxeles ruidosos (entrada: parámetros de escaneo, salida: resultados de escaneo de ruido)"""
│       ├── pixel_alive.py
│       │   └── """Ejecuta escaneo pixel alive usando PixelAliveMap para verificar responsividad de píxeles (entrada: parámetros de escaneo, salida: resultados de escaneo)"""
│       ├── scurve.py
│       │   └── """Ejecuta escaneo S-curve usando SCurveMap para medir curvas de respuesta de píxeles (entrada: parámetros de escaneo, salida: resultados de escaneo S-curve)"""
│       ├── threqu.py
│       │   └── """Ejecuta escaneo de ecualización de umbral usando ThresholdEqualizationMap (entrada: parámetros de escaneo, salida: resultados de ecualización)"""
│       ├── thrmin.py
│       │   └── """Ejecuta escaneo de minimización de umbral usando ThresholdMinimizationMap (entrada: parámetros de escaneo, salida: resultados de minimización)"""
│       ├── gain.py
│       │   └── """Ejecuta el Gain scan de Ph2_ACF (ToT frente a ΔVCal con ajuste lineal por píxel); debe lanzarse con la misma configuración de chip que la toma de datos (entrada: parámetros de escaneo, salida: .root del Gain scan)"""
│       └── gainopt.py
│           └── """Ejecuta la Gain optimization de Ph2_ACF y copia el KRUM_CURR_LIN elegido al XML, ya que los <Settings> del XML tienen prioridad sobre el .txt (entrada: parámetros de escaneo, salida: KRUM_CURR_LIN por chip)"""
│
├── chip/
│   ├── __init__.py
│   ├── register_map.py
│   │   └── """Enumeraciones para configuraciones del chip RD53A (umbrales, ganancias, latencia) con representaciones de strings (entrada: ninguna, salida: mapeos de nombres de registros/configuraciones)"""
│   └── detector_geometry.py
│       └── """Fuente única de la geometría del detector: hybrids, chips por capa, offsets XY por chip_lane, posiciones Z medidas, rd53_id y rotación de 180° de la SCC; sin dependencias externas (entrada: ninguna, salida: constantes y funciones de geometría)"""
│
├── config/
│   ├── __init__.py
│   ├── base_config_manager.py
│   │   └── """Clase abstracta base definiendo interfaz para todos los gestores de archivos de configuración con load/save/dirty-state tracking (entrada: rutas de archivos, salida: datos de configuración)"""
│   ├── system_config.py
│   │   └── """Singleton gestionando estado del sistema (IDLE, CALIBRATION, ACQUISITION, ANALYSIS) y rutas de configuración (Ph2_ACF, XML, resultados, plots) con validación de transiciones (entrada: paths y solicitudes de estado, salida: estado validado y rutas)"""
│   ├── acquisition_config.py
│   │   └── """Helper estático configurando ajustes de adquisición (directorio Ph2_ACF, ruta XML) en SystemConfig singleton (entrada: ph2_acf_dir, xml_path, salida: SystemConfig configurado con XmlManager)"""
│   ├── analysis_config.py
│   │   └── """Helper estático configurando ajustes de análisis (ruta archivo ROOT) en SystemConfig singleton (entrada: root_path, salida: SystemConfig configurado con ruta ROOT)"""
│   ├── calibration_config.py
│   │   └── """Helper estático configurando ajustes de calibración en SystemConfig singleton (entrada: base_dir, chip_id, salida: SystemConfig configurado con TxtManager)"""
│   ├── root/
│   │   ├── __init__.py
│   │   └── root_manager.py
│   │       └── """Carga con uproot el TTree de hits de un .root como arrays de awkward; acepta un fichero o una carpeta (carga el .root más reciente) y permite leer solo las ramas necesarias (entrada: ruta ROOT, salida: arrays con datos de eventos/hits)"""
│   ├── txt/
│   │   ├── __init__.py
│   │   └── txt_manager.py
│   │       └── """Gestiona archivos TXT de configuración de registros: lectura de máscaras de píxeles y estados (entrada: ruta TXT + base_dir, salida: Mask con estados de píxeles)"""
│   └── xml/
│       ├── __init__.py
│       └── xml_manager.py
│           └── """Gestiona archivos XML de configuración RD53A: lectura/escritura con auto-guardado (entrada: ruta XML, salida: árbol de configuración con ajustes de chip)"""
│
├── core/
│   ├── __init__.py
│   ├── base_map.py
│   │   └── """Clase abstracta base para todos los mapas de configuración (calibración & adquisición) con interfaz to_dict() (entrada: ninguna, salida: SettingsDict con mapeos)"""
│   ├── decorators.py
│   │   └── """Decorador asegurando que los recursos están cargados antes de la ejecución de operaciones (entrada: función, salida: función envuelta con pre-chequeo)"""
│   ├── exceptions.py
│   │   └── """Define jerarquía de excepciones personalizadas para errores de XML/TXT/ROOT, Terminal, análisis y violaciones de estado del sistema (entrada: detalles de error, salida: mensajes de excepción contextuales)"""
│   ├── mask.py
│   │   └── """Representación de máscara de píxeles para detector RD53A (192 filas × 400 columnas) con arrays de registros enable/disable/hitBUS/injEN/TDAC (entrada: ninguna, salida: objeto Mask con estados de control de píxeles)"""
│   ├── num_manager.py
│   │   └── """Gestor de número de ejecución para leer/escribir RunNumber.txt con soporte de output formateado (entrada: ruta de archivo, salida: número de ejecución como int o string formateado)"""
│   └── results_finder.py
│       └── """Búsqueda de ficheros en la carpeta Results (más recientes, XML de un run) y deducción del tipo de análisis por el nombre; sin dependencias de Qt, ROOT ni SystemConfig (entrada: rutas, salida: ficheros y tipo de análisis)"""
│
├── docs/
│   ├── GLOBAL_STRUCTURE.md
│   │   └── """Estructura completa y documentación del proyecto rd53_api (entrada: ninguna, salida: documento markdown con jerarquía de componentes)"""
│   ├── STATE_MACHINE.md
│   │   └── """Documentación de máquina de estados del sistema con diagramas y transiciones (entrada: ninguna, salida: documento markdown con especificación de estados)"""
│   ├── StateMachine_architecture.md
│   │   └── """Arquitectura técnica de la máquina de estados con ejemplos de uso (entrada: ninguna, salida: documento markdown detallado)"""
│   ├── StateMachine_architecture.docx
│   │   └── """Versión Word de arquitectura de máquina de estados (entrada: ninguna, salida: documento Word)"""
│   ├── StateMachine_architecture.pdf
│   │   └── """Versión PDF de arquitectura de máquina de estados (entrada: ninguna, salida: documento PDF)"""
│   ├── StateMachine_architecture.png
│   │   └── """Diagrama visual de arquitectura de máquina de estados (entrada: ninguna, salida: imagen PNG)"""
│   ├── Alignment.md
│   │   └── """Geometría del telescopio y alineamiento de los planos con trazas de rayos cósmicos (entrada: ninguna, salida: documento markdown)"""
│   └── version_rev.txt
│       └── """Registro de versiones y revisiones del proyecto (entrada: ninguna, salida: historial de versiones)"""
│
├── gui/
│   ├── __init__.py
│   ├── app.py
│   │   └── """Punto de entrada de la GUI (python3 -m src.gui.app): configura logging y registra las excepciones no capturadas sin cerrar la aplicación (entrada: ninguna, salida: aplicación Qt ejecutable)"""
│   ├── main_window.py
│   │   └── """Ventana principal con las pestañas CONFIG, CALIBRATION, ACQUISITION y ANALYSIS y un indicador del estado del sistema en la barra inferior (entrada: ninguna, salida: ventana principal)"""
│   ├── gui_utils.py
│   │   └── """Piezas de interfaz compartidas por las pestañas: vista de log y botón de cierre de pestañas (entrada: widgets, salida: widgets configurados)"""
│   ├── trajectory_view.py
│   │   └── """Panel Qt de trayectorias 3D con animación, selección y eliminación de tracks (entrada: tracks de HitAnalysis, salida: widget de trayectorias)"""
│   ├── energy_view.py
│   │   └── """Panel de resultados de EnergyAnalysis: energía depositada por cluster en cada chip (entrada: EnergyAnalysis, salida: widget con histogramas)"""
│   ├── latency_view.py
│   │   └── """Panel de resultados de LatencyAnalysis: posición de los hits en la ventana de trigger y aplicación de la latencia al XML y a las adquisiciones (entrada: LatencyAnalysis, salida: widget)"""
│   ├── noise_mask_view.py
│   │   └── """Panel de resultados de NoiseAnalysis: mapas de píxeles ruidosos y aplicación de la máscara a los TXT de la configuración activa (entrada: NoiseAnalysis, salida: widget)"""
│   └── tabs/
│       ├── __init__.py
│       ├── config_tab.py
│       │   └── """Tab de configuración del sistema con selección de rutas, XML, TXT y chips activos (entrada: SystemConfig, salida: UI de configuración)"""
│       ├── calibration_tab.py
│       │   └── """Tab de calibración con control de escaneos (PixelAlive, SCurve, Threshold equalization/minimization, Noise, Latency, Gain, Gain optimization) en un hilo de trabajo (entrada: SystemConfig, salida: UI de calibración)"""
│       ├── acquisition_tab.py
│       │   └── """Tab de adquisición: runs temporizados o standalone con disparo por Hit-OR, selección del nº de planos en coincidencia, conversión raw→root y análisis de hits (entrada: SystemConfig, salida: UI de adquisición)"""
│       └── analysis_tab.py
│           └── """Tab de análisis: interruptor Calibration/Acquisition, selector de fichero de Results y lanzamiento de los análisis de hits, ruido, latencia y energía en hilos de trabajo (entrada: ficheros de Results, salida: UI de análisis)"""
│
├── plotter/
│   ├── __init__.py
│   ├── plotter_base.py
│   │   └── """Clase abstracta base para todos los plotters de RD53A con registry automático. Métodos helpers para extracción de ROOT (TH1/TH2) y conversión a numpy arrays (entrada: root_path, canvas_path, salida: FigureCanvas)"""
│   ├── heatmap.py
│   │   └── """Plotters de TH2F Column vs Row del chip RD53A (PixelAlive, ToT, Threshold, Noise, TDAC, Masked) con máscaras de región activa (entrada: root_path, canvas_path, col_start, col_end, salida: FigureCanvas matplotlib)"""
│   ├── histogram1d.py
│   │   └── """Plotters de histogramas TH1F del chip RD53A (Threshold, Noise, Occupancy, ToT, TDAC, ThrEqualization y ajuste del Gain: Slope, Intercept, χ²/DoF) con media y banda ±σ (entrada: root_path, canvas_path, salida: FigureCanvas con estadísticas)"""
│   ├── scurve.py
│   │   └── """Plotter especializado para SCurves (TH2F Efficiency vs ΔVCal). Dibuja mapa de calor 2D + perfil medio con banda ±σ y barras de error (entrada: root_path, canvas_path, salida: FigureCanvas con perfil)"""
│   ├── gain.py
│   │   └── """Plotters del Gain scan (ToT frente a ΔVCal) y de la Gain optimization (KRUM elegido) (entrada: root_path, canvas_path, salida: FigureCanvas)"""
│   ├── calibration_view.py
│   │   └── """Lógica común para mostrar resultados de calibración en CalibrationTab y AnalysisTab: descubre los chips de un .root y construye sus gráficas (entrada: .root, salida: widget con gráficas por chip)"""
│   ├── noise_map.py
│   │   └── """Mapa de calor de píxeles ruidosos de un chip (matplotlib, sin ROOT) (entrada: píxeles ruidosos, salida: FigureCanvas)"""
│   ├── latency_histogram.py
│   │   └── """Posición de los hits en la ventana de trigger, un panel por chip (matplotlib, sin ROOT) (entrada: LatencyAnalysis, salida: FigureCanvas)"""
│   ├── energy_histogram.py
│   │   └── """Distribución de la energía depositada por cluster, en keV y ke⁻ (matplotlib, sin ROOT) (entrada: EnergyAnalysis, salida: FigureCanvas)"""
│   ├── detector_planes.py
│   │   └── """Dibujo 3D de los planos del detector y escala de color por ToT; tamaños, offsets y posiciones Z salen de detector_geometry (entrada: chips activos, salida: ejes 3D matplotlib)"""
│   ├── plotter_trajectory.py
│   │   └── """Plotter estático de trayectorias de partículas a partir de los tracks filtrados (entrada: datos de trayectorias, lista de chips activos, salida: figura 3D matplotlib)"""
│   └── trajectory_interactive.py
│       └── """Plotter 3D de trayectorias incrustable en Qt, con impactos coloreados por ToT, animación paso a paso, resaltado y visibilidad por track (entrada: tracks {(hybrid_id, chip_lane): (row, col, tot)}, salida: canvas matplotlib)"""
│
├── remote/
│   ├── __init__.py
│   └── terminal.py
│       └── """Gestor de sesión Terminal usando pexpect para ejecución de comandos bash con detección de errores y control de timeout (entrada: comandos bash, salida: output del comando, soporta context manager)"""
│
├── results/
│   ├── __init__.py
│   ├── acquisition_result.py
│   │   └── """Metadatos de un scan de adquisición: extiende ScanResult con los chips implicados y el tiempo de scan (entrada: datos del scan, salida: AcquisitionResult)"""
│   ├── analysis_result.py
│   │   └── """Metadatos de análisis: clase base y subclases Hit, Latency, Noise y Acquisition (entrada: datos analizados, salida: AnalysisResult)"""
│   ├── orchestration_result.py
│   │   └── """Resumen de cada ciclo StateOrchestrator.run_once(): transición de estado y métricas clave (entrada: resultados parciales, salida: OrchestrationResult)"""
│   └── scan_result.py
│       └── """Metadatos comunes de scans de calibración y adquisición (entrada: datos de scan, salida: ScanResult)"""
│
├── test/
│   ├── __init__.py
│   ├── analysis_base_test.py
│   ├── analysis_runner_test.py
│   ├── apply_mask_test.py
│   ├── cal_test.py
│   ├── hit_analysis_test.py
│   ├── hits_test.py
│   ├── latency_analysis_test.py
│   ├── noise_analysis_test.py
│   ├── plot_test.py
│   ├── root_test.py
│   ├── run_acquisition_real.py
│   ├── run_state_machine_inv.py
│   ├── run_state_machine.py
│   ├── run_test.py
│   ├── system_config_test.py
│   ├── system_state_test.py
│   ├── terminal_test.py
│   ├── test_plotter.py
│   ├── test_root.py
│   ├── txt_test.py
│   ├── xml_manager_test.py
│   └── xml_test.py
│
└── workflow/
    ├── __init__.py
    ├── state_orchestrator.py
    │   └── """Orquestador de alto nivel ejecutando secuencias de calibración, callbacks de adquisición y análisis con transiciones automáticas de estado (entrada: lista CalibrationSteps, executor de adquisición, salida: OrchestrationResult con estado y resultado)"""
    └── system_state.py
        └── """Define estados del sistema (IDLE, CALIBRATION, ACQUISITION, ANALYSIS), reglas de transición con condiciones y lógica de validación de estado (entrada: transiciones de estado, salida: próximos estados válidos o error)"""

---

## DESCRIPCIÓN GENERAL

### Propósito
**rd53_api** es una API Python para el control, calibración, adquisición y análisis de datos de un telescopio de rayos cósmicos de tres planos con chips RD53A. Proporciona una arquitectura modular con máquina de estados para gestionar los flujos de trabajo sobre Ph2_ACF (`CMSITminiDAQ`).

### Arquitectura Principal (7 Capas)
1. **Configuración** (`config/`): Gestión centralizada del estado del sistema y de los archivos de configuración (XML, TXT, ROOT)
2. **Calibración** (`calibration/`): Mapas, escaneos y procedimientos (máscara de ruido) para la calibración del chip RD53A
3. **Adquisición** (`acquisition/`): Mapas y escaneos para la toma de datos de física con disparo por Hit-OR
4. **Análisis de Datos** (`analysis/`): Hits y coincidencias, ruido, latencia, ganancia y energía
5. **Visualización** (`plotter/`): Plotters de calibración (heatmaps, histogramas, S-curves, gain) y de resultados (ruido, latencia, energía, trayectorias 3D)
6. **Orquestación** (`workflow/`): Máquina de estados para ejecutar secuencias complejas
7. **GUI** (`gui/`): Interfaz Qt con pestañas de configuración, calibración, adquisición y análisis

### Módulos Utilitarios
- **Core** (`core/`): Clases base, decoradores, máscaras, excepciones y búsqueda de resultados
- **Remote** (`remote/`): Gestor Terminal para ejecución de comandos bash
- **Results** (`results/`): Contenedores de metadatos de resultados
- **Chip** (`chip/`): Registros del chip RD53A y geometría del detector (fuente única)

### Flujo de Trabajo Típico
```
IDLE → CALIBRATION (Pixel Alive → S-curve → Threshold → Noise → Latency → Gain)
     → ANALYSIS    (NoiseAnalysis → máscara de ruido en los TXT)
     → ACQUISITION (runs de física con disparo por Hit-OR de la SCC)
     → ANALYSIS    (HitAnalysis + NoiseAnalysis; desde la pestaña ANALYSIS también Latency y Energy)
     → IDLE
```

### Cambios desde v1.2 (junio 2026)
- Geometría del detector centralizada en `chip/detector_geometry.py`, con distancias reales entre planos y la SCC girada 180°
- Alineamiento del detector con trazas cósmicas (`docs/Alignment.md`)
- Gain scan, Gain optimization y análisis de energía depositada (`analysis_energy.py`, `gain_calibration.py`)
- Análisis de latencia con disparo por Hit-OR y aplicación de la latencia desde la GUI
- Nueva pestaña ANALYSIS (ruido, latencia, energía, trayectorias con eliminación de tracks)
- Selección del número de planos en coincidencia en la adquisición
- Procedimiento de máscara de ruido (`calibration/procedures/noisemaskcal.py`)
- Eliminadas las carpetas `plots/` y `backup/` (y `src_old/` en la raíz del repositorio)

### Estadísticas del Proyecto
| Métrica | Valor |
|---------|-------|
| **Archivos Python** | 122 |
| **Directorios principales** | 13 |
| **Archivos de documentación** | 8 |
| **Módulos de test** | 23 |

---

**Estructura correspondiente a la versión v2.0-tfm (30 de noviembre de 2026).**
