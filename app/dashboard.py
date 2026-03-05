import streamlit as st
from neo4j import GraphDatabase

# 1. Configuración de conexión a nuestro contenedor Docker
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "admin123")

def obtener_nodos():
    """Consulta la base de datos para obtener los nombres reales de los lugares."""
    query = "MATCH (n:Ubicacion) RETURN n.id AS id, n.nombre AS nombre"
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        records, _, _ = driver.execute_query(query)
        # Retorna un diccionario { 'Almacén Principal Unare': 'A1', ... }
        return {rec["nombre"]: rec["id"] for rec in records}

def calcular_ruta(origen_id, destino_id):
    """Ejecuta el algoritmo de Dijkstra usando GDS y el costo penalizado."""
    query = """
    MATCH (origen:Ubicacion {id: $origen}), (destino:Ubicacion {id: $destino})
    CALL gds.shortestPath.dijkstra.stream('logisticsGraph', {
        sourceNode: origen,
        targetNode: destino,
        relationshipWeightProperty: 'costo_ruta'
    })
    YIELD totalCost, nodeIds
    RETURN 
        totalCost AS Costo_Total,
        [nodeId IN nodeIds | gds.util.asNode(nodeId).nombre] AS Ruta
    """
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        records, _, _ = driver.execute_query(query, origen=origen_id, destino=destino_id)
        if records:
            return records[0]["Costo_Total"], records[0]["Ruta"]
        return None, None

# --- Interfaz de Usuario (UI) ---

st.set_page_config(page_title="Smart Routing", page_icon="🚚")

st.title("🚚 Logistics Optimizer")
st.markdown("Dashboard interactivo para la optimización de rutas usando **Neo4j** y **Graph Data Science**.")

# Cargar los datos dinámicamente desde Neo4j
try:
    nodos = obtener_nodos()
    nombres_nodos = list(nodos.keys())
except Exception as e:
    st.error(f"Error conectando a Neo4j. Asegúrate de que el contenedor Docker esté corriendo. Detalle: {e}")
    st.stop()

# Panel lateral para los controles
st.sidebar.header("Configurar Envío")
origen_nombre = st.sidebar.selectbox("Punto de Origen", nombres_nodos)
destino_nombre = st.sidebar.selectbox("Punto de Destino", nombres_nodos)

# Botón de ejecución
if st.sidebar.button("Calcular Ruta Óptima"):
    if origen_nombre == destino_nombre:
        st.warning("El punto de origen y destino deben ser diferentes.")
    else:
        id_origen = nodos[origen_nombre]
        id_destino = nodos[destino_nombre]
        
        with st.spinner('Procesando algoritmos de grafos...'):
            costo, ruta = calcular_ruta(id_origen, id_destino)
            
            if ruta:
                st.success("¡Ruta óptima calculada con éxito!")
                st.metric(label="Costo Total Penalizado (Tráfico x Distancia)", value=round(costo, 2))
                
                st.subheader("🗺️ Itinerario paso a paso:")
                for i, parada in enumerate(ruta):
                    st.write(f"**{i+1}.** {parada}")
            else:
                st.error("No se encontró una ruta disponible que conecte estos puntos.")