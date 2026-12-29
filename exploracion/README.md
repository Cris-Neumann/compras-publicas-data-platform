# Exploración de la API de Mercado Público

Scripts para conocer los datos **antes** de diseñar el pipeline: cuántos hay, qué campos traen,
qué límites tiene la API y qué tan limpios vienen. No son parte del pipeline; son el registro de
la Semana 0 y se pueden volver a ejecutar a mano.

Solo usan la biblioteca estándar de Python (3.12 o más nueva): no hay que instalar nada.

## Antes de empezar

1. Pide un ticket gratuito (se ingresa con ClaveÚnica) en
   <https://api.mercadopublico.cl/modules/IniciarSesion.aspx>. La documentación oficial está en
   <https://www.chilecompra.gob.cl/api/>.
2. Guárdalo en un archivo `.env` en la raíz del repo, con esta línea:

   ```
   MERCADOPUBLICO_TICKET=tu-ticket
   ```

   El ticket es un secreto: `.env` está en `.gitignore` y los scripts nunca lo muestran.

## Cómo ejecutarlos

Desde la raíz del repo, en orden y con la misma fecha (formato `AAAA-MM-DD`; si no se indica,
se usa el día de ayer):

```bash
python3 exploracion/01_listado_del_dia.py --fecha 2026-12-22   # 2 consultas a la API
python3 exploracion/02_detalle_muestra.py --fecha 2026-12-22   # ~11 consultas a la API
python3 exploracion/03_calidad.py --fecha 2026-12-22           # sin consultas a la API
```

| Script | Qué hace |
|---|---|
| `01_listado_del_dia.py` | Descarga el listado de licitaciones y órdenes de compra de un día. Muestra cuántas son, sus campos, el reparto por estado y por tipo de compra. |
| `02_detalle_muestra.py` | Descarga el detalle de una compra por cada estado. Muestra la estructura del detalle (campos y tipos, sin valores) y la fecha de creación de cada compra. |
| `03_calidad.py` | Revisa los archivos descargados: repetidos, estados no documentados, nulos, vacíos, espacios sobrantes, números como texto, fechas, tipos distintos entre fuentes y posibles datos personales (solo los cuenta). |
| `api.py` | Ayudante común: lee el ticket, pausa entre consultas, reintenta ante HTTP 429 y 5xx y guarda las respuestas crudas. |

Las respuestas se guardan tal cual en `data/exploracion/<fecha>/`, que no se sube a git.

## Hallazgos (muestra del 22-12-2026)

1. **Volumen:** en un día hábil hubo ~1.000 licitaciones y ~19.000 órdenes de compra con
   movimiento. El listado completo pesa ~2,4 MB y cada consulta tarda menos de 1 segundo.
2. **La consulta por fecha trae lo que tuvo movimiento ese día, no lo creado ese día.** Por
   ejemplo, aparecen órdenes creadas en 2025 porque se modificaron el 22-12-2026. Por eso una
   misma compra aparece en varios días y **el listado de un día pasado cambia con el tiempo**
   (18.977 órdenes en una consulta y 18.960 unas horas después). El pipeline debe guardar una
   foto por día (Bronze) y quedarse con la versión más reciente de cada compra (Silver).
3. **El listado trae pocos campos** (código, nombre, estado y, en licitaciones, fecha de
   cierre). El detalle (comprador, proveedor, montos, ítems, fechas) exige **una consulta por
   compra**. Para ~20.000 compras diarias se superaría el límite de 10.000 consultas por día, así
   que hay que elegir qué detallar.
4. **La API frena y a veces falla:** respondió HTTP 429 ("demasiadas consultas") tras unas 6
   consultas seguidas y se soltó sola en pocos minutos, sin indicar cuánto esperar. También hubo
   un HTTP 500 persistente con una licitación puntual. Hay que pausar, reintentar y seguir si una
   compra falla. ChileCompra recomienda las descargas masivas entre las 22:00 y las 07:00.
5. **Calidad (trabajo para Silver):**
   - una licitación repetida en el mismo listado;
   - estados de licitación que la documentación no menciona (15 y 16);
   - muchos números guardados como texto (`"0"`, `"1"`, códigos);
   - textos vacíos `""` mezclados con `null`, y espacios sobrantes (`"Región de Coquimbo "`);
   - fechas sin zona horaria y con distinta cantidad de decimales;
   - campos con distinto tipo según la fuente (`CodigoTipo`, `CodigoCategoria`).
6. **Datos personales:** el detalle incluye nombres y cargos de funcionarios y contactos, y RUT
   de proveedores que pueden ser personas naturales. No se publicarán tal cual; las tablas de
   negocio mostrarán datos agregados.

Fuente de los datos: Dirección ChileCompra (API de Mercado Público).
