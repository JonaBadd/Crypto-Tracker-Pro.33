# Crypto Tracker Pro

Crypto Tracker Pro es una herramienta diseñada para gestionar y analizar portafolios de criptomonedas. Este programa permite a los usuarios realizar un seguimiento de sus inversiones, registrar transacciones, calcular ganancias y pérdidas, y visualizar la evolución de su portafolio a lo largo del tiempo.

## Características principales

- **Gestión de portafolios**: Permite registrar transacciones de compra y venta de criptomonedas.
- **Cálculo de valores**: Calcula automáticamente el valor actual del portafolio, las ganancias/pérdidas y el rendimiento.
- **Historial de transacciones**: Guarda un registro detallado de todas las operaciones realizadas.
- **Gráficos de evolución**: Genera gráficos para visualizar el rendimiento del portafolio en diferentes periodos de tiempo.
- **Transferencias**: Facilita la transferencia de fondos entre usuarios y exchanges.
- **Exportación a Excel**: Permite exportar el portafolio a un archivo Excel para un análisis más detallado.

## Requisitos

- Python 3.7 o superior
- Bibliotecas necesarias (incluidas en `requirements.txt`):
  - `requests`
  - `matplotlib`
  - `seaborn`
  - `colorama`
  - `pandas`
  - `numpy`

## Archivos principales

- `main.py`: Archivo principal que contiene la lógica del programa.
- `portfolio_pro.csv`: Archivo donde se registran las transacciones del portafolio.
- `portfolio_history_pro.csv`: Archivo donde se guarda el historial de valores del portafolio.
- `portfolio_log.csv`: Archivo donde se registran los eventos y logs del programa.

## Uso

1. Ejecuta el programa:
   ```bash
   python main.py
   ```
2. Sigue las instrucciones del menú para interactuar con las diferentes funcionalidades.

## Funcionalidades del menú

1. **Ver portafolio de un usuario**: Muestra el detalle del portafolio de un usuario específico.
2. **Ver portafolios combinados**: Permite consultar el portafolio combinado de varios usuarios.
3. **Agregar operación**: Registra una nueva transacción de compra o venta.
4. **Ver gráfico de evolución**: Genera un gráfico que muestra la evolución del portafolio en un periodo seleccionado.
5. **Transferir fondos**: Realiza transferencias de criptomonedas entre usuarios y/o exchanges.
6. **Salir**: Finaliza el programa.

## Ejemplo de uso

- Registrar una transacción:
  - Usuario: `John`
  - Exchange: `Binance`
  - Criptomoneda: `BTC`
  - Cantidad: `0.5`
  - Precio de compra: `30000 USD`

  Resultado:
  ```
  ✅ Operación agregada para John en Binance: 0.5 BTC a 30000 USD
  ```

- Generar gráfico de evolución:
  ```
  Selecciona un periodo:
  1. Últimas 24H
  2. Última semana
  3. Último mes
  4. Todo
  ```

## Ejemplo de salida en terminal

Al consultar el portafolio de un usuario, el programa muestra un resumen detallado en la terminal:

```
📊 Detalle del Portafolio:
 Usuario   Exchange Crypto  Cantidad Precio Compra Precio Actual  Inversión  Valor Actual         P/L Rendimiento (%)
   John    Binance    BTC      0.50     30,000.00     35,000.00 15,000.00     17,500.00   2,500.00         16.67%

=== RESUMEN FINAL ===
Inversión total: 15.000,00 USD
Valor actual: 17.500,00 USD
P/L total: +2.500,00 USD
Rendimiento total: +16,67%
```

## Ejemplo de archivo Excel exportado

Si decides exportar el portafolio a Excel, el archivo generado tendrá un formato similar al siguiente:

| Usuario | Exchange | Crypto | Cantidad | Precio Compra | Precio Actual | Inversión | Valor Actual | P/L     | Rendimiento (%) |
|---------|----------|--------|----------|---------------|---------------|-----------|--------------|---------|-----------------|
| John    | Binance  | BTC    | 0.50     | 30,000.00     | 35,000.00     | 15,000.00 | 17,500.00    | 2,500.00| 16.67%          |

El archivo se guardará con un nombre como `portafolio_20251019_155857.xlsx` en el directorio actual.

## Contribuciones

Las contribuciones son bienvenidas. Si deseas mejorar este proyecto, por favor abre un issue o envía un pull request.