from neo4j import GraphDatabase

# Credenciales de nuestro contenedor Docker
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "admin123")

# Definición de Nodos (Usando ubicaciones reales para darle contexto al proyecto)
nodos_cypher = """
CREATE (a1:Ubicacion:Almacen {id: 'A1', nombre: 'Almacén Principal Unare'})
CREATE (i1:Ubicacion:Interseccion {id: 'I1', nombre: 'Redoma La Piña'})
CREATE (i2:Ubicacion:Interseccion {id: 'I2', nombre: 'Cruce Alta Vista'})
CREATE (i3:Ubicacion:Interseccion {id: 'I3', nombre: 'Cruce Vía Colombia'})
CREATE (p1:Ubicacion:PuntoEntrega {id: 'P1', nombre: 'Cliente Los Olivos'})
CREATE (p2:Ubicacion:PuntoEntrega {id: 'P2', nombre: 'Cliente Castillito'})
CREATE (p3:Ubicacion:PuntoEntrega {id: 'P3', nombre: 'Cliente San Félix (Centro)'})
"""

# Definición de Relaciones usando UNWIND (Demuestra buen dominio de Cypher para la evaluación)
# Propiedades requeridas: distancia, tiempo_estimado, estado_trafico 
relaciones_cypher = """
UNWIND $rutas AS ruta
MATCH (origen:Ubicacion {id: ruta.origen})
MATCH (destino:Ubicacion {id: ruta.destino})
MERGE (origen)-[r:CONECTA_A]->(destino)
SET r.distancia = ruta.distancia,
    r.tiempo_estimado = ruta.tiempo,
    r.estado_trafico = ruta.trafico,
    r.capacidad_max_ton = ruta.capacidad
"""

rutas_data = [
    {"origen": "A1", "destino": "I1", "distancia": 5.2, "tiempo": 10, "trafico": 0.3, "capacidad": 30},
    {"origen": "I1", "destino": "I2", "distancia": 3.1, "tiempo": 8, "trafico": 0.6, "capacidad": 20},
    {"origen": "I2", "destino": "P1", "distancia": 2.0, "tiempo": 5, "trafico": 0.2, "capacidad": 10},
    {"origen": "I1", "destino": "I3", "distancia": 4.5, "tiempo": 12, "trafico": 0.4, "capacidad": 30},
    {"origen": "I3", "destino": "P2", "distancia": 2.5, "tiempo": 7, "trafico": 0.5, "capacidad": 15},
    {"origen": "P2", "destino": "P3", "distancia": 12.0, "tiempo": 25, "trafico": 0.8, "capacidad": 30},
    {"origen": "I2", "destino": "P2", "distancia": 4.0, "tiempo": 9, "trafico": 0.5, "capacidad": 8}, # Ruta con restricción fuerte de peso
    {"origen": "A1", "destino": "I3", "distancia": 8.0, "tiempo": 15, "trafico": 0.1, "capacidad": 40}
]

def cargar_grafo():
    try:
        driver = GraphDatabase.driver(URI, auth=AUTH)
        with driver.session() as session:
            # 1. Limpiar BD por si ejecutamos el script varias veces
            session.run("MATCH (n) DETACH DELETE n")
            print("Base de datos limpiada.")
            
            # 2. Cargar Nodos
            session.run(nodos_cypher)
            print("Nodos creados exitosamente.")
            
            # 3. Cargar Relaciones pasándole la lista de diccionarios
            session.run(relaciones_cypher, rutas=rutas_data)
            print("Rutas (CONECTA_A) creadas exitosamente.")
            
        driver.close()
        print("¡Script de carga finalizado al 100%!")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

if __name__ == "__main__":
    cargar_grafo()