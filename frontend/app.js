/**
 * Chatbot Frontend Application
 */

const API_BASE = 'http://localhost:8000/api';

// DOM Elements
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const chatForm = document.getElementById('chatForm');
const sendBtn = document.getElementById('sendBtn');
const statusText = document.getElementById('statusText');
const typingIndicator = document.getElementById('typingIndicator');
const healthBtn = document.getElementById('healthBtn');
const clearBtn = document.getElementById('clearBtn');
const healthModal = document.getElementById('healthModal');
const closeHealthModal = document.getElementById('closeHealthModal');
const healthDetails = document.getElementById('healthDetails');

// State
let isLoading = false;
let messageCount = 0;

/**
 * Initialize the application
 */
function init() {
    console.log('Initializing chatbot application...');
    
    // Event listeners
    chatForm.addEventListener('submit', handleSendMessage);
    healthBtn.addEventListener('click', showHealth);
    closeHealthModal.addEventListener('click', closeHealth);
    clearBtn.addEventListener('click', clearAllData);
    
    // Check health on load
    checkHealth();
    
    // Auto-focus input
    messageInput.focus();
    
    console.log('Application initialized');
}

/**
 * Handle sending a message
 */
async function handleSendMessage(e) {
    e.preventDefault();
    
    const message = messageInput.value.trim();
    if (!message || isLoading) return;
    
    // Disable input
    isLoading = true;
    sendBtn.disabled = true;
    messageInput.disabled = true;
    typingIndicator.style.display = 'inline-block';
    updateStatus('Sending message...');
    
    // Add user message to chat
    addMessage('user', message);
    messageInput.value = '';
    
    try {
        // Send to backend
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                system_prompt: null
            })
        });
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            updateStatus(`Response generated (using ${data.num_context_docs} context docs)`);
            addMessage('assistant', data.message);
        } else {
            throw new Error(data.message || 'Unknown error');
        }
        
    } catch (error) {
        console.error('Error sending message:', error);
        updateStatus(`Error: ${error.message}`);
        addMessage('error', `Failed to get response: ${error.message}`);
    } finally {
        // Re-enable input
        isLoading = false;
        sendBtn.disabled = false;
        messageInput.disabled = false;
        typingIndicator.style.display = 'none';
        updateStatus('Ready');
        messageInput.focus();
    }
}

/**
 * Add a message to the chat
 */
function addMessage(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}-message`;
    
    // Add animation
    messageDiv.style.animation = 'slideIn 0.3s ease-out';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = content;
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    setTimeout(() => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }, 100);
    
    messageCount++;
}

/**
 * Update status text
 */
function updateStatus(text) {
    statusText.textContent = text;
}

/**
 * Check system health
 */
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        
        // Update health indicator
        const indicator = document.querySelector('.health-indicator');
        const allHealthy = data.status === 'healthy';
        indicator.className = `health-indicator ${allHealthy ? 'healthy' : 'degraded'}`;
        
        console.log('Health check:', data);
        return data;
    } catch (error) {
        console.error('Health check failed:', error);
        const indicator = document.querySelector('.health-indicator');
        indicator.className = 'health-indicator error';
        return null;
    }
}

/**
 * Show health modal
 */
async function showHealth() {
    const health = await checkHealth();
    
    if (!health) {
        healthDetails.innerHTML = '<p style="color: red;">Failed to get health status</p>';
    } else {
        const services = {
            'llm': 'LLM (Ollama)',
            'embeddings': 'Embeddings',
            'vector_store': 'Vector Store',
            'memory': 'Memory'
        };
        
        let html = '<div class="health-items">';
        for (const [key, label] of Object.entries(services)) {
            const status = health[key] ? '✅ Operational' : '❌ Failed';
            const color = health[key] ? '#4caf50' : '#f44336';
            html += `<div class="health-item" style="border-left: 4px solid ${color};">
                <strong>${label}</strong>: ${status}
            </div>`;
        }
        html += '</div>';
        
        healthDetails.innerHTML = html;
    }
    
    healthModal.style.display = 'block';
}

/**
 * Close health modal
 */
function closeHealth() {
    healthModal.style.display = 'none';
}

/**
 * Clear all data
 */
async function clearAllData() {
    if (!confirm('Are you sure you want to clear all chat history and data? This cannot be undone.')) {
        return;
    }
    
    updateStatus('Clearing data...');
    
    try {
        const response = await fetch(`${API_BASE}/clear`, {
            method: 'POST'
        });
        
        if (response.ok) {
            // Clear chat UI
            chatMessages.innerHTML = `
                <div class="message system-message">
                    <p>👋 Welcome! I'm your local chatbot running on Ollama. All conversations are stored locally. How can I help you today?</p>
                </div>
            `;
            messageCount = 0;
            updateStatus('All data cleared');
            console.log('Data cleared successfully');
        } else {
            throw new Error('Failed to clear data');
        }
    } catch (error) {
        console.error('Error clearing data:', error);
        updateStatus(`Error clearing data: ${error.message}`);
    }
}

// Close modal when clicking outside
window.addEventListener('click', (e) => {
    if (e.target === healthModal) {
        closeHealth();
    }
});

// Initialize on load
document.addEventListener('DOMContentLoaded', init);
