import networkx as nx
import json
import os
from typing import Dict, Any, List

class MemoryGraph:
    def __init__(self, storage_path: str = "./data/memory_graph.json"):
        self.path = storage_path
        self.graph = nx.MultiDiGraph()
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self._load()

    # def add_fact_node(self, fact_id: str, metadata: Dict[str, Any]):
    #     """Adds or updates a fact node in the graph"""
    #     self.graph.add_node(fact_id, type="fact", **metadata)
    #     self._save()

    def add_fact_node(self, fact_id: str, metadata: Dict[str, Any]):
        """Adds or updates a fact node in the graph"""
        # Create a copy of metadata to avoid modifying the original dict
        node_attrs = metadata.copy()
    
        # Ensure 'type' is set to 'fact' only if not already specified, 
        # or override it safely:
        node_attrs["node_class"] = "fact" # Use a different key for the graph category
    
        self.graph.add_node(fact_id, **node_attrs)
        self._save()

    def link_nodes(self, source_id: str, target_id: str, relation: str):
        """Creates a directional edge between nodes (e.g., Fact -> derived_from -> Conversation)"""
        self.graph.add_edge(source_id, target_id, relation=relation)
        self._save()

    def get_related_nodes(self, node_id: str) -> List[str]:
        if not self.graph.has_node(node_id):
            return []
        return list(self.graph.neighbors(node_id))

    def _save(self):
        """Persists the graph as a node-link JSON for the React UI"""
        try:
            data = nx.node_link_data(self.graph)
            with open(self.path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving graph: {e}")

    def _load(self):
        """Loads graph from disk if it exists"""
        if os.path.exists(self.path):
            try:
                with open(self.path, 'r') as f:
                    data = json.load(f)
                    self.graph = nx.node_link_graph(data)
            except Exception as e:
                print(f"Error loading graph: {e}")
                self.graph = nx.MultiDiGraph()