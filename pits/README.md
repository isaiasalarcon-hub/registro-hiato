# PITS-AI experimental

Desde el panel o una ficha DEMO, abrir PITS-AI. Exportar antes de cambiar de modo o abandonar la pantalla. Solo material ficticio, sintético o público sin identificadores. La opción de Drive guarda imágenes y trazos en el libro privado de pruebas. Consulta [DRIVE.md](DRIVE.md). Sin conexión a Drive no se archivan las lecturas. La imagen del visor se procesa en el navegador. MedSAM en vivo envía la imagen al servidor que ejecuta Streamlit.

* Visor. Permite dibujar o editar la propuesta por contraste. Al abrir una imagen desde una ficha se precarga el código DEMO. Los ejemplos internos no se asocian a fichas.
* Ejemplo MedSAM. Inferencia precalculada sobre una elipse. Es editable sin instalar PyTorch. El contorno original procede de wanglab/medsam-vit-base. El diafragma es una aproximación por contraste o un trazo manual.
* MedSAM en vivo. Disponible en instalaciones que incluyan el motor. Seleccionar una imagen ficticia y ajustar los límites de la caja antes de segmentar. Revisar la línea amarilla y la máscara antes de registrar. El contorno editable simplifica la región de mayor área y puede omitir islas y huecos. La máscara binaria original se descarga por separado.

## Laboratorio separado del registro

Con Python 3.12 en un entorno virtual y desde la raíz del proyecto ejecutar

    python -m pip install -r pits/requirements-medsam.txt
    python -m streamlit run medsam_local.py --server.address 127.0.0.1

Usar los mismos paquetes además de requirements.txt para activar el motor dentro del registro. La instalación básica del registro queda libre de PyTorch. El primer uso descarga unos 375 MB del repositorio https://huggingface.co/wanglab/medsam-vit-base con revisión y SHA-256 fijados en motor.py. También se puede definir MEDSAM_DIR con config.json, preprocessor_config.json y pytorch_model.bin de esa revisión. El modelo se comparte en memoria, las imágenes no se cachean.

    python -m pits.prueba
    python -m pits.generar

El segundo comando regenera ejemplo.json. Prueba ficticia con referencia aproximada del 50 %, medición inicial del 68,14 % y Dice de la máscara original de 0,684. Sin validación clínica. El PITS es por área proyectada. La extrapolación se indica con línea discontinua. La exportación JSON separa el trazado inicial del corregido y conserva el recuadro y revisión de MedSAM.
