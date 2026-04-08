# METRADOS AI

Proyecto base en Python para iniciar una IA de metrados orientada a planos CAD.

## Qué hace esta versión
- Lee archivos DXF.
- Si `ezdxf` está instalado, usa un lector más robusto.
- Si `ezdxf` no está instalado, usa un lector DXF ASCII básico incluido.
- Clasifica elementos por capa.
- Aplica reglas configurables desde JSON.
- Consolida resultados.
- Genera un Excel con:
  - hoja de metrado
  - hoja de observaciones
  - hoja de trazabilidad
- Guarda además un JSON de depuración.

## Estructura
- `app/` arranque y pipeline
- `core/` lógica de negocio
- `adapters/` conversión y carga de archivos
- `data/` partidas, reglas y mapeo de capas
- `templates/` plantilla Excel
- `input/` archivos de entrada
- `output/` archivos generados

## Instalación
En la raíz del proyecto:

```bash
pip install -r requirements.txt
```

## Ejecutar demo
```bash
python run.py --demo
```

## Ejecutar con tu DXF
```bash
python run.py --plano "input/planos/tu_archivo.dxf"
```

## Ejecutar con PDF y Excel modelo
```bash
python run.py --plano "input/planos/tu_archivo.dxf" --pdf "input/pdf/tu_plano.pdf" --excel "input/excel_modelo/tu_plantilla.xlsx"
```

## Si tienes DWG
1. Instala ODA File Converter.
2. Ajusta la ruta en `app/config.py`.
3. Ejecuta:

```bash
python run.py --plano "input/planos/tu_archivo.dwg"
```

## Archivos de configuración
### `data/layer_map.json`
Relaciona capas CAD con tipo de elemento.

### `data/rules.json`
Define la fórmula de cada elemento.
Variables disponibles por defecto:
- `longitud`
- `area`
- `ancho`
- `alto`
- `espesor`
- `cantidad`

También puedes agregar variables fijas por regla dentro de `variables`.

### `data/partidas.json`
Controla el orden y código de las partidas consolidadas.

## Siguiente mejora recomendada
- leer bloques complejos
- asociar textos cercanos
- interpretar niveles desde cortes
- respetar exactamente tu Excel real
