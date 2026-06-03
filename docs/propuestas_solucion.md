# Propuestas de solución en Odoo 16 — Maxialimentos

## Caso 1 — Alertas de consecutivos y vencimientos de facturación electrónica

### Enfoque

Usaría contabilidad/facturación de Odoo 16 con localización colombiana y desarrollaría una extensión ligera para controlar resoluciones DIAN, prefijos, rangos autorizados, consecutivo actual y fecha de vencimiento.

### Modelos y campos sugeridos

Modelo personalizado sugerido: `l10n_co.dian.resolution` o extensión del modelo usado por la localización colombiana si ya existe en el proyecto.

Campos:

- `name`: número de resolución.
- `prefix`: prefijo autorizado.
- `sequence_id`: relación con `ir.sequence`.
- `number_from`: primer número autorizado.
- `number_to`: último número autorizado.
- `current_number`: número actual o último número usado.
- `date_from` y `date_to`: vigencia de resolución.
- `company_id` y `journal_id`: compañía y diario de ventas.
- `alert_remaining_numbers`: umbral de consecutivos restantes, por ejemplo 500.
- `alert_days_before_expiration`: días de anticipación, por ejemplo 30, 15 y 7.
- `state`: vigente, por vencer, agotándose, vencida, agotada.

### Detección de consecutivos próximos a agotarse

La detección se hace comparando el último consecutivo usado por el diario o la secuencia contra `number_to`:

```text
consecutivos_restantes = number_to - current_number
```

Si `consecutivos_restantes <= alert_remaining_numbers`, se lanza alerta. El cálculo puede ejecutarse con un `ir.cron` diario y también al publicar una factura para alertar en tiempo real.

### Detección de vencimiento

```text
días_restantes = date_to - fecha_actual
```

Recomiendo alertas a 30, 15 y 7 días. En una empresa con alta facturación, también conviene una alerta por consumo acelerado de consecutivos, no solo por días.

### Implementación de alertas

1. Actividad automática con `mail.activity` al responsable de facturación y al Director IT.
2. Correo usando plantilla `mail.template`.
3. Notificación interna tipo chatter en el diario o resolución.
4. Filtro en vista lista: “Resoluciones por vencer” y “Consecutivos agotándose”.

### Pasos de implementación

1. Revisar cómo está instalada la localización colombiana y dónde guarda resolución/prefijo.
2. Crear o extender modelo de resolución DIAN.
3. Relacionar resolución con diario y secuencia.
4. Crear método `_compute_remaining_numbers()` y `_compute_days_to_expire()`.
5. Crear cron diario para alertas.
6. Crear actividades automáticas y plantilla de correo.
7. Agregar vistas, filtros y pruebas.

---

## Caso 2 — Topes de facturación por línea y total en POS

### Enfoque

No lo resolvería solo con configuración nativa. Odoo POS requiere desarrollo, porque el error ocurre en la interfaz del cajero antes de enviar la orden al backend.

### Modelos y configuración

Extendería `pos.config` con:

- `max_line_amount`: valor máximo permitido por línea.
- `max_order_amount`: valor máximo permitido por orden.
- `enable_amount_limits`: booleano para activar/desactivar.

Opcionalmente, se puede tener tope por categoría de producto o por producto extendiendo `product.product` o `pos.category`.

### Validación técnica

Usaría doble validación:

1. **Frontend JS del POS**: bloquea al cajero inmediatamente antes de validar el pago o al cambiar cantidad/precio/descuento.
2. **Backend Python**: valida en `pos.order` al crear la orden para evitar bypass por sincronización, API o modo offline.

No usaría `onchange` tradicional porque el POS no trabaja como una vista form estándar del backend. Tampoco confiaría solo en `@api.constrains`, porque el cajero necesita feedback antes de finalizar la venta.

### Mensaje al cajero

```text
No se puede validar la orden.
La línea “Producto X” supera el valor máximo permitido por línea: $900.000.
Verifique cantidad, precio o descuento antes de continuar.
```

Para total de orden:

```text
No se puede validar la orden.
El total $9.000.000 supera el máximo autorizado para este punto de venta: $1.500.000.
Solicite autorización del supervisor.
```

### Pasos de implementación

1. Agregar campos de topes en `pos.config`.
2. Cargar los campos al frontend POS.
3. Extender el modelo JS de orden/línea para validar importes.
4. Bloquear validación de pago si supera topes.
5. Agregar validación backend en `pos.order.create` o en el flujo de procesamiento de órdenes.
6. Crear pruebas manuales en POS online/offline.

---

## Caso 3 — Pedido → traslado entre bodegas → entrega → factura

### Enfoque

Es configurable con Inventario estándar de Odoo 16 activando multi-almacén, rutas avanzadas y reglas de reabastecimiento entre almacenes. Puede requerir ajuste menor si el flujo exacto de Maxialimentos necesita nomenclatura, automatismos o validaciones adicionales.

### Configuración sugerida

Almacenes:

- `CEDI/Sede 2`
- `CEDI/Sede Norte`

Ubicaciones:

- `WH-S2/Stock`
- `WH-NORTE/Stock`
- ubicación de tránsito intercompañía o interna: `Transit Locations/Traslados internos`
- ubicación cliente estándar: `Partner Locations/Customers`

Rutas:

1. Ruta de venta desde `CEDI/Sede Norte` al cliente.
2. Regla de abastecimiento de `CEDI/Sede Norte` desde `CEDI/Sede 2`.
3. Ruta push/pull para crear traslado interno cuando una venta requiera stock en Sede Norte.

### Flujo documental

1. Cliente confirma pedido de venta (`sale.order`).
2. Odoo genera picking de entrega desde Sede Norte al cliente.
3. Si Sede Norte no tiene stock suficiente, se genera transferencia interna desde Sede 2 a Sede Norte.
4. Se valida salida de Sede 2.
5. Se valida recepción en Sede Norte.
6. Se valida entrega al cliente.
7. Se crea factura desde el pedido de venta según política de facturación.

### Pasos de configuración

1. Activar multi-almacén y rutas multietapa en Inventario.
2. Crear almacenes CEDI/Sede 2 y CEDI/Sede Norte.
3. Crear ubicación de tránsito para transferencias internas.
4. Configurar rutas y reglas pull entre Sede Norte y Sede 2.
5. Asignar ruta a productos o categorías.
6. Configurar política de entrega/facturación desde Ventas.
7. Probar con un producto sin stock en Sede Norte y con stock en Sede 2.

### Trazabilidad y reportes

- Smart buttons del pedido: entregas, facturas y movimientos.
- Reporte de movimientos de inventario (`stock.move`).
- Transferencias por estado (`stock.picking`).
- Forecast de producto.
- Trazabilidad por lote/serie si aplica.
- Vista de disponibilidad por almacén.

---

## Caso 4 — Carga masiva de PDFs de listas restrictivas a contactos

### Enfoque

Si Maxialimentos tiene Odoo Enterprise y usa Documentos, preferiría `documents.document` porque permite carpetas, etiquetas, propietarios, flujo documental y búsqueda. Si no, usaría adjuntos nativos `ir.attachment` vinculados a `res.partner` y visibles en chatter.

### Diseño de carga masiva

Crearía un wizard `restrictive.list.pdf.import.wizard` con:

- Archivo ZIP con PDFs.
- Modo de asociación: por NIT, número de documento, nombre exacto o CSV de mapeo.
- Carpeta destino si usa Documentos.
- Etiquetas: “Listas restrictivas”, proveedor/cliente, fecha de consulta.
- Opción de publicar mensaje en chatter.

### Asociación correcta al contacto

Recomendado: usar NIT/documento normalizado, no nombre. El nombre tiene riesgos por tildes, abreviaturas, razón social y homónimos.

Convención sugerida de archivo:

```text
NIT_FECHA_PROVEEDOR.pdf
900123456_2026-06-01_ACME.pdf
```

Proceso:

1. Descomprimir ZIP.
2. Leer nombre de archivo o CSV de mapeo.
3. Normalizar NIT quitando puntos, guiones y dígito de verificación si la base lo maneja separado.
4. Buscar `res.partner` por `vat`.
5. Crear `ir.attachment` con `res_model='res.partner'` y `res_id=partner.id`.
6. Si se usa Documentos, crear `documents.document` relacionado al adjunto y carpeta.
7. Publicar mensaje en chatter con `message_post`.
8. Generar reporte de cargados, no encontrados y duplicados.

### Riesgos técnicos

- Archivos grandes pueden afectar base de datos si se almacenan en DB en lugar de filestore.
- Miles de PDFs deben cargarse en lotes con commits controlados.
- Riesgo de duplicados si no se calcula hash/checksum.
- Asociación por nombre puede generar falsos positivos.
- Permisos: los PDFs pueden contener datos sensibles de compliance; se deben revisar grupos de acceso.

---

## Caso 5 — Criterio técnico Odoo.sh y Scrum

### Rama Development con build roto por `Pedido_peso`

No seguiría trabajando directamente en Staging como práctica normal, porque se rompe el flujo Dev → Staging → Producción y aumenta el riesgo de desplegar cambios no probados.

#### Primeros 5 días

**Día 1: diagnóstico sin tocar producción**

1. Revisar último build exitoso de Development.
2. Leer logs de Odoo.sh y aislar si falla por dependencias, manifest, imports, XML, seguridad, migración o tests.
3. Crear rama nueva desde el último estado estable o desde Staging si Development está muy divergente.
4. Hacer backup/export de ramas y confirmar que Producción no se toca.

**Día 2: reproducir localmente**

1. Levantar Odoo 16 local con los módulos custom.
2. Instalar solo `Pedido_peso` y dependencias.
3. Corregir errores mínimos para que instale.
4. Documentar causa raíz.

**Día 3: recuperar pipeline**

1. Crear PR hacia Development con la corrección.
2. Si el módulo no es crítico, desactivarlo temporalmente del repositorio o moverlo a rama de soporte, pero sin borrarlo sin trazabilidad.
3. Ejecutar build limpio.

**Día 4: reconciliar Staging y Development**

1. Comparar diferencias entre Staging y Development.
2. Pasar a Development los cambios válidos que se hicieron indebidamente en Staging.
3. Preparar checklist de QA.

**Día 5: estabilizar proceso**

1. Dejar Development compilando.
2. Definir regla de equipo: nadie desarrolla directo en Staging.
3. Crear checklist de revisión para manifest, dependencias, XML IDs, seguridad y pruebas de instalación.
4. Presentar informe ejecutivo: causa, impacto, corrección, riesgos pendientes y plan preventivo.

### Sprint con historia más compleja al día 8

Lo manejaría con transparencia temprana. Al día 8 avisaría al Director IT y al Scrum Master/Product Owner con evidencia: avance real, bloqueo, riesgo, impacto y opciones.

Acciones:

1. Reestimar la historia compleja.
2. Dividirla en entregables: parte mínima funcional para este sprint y mejoras para el siguiente.
3. Proteger la calidad: no cerrar historias incompletas ni subir código riesgoso.
4. Negociar alcance, no calidad.
5. Si una historia no cabe, moverla formalmente al backlog o siguiente sprint.
6. Actualizar tablero y comunicar el nuevo forecast.

Mensaje ejecutivo que daría:

```text
Detecté que la historia X requiere más trabajo del estimado por dependencias no visibles al planear. Puedo entregar A y B completos, y de X entregar el componente mínimo validado o moverla al siguiente sprint. Recomiendo no forzar las tres porque compromete calidad y producción.
```
