// State management
let conversionType = 'ipc_to_bns';
let selectedIPCSections = [];
let selectedBNSSections = [];

// DOM Elements - Converter
const sectionInput = document.getElementById('section-input');
const outputBox = document.getElementById('output-box');
const resultInfo = document.getElementById('result-info');
const convertBtn = document.getElementById('convert-btn');
const clearBtn = document.getElementById('clear-btn');
const ipcToBnsBtn = document.getElementById('ipc-to-bns-btn');
const bnsToIpcBtn = document.getElementById('bns-to-ipc-btn');
const swapBtn = document.getElementById('swap-btn');
const inputLabel = document.getElementById('input-label');
const outputLabel = document.getElementById('output-label');
const inputYear = document.getElementById('input-year');
const outputYear = document.getElementById('output-year');
const suggestions = document.getElementById('suggestions');
const resultTitle = document.getElementById('result-title');
const resultNotes = document.getElementById('result-notes');

// DOM Elements - FIR
const firForm = document.getElementById('fir-form');
const ipcSectionInput = document.getElementById('ipc-section-input');
const addIpcSectionBtn = document.getElementById('add-ipc-section');
const ipcSuggestions = document.getElementById('ipc-suggestions');
const selectedSectionsContainer = document.getElementById('selected-sections');
const generateFirBtn = document.getElementById('generate-fir-btn');
const clearFirBtn = document.getElementById('clear-fir-btn');

// Event Listeners - Converter
ipcToBnsBtn.addEventListener('click', () => setConversionType('ipc_to_bns'));
bnsToIpcBtn.addEventListener('click', () => setConversionType('bns_to_ipc'));
swapBtn.addEventListener('click', swapConversionType);
convertBtn.addEventListener('click', performConversion);
clearBtn.addEventListener('click', clearAll);
sectionInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        performConversion();
    }
});
sectionInput.addEventListener('input', handleInput);

// Event Listeners - FIR
ipcSectionInput.addEventListener('input', handleFirSectionInput);
ipcSectionInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        addIpcSection();
    }
});
addIpcSectionBtn.addEventListener('click', addIpcSection);
firForm.addEventListener('submit', handleFirSubmit);
clearFirBtn.addEventListener('click', clearFirForm);

// Initialize dates
document.getElementById('fir-date').valueAsDate = new Date();
document.getElementById('fir-time').value = new Date().toTimeString().slice(0, 5);
document.getElementById('incident-date').valueAsDate = new Date();
document.getElementById('incident-time').value = new Date().toTimeString().slice(0, 5);

// ============= CONVERTER FUNCTIONS =============

function setConversionType(type) {
    conversionType = type;
    
    if (type === 'ipc_to_bns') {
        ipcToBnsBtn.classList.add('active');
        bnsToIpcBtn.classList.remove('active');
        inputLabel.textContent = 'Indian Penal Code';
        outputLabel.textContent = 'Bharatiya Nyaya Sanhita';
        inputYear.textContent = '1860';
        outputYear.textContent = '2023';
        sectionInput.placeholder = 'Enter IPC section (e.g., 302, 376, 420)';
    } else {
        ipcToBnsBtn.classList.remove('active');
        bnsToIpcBtn.classList.add('active');
        inputLabel.textContent = 'Bharatiya Nyaya Sanhita';
        outputLabel.textContent = 'Indian Penal Code';
        inputYear.textContent = '2023';
        outputYear.textContent = '1860';
        sectionInput.placeholder = 'Enter BNS section (e.g., 103, 64, 318)';
    }
    
    clearAll();
}

function swapConversionType() {
    if (conversionType === 'ipc_to_bns') {
        setConversionType('bns_to_ipc');
    } else {
        setConversionType('ipc_to_bns');
    }
}

function handleInput(e) {
    const value = e.target.value.trim();
    
    if (value.length >= 1) {
        searchSections(value);
    } else {
        suggestions.style.display = 'none';
    }
}

async function searchSections(query) {
    try {
        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}&type=${conversionType === 'ipc_to_bns' ? 'ipc' : 'bns'}`);
        const data = await response.json();
        
        if (data.results && data.results.length > 0) {
            displaySuggestions(data.results);
        } else {
            suggestions.style.display = 'none';
        }
    } catch (error) {
        console.error('Search error:', error);
    }
}

function displaySuggestions(results) {
    suggestions.innerHTML = '';
    
    results.forEach(result => {
        const item = document.createElement('div');
        item.className = 'suggestion-item';
        
        if (conversionType === 'ipc_to_bns') {
            item.innerHTML = `
                <div class="suggestion-section">IPC ${result.section} → BNS ${result.bns}</div>
                <div class="suggestion-title">${result.title}</div>
            `;
            item.addEventListener('click', () => {
                sectionInput.value = result.section;
                suggestions.style.display = 'none';
                performConversion();
            });
        } else {
            item.innerHTML = `
                <div class="suggestion-section">BNS ${result.section} → IPC ${result.ipc}</div>
                <div class="suggestion-title">${result.title}</div>
            `;
            item.addEventListener('click', () => {
                sectionInput.value = result.section;
                suggestions.style.display = 'none';
                performConversion();
            });
        }
        
        suggestions.appendChild(item);
    });
    
    suggestions.style.display = 'block';
}

async function performConversion() {
    const section = sectionInput.value.trim();
    
    if (!section) {
        showError('Please enter a section number');
        return;
    }
    
    // Show loading state
    convertBtn.disabled = true;
    convertBtn.innerHTML = '<div class="loading"></div>';
    
    try {
        const response = await fetch('/api/convert', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                section: section,
                type: conversionType
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayResult(data);
        } else {
            showError(data.message);
        }
    } catch (error) {
        showError('An error occurred. Please try again.');
        console.error('Conversion error:', error);
    } finally {
        convertBtn.disabled = false;
        convertBtn.innerHTML = `
            <span>Convert</span>
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M3 8H13M13 8L9 4M13 8L9 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
        `;
    }
}

function displayResult(data) {
    outputBox.classList.add('has-result');
    outputBox.innerHTML = `
        <div class="result-content">
            <div class="result-section">${data.output}</div>
        </div>
    `;
    
    resultTitle.textContent = data.title;
    resultNotes.textContent = data.notes;
    resultInfo.style.display = 'block';
    
    // Hide suggestions
    suggestions.style.display = 'none';
    
    // Smooth scroll to result
    resultInfo.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function showError(message) {
    outputBox.classList.remove('has-result');
    outputBox.innerHTML = `
        <div class="error-message">
            ${message}
        </div>
    `;
    resultInfo.style.display = 'none';
}

function clearAll() {
    sectionInput.value = '';
    outputBox.classList.remove('has-result');
    outputBox.innerHTML = `
        <div class="placeholder-content">
            <svg width="48" height="48" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M24 8V24M24 32H24.02M42 24C42 33.9411 33.9411 42 24 42C14.0589 42 6 33.9411 6 24C6 14.0589 14.0589 6 24 6C33.9411 6 42 14.0589 42 24Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <p>Enter a section number to see the conversion</p>
        </div>
    `;
    resultInfo.style.display = 'none';
    suggestions.style.display = 'none';
    sectionInput.focus();
}

// ============= FIR FUNCTIONS =============

function handleFirSectionInput(e) {
    const value = e.target.value.trim();
    
    if (value.length >= 1) {
        searchFirSections(value);
    } else {
        ipcSuggestions.style.display = 'none';
    }
}

async function searchFirSections(query) {
    try {
        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}&type=ipc`);
        const data = await response.json();
        
        if (data.results && data.results.length > 0) {
            displayFirSuggestions(data.results);
        } else {
            ipcSuggestions.style.display = 'none';
        }
    } catch (error) {
        console.error('Search error:', error);
    }
}

function displayFirSuggestions(results) {
    ipcSuggestions.innerHTML = '';
    
    results.forEach(result => {
        const item = document.createElement('div');
        item.className = 'fir-suggestion-item';
        
        item.innerHTML = `
            <div class="fir-suggestion-main">
                <span class="fir-suggestion-section">IPC ${result.section}</span>
                <span class="fir-suggestion-arrow">→</span>
                <span class="fir-suggestion-bns">BNS ${result.bns}</span>
            </div>
            <div class="fir-suggestion-title">${result.title}</div>
        `;
        
        item.addEventListener('click', () => {
            addSectionToFir(result.section, result.bns, result.title);
            ipcSectionInput.value = '';
            ipcSuggestions.style.display = 'none';
        });
        
        ipcSuggestions.appendChild(item);
    });
    
    ipcSuggestions.style.display = 'block';
}

async function addIpcSection() {
    const section = ipcSectionInput.value.trim();
    
    if (!section) {
        return;
    }
    
    try {
        const response = await fetch('/api/convert', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                section: section,
                type: 'ipc_to_bns'
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            const bnsSection = data.output.replace('BNS ', '');
            addSectionToFir(section, bnsSection, data.title);
            ipcSectionInput.value = '';
            ipcSuggestions.style.display = 'none';
        } else {
            alert(data.message);
        }
    } catch (error) {
        console.error('Error adding section:', error);
        alert('Error adding section. Please try again.');
    }
}

function addSectionToFir(ipcSection, bnsSection, title) {
    // Check if already added
    if (selectedIPCSections.some(s => s.section === ipcSection)) {
        alert('This section is already added');
        return;
    }
    
    selectedIPCSections.push({
        section: ipcSection,
        title: title
    });
    
    selectedBNSSections.push({
        section: bnsSection,
        title: title
    });
    
    updateSelectedSectionsDisplay();
}

function updateSelectedSectionsDisplay() {
    if (selectedIPCSections.length === 0) {
        selectedSectionsContainer.innerHTML = `
            <div class="no-sections-message">
                <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M16 6V16M16 22H16.01M28 16C28 22.6274 22.6274 28 16 28C9.37258 28 4 22.6274 4 16C4 9.37258 9.37258 4 16 4C22.6274 4 28 9.37258 28 16Z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                <p>No sections added yet. Start by adding IPC sections above.</p>
                <p class="hint">BNS equivalents will be shown automatically</p>
            </div>
        `;
        return;
    }
    
    selectedSectionsContainer.innerHTML = '<h4 class="sections-list-title">Applied Sections</h4>';
    
    selectedIPCSections.forEach((ipcSec, index) => {
        const bnsSec = selectedBNSSections[index];
        
        const sectionCard = document.createElement('div');
        sectionCard.className = 'section-card';
        
        sectionCard.innerHTML = `
            <div class="section-card-content">
                <div class="section-pair">
                    <div class="section-item ipc-section">
                        <span class="section-badge">IPC ${ipcSec.section}</span>
                        <span class="section-title">${ipcSec.title}</span>
                    </div>
                    <div class="section-arrow">
                        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M5 10H15M15 10L11 6M15 10L11 14" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </div>
                    <div class="section-item bns-section">
                        <span class="section-badge">BNS ${bnsSec.section}</span>
                        <span class="section-title">${bnsSec.title}</span>
                    </div>
                </div>
            </div>
            <button type="button" class="btn-remove-section" onclick="removeSection(${index})">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 4L4 12M4 4L12 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
            </button>
        `;
        
        selectedSectionsContainer.appendChild(sectionCard);
    });
}

function removeSection(index) {
    selectedIPCSections.splice(index, 1);
    selectedBNSSections.splice(index, 1);
    updateSelectedSectionsDisplay();
}

async function handleFirSubmit(e) {
    e.preventDefault();
    
    if (selectedIPCSections.length === 0) {
        alert('Please add at least one IPC section');
        return;
    }
    
    // Show loading
    generateFirBtn.disabled = true;
    generateFirBtn.innerHTML = `
        <div class="loading"></div>
        Generating FIR...
    `;
    
    try {
        const firData = {
            fir_number: document.getElementById('fir-number').value,
            date: document.getElementById('fir-date').value,
            time: document.getElementById('fir-time').value,
            police_station: document.getElementById('police-station').value,
            district: document.getElementById('district').value,
            complainant_name: document.getElementById('complainant-name').value,
            complainant_address: document.getElementById('complainant-address').value,
            complainant_phone: document.getElementById('complainant-phone').value,
            accused_name: document.getElementById('accused-name').value,
            accused_address: document.getElementById('accused-address').value,
            incident_date: document.getElementById('incident-date').value,
            incident_time: document.getElementById('incident-time').value,
            incident_place: document.getElementById('incident-place').value,
            description: document.getElementById('incident-description').value,
            ipc_sections: selectedIPCSections,
            bns_sections: selectedBNSSections
        };
        
        const response = await fetch('/api/generate-fir-pdf', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(firData)
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `FIR_${firData.fir_number.replace('/', '_')}_${new Date().toISOString().split('T')[0]}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            alert('FIR PDF generated successfully!');
        } else {
            alert('Error generating FIR. Please try again.');
        }
    } catch (error) {
        console.error('Error generating FIR:', error);
        alert('Error generating FIR. Please try again.');
    } finally {
        generateFirBtn.disabled = false;
        generateFirBtn.innerHTML = `
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M14 10V12.6667C14 13.0203 13.8595 13.3594 13.6095 13.6095C13.3594 13.8595 13.0203 14 12.6667 14H3.33333C2.97971 14 2.64057 13.8595 2.39052 13.6095C2.14048 13.3594 2 13.0203 2 12.6667V10M11.3333 5.33333L8 2M8 2L4.66667 5.33333M8 2V10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            Generate & Download FIR
        `;
    }
}

function clearFirForm() {
    if (confirm('Are you sure you want to clear the entire form?')) {
        firForm.reset();
        selectedIPCSections = [];
        selectedBNSSections = [];
        updateSelectedSectionsDisplay();
        
        // Reset dates
        document.getElementById('fir-date').valueAsDate = new Date();
        document.getElementById('fir-time').value = new Date().toTimeString().slice(0, 5);
        document.getElementById('incident-date').valueAsDate = new Date();
        document.getElementById('incident-time').value = new Date().toTimeString().slice(0, 5);
    }
}

// ============= UTILITY FUNCTIONS =============

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Click outside to close suggestions
document.addEventListener('click', function(e) {
    if (!e.target.closest('.input-wrapper') && !e.target.closest('.suggestions')) {
        suggestions.style.display = 'none';
    }
    if (!e.target.closest('.section-add-wrapper') && !e.target.closest('.section-suggestions')) {
        ipcSuggestions.style.display = 'none';
    }
});

// Initialize
sectionInput.focus();