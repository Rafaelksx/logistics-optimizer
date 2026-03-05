// 1. Limpiar la base de datos (Opcional, para evitar duplicados)
MATCH (n) DETACH DELETE n;

// 2. Creación de Nodos (Almacenes, Intersecciones y Clientes)
CREATE (a1:Ubicacion:Almacen {id: 'A1', nombre: 'Almacén Principal Unare'})
CREATE (i1:Ubicacion:Interseccion {id: 'I1', nombre: 'Redoma La Piña'})
CREATE (i2:Ubicacion:Interseccion {id: 'I2', nombre: 'Cruce Alta Vista'})
CREATE (i3:Ubicacion:Interseccion {id: 'I3', nombre: 'Cruce Vía Colombia'})
CREATE (p1:Ubicacion:PuntoEntrega {id: 'P1', nombre: 'Cliente Los Olivos'})
CREATE (p2:Ubicacion:PuntoEntrega {id: 'P2', nombre: 'Cliente Castillito'})
CREATE (p3:Ubicacion:PuntoEntrega {id: 'P3', nombre: 'Cliente San Félix (Centro)'});

// 3. Creación de Relaciones (Rutas con sus propiedades de peso)
MATCH (a1:Ubicacion {id: 'A1'}), (i1:Ubicacion {id: 'I1'}) MERGE (a1)-[r1:CONECTA_A]->(i1) SET r1.distancia = 5.2, r1.tiempo_estimado = 10, r1.estado_trafico = 0.3, r1.capacidad_max_ton = 30;
MATCH (i1:Ubicacion {id: 'I1'}), (i2:Ubicacion {id: 'I2'}) MERGE (i1)-[r2:CONECTA_A]->(i2) SET r2.distancia = 3.1, r2.tiempo_estimado = 8, r2.estado_trafico = 0.6, r2.capacidad_max_ton = 20;
MATCH (i2:Ubicacion {id: 'I2'}), (p1:Ubicacion {id: 'P1'}) MERGE (i2)-[r3:CONECTA_A]->(p1) SET r3.distancia = 2.0, r3.tiempo_estimado = 5, r3.estado_trafico = 0.2, r3.capacidad_max_ton = 10;
MATCH (i1:Ubicacion {id: 'I1'}), (i3:Ubicacion {id: 'I3'}) MERGE (i1)-[r4:CONECTA_A]->(i3) SET r4.distancia = 4.5, r4.tiempo_estimado = 12, r4.estado_trafico = 0.4, r4.capacidad_max_ton = 30;
MATCH (i3:Ubicacion {id: 'I3'}), (p2:Ubicacion {id: 'P2'}) MERGE (i3)-[r5:CONECTA_A]->(p2) SET r5.distancia = 2.5, r5.tiempo_estimado = 7, r5.estado_trafico = 0.5, r5.capacidad_max_ton = 15;
MATCH (p2:Ubicacion {id: 'P2'}), (p3:Ubicacion {id: 'P3'}) MERGE (p2)-[r6:CONECTA_A]->(p3) SET r6.distancia = 12.0, r6.tiempo_estimado = 25, r6.estado_trafico = 0.8, r6.capacidad_max_ton = 30;
MATCH (i2:Ubicacion {id: 'I2'}), (p2:Ubicacion {id: 'P2'}) MERGE (i2)-[r7:CONECTA_A]->(p2) SET r7.distancia = 4.0, r7.tiempo_estimado = 9, r7.estado_trafico = 0.5, r7.capacidad_max_ton = 8;
MATCH (a1:Ubicacion {id: 'A1'}), (i3:Ubicacion {id: 'I3'}) MERGE (a1)-[r8:CONECTA_A]->(i3) SET r8.distancia = 8.0, r8.tiempo_estimado = 15, r8.estado_trafico = 0.1, r8.capacidad_max_ton = 40;