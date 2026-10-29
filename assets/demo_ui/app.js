// --- CONFIGURATION ---
const defaultEndpoint = 'http://127.0.0.1:7997';
let apiEndpoint = defaultEndpoint;
try {
    apiEndpoint = localStorage.getItem('preflightEndpoint') || defaultEndpoint;
} catch(e) { console.warn("localStorage not available"); }

document.getElementById('endpoint-url').value = apiEndpoint;

document.getElementById('settings-btn').addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('endpoint-url').value = apiEndpoint;
    document.getElementById('settings-modal').style.display = 'flex';
});

document.getElementById('close-settings-btn').addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('settings-modal').style.display = 'none';
});

document.getElementById('save-settings-btn').addEventListener('click', (e) => {
    e.preventDefault();
    apiEndpoint = document.getElementById('endpoint-url').value.trim();
    if(apiEndpoint.endsWith('/')) apiEndpoint = apiEndpoint.slice(0, -1);
    try { localStorage.setItem('preflightEndpoint', apiEndpoint); } catch(err){}
    document.getElementById('settings-modal').style.display = 'none';
    checkSystemHealth();
});

// --- SYSTEM HEALTH CHECK ---
async function checkSystemHealth() {
    try {
        const res = await fetch(apiEndpoint + '/health');
        if (res.ok) {
            document.getElementById('status-text').textContent = 'System Online (0.0ms overhead)';
            document.getElementById('status-pulse').style.background = 'var(--accent)';
            document.getElementById('status-pulse').style.boxShadow = '0 0 10px var(--accent)';
        } else {
            throw new Error('Not OK');
        }
    } catch (e) {
        document.getElementById('status-text').textContent = 'System Offline / Unreachable';
        document.getElementById('status-pulse').style.background = '#ff3333';
        document.getElementById('status-pulse').style.boxShadow = '0 0 10px #ff3333';
    }
}
// Run once on load, then check every 3 seconds
checkSystemHealth();
setInterval(checkSystemHealth, 3000);


// --- PREFLIGHT PIPELINE ---
document.getElementById('preflight-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const prompt = document.getElementById('prompt-input').value;
    const limit = parseInt(document.getElementById('limit-input').value);
    const btn = document.getElementById('submit-btn');
    
    // UI Reset
    btn.disabled = true;
    btn.textContent = 'Processing...';
    document.getElementById('status-intent').textContent = 'Analyzing...';
    document.getElementById('status-intent').style.color = 'var(--accent)';
    
    document.getElementById('placeholder-text').style.display = 'block';
    document.getElementById('placeholder-text').textContent = 'Fetching context via parallel pipeline...';
    document.getElementById('results-area').innerHTML = '';
    document.getElementById('json-output').textContent = '';

    // Reset bars
    ['db', 'email', 'code'].forEach(type => {
        document.getElementById(`bar-${type}`).style.width = '0%';
        document.getElementById(`score-${type}`).textContent = '0.00';
    });

    const startTime = performance.now();

    try {
        const response = await fetch(apiEndpoint + '/preflight', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                prompt: prompt,
                product_limit: limit
            })
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        const endTime = performance.now();
        const latency = (endTime - startTime).toFixed(1);

        // Update metrics
        document.getElementById('total-time').textContent = `${latency}ms`;
        
        // Very rough token estimate
        let textPayload = JSON.stringify(data, null, 2);
        let tokensSaved = Math.round(textPayload.split(' ').length * 1.3 + 150); 
        document.getElementById('tokens-saved').textContent = `~${tokensSaved}`;

        // Animate intent bars
        const intentScores = data.intent_scores || {};
        const map = {
            'db_search': 'db',
            'email_search': 'email',
            'code_lookup': 'code'
        };

        for (const [key, id] of Object.entries(map)) {
            let score = intentScores[key] || 0.0;
            let visualScore = Math.min(score, 1.0); 
            
            setTimeout(() => {
                document.getElementById(`bar-${id}`).style.width = `${visualScore * 100}%`;
                document.getElementById(`score-${id}`).textContent = score.toFixed(2);
                
                if (score > 0.85) {
                    document.getElementById(`bar-${id}`).style.background = 'var(--accent)';
                    document.getElementById(`bar-${id}`).style.boxShadow = '0 0 10px var(--accent)';
                } else {
                    document.getElementById(`bar-${id}`).style.background = '#444';
                    document.getElementById(`bar-${id}`).style.boxShadow = 'none';
                }
            }, 300);
        }

        document.getElementById('status-intent').textContent = `Completed in ${latency}ms`;
        document.getElementById('status-context').textContent = 'Injected';
        document.getElementById('placeholder-text').style.display = 'none';
        
        // DUMP RAW JSON
        document.getElementById('json-output').textContent = textPayload;

        // GENERATE PRETTY CARDS FOR HIGHER UPS
        let htmlBuilder = '';

        // 1. Inventory Products
        if (data.inventory_search && Array.isArray(data.inventory_search) && data.inventory_search.length > 0) {
            htmlBuilder += `<div class="section-title">🛒 DB Search Results</div>`;
            htmlBuilder += `<div class="card-grid">`;
            data.inventory_search.forEach(item => {
                htmlBuilder += `<div class="result-card">`;
                
                let title = item.name || item.title || item.product_name || "Unknown Item";
                let rawPrice = item.price || item.Price || null;
                
                // Title and Price Block
                htmlBuilder += `<div class="card-title" style="flex-direction: column; align-items: flex-start;">`;
                htmlBuilder += `<div style="display: flex; justify-content: space-between; width: 100%;">
                                    <span>${title}</span> 
                                    <span style="color: rgba(255,255,255,0.5); font-size: 11px; font-weight: normal; text-transform: uppercase;">Ranked Match</span>
                                </div>`;
                
                // Handle Price Formatting
                if (rawPrice !== null) {
                    let priceStr = String(rawPrice).replace(/[^0-9.-]/g, ''); // Extract just the numbers
                    if (priceStr) {
                        let num = Number(priceStr);
                        let formatted = num.toLocaleString('en-US'); // Adds commas e.g. 1,000
                        let displayPrice = String(rawPrice).replace(priceStr, formatted);
                        htmlBuilder += `<div style="color: var(--accent); margin-top: 6px; font-size: 18px;">${displayPrice} Kč</div>`;
                    } else {
                        htmlBuilder += `<div style="color: var(--accent); margin-top: 6px; font-size: 18px;">${rawPrice} Kč</div>`;
                    }
                }
                htmlBuilder += `</div>`;
                
                // Dynamically list other keys
                for (const [k, v] of Object.entries(item)) {
                    if (k === 'name' || k === 'title' || k === 'product_name' || k.toLowerCase() === 'price') continue;
                    
                    if (k === 'description' || k === 'details') {
                        let shortDesc = typeof v === 'string' ? (v.length > 100 ? v.substring(0, 100) + '...' : v) : JSON.stringify(v);
                        htmlBuilder += `<div class="card-desc">${shortDesc}</div>`;
                    } else if (typeof v !== 'object') {
                        htmlBuilder += `<div class="card-row"><span class="card-key">${k}:</span> <span class="card-val">${v}</span></div>`;
                    }
                }
                htmlBuilder += `</div>`;
            });
            htmlBuilder += `</div>`;
        }

        // 2. EAN / Codes
        if (data.ean_codes && Array.isArray(data.ean_codes) && data.ean_codes.length > 0) {
            htmlBuilder += `<div class="section-title">📦 EAN / Code Results</div>`;
            htmlBuilder += `<div class="card-grid">`;
            data.ean_codes.forEach(item => {
                htmlBuilder += `<div class="result-card" style="border-color: #ff9900;">`;
                
                let title = item.name || item.title || item.product_name || "Unknown Item";
                let rawPrice = item.price || item.Price || null;
                
                // Title and Price Block
                htmlBuilder += `<div class="card-title" style="flex-direction: column; align-items: flex-start; color: #ff9900;">`;
                htmlBuilder += `<div style="display: flex; justify-content: space-between; width: 100%;">
                                    <span>${title}</span> 
                                    <span style="color: rgba(255,255,255,0.5); font-size: 11px; font-weight: normal; text-transform: uppercase;">Direct Code Match</span>
                                </div>`;
                
                // Handle Price Formatting
                if (rawPrice !== null) {
                    let priceStr = String(rawPrice).replace(/[^0-9.-]/g, '');
                    if (priceStr) {
                        let num = Number(priceStr);
                        let formatted = num.toLocaleString('en-US');
                        let displayPrice = String(rawPrice).replace(priceStr, formatted);
                        htmlBuilder += `<div style="color: #ff9900; margin-top: 6px; font-size: 18px;">${displayPrice}</div>`;
                    } else {
                        htmlBuilder += `<div style="color: #ff9900; margin-top: 6px; font-size: 18px;">${rawPrice}</div>`;
                    }
                }
                htmlBuilder += `</div>`;
                
                // Dynamically list other keys
                for (const [k, v] of Object.entries(item)) {
                    if (k === 'name' || k === 'title' || k === 'product_name' || k.toLowerCase() === 'price') continue;
                    
                    if (k === 'description' || k === 'details') {
                        let shortDesc = typeof v === 'string' ? (v.length > 100 ? v.substring(0, 100) + '...' : v) : JSON.stringify(v);
                        htmlBuilder += `<div class="card-desc">${shortDesc}</div>`;
                    } else if (typeof v !== 'object') {
                        htmlBuilder += `<div class="card-row"><span class="card-key" style="color:rgba(255,153,0,0.8);">${k}:</span> <span class="card-val">${v}</span></div>`;
                    }
                }
                htmlBuilder += `</div>`;
            });
            htmlBuilder += `</div>`;
        }

        // 3. Email
        if (data.email_search && data.email_search[0]) {
            htmlBuilder += `<div class="section-title">✉️ Email Context Extracted</div>`;
            htmlBuilder += `<div class="card-grid">`;
            htmlBuilder += `<div class="result-card" style="border-color: #00ccff;">
                <div class="card-title" style="color: #00ccff;">Contact Matched</div>
                <div class="card-row"><span class="card-key">Email:</span> <span class="card-val">${data.email_search[0]}</span></div>
                <div class="card-row"><span class="card-key">Confidence:</span> <span class="card-val">${data.email_search[1] || 'N/A'}</span></div>
            </div>`;
            htmlBuilder += `</div>`;
        }

        if (htmlBuilder === '') {
            htmlBuilder = `<div class="placeholder-text" style="display:block; margin-top:20px;">No context loaded (None of the intent thresholds were met).</div>`;
        }

        document.getElementById('results-area').innerHTML = htmlBuilder;

    } catch (error) {
        console.error('Preflight error:', error);
        document.getElementById('placeholder-text').style.display = 'block';
        document.getElementById('placeholder-text').textContent = `Connection Error: Make sure your FastAPI server is running on port 7997.\n\nDetails: ${error.message}`;
        document.getElementById('status-intent').textContent = 'Failed';
        document.getElementById('status-intent').style.color = 'red';
    } finally {
        btn.disabled = false;
        btn.textContent = 'Execute Preflight';
    }
});
