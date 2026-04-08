// ============================================================
// KCET RANK PREDICTOR - ENHANCED APP
// Multi-page Application with History & Advanced Features
// ============================================================

const API_BASE_URL = 'http://127.0.0.1:8000';

// State Management
const state = {
    currentPage: 'home',
    currentRank: null,
    currentCategory: 'General',
    predictions: [],
    history: JSON.parse(localStorage.getItem('kcetHistory')) || []
};

// DOM Elements
const navbar = document.querySelector('.navbar');
const navToggle = document.getElementById('navToggle');
const navLinks = document.querySelectorAll('.nav-link');
const pages = document.querySelectorAll('.page');
const predictionForm = document.getElementById('prediction-form');
const recommendationForm = document.getElementById('recommendation-form');
const loadingOverlay = document.getElementById('loading-overlay');

// ============================================================
// INITIALIZATION
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    loadHistory();
    updateDashboard();
});

function initializeEventListeners() {
    // Navigation
    navToggle.addEventListener('click', toggleMobileMenu);
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            const page = e.currentTarget.dataset.page;
            navigateTo(page);
            closeMobileMenu();
        });
    });

    // Scroll events
    window.addEventListener('scroll', updateNavbar);

    // Forms
    predictionForm.addEventListener('submit', handlePredictionSubmit);
    recommendationForm.addEventListener('submit', handleRecommendationSubmit);
    document.getElementById('find-colleges-btn').addEventListener('click', scrollToRecommendations);
    document.getElementById('contact-form')?.addEventListener('submit', handleContactSubmit);
}

// ============================================================
// NAVIGATION & PAGE MANAGEMENT
// ============================================================

function navigateTo(pageName) {
    // Hide all pages
    pages.forEach(page => page.classList.remove('active'));

    // Show selected page
    const targetPage = document.querySelector(`[data-page="${pageName}"]`);
    if (targetPage) {
        targetPage.classList.add('active');
        state.currentPage = pageName;
        window.scrollTo(0, 0);
        updateActiveNavLink(pageName);
    }
}

function updateActiveNavLink(pageName) {
    navLinks.forEach(link => {
        link.classList.toggle('active', link.dataset.page === pageName);
    });
}

function toggleMobileMenu() {
    const navLinksUl = document.querySelector('.nav-links');
    navLinksUl.classList.toggle('active');
}

function closeMobileMenu() {
    const navLinksUl = document.querySelector('.nav-links');
    navLinksUl.classList.remove('active');
}

function updateNavbar() {
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
    } else {
        navbar.classList.remove('scrolled');
    }
}

// ============================================================
// UTILITY FUNCTIONS
// ============================================================

function showLoading() {
    loadingOverlay.classList.remove('hidden');
}

function hideLoading() {
    loadingOverlay.classList.add('hidden');
}

function formatNumber(num) {
    return num.toLocaleString('en-IN');
}

function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <span>${message}</span>
        <button onclick="this.parentElement.remove()"><i class="fas fa-times"></i></button>
    `;
    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease-out forwards';
        setTimeout(() => notification.remove(), 300);
    }, 4000);
}

// ============================================================
// PREDICTION LOGIC
// ============================================================

async function handlePredictionSubmit(e) {
    e.preventDefault();

    const formData = {
        physics: parseFloat(document.getElementById('physics').value),
        chemistry: parseFloat(document.getElementById('chemistry').value),
        math: parseFloat(document.getElementById('math').value),
        board_percentage: parseFloat(document.getElementById('board').value),
        category: document.getElementById('category').value
    };

    if (!formData.category) {
        showNotification('Please select a category', 'error');
        return;
    }

    showLoading();
    try {
        const response = await fetch(`${API_BASE_URL}/predict-rank`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        if (!response.ok) throw new Error('Prediction failed');

        const data = await response.json();
        displayPredictionResults(data);
        state.currentRank = data.predicted_rank;
        state.currentCategory = formData.category;

        // Save to history
        savePredictionToHistory(formData, data);

        showNotification('Rank predicted successfully!', 'success');
    } catch (error) {
        console.error('Error:', error);
        showNotification('Failed to predict rank. Please try again.', 'error');
    } finally {
        hideLoading();
    }
}

function displayPredictionResults(data) {
    document.getElementById('predicted-rank').textContent = formatNumber(data.predicted_rank);
    document.getElementById('p10-rank').textContent = formatNumber(data.p10_rank);
    document.getElementById('p90-rank').textContent = formatNumber(data.p90_rank);
    document.getElementById('kcet-score').textContent = `${data.kcet_score.toFixed(1)}/180`;
    
    const confidenceEl = document.getElementById('confidence');
    confidenceEl.textContent = data.confidence.charAt(0).toUpperCase() + data.confidence.slice(1);
    confidenceEl.className = `confidence-badge ${data.confidence}`;
    
    document.getElementById('explanation').textContent = data.explanation;
    document.getElementById('prediction-results').classList.remove('hidden');
}

function savePredictionToHistory(formData, result) {
    const historyEntry = {
        id: Date.now(),
        timestamp: new Date().toLocaleString('en-IN'),
        marks: {
            physics: formData.physics,
            chemistry: formData.chemistry,
            math: formData.math,
            board: formData.board_percentage,
            category: formData.category
        },
        result: {
            rank: result.predicted_rank,
            confidence: result.confidence,
            score: result.kcet_score
        }
    };

    state.history.unshift(historyEntry);
    localStorage.setItem('kcetHistory', JSON.stringify(state.history));
    updateDashboard();
}

// ============================================================
// COLLEGE RECOMMENDATIONS
// ============================================================

async function handleRecommendationSubmit(e) {
    e.preventDefault();

    if (!state.currentRank) {
        showNotification('Please predict your rank first', 'error');
        return;
    }

    const branches = getSelectedValues('branches');
    const cities = getSelectedValues('cities');

    // Handle "All" options
    const finalBranches = branches.includes('*all') ? [] : branches;
    const finalCities = cities.includes('*all') ? [] : cities;

    const formData = {
        rank: state.currentRank,
        category: state.currentCategory,
        branches: finalBranches,
        cities: finalCities,
        budget_tier: document.getElementById('budget').value
    };

    showLoading();
    try {
        const response = await fetch(`${API_BASE_URL}/recommend-colleges`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        if (!response.ok) throw new Error('Recommendation failed');

        const data = await response.json();
        displayRecommendations(data);
        showNotification(`Found ${data.total_options} colleges!`, 'success');
    } catch (error) {
        console.error('Error:', error);
        showNotification('Failed to get recommendations. Please try again.', 'error');
    } finally {
        hideLoading();
    }
}

function getSelectedValues(selectId) {
    const select = document.getElementById(selectId);
    return Array.from(select.selectedOptions).map(opt => opt.value);
}

function displayRecommendations(data) {
    document.getElementById('recommendations-section').classList.remove('hidden');
    
    // Display guidance
    const guidanceBox = document.getElementById('guidance-box');
    if (data.guidance) {
        document.getElementById('guidance-text').textContent = data.guidance;
        guidanceBox.classList.remove('hidden');
    }

    // Display colleges
    displayCollegeCategory('safe', data.safe_colleges);
    displayCollegeCategory('target', data.target_colleges);
    displayCollegeCategory('reach', data.reach_colleges);

    scrollToElement(document.getElementById('recommendations-section'));
}

function displayCollegeCategory(category, colleges) {
    const container = document.getElementById(`${category}-colleges`);
    const countEl = document.getElementById(`${category}-count`);
    
    countEl.textContent = colleges.length;
    container.innerHTML = '';

    if (colleges.length === 0) {
        container.innerHTML = '<p style="padding: 20px; text-align: center; color: #64748b;">No colleges found in this category.</p>';
        return;
    }

    colleges.forEach(college => {
        container.appendChild(createCollegeCard(college));
    });
}

function createCollegeCard(college) {
    const card = document.createElement('div');
    card.className = 'college-card';

    const feeEmoji = {
        'low': '💰',
        'medium': '💵',
        'high': '💸',
        'premium': '💎'
    }[college.fees_tier] || '💰';

    const typeIcon = {
        'Autonomous': '🏛️',
        'Government': '🏢',
        'Private': '🎓'
    }[college.university_type] || '🎓';

    card.innerHTML = `
        <div class="college-header">
            <div class="college-name">${college.college_name}</div>
            <div class="college-year">Year: ${college.year || '2024'}</div>
        </div>
        <div class="college-details">
            <div class="detail-row">
                <div class="detail-item">
                    <span class="detail-label">📚 Branch</span>
                    <span class="detail-value">${college.branch}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">📍 City</span>
                    <span class="detail-value">${college.city}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">🎯 Category</span>
                    <span class="detail-value">${college.category || 'General'}</span>
                </div>
            </div>
            <div class="detail-row">
                <div class="detail-item">
                    <span class="detail-label">📊 Cutoff</span>
                    <span class="detail-value highlight">${formatNumber(college.closing_rank)}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">👥 Seats</span>
                    <span class="detail-value">${college.intake}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">${typeIcon} Type</span>
                    <span class="detail-value">${college.university_type}</span>
                </div>
            </div>
            <div class="detail-row">
                <div class="detail-item">
                    <span class="detail-label">${feeEmoji} Fee</span>
                    <span class="detail-value fee-badge ${college.fees_tier}">${college.fees_tier.charAt(0).toUpperCase() + college.fees_tier.slice(1)}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">📈 Gap</span>
                    <span class="detail-value">${college.rank_gap > 0 ? '+' : ''}${formatNumber(college.rank_gap)} ranks</span>
                </div>
            </div>
        </div>
        <div class="college-footer">
            <span class="probability-badge ${getProbabilityClass(college.admission_probability)}">
                ${college.admission_probability} chance
            </span>
        </div>
    `;

    return card;
}

function getProbabilityClass(probability) {
    if (probability.includes('80') || probability.includes('90')) return 'high';
    if (probability.includes('50') || probability.includes('70')) return 'good';
    return 'possible';
}

function scrollToRecommendations() {
    document.getElementById('recommendations-section').classList.remove('hidden');
    scrollToElement(document.getElementById('recommendations-section'));
}

function scrollToElement(element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ============================================================
// DASHBOARD & HISTORY
// ============================================================

function updateDashboard() {
    const totalPredictions = state.history.length;
    document.getElementById('total-predictions').textContent = totalPredictions;

    if (totalPredictions > 0) {
        const ranks = state.history.map(h => h.result.rank);
        const avgRank = Math.round(ranks.reduce((a, b) => a + b, 0) / ranks.length);
        document.getElementById('avg-rank').textContent = formatNumber(avgRank);
        document.getElementById('last-updated').textContent = state.history[0].timestamp;
    } else {
        document.getElementById('avg-rank').textContent = '-';
        document.getElementById('last-updated').textContent = 'Never';
    }

    document.getElementById('colleges-explored').textContent = 'Coming Soon';
}

function loadHistory() {
    const historyList = document.getElementById('history-list');
    
    if (state.history.length === 0) {
        historyList.innerHTML = `
            <p class="empty-state">
                <i class="fas fa-inbox"></i>
                No predictions yet. Start by making your first prediction!
            </p>
        `;
        return;
    }

    historyList.innerHTML = state.history.map(entry => `
        <div class="history-item">
            <div class="history-date">
                <i class="fas fa-calendar"></i> ${entry.timestamp}
            </div>
            <div class="history-details">
                <div class="history-detail">
                    <span class="history-detail-label">Physics</span>
                    <span class="history-detail-value">${entry.marks.physics}/60</span>
                </div>
                <div class="history-detail">
                    <span class="history-detail-label">Chemistry</span>
                    <span class="history-detail-value">${entry.marks.chemistry}/60</span>
                </div>
                <div class="history-detail">
                    <span class="history-detail-label">Math</span>
                    <span class="history-detail-value">${entry.marks.math}/60</span>
                </div>
                <div class="history-detail">
                    <span class="history-detail-label">Board %</span>
                    <span class="history-detail-value">${entry.marks.board}%</span>
                </div>
                <div class="history-detail">
                    <span class="history-detail-label">Category</span>
                    <span class="history-detail-value">${entry.marks.category}</span>
                </div>
                <div class="history-detail">
                    <span class="history-detail-label">Predicted Rank</span>
                    <span class="history-detail-value" style="color: #6366f1; font-weight: 900;">
                        ${formatNumber(entry.result.rank)}
                    </span>
                </div>
                <div class="history-detail">
                    <span class="history-detail-label">Confidence</span>
                    <span class="history-detail-value">${entry.result.confidence}</span>
                </div>
            </div>
        </div>
    `).join('');
}

// ============================================================
// CONTACT FORM
// ============================================================

function handleContactSubmit(e) {
    e.preventDefault();

    const formData = {
        name: document.getElementById('contact-name').value,
        email: document.getElementById('contact-email').value,
        subject: document.getElementById('contact-subject').value,
        message: document.getElementById('contact-message').value
    };

    // Here you would typically send to a backend
    console.log('Contact form submitted:', formData);
    showNotification('Thank you! We will get back to you soon.', 'success');
    
    e.target.reset();
}

// ============================================================
// CSS FOR NOTIFICATIONS (add dynamically)
// ============================================================

const notificationStyles = `
    .notification {
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        color: white;
        font-weight: 600;
        z-index: 3000;
        display: flex;
        align-items: center;
        gap: 1rem;
        animation: slideInRight 0.3s ease-out;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
    }

    .notification-success {
        background: linear-gradient(135deg, #10b981, #059669);
    }

    .notification-error {
        background: linear-gradient(135deg, #ef4444, #dc2626);
    }

    .notification button {
        background: none;
        border: none;
        color: white;
        cursor: pointer;
        font-size: 1.2rem;
        padding: 0;
        transition: transform 0.2s;
    }

    .notification button:hover {
        transform: scale(1.2);
    }

    @media (max-width: 768px) {
        .notification {
            right: 10px;
            left: 10px;
        }
    }
`;

const styleElement = document.createElement('style');
styleElement.textContent = notificationStyles;
document.head.appendChild(styleElement);

// ============================================================
// SMOOTH SCROLL & PAGE INITIALIZATION
// ============================================================

// Set home as default page
navigateTo('home');
