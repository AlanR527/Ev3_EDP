import datetime
import csv
import sqlite3

def inicializar_base_datos():
    conexion = sqlite3.connect('sistema_reservaciones.db')
    cursor = conexion.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id_cliente TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            apellidos TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS salas (
            id_sala TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            cupo INTEGER NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reservaciones (
            id_reservacion TEXT PRIMARY KEY,
            id_cliente TEXT NOT NULL,
            id_sala TEXT NOT NULL,
            fecha DATE NOT NULL,
            turno TEXT NOT NULL,
            evento TEXT NOT NULL,
            FOREIGN KEY (id_cliente) REFERENCES clientes (id_cliente),
            FOREIGN KEY (id_sala) REFERENCES salas (id_sala)
        )
    ''')
    
    conexion.commit()
    conexion.close()

def obtener_conexion():
    return sqlite3.connect('sistema_reservaciones.db')


def obtener_contador(tabla):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    if tabla == 'clientes':
        cursor.execute("SELECT COUNT(*) FROM clientes")
    elif tabla == 'salas':
        cursor.execute("SELECT COUNT(*) FROM salas")
    elif tabla == 'reservaciones':
        cursor.execute("SELECT COUNT(*) FROM reservaciones")
    
    conteo = cursor.fetchone()[0]
    conexion.close()
    return conteo + 1

def menu_principal():
    inicializar_base_datos()
    
    while True:
        print("\n--- MENÚ PRINCIPAL ---")
        print("1. Registrar nuevo cliente")
        print("2. Registrar nueva sala")
        print("3. Registrar reservación")
        print("4. Editar nombre de evento")
        print("5. Consultar reservaciones por fecha")
        print("6. Salir")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            registrar_cliente()
        elif opcion == "2":
            registrar_sala()
        elif opcion == "3":
            registrar_reservacion()
        elif opcion == "4":
            editar_reservacion()
        elif opcion == "5":
            consultar_reservaciones()
        elif opcion == "6":
            salir_programa()
        else:
            print("Opción inválida. Intente de nuevo.")


def validar_texto(texto):
    return all(caracter.isalpha() or caracter.isspace() for caracter in texto) and texto.strip() != ""


def registrar_cliente():
    nombre_cliente = input("Ingrese el nombre del cliente: ").strip()
    apellidos_cliente = input("Ingrese los apellidos del cliente: ").strip()

    if not validar_texto(nombre_cliente) or not validar_texto(apellidos_cliente):
        print("Error: el nombre y apellidos solo pueden contener letras y espacios.")
        return

    id_cliente = f"cliente_{obtener_contador('clientes')}"
    
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO clientes (id_cliente, nombre, apellidos) VALUES (?, ?, ?)",
        (id_cliente, nombre_cliente, apellidos_cliente)
    )
    conexion.commit()
    conexion.close()
    
    print(f"Cliente registrado correctamente: {apellidos_cliente}, {nombre_cliente}")


def registrar_sala():
    while True:
        nombre_sala = input("Ingrese el nombre de la sala (o CANCELAR): ").strip()
        if nombre_sala.upper() == "CANCELAR":
            return
        if not validar_texto(nombre_sala):
            print("Error: el nombre de la sala solo puede contener letras y espacios.")
            continue

        while True:
            try:
                cupo_sala = int(input("Ingrese el cupo de la sala: "))
                if cupo_sala <= 0:
                    print("El cupo debe ser mayor que 0.")
                    continue
                break
            except ValueError:
                print("Cupo inválido, debe ser un número.")
        break

    id_sala = f"sala_{obtener_contador('salas')}"
    
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO salas (id_sala, nombre, cupo) VALUES (?, ?, ?)",
        (id_sala, nombre_sala, cupo_sala)
    )
    conexion.commit()
    conexion.close()
    
    print(f"Sala '{nombre_sala}' registrada correctamente.")


def pedir_fecha_valida():
    while True:
        fecha_texto = input("Ingrese la fecha (dd-mm-aaaa) o CANCELAR: ").strip()
        if fecha_texto.upper() == "CANCELAR":
            return None
        try:
            fecha = datetime.datetime.strptime(fecha_texto, "%d-%m-%Y").date()
            if (fecha - datetime.date.today()).days < 2:
                print("La fecha debe ser al menos 2 días después de hoy.")
                continue
            return fecha
        except ValueError:
            print("Formato inválido. Use dd-mm-aaaa.")


def listar_clientes():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id_cliente, nombre, apellidos FROM clientes ORDER BY apellidos, nombre")
    clientes = cursor.fetchall()
    conexion.close()
    
    if not clientes:
        print("No hay clientes registrados.")
        return []
    
    print("\n" + "="*50)
    print(f"{'CLIENTES REGISTRADOS':^50}")
    print("="*50)
    print(f"{'No.':<4} {'Apellidos':<20} {'Nombre':<15}")
    print("-"*50)
    
    for indice, (id_cliente, nombre, apellidos) in enumerate(clientes, start=1):
        print(f"{indice:<4} {apellidos:<20} {nombre:<15}")
    print("="*50)
    
    return clientes


def listar_salas():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id_sala, nombre, cupo FROM salas")
    salas = cursor.fetchall()
    conexion.close()
    
    if not salas:
        print("No hay salas registradas.")
        return []
    
    print("\n" + "="*40)
    print(f"{'SALAS DISPONIBLES':^40}")
    print("="*40)
    print(f"{'No.':<4} {'Nombre':<20} {'Cupo':<10}")
    print("-"*40)
    
    for indice, (id_sala, nombre, cupo) in enumerate(salas, start=1):
        print(f"{indice:<4} {nombre:<20} {cupo:<10}")
    print("="*40)
    
    return salas


def registrar_reservacion():
    clientes_lista = listar_clientes()
    if not clientes_lista:
        print("Primero registre clientes.")
        return

    salas_lista = listar_salas()
    if not salas_lista:
        print("Primero registre salas.")
        return

    try:
        opcion_cliente = int(input("Seleccione el número del cliente (0 para cancelar): "))
        if opcion_cliente == 0:
            return
        id_cliente = clientes_lista[opcion_cliente - 1][0]
    except (ValueError, IndexError):
        print("Selección inválida.")
        return

    fecha_reservacion = pedir_fecha_valida()
    if fecha_reservacion is None:
        return

    try:
        opcion_sala = int(input("Seleccione el número de la sala (0 para cancelar): "))
        if opcion_sala == 0:
            return
        id_sala = salas_lista[opcion_sala - 1][0]
    except (ValueError, IndexError):
        print("Selección inválida.")
        return

    print("\nSeleccione el turno:")
    print("[1] Mañana [2] Tarde [3] Noche")
    opcion_turno = input("Opción: ").strip()
    turnos = {"1": "Mañana", "2": "Tarde", "3": "Noche"}
    turno_reservacion = turnos.get(opcion_turno)
    if not turno_reservacion:
        print("Opción de turno inválida.")
        return

    nombre_evento = input("Ingrese el nombre del evento: ").strip()
    if not validar_texto(nombre_evento):
        print("Error: el nombre del evento solo puede contener letras y espacios.")
        return

    id_reservacion = f"reservacion_{obtener_contador('reservaciones')}"
    
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        """INSERT INTO reservaciones 
        (id_reservacion, id_cliente, id_sala, fecha, turno, evento) 
        VALUES (?, ?, ?, ?, ?, ?)""",
        (id_reservacion, id_cliente, id_sala, fecha_reservacion, turno_reservacion, nombre_evento)
    )
    conexion.commit()
    conexion.close()
    
    print(f"Reservación '{nombre_evento}' registrada correctamente.")


def editar_reservacion():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    try:
        fecha_inicio = datetime.datetime.strptime(input("Ingrese fecha inicio (dd-mm-aaaa): "), "%d-%m-%Y").date()
        fecha_fin = datetime.datetime.strptime(input("Ingrese fecha fin (dd-mm-aaaa): "), "%d-%m-%Y").date()
    except ValueError:
        print("Formato de fecha inválido.")
        conexion.close()
        return

    cursor.execute('''
        SELECT reservaciones.id_reservacion, reservaciones.evento, reservaciones.fecha, salas.nombre 
        FROM reservaciones 
        JOIN salas ON reservaciones.id_sala = salas.id_sala 
        WHERE reservaciones.fecha BETWEEN ? AND ?
        ORDER BY reservaciones.fecha
    ''', (fecha_inicio.strftime("%Y-%m-%d"), fecha_fin.strftime("%Y-%m-%d")))
    
    reservaciones_encontradas = cursor.fetchall()

    if not reservaciones_encontradas:
        print("No hay reservaciones en ese rango de fechas.")
        conexion.close()
        return

    print("\n" + "="*70)
    print(f"{'RESERVACIONES EN EL RANGO DE FECHAS':^70}")
    print("="*70)
    print(f"{'No.':<4} {'Evento':<25} {'Fecha':<12} {'Sala':<20}")
    print("-"*70)
    
    for indice, (id_reservacion, evento, fecha_str, sala) in enumerate(reservaciones_encontradas, start=1):
        # Convertir string de fecha a formato dd-mm-aaaa
        fecha_objeto = datetime.datetime.strptime(fecha_str, "%Y-%m-%d").date()
        fecha_formateada = fecha_objeto.strftime("%d-%m-%Y")
        print(f"{indice:<4} {evento:<25} {fecha_formateada:<12} {sala:<20}")
    print("="*70)

    try:
        seleccion = int(input("Seleccione el número de la reservación a editar (0 cancelar): "))
        if seleccion == 0:
            conexion.close()
            return
        id_seleccion = reservaciones_encontradas[seleccion - 1][0]
    except (ValueError, IndexError):
        print("Selección inválida.")
        conexion.close()
        return

    nuevo_nombre = input("Ingrese nuevo nombre del evento: ").strip()
    if not validar_texto(nuevo_nombre):
        print("Error: solo letras y espacios.")
        conexion.close()
        return

    cursor.execute(
        "UPDATE reservaciones SET evento = ? WHERE id_reservacion = ?",
        (nuevo_nombre, id_seleccion)
    )
    conexion.commit()
    conexion.close()
    
    print("Evento actualizado correctamente.")


def exportar_a_csv(reservaciones_encontradas, fecha_consulta):
    nombre_archivo = f"reporte_{fecha_consulta.strftime('%d-%m-%Y')}.csv"
    with open(nombre_archivo, "w", newline="", encoding="utf-8") as archivo_csv:
        escritor = csv.DictWriter(archivo_csv, fieldnames=["Sala", "Cliente", "Evento", "Turno"])
        escritor.writeheader()
        for datos_reservacion in reservaciones_encontradas:
            escritor.writerow({
                "Sala": datos_reservacion[3],  
                "Cliente": f"{datos_reservacion[5]}, {datos_reservacion[4]}",  
                "Evento": datos_reservacion[1],  
                "Turno": datos_reservacion[2]   
            })
    print(f"Reporte exportado a CSV: {nombre_archivo}")


def consultar_reservaciones():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    try:
        fecha_consulta = datetime.datetime.strptime(input("Ingrese fecha a consultar (dd-mm-aaaa): "), "%d-%m-%Y").date()
    except ValueError:
        print("Formato inválido.")
        conexion.close()
        return

    cursor.execute('''
        SELECT reservaciones.id_reservacion, reservaciones.evento, reservaciones.turno, salas.nombre, clientes.nombre, clientes.apellidos 
        FROM reservaciones 
        JOIN salas ON reservaciones.id_sala = salas.id_sala 
        JOIN clientes ON reservaciones.id_cliente = clientes.id_cliente 
        WHERE reservaciones.fecha = ?
        ORDER BY salas.nombre, reservaciones.turno
    ''', (fecha_consulta.strftime("%Y-%m-%d"),))
    
    reservaciones_encontradas = cursor.fetchall()
    conexion.close()

    if not reservaciones_encontradas:
        print("No hay reservaciones en esa fecha.")
        return

    
    print(f"\n{'REPORTE DEL DÍA ' + fecha_consulta.strftime('%d-%m-%Y'):^80}")
    print("=" * 80)
    print(f"{'Sala':<20} {'Cliente':<25} {'Evento':<25} {'Turno':<10}")
    print("-" * 80)
    
    for reservacion_actual in reservaciones_encontradas:
        id_reservacion, evento, turno, sala, nombre_cliente, apellidos_cliente = reservacion_actual
        cliente_completo = f"{apellidos_cliente}, {nombre_cliente}"
        print(f"{sala:<20} {cliente_completo:<25} {evento:<25} {turno:<10}")
    
    print("-" * 80)
    print(f"Total de reservaciones: {len(reservaciones_encontradas)}")
    print("=" * 80)

    if input("¿Desea exportar este reporte a CSV? (S/N): ").strip().upper() == "S":
        exportar_a_csv(reservaciones_encontradas, fecha_consulta)


def salir_programa():
    if input("¿Está seguro que desea salir? (S/N): ").strip().upper() == "S":
        print("Datos guardados en la base de datos. Saliendo del programa...")
        exit()
    else:
        print("Regresando al menú principal...")


if __name__ == "__main__":
    menu_principal()