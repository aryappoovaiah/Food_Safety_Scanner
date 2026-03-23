// API Configuration
const API_BASE_URL = ''; // Relative to same origin

// DOM Elements
const imageInput = document.getElementById('imageInput');
const imagePreview = document.getElementById('imagePreview');
const previewImage = document.getElementById('previewImage');
const scanBtn = document.getElementById('scanBtn');
const uploadCard = document.getElementById('uploadCard');
const resultsSection = document.getElementById('resultsSection');
const loadingOverlay = document.getElementById('loadingOverlay');
const rawText = document.getElementById('rawText');
const ingredientsList = document.getElementById('ingredientsList');
const summary = document.getElementById('summary');

// Event Listeners
imageInput.addEventListener('change', handleImageUpload);

function handleImageUpload(event) {
    const file = event.target.files[0];
    if (file) {
        const reader = new FileReader();
        
        reader.onload = function(e) {
            previewImage.src = e.target.result;
            imagePreview.style.display = 'block';
            scanBtn.disabled = false;
        }
        
        reader.readAsDataURL(file);
    }
}

function removeImage() {
    imageInput.value = '';
    imagePreview.style.display = 'none';
    previewImage.src = '';
    scanBtn.disabled = true;
}

async function scanIngredients() {
    const file = imageInput.files[0];
    if (!file) return;

    console.log('Starting ingredient scan with file:', file.name);

    // Show loading
    loadingOverlay.style.display = 'flex';

    const formData = new FormData();
    formData.append('image', file);

    console.log('Sending request to /scan endpoint...');

    try {
        const response = await fetch(`${API_BASE_URL}/scan`, {
            method: 'POST',
            body: formData
        });

        console.log('Response received:', response.status);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        console.log('Response data:', data);

        // Hide loading
        loadingOverlay.style.display = 'none';

        if (data.error) {
            showError(data.error);
            return;
        }

        displayResults(data);
        
    } catch (error) {
        console.error('Error during scan:', error);
        loadingOverlay.style.display = 'none';
        showError('Failed to connect to the server. Make sure the backend is running.');
    }
}

function displayResults(data) {
    console.log('Displaying results:', data);

    // Hide upload card and show results
    uploadCard.style.display = 'none';
    resultsSection.style.display = 'block';

    // Display raw text
    rawText.textContent = data.raw_text || 'No text detected';
    console.log('Raw text displayed');

    // Display ingredients and calculate summary
    displayIngredients(data.ingredients);
    displaySummary(data.ingredients);
}

function displayIngredients(ingredients) {
    console.log('Displaying ingredients:', ingredients);

    ingredientsList.innerHTML = '';

    if (!ingredients || ingredients.length === 0) {
        ingredientsList.innerHTML = '<div class="ingredient-item">No ingredients detected</div>';
        return;
    }

    ingredients.forEach(ingredient => {
        console.log('Processing ingredient:', ingredient);

        const ingredientElement = document.createElement('div');
        ingredientElement.className = 'ingredient-item';
        
        const riskClass = getRiskClass(ingredient.score);
        const riskText = getRiskText(ingredient.score);
        const riskDescription = ingredient.risk || 'Unknown risk';

        ingredientElement.innerHTML = `
            <div class="ingredient-name">${ingredient.ingredient}</div>
            <div class="ingredient-risk ${riskClass}" title="${riskDescription}">
                ${riskText}
            </div>
        `;

        ingredientsList.appendChild(ingredientElement);
    });

    console.log('Ingredients display completed');
}

function displayDiseaseAnalysis(ingredients) {
    const diseaseContainer = document.getElementById('disease-analysis');
    diseaseContainer.innerHTML = '';

    // Define diseases
    const diseases = ['diabetes', 'hypertension', 'heart_disease', 'obesity', 'kidney_disease'];

    // Create disease analysis cards
    diseases.forEach(disease => {
        const diseaseCard = document.createElement('div');
        diseaseCard.className = 'disease-card';

        // Get risk level for this disease
        let riskLevel = 'Low';
        let riskScore = 0;

        // Look for product-level risk data
        if (ingredients && ingredients.length > 0) {
            // Check if there's a product-level entry
            const productEntry = ingredients.find(ing => ing.name && ing.name.toLowerCase().includes('product'));
            if (productEntry && productEntry[disease]) {
                riskScore = productEntry[disease];
                if (riskScore >= 0.7) riskLevel = 'High';
                else if (riskScore >= 0.4) riskLevel = 'Medium';
                else riskLevel = 'Low';
            }
        }

        // Set color based on risk level
        let colorClass = '';
        if (riskLevel === 'High') colorClass = 'high-risk';
        else if (riskLevel === 'Medium') colorClass = 'medium-risk';
        else colorClass = 'low-risk';

        diseaseCard.innerHTML = `
            <h3>${disease.replace('_', ' ').toUpperCase()}</h3>
            <div class="risk-indicator ${colorClass}">
                <span class="risk-level">${riskLevel} Risk</span>
                <span class="risk-score">${(riskScore * 100).toFixed(1)}%</span>
            </div>
        `;

        diseaseContainer.appendChild(diseaseCard);
    });
}

    console.log('Product risks display completed');


function displaySummary(ingredients) {
    if (!ingredients) return;

    const counts = {
        safe: 0,
        caution: 0,
        harmful: 0,
        unknown: 0
    };

    ingredients.forEach(ing => {
        const score = ing.overall_score?.toLowerCase() || 'unknown';
        if (score === 'safe') counts.safe++;
        else if (score === 'caution') counts.caution++;
        else if (score === 'harmful') counts.harmful++;
        else counts.unknown++;
    });

    summary.innerHTML = `
        ${counts.safe > 0 ? `<span class="summary-item summary-safe">${counts.safe} Safe</span>` : ''}
        ${counts.caution > 0 ? `<span class="summary-item summary-caution">${counts.caution} Caution</span>` : ''}
        ${counts.harmful > 0 ? `<span class="summary-item summary-harmful">${counts.harmful} Harmful</span>` : ''}
        ${counts.unknown > 0 ? `<span class="summary-item summary-unknown">${counts.unknown} Unknown</span>` : ''}
    `;
}

function getRiskClass(score) {
    switch (score?.toLowerCase()) {
        case 'safe': return 'risk-safe';
        case 'caution': return 'risk-caution';
        case 'harmful': return 'risk-harmful';
        default: return 'risk-unknown';
    }
}

function getRiskText(score) {
    switch (score?.toLowerCase()) {
        case 'safe': return 'Safe';
        case 'caution': return 'Caution';
        case 'harmful': return 'Harmful';
        default: return 'Unknown';
    }
}

function resetScanner() {
    // Reset everything
    removeImage();
    uploadCard.style.display = 'block';
    resultsSection.style.display = 'none';
    rawText.textContent = '';
    ingredientsList.innerHTML = '';
    summary.innerHTML = '';
}

function showError(message) {
    alert('Error: ' + message);
}

// Drag and drop functionality
document.addEventListener('DOMContentLoaded', function() {
    const uploadCard = document.getElementById('uploadCard');
    
    uploadCard.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadCard.style.background = '#f0f0f0';
    });
    
    uploadCard.addEventListener('dragleave', function(e) {
        e.preventDefault();
        uploadCard.style.background = 'white';
    });
    
    uploadCard.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadCard.style.background = 'white';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            imageInput.files = files;
            handleImageUpload({ target: { files: files } });
        }
    });
});