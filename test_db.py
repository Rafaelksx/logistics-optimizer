from neo4j import GraphDatabase

# URI y credenciales configuradas en el docker-compose
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "admin123")

def test_connection():
    try:
        # Intentar conectar
        with GraphDatabase.driver(URI, auth=AUTH) as driver:
            driver.verify_connectivity()
            print("¡Conexión exitosa a Neo4j! El entorno está listo.")
    except Exception as e:
        print(f"Error de conexión: {e}")

if __name__ == "__main__":
    test_connection()