"""
Script para crear las tablas de Proyectos Automotrices
Ejecuta: python setup_proyectos.py
"""

import sqlite3
import os
from datetime import datetime

def setup_proyectos_db():
    """Crea las tablas necesarias para proyectos automotrices"""
    
    # Ruta a la base de datos
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, 'data', 'autopartes_inventario.db')
    
    print("="*60)
    print("CONFIGURACION DE PROYECTOS AUTOMOTRICES")
    print("="*60)
    print(f"Base de datos: {db_path}\n")
    
    if not os.path.exists(db_path):
        print("❌ Error: Base de datos no encontrada")
        print("   Ejecuta primero tu sistema de inventario para crear la BD")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Tabla de Proyectos
        print("📋 Creando tabla: proyectos...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proyectos (
                id TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                vehiculo_marca TEXT NOT NULL,
                vehiculo_modelo TEXT NOT NULL,
                vehiculo_anio TEXT NOT NULL,
                descripcion TEXT,
                fecha_inicio TEXT,
                fecha_estimada_fin TEXT,
                presupuesto REAL,
                gastado REAL DEFAULT 0,
                estado TEXT DEFAULT 'En Planificacion',
                prioridad TEXT DEFAULT 'Media',
                progreso INTEGER DEFAULT 0,
                notas TEXT,
                fecha_creacion TEXT
            )
        ''')
        print("   ✅ Tabla 'proyectos' creada")
        
        # Tabla de Sistemas del Proyecto
        print("📋 Creando tabla: proyectos_sistemas...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proyectos_sistemas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                proyecto_id TEXT NOT NULL,
                nombre_sistema TEXT NOT NULL,
                descripcion TEXT,
                estado TEXT DEFAULT 'Pendiente',
                prioridad INTEGER DEFAULT 1,
                orden INTEGER,
                completado INTEGER DEFAULT 0,
                fecha_completado TEXT,
                FOREIGN KEY (proyecto_id) REFERENCES proyectos (id) ON DELETE CASCADE
            )
        ''')
        print("   ✅ Tabla 'proyectos_sistemas' creada")
        
        # Tabla de Partes Necesarias por Sistema
        print("📋 Creando tabla: proyectos_partes_necesarias...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proyectos_partes_necesarias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sistema_id INTEGER NOT NULL,
                proyecto_id TEXT NOT NULL,
                nombre_parte TEXT NOT NULL,
                descripcion TEXT,
                cantidad_necesaria INTEGER DEFAULT 1,
                cantidad_conseguida INTEGER DEFAULT 0,
                en_inventario INTEGER DEFAULT 0,
                pieza_inventario_id TEXT,
                costo_estimado REAL,
                costo_real REAL,
                proveedor TEXT,
                conseguida INTEGER DEFAULT 0,
                fecha_conseguida TEXT,
                notas TEXT,
                FOREIGN KEY (sistema_id) REFERENCES proyectos_sistemas (id) ON DELETE CASCADE,
                FOREIGN KEY (proyecto_id) REFERENCES proyectos (id) ON DELETE CASCADE,
                FOREIGN KEY (pieza_inventario_id) REFERENCES piezas (id)
            )
        ''')
        print("   ✅ Tabla 'proyectos_partes_necesarias' creada")
        
        # Tabla de Historial/Actividades del Proyecto
        print("📋 Creando tabla: proyectos_actividades...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proyectos_actividades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                proyecto_id TEXT NOT NULL,
                fecha TEXT NOT NULL,
                tipo TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                usuario TEXT,
                FOREIGN KEY (proyecto_id) REFERENCES proyectos (id) ON DELETE CASCADE
            )
        ''')
        print("   ✅ Tabla 'proyectos_actividades' creada")
        
        # Tabla de Fotos del Proyecto
        print("📋 Creando tabla: proyectos_fotos...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proyectos_fotos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                proyecto_id TEXT NOT NULL,
                sistema_id INTEGER,
                imagen_data TEXT NOT NULL,
                descripcion TEXT,
                fecha TEXT,
                FOREIGN KEY (proyecto_id) REFERENCES proyectos (id) ON DELETE CASCADE,
                FOREIGN KEY (sistema_id) REFERENCES proyectos_sistemas (id) ON DELETE SET NULL
            )
        ''')
        print("   ✅ Tabla 'proyectos_fotos' creada")
        
        conn.commit()
        print("\n✅ Todas las tablas creadas exitosamente")
        
        # Crear un proyecto de ejemplo
        print("\n📝 ¿Deseas crear un proyecto de ejemplo? (s/n): ", end="")
        respuesta = input().lower()
        
        if respuesta == 's':
            crear_proyecto_ejemplo(cursor, conn)
        
        conn.close()
        print("\n✅ Configuracion completada!")
        print("\nAhora puedes usar el gestor de proyectos:")
        print("   python gestor_proyectos.py")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        conn.rollback()
        conn.close()


def crear_proyecto_ejemplo(cursor, conn):
    """Crea un proyecto de ejemplo para demostración"""
    
    proyecto_id = f"PROY-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # Insertar proyecto
    cursor.execute('''
        INSERT INTO proyectos VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        proyecto_id,
        "Restauracion Nissan Sentra B13",
        "Nissan",
        "Sentra B13",
        "1995",
        "Restauracion completa de Nissan Sentra B13 1995 - Proyecto drift",
        datetime.now().strftime('%Y-%m-%d'),
        "2026-06-30",
        50000.00,
        5000.00,
        "En Progreso",
        "Alta",
        15,
        "Proyecto personal - Transformacion a auto drift",
        datetime.now().isoformat()
    ))
    
    # Insertar sistemas
    sistemas = [
        ("Motor", "Preparacion y mejoras del motor SR20DET", "En Progreso", 1, 1),
        ("Suspension", "Sistema de suspension deportiva y coilovers", "Pendiente", 2, 2),
        ("Transmision", "Cambio a transmision manual reforzada", "Pendiente", 3, 3),
        ("Frenos", "Sistema de frenos de alto rendimiento", "Pendiente", 4, 4),
        ("Carroceria", "Reparacion y pintura completa", "Planificacion", 5, 5)
    ]
    
    sistema_ids = []
    for sistema in sistemas:
        cursor.execute('''
            INSERT INTO proyectos_sistemas (proyecto_id, nombre_sistema, descripcion, estado, prioridad, orden)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (proyecto_id,) + sistema)
        sistema_ids.append(cursor.lastrowid)
    
    # Insertar partes necesarias para el motor
    partes_motor = [
        ("Turbo GT2871R", "Turbocharger para 300-400hp", 1, 0, 0, 15000.00),
        ("Intercooler", "Intercooler frontal de alto flujo", 1, 0, 0, 5000.00),
        ("Inyectores 550cc", "Set de 4 inyectores de alto flujo", 1, 1, 1, 4000.00),
        ("Bomba de combustible", "Bomba Walbro 255lph", 1, 0, 0, 2000.00),
        ("ECU programable", "Megasquirt o similar", 1, 0, 0, 8000.00)
    ]
    
    for parte in partes_motor:
        cursor.execute('''
            INSERT INTO proyectos_partes_necesarias 
            (sistema_id, proyecto_id, nombre_parte, descripcion, cantidad_necesaria, 
             cantidad_conseguida, en_inventario, costo_estimado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (sistema_ids[0], proyecto_id) + parte)
    
    # Insertar partes para suspension
    partes_suspension = [
        ("Coilovers", "Coilovers ajustables BC Racing o similar", 1, 0, 0, 12000.00),
        ("Brazos de control", "Brazos ajustables delanteros y traseros", 4, 0, 0, 6000.00),
        ("Barra estabilizadora", "Barra delantera y trasera reforzada", 2, 0, 0, 3000.00)
    ]
    
    for parte in partes_suspension:
        cursor.execute('''
            INSERT INTO proyectos_partes_necesarias 
            (sistema_id, proyecto_id, nombre_parte, descripcion, cantidad_necesaria, 
             cantidad_conseguida, en_inventario, costo_estimado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (sistema_ids[1], proyecto_id) + parte)
    
    # Registrar actividad inicial
    cursor.execute('''
        INSERT INTO proyectos_actividades (proyecto_id, fecha, tipo, descripcion)
        VALUES (?, ?, ?, ?)
    ''', (
        proyecto_id,
        datetime.now().isoformat(),
        "Creacion",
        "Proyecto creado - Restauracion Nissan Sentra B13 iniciada"
    ))
    
    conn.commit()
    print(f"\n✅ Proyecto de ejemplo creado: {proyecto_id}")
    print("   Nombre: Restauracion Nissan Sentra B13")
    print("   Sistemas: 5")
    print("   Partes necesarias: 8")


if __name__ == "__main__":
    setup_proyectos_db()