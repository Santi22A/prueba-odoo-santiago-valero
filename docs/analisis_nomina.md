# Análisis de regla salarial colombiana — Auxilio de transporte

## Regla original evaluada

```python
# Regla: Auxilio de transporte colombiano
# Código: TRANS

result = 0
salario_basico = payslip.contract_id.wage

if salario_basico <= (2 * 1_300_000):
    result = 162_000

dias_trabajados = worked_days.WORK100.number_of_days if worked_days.WORK100 else 30
result = result * (dias_trabajados / 30)
```

## Errores identificados

### 1. Valores legales quemados y desactualizados

La regla usa `1_300_000` como SMMLV y `162_000` como auxilio de transporte. Esos valores corresponden a 2024, no a 2026. Para 2026, el SMMLV es **$1.750.905** y el auxilio de transporte es **$249.095**. La regla debe parametrizar estos valores por vigencia, no dejarlos quemados en código.

Impacto: liquida mal el derecho y el valor del auxilio en cualquier año diferente a 2024.

### 2. El umbral debe calcularse con el SMMLV vigente de la fecha de liquidación

La condición legal general es: tienen derecho al auxilio de transporte quienes devengan hasta dos salarios mínimos legales mensuales vigentes, salvo exclusiones aplicables. Por eso el tope para 2026 es:

```text
2 * 1.750.905 = 3.501.810
```

La regla original usa `2 * 1_300_000`, por lo que excluye incorrectamente trabajadores que en 2026 sí podrían tener derecho entre $2.600.001 y $3.501.810.

### 3. No contempla modalidad remota o auxilio de conectividad

En nómina colombiana, cuando aplica trabajo remoto o teletrabajo en las condiciones legales correspondientes, puede aplicarse auxilio de conectividad digital en lugar del auxilio de transporte. Si el módulo de nómina maneja modalidades de trabajo, la regla debe considerar un indicador contractual o del empleado para no pagar conceptos incompatibles al mismo tiempo.

### 4. No valida si el empleado realmente debe recibir auxilio

Además del salario, hay condiciones operativas: por ejemplo, si el trabajador no se desplaza o si la empresa suministra transporte, el auxilio puede no aplicar. En Odoo esto debería parametrizarse en contrato, empleado o estructura salarial mediante un campo como `l10n_co_transport_allowance`.

### 5. Prorrateo incompleto por días trabajados

La regla prorratea únicamente con `WORK100`. En nómina real, el auxilio de transporte se paga proporcionalmente a los días efectivamente laborados o reconocidos según política legal/empresarial; ausencias no remuneradas, suspensiones, licencias no remuneradas o incapacidades pueden afectar el cálculo. Usar solo `WORK100` puede fallar si el módulo maneja varios códigos de días trabajados.

### 6. Acceso frágil a `worked_days.WORK100`

`worked_days.WORK100` puede no existir dependiendo de la estructura salarial, localización o configuración. La expresión `if worked_days.WORK100` puede lanzar error si el código no está disponible como atributo. Es más seguro acceder mediante `worked_days.dict.get('WORK100')` cuando el motor de reglas lo permite, o proteger el acceso según la API del módulo de nómina instalado.

### 7. Falta redondeo consistente

El resultado puede quedar decimal por el prorrateo. En nómina debe redondearse de forma consistente con la política de la compañía y la moneda COP. Normalmente se redondea a peso entero.

### 8. Falta parametrización por compañía y vigencia

Maxialimentos puede tener varias compañías o vigencias históricas. Lo correcto es guardar SMMLV y auxilio de transporte en parámetros, tablas de reglas o inputs legales por año, no en la regla salarial.

## Versión corregida sugerida para Odoo 16

> Nota: esta versión es autocontenida para la prueba. En producción, `SMMLV` y `AUX_TRANSPORTE` deben salir de parámetros legales versionados por fecha y compañía.

```python
# Regla: Auxilio de transporte colombiano
# Código: TRANS
# Vigencia legal 2026

result = 0.0

SMMLV = 1_750_905
AUX_TRANSPORTE = 249_095
TOPE_AUXILIO = 2 * SMMLV
DIAS_MES_NOMINA = 30.0

contract = payslip.contract_id
salario_basico = contract.wage or 0.0

# Campo sugerido personalizado en contrato:
# contract.l10n_co_transport_allowance_enabled = True/False
# Permite excluir casos como transporte suministrado por empresa, trabajador remoto,
# o política interna validada por RRHH.
aplica_por_configuracion = getattr(contract, 'l10n_co_transport_allowance_enabled', True)

# Acceso defensivo a días trabajados.
# En muchos módulos de nómina, WORK100 representa días ordinarios trabajados.
work100 = worked_days.dict.get('WORK100') if hasattr(worked_days, 'dict') else False

if work100:
    dias_base = work100.number_of_days or 0.0
else:
    # Si no hay línea de días, se asume mes completo solo como fallback controlado.
    dias_base = 30.0

if aplica_por_configuracion and salario_basico <= TOPE_AUXILIO:
    result = AUX_TRANSPORTE * (dias_base / DIAS_MES_NOMINA)

# Redondeo a pesos colombianos.
result = round(result)
```

## Recomendación de diseño senior

1. Crear un modelo de parámetros legales por país/año, por ejemplo `hr.payroll.legal.parameter`, con campos `year`, `smmlv`, `transport_allowance`, `date_from`, `date_to` y `company_id`.
2. En la regla salarial, consultar el parámetro aplicable por `payslip.date_to` y compañía.
3. Agregar en contrato un campo explícito para controlar si el empleado recibe auxilio de transporte/conectividad.
4. Crear pruebas unitarias de nómina para casos borde: salario igual al tope, salario superior al tope, ingreso/retiro a mitad de mes, ausencias no remuneradas y mes completo.
