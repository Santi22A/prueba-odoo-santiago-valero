# prueba-odoo-santiago-valero

Repositorio de entrega para la prueba técnica de Desarrollador Odoo — Maxialimentos SAS.

## Estructura

```text
prueba-odoo-santiago-valero/
├── it_inventory_insumos/        # Módulo Odoo 16 del ejercicio 1
│   ├── __manifest__.py
│   ├── __init__.py
│   ├── models/
│   ├── views/
│   └── security/
├── docs/
│   ├── analisis_nomina.md       # Ejercicio 2
│   └── propuestas_solucion.md   # Ejercicio 3
└── README.md
```

## Ejercicio 1 — Módulo `it_inventory_insumos`

El módulo crea el modelo `it.inventory.insumo` para controlar insumos IT por sede.

Incluye:

- Nombre del insumo.
- Categoría: tóner, cable, repuesto, herramienta u otro.
- Sede: Bogotá Principal, Sede 2, San Martin o Granada CILA.
- Cantidad en stock.
- Cantidad mínima de alerta.
- Precio unitario.
- Proveedor relacionado con `res.partner`.
- Vista lista y formulario.
- Indicador visual de stock bajo con badge y decoración en lista.
- Chatter y actividades mediante `mail.thread` y `mail.activity.mixin`.
- Restricciones para evitar cantidades o precios negativos.

## Instalación en Odoo 16

1. Copiar la carpeta `it_inventory_insumos` dentro del directorio de addons custom.
2. Reiniciar el servicio de Odoo.
3. Activar modo desarrollador.
4. Actualizar lista de aplicaciones.
5. Buscar “IT Inventory Insumos”.
6. Instalar.

También se puede instalar por línea de comandos:

```bash
odoo-bin -d nombre_base -i it_inventory_insumos --addons-path=/ruta/odoo/addons,/ruta/custom/addons
```

## Validaciones técnicas incluidas

- Manifest completo con versión, licencia, autor y descripción.
- Seguridad básica para usuarios internos.
- Modelo usando ORM estándar de Odoo.
- Campo computado almacenado `stock_bajo` para permitir filtros y agrupaciones.
- Vista search con filtro “Stock bajo”.

## Ejercicio 2 — Nómina colombiana

La respuesta está en:

```text
docs/analisis_nomina.md
```

Incluye errores detectados, explicación técnica/legal y una versión corregida para 2026.

## Ejercicio 3 — Propuestas de solución

La respuesta está en:

```text
docs/propuestas_solucion.md
```

Incluye propuestas para:

1. Alertas de consecutivos y vencimientos DIAN.
2. Topes de facturación en POS.
3. Flujo pedido → traslado → entrega → factura.
4. Carga masiva de PDFs de listas restrictivas.
5. Criterio técnico Odoo.sh y Scrum.

## Notas de criterio senior

- Para una implementación productiva, los valores legales de nómina deben parametrizarse por vigencia, país y compañía.
- Para POS, la validación debe estar tanto en frontend como en backend.
- Para documentos sensibles, se deben revisar permisos, almacenamiento y trazabilidad.
- En Odoo.sh, Development debe recuperarse y volver a ser la rama base de integración; trabajar directo en Staging debe tratarse como contingencia, no como proceso.
