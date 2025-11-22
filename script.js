const generateBtn = document.getElementById('generateBtn');
const copyBtn = document.getElementById('copyBtn');
const keyText = document.getElementById('keyText');

let currentKey = null;

generateBtn.addEventListener('click', async () => {
    const key = generateKey();
    currentKey = key;
    
    keyText.textContent = key;
    keyText.style.color = '#00ff41';
    
    copyBtn.disabled = false;
    
    await saveKeyToBackend(key);
});

copyBtn.addEventListener('click', () => {
    if (currentKey) {
        navigator.clipboard.writeText(currentKey).then(() => {
            const originalText = copyBtn.innerHTML;
            copyBtn.innerHTML = '<span>✅ Copied!</span>';
            
            setTimeout(() => {
                copyBtn.innerHTML = originalText;
            }, 2000);
        }).catch(err => {
            console.error('Failed to copy:', err);
            alert('Failed to copy key to clipboard');
        });
    }
});

function generateKey() {
    const randomPart = generateRandomString(4);
    return `XENO-ONTOP-${randomPart}-FREE`;
}

function generateRandomString(length) {
    const characters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
    let result = '';
    for (let i = 0; i < length; i++) {
        result += characters.charAt(Math.floor(Math.random() * characters.length));
    }
    return result;
}

async function saveKeyToBackend(key) {
    try {
        const response = await fetch('/saveKey', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ key: key })
        });
        
        const data = await response.json();
        
        if (data.success) {
            console.log('Key saved:', data);
        } else {
            keyText.textContent = data.error || 'Error saving key. Please try again.';
            keyText.style.color = '#ff4141';
        }
    } catch (error) {
        console.error('Error saving key:', error);
        keyText.textContent = 'Error saving key. Please try again.';
        keyText.style.color = '#ff4141';
    }
}
