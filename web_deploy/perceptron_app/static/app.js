let currentPrediction = null;

document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadHistory();
    loadSavedEvaluations();

    const predictBtn = document.getElementById('predict-btn');
    predictBtn.addEventListener('click', handlePrediction);
    
    const saveBtn = document.getElementById('save-btn');
    saveBtn.addEventListener('click', handleSaveEvaluation);
});

async function loadStats() {
    try {
        const response = await fetch('api/stats');
        const data = await response.json();

        if (data.error) {
            console.error(data.error);
            return;
        }

        // Fill stats
        document.getElementById('s-train').innerText = data.stats.train_size;
        document.getElementById('s-test').innerText = data.stats.test_size;
        document.getElementById('s-vocab').innerText = data.stats.vocab_size;
        document.getElementById('s-acc').innerText = data.stats.accuracy.toFixed(1) + ' %';

        // Draw Chart
        drawChart(data.history);

        // Fill top words
        fillList('list-pos', data.top_positive, 'pos');
        fillList('list-neg', data.top_negative, 'neg');

    } catch (e) {
        console.error("Failed to load stats:", e);
    }
}

function drawChart(historyData) {
    const ctx = document.getElementById('historyChart').getContext('2d');
    const labels = historyData.map((_, i) => `Epocha ${i + 1}`);

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Počet chyb perceptronu',
                data: historyData,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.2)',
                borderWidth: 3,
                tension: 0.3,
                fill: true,
                pointBackgroundColor: '#fff',
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    ticks: { color: '#94a3b8' }
                },
                x: {
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    ticks: { color: '#94a3b8' }
                }
            },
            plugins: {
                legend: { labels: { color: '#f8fafc' } }
            }
        }
    });
}

function fillList(elementId, items, type) {
    const ul = document.getElementById(elementId);
    ul.innerHTML = '';
    items.forEach(item => {
        const li = document.createElement('li');
        li.innerHTML = `<span>${item.word}</span> <span class="w-weight" style="color: var(--${type}-color)">${item.weight > 0 ? '+' : ''}${item.weight}</span>`;
        ul.appendChild(li);
    });
}

async function handlePrediction() {
    const textInput = document.getElementById('predict-input').value;
    if (!textInput.trim()) return;

    const btn = document.getElementById('predict-btn');
    btn.innerText = 'Vyhodnocuji...';
    btn.disabled = true;
    
    // Vyčistit předchozí komentář a uložená data
    document.getElementById('save-comment').value = '';
    currentPrediction = null;

    try {
        const response = await fetch('api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: textInput })
        });
        
        const data = await response.json();
        
        if (data.error) {
            alert(data.error);
            return;
        }

        // Uložit do globální proměnné pro případné ruční uložení anotace
        currentPrediction = data;

        // Zobrazit výsledek
        const resBox = document.getElementById('predict-result');
        resBox.classList.remove('hidden');

        const sentEl = document.getElementById('r-sentiment');
        sentEl.innerText = data.sentiment;
        sentEl.className = `sentiment-${data.sentiment.toLowerCase()}`;

        document.getElementById('r-score').innerText = data.raw_score;
        document.getElementById('r-theta').innerText = data.threshold;

        // Vykreslit příspěvky slov
        const contribBox = document.getElementById('r-contributions');
        contribBox.innerHTML = '';
        
        if (data.contributions.length === 0) {
            contribBox.innerHTML = '<span class="tag">Žádné slovo z této věty se ve slovníku nenašlo.</span>';
        } else {
            data.contributions.forEach(c => {
                const span = document.createElement('span');
                span.className = `tag ${c.weight > 0 ? 'pos' : (c.weight < 0 ? 'neg' : '')}`;
                span.innerText = `${c.word} (${c.weight > 0 ? '+' : ''}${c.weight})`;
                contribBox.appendChild(span);
            });
        }

        // Znovu načíst historii
        loadHistory();

    } catch (e) {
        console.error(e);
    } finally {
        btn.innerText = 'Vyhodnotit sentiment';
        btn.disabled = false;
    }
}

async function handleSaveEvaluation() {
    if (!currentPrediction) {
        alert("Nemáte co uložit, nejprve vyhodnoťte větu.");
        return;
    }
    
    const comment = document.getElementById('save-comment').value.trim();
    if (!comment) {
        alert("Prosím zadejte alespoň krátký komentář, proč si toto hodnocení ukládáte.");
        return;
    }
    
    const payload = {
        ...currentPrediction,
        user_comment: comment,
        date: new Date().toISOString()
    };
    
    const btn = document.getElementById('save-btn');
    btn.innerText = 'Ukládám...';
    btn.disabled = true;
    
    try {
        const response = await fetch('api/save', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        const resData = await response.json();
        if (resData.success) {
            document.getElementById('save-comment').value = '';
            alert("Hodnocení s komentářem bylo úspěšně uloženo do deníku.");
            loadSavedEvaluations();
        } else {
            alert(resData.error || "Chyba při ukládání.");
        }
    } catch(e) {
        console.error(e);
        alert("Nepodařilo se připojit k serveru.");
    } finally {
        btn.innerText = 'Uložit do anotačního deníku';
        btn.disabled = false;
    }
}

async function loadHistory() {
    try {
        const response = await fetch('api/history');
        const history = await response.json();

        const ul = document.getElementById('history-list');
        ul.innerHTML = '';
        
        if (history.length === 0) {
            ul.innerHTML = '<li>Zatím nebylo nic vyhledáno.</li>';
            return;
        }

        history.forEach(item => {
            const li = document.createElement('li');
            li.innerHTML = `
                <div class="h-sent sentiment-${item.sentiment.toLowerCase()}">${item.sentiment} (${item.raw_score})</div>
                <div class="h-text">"${item.text.length > 50 ? item.text.substring(0, 50) + '...' : item.text}"</div>
            `;
            ul.appendChild(li);
        });
    } catch (e) {
        console.error(e);
    }
}

async function loadSavedEvaluations() {
    try {
        const response = await fetch('api/saved');
        const savedData = await response.json();
        
        const container = document.getElementById('saved-evaluations-list');
        container.innerHTML = '';
        
        if (savedData.length === 0) {
            container.innerHTML = '<p class="desc">Deník je prázdný. Uložte si první vyhodnocení z formuláře výše.</p>';
            return;
        }
        
        savedData.forEach(item => {
            const card = document.createElement('div');
            card.className = 'saved-card';
            
            const dateStr = new Date(item.date).toLocaleString('cs-CZ');
            const sentClass = `sentiment-${item.sentiment.toLowerCase()}`;
            
            // Sestavení stringu nalezených slov
            let wordsHtml = item.contributions.map(c => 
                `<span class="tag ${c.weight > 0 ? 'pos' : (c.weight < 0 ? 'neg' : '')}">${c.word} (${c.weight > 0 ? '+' : ''}${c.weight})</span>`
            ).join(' ');
            
            if(!wordsHtml) wordsHtml = '<em>Žádná známá slova</em>';
            
            card.innerHTML = `
                <div class="s-text">"${item.text}"</div>
                
                <div class="s-details">
                    <div>
                        <strong>Verdikt:</strong> 
                        <span class="${sentClass} font-bold">${item.sentiment}</span> 
                        (Skóre: ${item.raw_score})
                    </div>
                    <div>
                        <strong>Uloženo:</strong> ${dateStr}
                    </div>
                </div>
                
                <div class="s-details">
                    <div style="flex:1">
                        <strong>Klíčová slova, která rozhodla:</strong><br>
                        <div class="contributions-box" style="margin-top:0.5rem">${wordsHtml}</div>
                    </div>
                </div>
                
                <div class="s-comment">
                    <strong>Komentář uživatele:</strong>
                    ${item.user_comment.replace(/\n/g, '<br>')}
                </div>
            `;
            container.appendChild(card);
        });
        
    } catch(e) {
        console.error(e);
    }
}
