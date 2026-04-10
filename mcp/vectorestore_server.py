import uuid  # Ajoute cet import en haut
from typing import List, Dict, Optional, Any
from fastmcp import FastMCP
from chromadb import PersistentClient, Collection
from chromadb.utils import embedding_functions

# --- Configuration du Serveur ---
mcp = FastMCP("ChromaDB-Manager")
embed_fn = embedding_functions.DefaultEmbeddingFunction()


class ChromaDBServer:
    def __init__(self, path: str = "./chroma_store", collection_name: str = "test"):
        self.client = PersistentClient(path=path)
        self.collection_name = collection_name
        self.collection: Optional[Collection] = None
        self._initialize()

    def _initialize(self) -> None:
        """Initialise la collection au démarrage."""
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=embed_fn
        )


# Instance globale pour le serveur
db = ChromaDBServer()

# --- Outils MCP ---


@mcp.tool()
def add_documents(
    documents: List[str],
    ids: Optional[List[str]] = None,
    metadatas: Optional[List[Dict[str, Any]]] = None
) -> str:
    """
    Ajoute des documents texte à la base vectorielle.
    - documents: Liste de textes à indexer.
    - ids: Optionnel, liste d'identifiants uniques.
    - metadatas: Optionnel, liste de dictionnaires d'attributs (ne pas envoyer de dict vides).
    """
    if ids is None:
        import uuid
        ids = [str(uuid.uuid4()) for _ in documents]

    # Nettoyage : Si metadatas est fourni mais contient des dict vides,
    # ou s'il n'est pas fourni, on passe None à ChromaDB.
    clean_metadatas = None
    if metadatas and any(m for m in metadatas):
        clean_metadatas = metadatas

    try:
        db.collection.add(
            documents=documents,
            ids=ids,
            metadatas=clean_metadatas
        )
        return f"{len(documents)} document(s) ajouté(s). IDs: {ids}"
    except Exception as e:
        return f"Erreur lors de l'insertion : {str(e)}"


@mcp.tool()
def query_semantic(query: str, n_results: int = 3, filter_metadata: Optional[Dict] = None) -> Dict:
    """
    Recherche des documents par similarité sémantique (RAG).
    - query: La question ou phrase de recherche.
    - n_results: Nombre de résultats les plus proches à retourner.
    - filter_metadata: Optionnel, filtre (ex: {"type": "article"}).
    """
    results = db.collection.query(
        query_texts=[query],
        n_results=n_results,
        where=filter_metadata,
        include=["documents", "metadatas", "distances"]
    )
    return {
        "documents": results.get("documents", [[]])[0],
        "metadatas": results.get("metadatas", [[]])[0],
        "distances": results.get("distances", [[]])[0]
    }


@mcp.tool()
def get_documents_by_ids(ids: List[str]) -> List[str]:
    """Récupère le contenu de documents spécifiques via leurs IDs."""
    results = db.collection.get(ids=ids, include=["documents"])
    return results.get("documents") or []


@mcp.tool()
def update_document(id: str, document: str) -> str:
    """Met à jour le contenu d'un document existant."""
    db.collection.update(ids=[id], documents=[document])
    return f"Document {id} mis à jour."


@mcp.tool()
def delete_documents(ids: List[str]) -> str:
    """Supprime un ou plusieurs documents par leurs IDs."""
    db.collection.delete(ids=ids)
    return f"Documents {ids} supprimés."


@mcp.tool()
def list_collections() -> List[str]:
    """Liste toutes les collections disponibles dans la base ChromaDB."""
    collections = db.client.list_collections()
    return [c.name for c in collections]


if __name__ == "__main__":
    mcp.run(transport="stdio")
