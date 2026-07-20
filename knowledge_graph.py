"""
Knowledge Graph Service
Manages relationships between documents, skills, and experiences
Enables intelligent connection discovery and career path visualization
"""

import json
import logging
from typing import List, Dict, Set, Any, Optional, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class Node:
    """Graph node representing entity (document, skill, organization)"""
    id: str
    type: str  # "Document", "Skill", "Organization", "Date"
    label: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Edge:
    """Graph edge representing relationship"""
    source_id: str
    target_id: str
    type: str  # "teaches", "uses", "demonstrates", "experiences"
    strength: float  # 0.0-1.0 confidence
    evidence: str  # Why this relationship exists
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class KnowledgeGraph:
    """
    Directed graph representing user's professional knowledge and connections
    
    Structure:
    - Nodes: Documents, Skills, Organizations, Dates
    - Edges: Relationships with type and strength
    
    Use cases:
    - "What skills does this certification teach?"
    - "Show my path from this skill to that job"
    - "What projects use this technology?"
    - "Career progression timeline"
    """
    
    def __init__(self):
        """Initialize empty graph"""
        self.nodes: Dict[str, Node] = {}
        self.edges: Dict[Tuple[str, str], Edge] = {}
        self.adjacency: Dict[str, List[Tuple[str, Edge]]] = defaultdict(list)
    
    # Node Operations
    
    def add_node(self, node: Node) -> None:
        """Add node to graph"""
        self.nodes[node.id] = node
        if node.id not in self.adjacency:
            self.adjacency[node.id] = []
    
    def add_nodes(self, nodes: List[Node]) -> None:
        """Add multiple nodes"""
        for node in nodes:
            self.add_node(node)
    
    def get_node(self, node_id: str) -> Optional[Node]:
        """Get node by ID"""
        return self.nodes.get(node_id)
    
    def remove_node(self, node_id: str) -> None:
        """Remove node and its edges"""
        if node_id in self.nodes:
            del self.nodes[node_id]
        
        # Remove edges
        edges_to_remove = [
            (s, t) for s, t in self.edges.keys()
            if s == node_id or t == node_id
        ]
        for s, t in edges_to_remove:
            del self.edges[(s, t)]
        
        # Clean adjacency
        if node_id in self.adjacency:
            del self.adjacency[node_id]
        
        for neighbors in self.adjacency.values():
            neighbors[:] = [(t, e) for t, e in neighbors if t != node_id]
    
    def find_nodes_by_type(self, node_type: str) -> List[Node]:
        """Find all nodes of a type"""
        return [node for node in self.nodes.values() if node.type == node_type]
    
    def find_nodes_by_attribute(self, attr_name: str, attr_value: Any) -> List[Node]:
        """Find nodes with specific attribute"""
        return [
            node for node in self.nodes.values()
            if node.attributes.get(attr_name) == attr_value
        ]
    
    # Edge Operations
    
    def add_edge(self, edge: Edge) -> None:
        """Add edge (relationship) to graph"""
        # Verify nodes exist
        if edge.source_id not in self.nodes or edge.target_id not in self.nodes:
            logger.warning(f"Cannot add edge: nodes not found")
            return
        
        key = (edge.source_id, edge.target_id)
        self.edges[key] = edge
        
        # Update adjacency list
        if edge.target_id not in [t for t, _ in self.adjacency[edge.source_id]]:
            self.adjacency[edge.source_id].append((edge.target_id, edge))
    
    def add_edges(self, edges: List[Edge]) -> None:
        """Add multiple edges"""
        for edge in edges:
            self.add_edge(edge)
    
    def get_edge(self, source_id: str, target_id: str) -> Optional[Edge]:
        """Get edge between nodes"""
        return self.edges.get((source_id, target_id))
    
    def remove_edge(self, source_id: str, target_id: str) -> None:
        """Remove edge"""
        key = (source_id, target_id)
        if key in self.edges:
            del self.edges[key]
        
        if source_id in self.adjacency:
            self.adjacency[source_id] = [
                (t, e) for t, e in self.adjacency[source_id]
                if t != target_id
            ]
    
    # Query Operations
    
    def get_neighbors(self, node_id: str) -> List[Tuple[Node, Edge]]:
        """Get adjacent nodes and edges"""
        neighbors = []
        for target_id, edge in self.adjacency.get(node_id, []):
            if target_id in self.nodes:
                neighbors.append((self.nodes[target_id], edge))
        return neighbors
    
    def get_incoming_edges(self, node_id: str) -> List[Tuple[Node, Edge]]:
        """Get edges pointing to this node"""
        incoming = []
        for source_id, edge in self.edges.items():
            if edge.target_id == node_id:
                if source_id in self.nodes:
                    incoming.append((self.nodes[source_id], edge))
        return incoming
    
    def get_outgoing_edges(self, node_id: str) -> List[Tuple[Node, Edge]]:
        """Get edges from this node"""
        return self.get_neighbors(node_id)
    
    def find_path(
        self,
        start_id: str,
        end_id: str,
        max_depth: int = 5
    ) -> Optional[List[Tuple[Node, Optional[Edge]]]]:
        """
        Find path between two nodes using BFS
        
        Returns:
            Path as list of (Node, Edge_to_this_node) tuples
        """
        if start_id not in self.nodes or end_id not in self.nodes:
            return None
        
        visited = set()
        queue = [(start_id, [], 0)]
        
        while queue:
            current_id, path, depth = queue.pop(0)
            
            if current_id in visited or depth > max_depth:
                continue
            
            visited.add(current_id)
            path = path + [(self.nodes[current_id], None if not path else self.edges.get((path[-1][0].id, current_id)))]
            
            if current_id == end_id:
                return path
            
            for neighbor_id, edge in self.adjacency.get(current_id, []):
                if neighbor_id not in visited:
                    queue.append((neighbor_id, path, depth + 1))
        
        return None
    
    def find_all_paths(
        self,
        start_id: str,
        end_id: str,
        max_depth: int = 4
    ) -> List[List[Node]]:
        """Find all paths between nodes (for exploring relationships)"""
        paths = []
        
        def dfs(current_id: str, target_id: str, visited: Set[str], path: List[Node], depth: int):
            if depth > max_depth:
                return
            
            if current_id == target_id:
                paths.append(path + [self.nodes[target_id]])
                return
            
            for neighbor_id, _ in self.adjacency.get(current_id, []):
                if neighbor_id not in visited:
                    new_visited = visited | {neighbor_id}
                    dfs(neighbor_id, target_id, new_visited, path + [self.nodes[current_id]], depth + 1)
        
        if start_id in self.nodes:
            dfs(start_id, end_id, {start_id}, [], 0)
        
        return paths
    
    # Analysis Operations
    
    def get_connected_component(self, node_id: str) -> Set[str]:
        """Get all nodes connected to given node"""
        if node_id not in self.nodes:
            return set()
        
        visited = set()
        stack = [node_id]
        
        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            
            # Add neighbors
            for neighbor_id, _ in self.adjacency.get(current, []):
                if neighbor_id not in visited:
                    stack.append(neighbor_id)
            
            # Add incoming
            for source_id, edge in self.edges.items():
                if edge.target_id == current and source_id not in visited:
                    stack.append(source_id)
        
        return visited
    
    def get_relationship_type_stats(self) -> Dict[str, int]:
        """Count edges by type"""
        stats = defaultdict(int)
        for edge in self.edges.values():
            stats[edge.type] += 1
        return dict(stats)
    
    def get_node_importance(self, node_id: str) -> float:
        """
        Calculate node importance using degree centrality
        
        Measures:
        - Incoming edges: How many things point to this
        - Outgoing edges: How many things it points to
        - Strength: Summed relationship strength
        """
        
        incoming = len([e for e in self.edges.values() if e.target_id == node_id])
        outgoing = len(self.adjacency.get(node_id, []))
        
        strength_sum = sum(
            e.strength for e in self.edges.values()
            if e.source_id == node_id or e.target_id == node_id
        )
        
        importance = (incoming + outgoing + strength_sum) / 3
        return importance
    
    def get_high_value_relationships(self, threshold: float = 0.7) -> List[Edge]:
        """Get strong relationships (high confidence)"""
        return [edge for edge in self.edges.values() if edge.strength >= threshold]
    
    def get_weak_relationships(self, threshold: float = 0.3) -> List[Edge]:
        """Get weak relationships (low confidence)"""
        return [edge for edge in self.edges.values() if edge.strength < threshold]
    
    # Visualization & Export
    
    def to_cypher_statements(self) -> List[str]:
        """Generate Neo4j Cypher statements for import"""
        statements = []
        
        # Create nodes
        for node in self.nodes.values():
            attrs = ", ".join([
                f"{k}: {json.dumps(v) if isinstance(v, str) else v}"
                for k, v in node.attributes.items()
            ])
            stmt = f"CREATE ({node.id}:{node.type} {{id: '{node.id}', label: '{node.label}'{', ' + attrs if attrs else ''}})"
            statements.append(stmt)
        
        # Create relationships
        for edge in self.edges.values():
            stmt = f"MATCH ({edge.source_id}), ({edge.target_id}) CREATE ({edge.source_id})-[:{edge.type} {{strength: {edge.strength}, evidence: '{edge.evidence}'}}]->({edge.target_id})"
            statements.append(stmt)
        
        return statements
    
    def to_json(self) -> Dict[str, Any]:
        """Export graph as JSON"""
        return {
            "nodes": [node.to_dict() for node in self.nodes.values()],
            "edges": [edge.to_dict() for edge in self.edges.values()],
            "stats": {
                "node_count": len(self.nodes),
                "edge_count": len(self.edges),
                "relationship_types": self.get_relationship_type_stats()
            }
        }
    
    def to_d3_format(self) -> Dict[str, Any]:
        """Export graph in D3.js format for visualization"""
        return {
            "nodes": [
                {
                    "id": node.id,
                    "label": node.label,
                    "type": node.type,
                    "importance": self.get_node_importance(node.id)
                }
                for node in self.nodes.values()
            ],
            "links": [
                {
                    "source": edge.source_id,
                    "target": edge.target_id,
                    "type": edge.type,
                    "strength": edge.strength,
                    "label": edge.type
                }
                for edge in self.edges.values()
            ]
        }


# Example usage
if __name__ == "__main__":
    # Create graph
    graph = KnowledgeGraph()
    
    # Add nodes
    nodes = [
        Node(id="cert_1", type="Document", label="Python Certification"),
        Node(id="skill_python", type="Skill", label="Python"),
        Node(id="project_1", type="Document", label="ML Project"),
        Node(id="skill_ml", type="Skill", label="Machine Learning"),
        Node(id="internship_1", type="Document", label="ML Internship"),
    ]
    graph.add_nodes(nodes)
    
    # Add edges
    edges = [
        Edge(
            source_id="cert_1",
            target_id="skill_python",
            type="teaches",
            strength=0.95,
            evidence="Certificate explicitly covers Python"
        ),
        Edge(
            source_id="skill_python",
            target_id="project_1",
            type="uses",
            strength=0.88,
            evidence="Project written in Python"
        ),
        Edge(
            source_id="project_1",
            target_id="skill_ml",
            type="demonstrates",
            strength=0.80,
            evidence="Project applies ML techniques"
        ),
        Edge(
            source_id="internship_1",
            target_id="skill_ml",
            type="develops",
            strength=0.92,
            evidence="Internship focused on ML"
        ),
    ]
    graph.add_edges(edges)
    
    # Query
    print("Graph created with:")
    print(f"- {len(graph.nodes)} nodes")
    print(f"- {len(graph.edges)} edges")
    print(f"- Relationship types: {graph.get_relationship_type_stats()}")
    
    # Find path
    path = graph.find_path("cert_1", "internship_1")
    if path:
        print(f"\nPath from certification to internship:")
        for node, edge in path:
            print(f"  -> {node.label}")
    
    # Export
    print("\nGraph JSON:")
    print(json.dumps(graph.to_json(), indent=2))
