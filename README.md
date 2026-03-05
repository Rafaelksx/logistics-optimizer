# 🚚 Proyecto III: Logistics Optimizer (Smart Routing)

**Universidad:** Universidad Nacional Experimental de Guayana (UNEG)
**Coordinación:** Ingeniería Informática
**Asignatura:** Sistemas de Bases de Datos II
**Semestre:** 2025-11
**Profesora:** Clinia Cordero
**Autor:** Rafael

---

## 📌 1. Objetivo del Proyecto
Diseñar un sistema de gestión de logística que optimice rutas de entrega
considerando variables dinámicas como tráfico, costo y capacidad de carga.

---

## 🗺️ 2. Modelo de Datos
Se implementó el esquema de grafos evitando el modelo relacional tradicional:

* **Nodos:** `Almacén`, `Punto Entrega` e `Intersección`.
* **Relaciones:** `CONECTA_A` (Representa calles o rutas).
* **Propiedades:** `distancia` (Float), `tiempo_estimado` (Int),
    `estado_trafico` (Float de 0.0 a 1.0), y `capacidad_max_ton` (para las
    restricciones de carga).

### Grafo Completo de la Red Logística
![Grafo Completo](capturas/grafo_completo.png)

---

## ⚖️ 3. Justificación Técnica: Neo4j vs. SQL
Para este caso específico, Neo4j es superior a SQL por las siguientes razones:
1.  **Pathfinding Eficiente:** SQL requiere recursividad (CTEs) y múltiples `JOINs`
    costosos para buscar rutas. Cypher usa patrones de longitud variable
    (`*1..n`) para navegar relaciones de forma nativa e instantánea.
2.  **Librerías Nativas:** El uso de Graph Data Science (GDS) permite ejecutar
    algoritmos de grafos en memoria (Dijkstra y A*) en tiempo real, lo cual es
    inviable en motores relacionales puros.

---

## 💻 4. Diccionario de Consultas (Complejidad Cypher y GDS)
El siguiente documento contiene 5 consultas complejas usando `WITH`, `UNWIND`
  y la librería `GDS`:

1. Carga de datos masiva (UNWIND)

   ```cypher
   UNWIND $rutas AS ruta
   MATCH (origen:Ubicacion {id: ruta.origen})
   MATCH (destino:Ubicacion {id: ruta.destino})
   MERGE (origen)-[r:CONECTA_A]->(destino)
   SET r.distancia = ruta.distancia, r.tiempo_estimado = ruta.tiempo,
       r.estado_trafico = ruta.trafico, r.capacidad_max_ton = ruta.capacidad
   ```

2. Cálculo de Costo de Ruta

   Implementación de la función que calcula el costo total de la ruta basada en: Costo = (distancia * factor_trafico).
   ```cypher
   MATCH ()-[r:CONECTA_A]->()
   SET r.costo_ruta = r.distancia * r.estado_trafico
   RETURN r.distancia, r.estado_trafico, r.costo_ruta
   ```

3. Proyección de Grafo en Memoria (GDS)

   Uso de proyecciones de grafo en memoria con GDS para ejecutar algoritmos en tiempo real.

   ```cypher
   CALL gds.graph.project(
     'logisticsGraph',
     'Ubicacion',
     'CONECTA_A',
     { relationshipProperties: ['distancia', 'costo_ruta', 'tiempo_estimado'] }
   )
   ```

4. Comparación Dijkstra vs A* (Optimización)

   Compara los resultados de Dijkstra frente a A* considerando una heurística de tiempo/tráfico.

   ```cypher
   MATCH (origen:Ubicacion {id: 'A1'}), (destino:Ubicacion {id: 'P3'})
   CALL gds.shortestPath.dijkstra.stream('logisticsGraph', {
       sourceNode: origen,
       targetNode: destino,
       relationshipWeightProperty: 'costo_ruta'
   })
   YIELD totalCost, nodeIds
   RETURN 'Optimización por Tráfico' AS Algoritmo, totalCost AS Costo_Total,
          [nodeId IN nodeIds | gds.util.asNode(nodeId).nombre] AS Ruta_Tomada
   ```

5. Filtrado por Restricciones de Carga en Tiempo Real

   Si un camión supera X toneladas, ciertas rutas (`CONECTA_A`) quedan deshabilitadas para la consulta.

   ```cypher
   WITH 25 AS peso_camion, 'A1' AS almacen, 'P2' AS cliente
   MATCH (origen:Ubicacion {id: almacen}), (destino:Ubicacion {id: cliente})
   MATCH ruta = (origen)-[:CONECTA_A*]->(destino)

   WHERE ALL(calle IN relationships(ruta) WHERE calle.capacidad_max_ton >= peso_camion)
   RETURN peso_camion AS Toneladas_Camion,
          [n IN nodes(ruta) | n.nombre] AS Nodos_Recorridos,
          reduce(total = 0, r IN relationships(ruta) | total + r.distancia) AS Distancia_Total_Km
   ORDER BY Distancia_Total_Km ASC LIMIT 1
   ```


---

## 🚀 5. Ejecución del Proyecto

Para asegurar el rigor académico, el repositorio contiene:

* **Infraestructura:** Levantar el contenedor ejecutando `docker compose up -d`.
* **Entorno Python:** Instalar dependencias con `pip install -r requirements.txt`.
* **Carga de Datos:** Ejecutar el archivo de Python (`python scripts/cargar_datos.py`) o importar directamente el archivo `.cypher` ubicado en `scripts/dump.cypher`.
* **Dashboard:** Visualizar los resultados en la interfaz simple de Streamlit (`streamlit run app/dashboard.py`) o en el Neo4j Browser (`localhost:7474`).