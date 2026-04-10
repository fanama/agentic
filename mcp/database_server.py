import sqlite3
from typing import List, Any, Dict
from fastmcp import FastMCP

# Initialisation du serveur MCP
mcp = FastMCP("SQLite-Manager")

DB_PATH = "data.db"


def execute_query(query: str, params: tuple = (), commit: bool = False) -> List[Dict[str, Any]]:
    """Fonction utilitaire pour interagir avec la base de données."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query, params)
        if commit:
            conn.commit()
            return [{"status": "success", "rows_affected": cursor.rowcount}]
        return [dict(row) for row in cursor.fetchall()]


@mcp.tool()
def create_table(table_name: str, columns_definition: str) -> str:
    """
    Crée une nouvelle table.
    Exemple: columns_definition="id INTEGER PRIMARY KEY, name TEXT, age INTEGER"
    """
    query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_definition})"
    execute_query(query, commit=True)
    return f"Table '{table_name}' créée ou déjà existante."


@mcp.tool()
def insert_row(table_name: str, data: Dict[str, Any]) -> str:
    """
    Insère une ligne dans une table. 
    Exemple: data={"name": "Alice", "age": 30}
    """
    columns = ', '.join(data.keys())
    placeholders = ', '.join(['?' for _ in data])
    query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    execute_query(query, tuple(data.values()), commit=True)
    return "Données insérées avec succès."


@mcp.tool()
def list_tables() -> List[str]:
    """Liste toutes les tables de la base de données."""
    query = "SELECT name FROM sqlite_master WHERE type='table';"
    rows = execute_query(query)
    return [row["name"] for row in rows]


@mcp.tool()
def query_db(sql_query: str) -> List[Dict[str, Any]]:
    """Exécute une requête SQL SELECT personnalisée et retourne les résultats."""
    return execute_query(sql_query)


@mcp.tool()
def get_table_schema(table_name: str) -> List[Dict[str, Any]]:
    """Retourne la structure (colonnes, types) d'une table spécifique."""
    return execute_query(f"PRAGMA table_info({table_name})")


if __name__ == "__main__":
    # Initialisation optionnelle d'une table par défaut si besoin
    mcp.run(transport="stdio")
