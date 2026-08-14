document.addEventListener('DOMContentLoaded', () => {
    const inputBox = document.getElementById('user-input');
    const outputBox = document.getElementById('output');

    // Auto-scroll output when new elements are added
    const observer = new MutationObserver(() => {
        outputBox.scrollTop = outputBox.scrollHeight;
    });
    
    observer.observe(outputBox, { childList: true });

    // Handle Enter key for input
    inputBox.addEventListener('keydown', (event) => {
        if (event.key === 'Enter') {
            const val = inputBox.value;
            inputBox.value = ''; // clear input
            
            // Pass the input value to the Python function exposed on window
            if (typeof window.process_ui_input === 'function') {
                window.process_ui_input(val);
            } else {
                console.error("Python function 'process_ui_input' is not yet ready or exposed.");
            }
        }
    });
});

// Animation Functions Exposed to Python/PyScript
window.movePlayerToNode = function(levelIndex) {
    // Ensure index is within 0-9
    const safeIndex = Math.max(0, Math.min(9, levelIndex));
    const targetNode = document.getElementById(`node-${safeIndex}`);
    const playerAvatar = document.getElementById('player-avatar');
    const track = document.getElementById('progression-track');

    if (targetNode && playerAvatar && track) {
        // Calculate position relative to the track
        const trackRect = track.getBoundingClientRect();
        const nodeRect = targetNode.getBoundingClientRect();
        
        const relativeLeft = nodeRect.left - trackRect.left;
        
        // Use CSS left transition
        playerAvatar.style.left = `${relativeLeft}px`;
    }
};

window.shakePlayer = function() {
    const playerAvatar = document.getElementById('player-avatar');
    if (playerAvatar) {
        playerAvatar.classList.remove('error-shake');
        // trigger reflow
        void playerAvatar.offsetWidth;
        playerAvatar.classList.add('error-shake');
        
        // Remove class after animation (0.4s)
        setTimeout(() => {
            playerAvatar.classList.remove('error-shake');
        }, 400);
    }
};
