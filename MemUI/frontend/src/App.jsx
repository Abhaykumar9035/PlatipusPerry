import { useState, useEffect, useRef, useCallback } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import './App.css';

function App() {
  const [graphData, setGraphData] = useState({ nodes: [], links: [] });
  const [selectedNode, setSelectedNode] = useState(null);
  const [loading, setLoading] = useState(true);
  const fgRef = useRef();

  // Fetch graph data from the FastAPI backend
  const fetchGraph = async () => {
    try {
      // FIX 1: Added /api prefix to match the FastAPI router configuration
      const response = await fetch('http://localhost:8000/api/memory/graph');
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      
      // Update graph data
      setGraphData({
        nodes: data.nodes || [],
        links: data.links || []
      });
      
      setLoading(false);

      // FIX 2: Auto-zoom to fit the graph on first load so user doesn't see a blank screen
      if (fgRef.current && data.nodes?.length > 0) {
        // Short timeout ensures the engine has started positioning nodes before zooming
        setTimeout(() => {
          fgRef.current.zoomToFit(400, 50);
        }, 500);
      }
    } catch (error) {
      console.error("Error fetching memory graph:", error);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGraph();
    // Refresh graph every 10 seconds to see live updates from background processing
    const interval = setInterval(fetchGraph, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleNodeClick = useCallback(node => {
    setSelectedNode(node);
    
    // Auto-center camera on the clicked node
    if (fgRef.current) {
      fgRef.current.centerAt(node.x, node.y, 1000);
      fgRef.current.zoom(4, 1000);
    }
  }, []);

  // Determine node color based on its type or node_class
  const getNodeColor = (node) => {
    // FIX 3: Check both 'type' and 'node_class' (compatibility with the Python backend fix)
    const type = node.type || node.node_class;
    if (type === 'fact') return '#ff5722'; // Orange for extracted facts
    if (type === 'conversation') return '#03a9f4'; // Blue for raw conversation logs
    return '#9e9e9e'; // Gray for unknown
  };

  return (
    <div className="app-container">
      <div className="sidebar">
        <h2>🧠 Cognitive Memory</h2>
        
        {/* FIX 4: Visual Stat Badges for better UX */}
        <div className="stats">
          <span className="badge conversation">Nodes: {graphData.nodes.length}</span>
          <span className="badge fact">Links: {graphData.links.length}</span>
        </div>
        
        <hr />
        
        {selectedNode ? (
          <div className="node-details">
            <h3>Memory Node</h3>
            <p><strong>ID:</strong> <small>{selectedNode.id}</small></p>
            
            {/* Displaying type with fallback for compatibility */}
            <p><strong>Type:</strong> 
              <span className={`badge ${selectedNode.type || selectedNode.node_class}`}>
                {selectedNode.type || selectedNode.node_class}
              </span>
            </p>
            
            {selectedNode.content && (
              <div className="content-box">
                <strong>Extracted Content:</strong>
                <p>{selectedNode.content}</p>
              </div>
            )}

            {selectedNode.confidence && (
              <p><strong>Confidence:</strong> {(selectedNode.confidence * 100).toFixed(0)}%</p>
            )}
          </div>
        ) : (
          <p className="hint">Select a node in the graph to inspect the extracted knowledge.</p>
        )}
      </div>

      <div className="graph-container">
        {loading ? (
          <div className="loading">Connecting to Neural Engine...</div>
        ) : (
          <ForceGraph2D
            ref={fgRef}
            graphData={graphData}
            // FIX 5: Dynamic Labeling
            nodeLabel={node => `${node.type || node.node_class}: ${node.content || node.id}`}
            nodeColor={getNodeColor}
            nodeRelSize={8} // Larger nodes for easier clicking
            linkWidth={1.5}
            linkColor={() => '#444'} // Better contrast against dark background
            
            // FIX 6: Directional Arrows to show flow (e.g. Fact derived from Conversation)
            linkDirectionalArrowLength={3.5}
            linkDirectionalArrowRelPos={1}
            
            // Visual particles to indicate "active" connections
            linkDirectionalParticles={2}
            linkDirectionalParticleSpeed={0.005}
            
            onNodeClick={handleNodeClick}
            backgroundColor="#1e1e1e"
          />
        )}
      </div>
    </div>
  );
}

export default App;