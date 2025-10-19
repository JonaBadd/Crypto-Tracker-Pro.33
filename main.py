import csv
import os
import requests
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from colorama import init, Fore, Style
import pandas as pd
import numpy as np

# === CONFIGURACIÓN ===
PORTFOLIO_FILE = "portfolio_pro.csv"
HISTORY_FILE = "portfolio_history_pro.csv"
LOG_FILE = "portfolio_log.csv"
API_URL = "https://api.coingecko.com/api/v3/simple/price"

# Inicializar colorama y seaborn
init(autoreset=True)
sns.set_theme(style="whitegrid")

# Mapear tickers a IDs de CoinGecko
TICKER_TO_ID = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "MATIC": "matic-network",
    "BNB": "binancecoin",
    "SOL": "solana",
    "ADA": "cardano",
    "DOT": "polkadot",
    "LTC": "litecoin",
    "XRP": "ripple"
}

# === FUNCIONES ===
def obtener_precio(coin_id, vs="usd"):
    try:
        response = requests.get(API_URL, params={"ids": coin_id, "vs_currencies": vs})
        data = response.json()
        return data[coin_id][vs]
    except Exception as e:
        print(f"Error obteniendo precio de {coin_id}: {e}")
        return None

def inicializar_csv(file, headers):
    if not os.path.exists(file):
        with open(file, mode="w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)

def registrar_log(evento, detalle):
    with open(LOG_FILE, mode="a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), evento, detalle])

def agregar_transaccion(usuario, exchange, symbol, cantidad, precio_compra):
    with open(PORTFOLIO_FILE, mode="a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                         usuario, exchange, symbol, cantidad, precio_compra])
    registrar_log("NUEVA OPERACIÓN",
                  f"{usuario} @ {exchange}: {cantidad} {symbol} a {precio_compra} USD")
    print(f"✅ Operación agregada para {usuario} en {exchange}: {cantidad} {symbol} a {precio_compra} USD")

def leer_portafolio(filtros_usuarios=None):
    transacciones = []
    if not os.path.exists(PORTFOLIO_FILE):
        return transacciones
    with open(PORTFOLIO_FILE, mode="r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if filtros_usuarios is None or row["usuario"] in filtros_usuarios:
                transacciones.append(row)
    return transacciones

def calcular_valores(transacciones):
    inversion_total = 0
    valor_actual = 0
    resumen = []

    for t in transacciones:
        symbol = t["symbol"]
        cantidad = float(t["cantidad"])
        precio_compra = float(t["precio_compra"])
        inversion = cantidad * precio_compra
        inversion_total += inversion

        # Obtener precio actual usando la API
        coin_id = [k for k, v in TICKER_TO_ID.items() if v == symbol]
        if coin_id:
            coin_id = coin_id[0]
        else:
            coin_id = symbol
        precio_actual = obtener_precio(symbol)
        if precio_actual is None:
            precio_actual = 0

        valor = cantidad * precio_actual
        valor_actual += valor
        ganancia = valor - inversion
        rendimiento = (ganancia / inversion) * 100 if inversion != 0 else 0

        resumen.append([t["usuario"], t["exchange"], symbol, cantidad,
                        precio_compra, precio_actual, inversion, valor, ganancia, rendimiento])

    rendimiento_total = (valor_actual - inversion_total) / inversion_total * 100 if inversion_total != 0 else 0
    return inversion_total, valor_actual, resumen, rendimiento_total

def guardar_historial(usuario, inversion_total, valor_actual):
    pl = valor_actual - inversion_total
    with open(HISTORY_FILE, mode="a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                         usuario, inversion_total, valor_actual, pl])
    registrar_log("HISTORIAL GUARDADO",
                  f"{usuario}: Inv {inversion_total:.2f} | Valor {valor_actual:.2f} | P/L {pl:.2f}")

def graficar_historial(periodo="1M", usuarios=None):
    if not os.path.exists(HISTORY_FILE):
        print("⚠️ No hay historial aún.")
        return

    df = pd.read_csv(HISTORY_FILE, parse_dates=["fecha"])
    if usuarios and usuarios != ["ALL"]:
        df = df[df["usuario"].isin(usuarios)]

    if df.empty:
        print("⚠️ No hay historial para los usuarios seleccionados.")
        return

    ahora = datetime.now()
    if periodo == "24H":
        limite = ahora - timedelta(days=1)
    elif periodo == "1W":
        limite = ahora - timedelta(weeks=1)
    elif periodo == "1M":
        limite = ahora - timedelta(days=30)
    else:
        limite = df["fecha"].min()

    df = df[df["fecha"] >= limite]

    plt.figure(figsize=(12, 6))
    for usuario in df["usuario"].unique():
        df_user = df[df["usuario"] == usuario]
        plt.plot(df_user["fecha"], df_user["valor_actual"], label=f"{usuario}")

    plt.title(f"Evolución del portafolio ({periodo})")
    plt.xlabel("Fecha")
    plt.ylabel("Valor en USD")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.show()

def transferir_fondos(origen, destino, symbol, cantidad, exchange_origen, exchange_destino):
    precio_actual = obtener_precio(symbol)
    if precio_actual is None:
        print("❌ Error obteniendo precio actual.")
        return

    agregar_transaccion(origen, exchange_origen, symbol, -cantidad, precio_actual)
    agregar_transaccion(destino, exchange_destino, symbol, cantidad, precio_actual)

    registrar_log("TRANSFERENCIA",
                  f"{cantidad} {symbol} transferidos de {origen}@{exchange_origen} -> {destino}@{exchange_destino}")
    print(f"🔁 Transferencia completada: {cantidad} {symbol} de {origen}@{exchange_origen} a {destino}@{exchange_destino}")

def mostrar_portafolio(resumen, inversion_total, valor_actual, rendimiento_total, export_excel=False):
    # Convertir a pandas DataFrame
    df_resumen = pd.DataFrame(resumen, columns=[
        "Usuario", "Exchange", "Crypto", "Cantidad",
        "Precio Compra", "Precio Actual", "Inversión",
        "Valor Actual", "P/L", "Rendimiento (%)"
    ])

    # Formatear valores a estilo financiero (100.000,33)
    for col in ["Precio Compra", "Precio Actual", "Inversión", "Valor Actual", "P/L", "Rendimiento (%)"]:
        df_resumen[col] = df_resumen[col].apply(lambda x: "{:,.2f}".format(x).replace(",", "X").replace(".", ",").replace("X", "."))

    # Aplicar colores a P/L y Rendimiento
    df_resumen["P/L"] = df_resumen["P/L"].apply(lambda x: f"{Fore.GREEN}{x}{Style.RESET_ALL}" if float(x.replace('.', '').replace(',', '.')) >= 0 else f"{Fore.RED}{x}{Style.RESET_ALL}")
    df_resumen["Rendimiento (%)"] = df_resumen["Rendimiento (%)"].apply(lambda x: f"{Fore.GREEN}{x}{Style.RESET_ALL}" if float(x.replace('.', '').replace(',', '.')) >= 0 else f"{Fore.RED}{x}{Style.RESET_ALL}")

    print("\n📊 Detalle del Portafolio:")
    print(df_resumen.to_string(index=False))

    color_total = Fore.GREEN if (valor_actual - inversion_total) >= 0 else Fore.RED
    print("\n=== RESUMEN FINAL ===")
    print(f"Inversión total: {inversion_total:,.2f} USD".replace(",", "X").replace(".", ",").replace("X", "."))
    print(f"Valor actual: {valor_actual:,.2f} USD".replace(",", "X").replace(".", ",").replace("X", "."))
    print(f"P/L total: {color_total}{(valor_actual - inversion_total):,.2f} USD{Style.RESET_ALL}".replace(",", "X").replace(".", ",").replace("X", "."))
    print(f"Rendimiento total: {color_total}{rendimiento_total:,.2f}%{Style.RESET_ALL}".replace(",", "X").replace(".", ",").replace("X", "."))

    if export_excel:
        df_excel = pd.DataFrame(resumen, columns=[
            "Usuario", "Exchange", "Crypto", "Cantidad",
            "Precio Compra", "Precio Actual", "Inversión",
            "Valor Actual", "P/L", "Rendimiento (%)"
        ])
        df_excel.to_excel(f"portafolio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx", index=False)
        print(f"\n💾 Portafolio exportado a Excel correctamente.")

    return df_resumen.to_numpy()

# === MAIN ===
if __name__ == "__main__":
    inicializar_csv(PORTFOLIO_FILE, ["fecha", "usuario", "exchange", "symbol", "cantidad", "precio_compra"])
    inicializar_csv(HISTORY_FILE, ["fecha", "usuario", "inversion_total", "valor_actual", "p_l"])
    inicializar_csv(LOG_FILE, ["fecha", "evento", "detalle"])

    while True:
        print("\n=== Menú Crypto Tracker Pro ===")
        print("1. Ver portafolio de un usuario")
        print("2. Ver portafolios combinados (varios usuarios)")
        print("3. Agregar operación")
        print("4. Ver gráfico de evolución (usuario/varios/todos)")
        print("5. Transferir fondos entre usuarios/exchanges")
        print("6. Salir")

        opcion = input("Selecciona una opción: ")

        if opcion == "1":
            usuario = input("Usuario a consultar: ")
            transacciones = leer_portafolio([usuario])
            if not transacciones:
                print("⚠️ No hay transacciones para este usuario.")
            else:
                inversion_total, valor_actual, resumen, rendimiento_total = calcular_valores(transacciones)
                guardar_historial(usuario, inversion_total, valor_actual)
                exportar = input("¿Exportar portafolio a Excel? (s/n): ").lower() == "s"
                mostrar_portafolio(resumen, inversion_total, valor_actual, rendimiento_total, export_excel=exportar)

        elif opcion == "2":
            usuarios = input("Usuarios a consultar (separados por coma, o 'ALL' para todos): ")
            if usuarios.strip().upper() == "ALL":
                transacciones = leer_portafolio()
            else:
                lista_usuarios = [u.strip() for u in usuarios.split(",")]
                transacciones = leer_portafolio(lista_usuarios)

            if not transacciones:
                print("⚠️ No hay transacciones para los usuarios seleccionados.")
            else:
                inversion_total, valor_actual, resumen, rendimiento_total = calcular_valores(transacciones)
                for usuario in set([t[0] for t in resumen]):
                    guardar_historial(usuario, inversion_total, valor_actual)
                exportar = input("¿Exportar portafolio a Excel? (s/n): ").lower() == "s"
                mostrar_portafolio(resumen, inversion_total, valor_actual, rendimiento_total, export_excel=exportar)

        elif opcion == "3":
            usuario = input("Usuario: ")
            exchange = input("Exchange: ")
            ticker = input("Crypto (ej: BTC, ETH, MATIC): ").upper()
            if ticker not in TICKER_TO_ID:
                print("⚠️ Ticker no reconocido.")
                continue
            symbol = TICKER_TO_ID[ticker]
            cantidad = float(input("Cantidad (usa negativo si es venta): "))
            precio = float(input("Precio unitario en USD: "))
            agregar_transaccion(usuario, exchange, symbol, cantidad, precio)

        elif opcion == "4":
            usuarios = input("Usuarios a graficar (separados por coma, o 'ALL' para todos): ")
            if usuarios.strip().upper() == "ALL":
                usuarios = ["ALL"]
            else:
                usuarios = [u.strip() for u in usuarios.split(",")]

            print("\nSelecciona un periodo:")
            print("1. Últimas 24H")
            print("2. Última semana")
            print("3. Último mes")
            print("4. Todo")
            opcion_p = input("Opción: ")

            if opcion_p == "1":
                periodo = "24H"
            elif opcion_p == "2":
                periodo = "1W"
            elif opcion_p == "3":
                periodo = "1M"
            else:
                periodo = "ALL"

            graficar_historial(periodo, usuarios)

        elif opcion == "5":
            origen = input("Usuario origen: ")
            destino = input("Usuario destino: ")
            ticker = input("Crypto (ej: BTC, ETH, MATIC): ").upper()
            if ticker not in TICKER_TO_ID:
                print("⚠️ Ticker no reconocido.")
                continue
            symbol = TICKER_TO_ID[ticker]
            cantidad = float(input("Cantidad a transferir: "))
            exchange_origen = input("Exchange origen: ")
            exchange_destino = input("Exchange destino: ")
            transferir_fondos(origen, destino, symbol, cantidad, exchange_origen, exchange_destino)

        elif opcion == "6":
            print("👋 Saliendo de Crypto Tracker Pro...")
            break
        else:
            print("⚠️ Opción no válida.")
