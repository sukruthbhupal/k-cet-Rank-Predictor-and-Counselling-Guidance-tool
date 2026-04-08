// Configuration
const API_BASE_URL = 'http://127.0.0.1:8000';

// State
let currentRank = null;
let currentCategory = 'General';

// DOM Elements (lazy initialization)
let predictionForm, recommendationForm, predictionResults, recommendationResults, loadingOverlay;

// Utility functions
function showLoading() {
  if (loadingOverlay) loadingOverlay.classList.remove('hidden');
}

function hideLoading() {
  if (loadingOverlay) loadingOverlay.classList.add('hidden');
}

function showError(message) {
  const el = document.createElement('div');
  el.className = 'toast toast-error';
  el.textContent = '⚠️ ' + message;
  Object.assign(el.style, {
    position: 'fixed',
    top: '18px',
    right: '18px',
    background: 'linear-gradient(135deg, #ef4444, #dc2626)',
    color: 'white',
    padding: '10px 14px',
    borderRadius: '8px',
    zIndex: '9999'
  });
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 4200);
}

function showSuccess(message) {
  const el = document.createElement('div');
  el.className = 'toast toast-success';
  el.textContent = '✓ ' + message;
  Object.assign(el.style, {
    position: 'fixed',
    top: '18px',
    right: '18px',
    background: 'linear-gradient(135deg, #10b981, #059669)',
    color: 'white',
    padding: '10px 14px',
    borderRadius: '8px',
    zIndex: '9999'
  });
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

function formatNumber(n) {
  return (typeof n === 'number') ? n.toLocaleString('en-IN') : n;
}

function scrollToElement(el) {
  if (el && el.scrollIntoView) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

// API calls
async function predictRank(payload) {
  const res = await fetch(API_BASE_URL + '/predict-rank', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    const j = await res.json().catch(() => ({}));
    throw new Error(j.detail || 'Prediction failed');
  }
  return res.json();
}

async function recommendColleges(payload) {
  const res = await fetch(API_BASE_URL + '/recommend-colleges', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    const j = await res.json().catch(() => ({}));
    throw new Error(j.detail || 'Recommendation failed');
  }
  return res.json();
}

// Display helpers
function displayPredictionResults(data) {
  document.getElementById('predicted-rank').textContent = formatNumber(data.predicted_rank);
  document.getElementById('p10-rank').textContent = formatNumber(data.p10_rank);
  document.getElementById('p90-rank').textContent = formatNumber(data.p90_rank);
  document.getElementById('kcet-score').textContent = ((data.kcet_score || 0).toFixed(1)) + '/180';

  const confEl = document.getElementById('confidence');
  confEl.textContent = (data.confidence || '').replace(/^./, function(s) { return s.toUpperCase(); });
  confEl.style.color = data.confidence === 'high' ? '#10b981' : data.confidence === 'medium' ? '#f59e0b' : '#ef4444';

  document.getElementById('explanation').textContent = data.explanation || '';
  predictionResults.classList.remove('hidden');

  const rankInput = document.getElementById('rank-input');
  if (rankInput) rankInput.value = data.predicted_rank;
  currentRank = data.predicted_rank;

  showSuccess('Rank predicted');
  scrollToElement(predictionResults);
}

function createCollegeCard(college) {
  const card = document.createElement('div');
  card.className = 'college-card';

  const probClass =
    (college.admission_probability || '').toLowerCase().includes('80') ||
    (college.admission_probability || '').toLowerCase().includes('90')
      ? 'high'
      : (college.admission_probability || '').toLowerCase().includes('50')
      ? 'good'
      : 'possible';

  const gap =
    (college.rank_gap || 0) > 0
      ? formatNumber(college.rank_gap) + ' ranks better'
      : formatNumber(Math.abs(college.rank_gap || 0)) + ' ranks short';

  const category = college.category || 'General';
  const typeIcon =
    college.university_type === 'Autonomous' ? '🏛️' : college.university_type === 'Government' ? '🏢' : '🎓';
  const feeEmoji =
    college.fees_tier === 'low' ? '💰' : college.fees_tier === 'medium' ? '💵' : college.fees_tier === 'high' ? '💸' : '💎';

  card.innerHTML = '<div class="college-header"><div class="college-name">' + college.college_name + '</div><div class="college-year">Year: ' + (college.year || '2024') + '</div></div>' +
    '<div class="college-details">' +
    '<div class="detail-row">' +
    '<div class="detail-item"><span class="detail-label">📚 Branch</span><span class="detail-value">' + college.branch + '</span></div>' +
    '<div class="detail-item"><span class="detail-label">📍 City</span><span class="detail-value">' + college.city + '</span></div>' +
    '<div class="detail-item"><span class="detail-label">🎯 Category</span><span class="detail-value">' + category + '</span></div>' +
    '</div>' +
    '<div class="detail-row">' +
    '<div class="detail-item"><span class="detail-label">📊 Cutoff Rank</span><span class="detail-value highlight">' + formatNumber(college.closing_rank) + '</span></div>' +
    '<div class="detail-item"><span class="detail-label">👥 Intake</span><span class="detail-value">' + college.intake + '</span></div>' +
    '<div class="detail-item"><span class="detail-label">' + typeIcon + ' Type</span><span class="detail-value">' + college.university_type + '</span></div>' +
    '</div>' +
    '<div class="detail-row">' +
    '<div class="detail-item"><span class="detail-label">' + feeEmoji + ' Fee Tier</span><span class="detail-value fee-badge ' + college.fees_tier + '">' + (college.fees_tier || 'N/A') + '</span></div>' +
    '<div class="detail-item"><span class="detail-label">📈 Rank Gap</span><span class="detail-value rank-gap-text">' + gap + '</span></div>' +
    '</div>' +
    '</div>' +
    '<div class="college-footer"><span class="probability-badge ' + probClass + '">' + (college.admission_probability || '') + ' chance</span></div>';

  card.tabIndex = 0;
  card.addEventListener('keypress', function(e) {
    if (e.key === 'Enter' || e.key === ' ') {
      card.classList.toggle('expanded');
    }
  });

  return card;
}

function displayRecommendationResults(data) {
  document.getElementById('guidance-text').textContent = data.guidance || '';
  document.getElementById('safe-count').textContent = (data.safe_colleges || []).length;
  document.getElementById('target-count').textContent = (data.target_colleges || []).length;
  document.getElementById('reach-count').textContent = (data.reach_colleges || []).length;

  const safeContainer = document.getElementById('safe-colleges');
  const targetContainer = document.getElementById('target-colleges');
  const reachContainer = document.getElementById('reach-colleges');

  safeContainer.innerHTML = '';
  targetContainer.innerHTML = '';
  reachContainer.innerHTML = '';

  (data.safe_colleges || []).forEach(function(c) { safeContainer.appendChild(createCollegeCard(c)); });
  (data.target_colleges || []).forEach(function(c) { targetContainer.appendChild(createCollegeCard(c)); });
  (data.reach_colleges || []).forEach(function(c) { reachContainer.appendChild(createCollegeCard(c)); });

  recommendationResults.classList.remove('hidden');
  showSuccess('Found ' + (data.total_options || 0) + ' options');
  scrollToElement(recommendationResults);
}

// Form initialization
function initForms() {
  predictionForm = document.getElementById('prediction-form');
  recommendationForm = document.getElementById('recommendation-form');
  predictionResults = document.getElementById('prediction-results');
  recommendationResults = document.getElementById('recommendation-results');
  loadingOverlay = document.getElementById('loading-overlay');

  if (!predictionForm || !recommendationForm) {
    console.error('Form elements not found');
    return;
  }

  predictionForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    const payload = {
      physics_marks: parseFloat(document.getElementById('physics').value) || 0,
      chemistry_marks: parseFloat(document.getElementById('chemistry').value) || 0,
      math_marks: parseFloat(document.getElementById('math').value) || 0,
      board_percentage: parseFloat(document.getElementById('board').value) || 0,
      category: document.getElementById('category').value || 'General'
    };

    if (
      payload.physics_marks < 0 ||
      payload.physics_marks > 60 ||
      payload.chemistry_marks < 0 ||
      payload.chemistry_marks > 60 ||
      payload.math_marks < 0 ||
      payload.math_marks > 60
    ) {
      showError('Marks must be between 0 and 60');
      return;
    }

    if (payload.board_percentage < 0 || payload.board_percentage > 100) {
      showError('Board % must be 0-100');
      return;
    }

    try {
      showLoading();
      const res = await predictRank(payload);
      displayPredictionResults(res);
      currentCategory = payload.category;
      document.getElementById('rec-category').value = currentCategory;
    } catch (err) {
      showError(err.message);
    } finally {
      hideLoading();
    }
  });

  recommendationForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    const rank = parseInt(document.getElementById('rank-input').value) || 0;
    const category = document.getElementById('rec-category').value || 'General';

    const branchSelect = document.getElementById('branches');
    let branches = Array.from(branchSelect.selectedOptions).map(function(o) { return o.value; });

    const citySelect = document.getElementById('cities');
    let cities = Array.from(citySelect.selectedOptions).map(function(o) { return o.value; });

    const allBranches = [
      'Computer Science',
      'Information Science',
      'Electronics and Communication',
      'Electrical and Electronics',
      'Mechanical Engineering',
      'Civil Engineering',
      'Biotechnology',
      'Industrial Engineering'
    ];
    const allCities = ['Bangalore', 'Mysore', 'Mangalore', 'Hubli', 'Manipal', 'Tumkur', 'Hassan'];

    if (branches.includes('*all')) branches = allBranches;
    if (cities.includes('*all')) cities = allCities;

    const budget = document.getElementById('budget').value || 'all';

    if (rank < 1 || rank > 200000) {
      showError('Rank must be 1-200,000');
      return;
    }

    try {
      showLoading();
      const res = await recommendColleges({ rank: rank, category: category, branches: branches, cities: cities, budget_tier: budget });
      displayRecommendationResults(res);
    } catch (err) {
      showError(err.message);
    } finally {
      hideLoading();
    }
  });

  // Sync categories between both forms
  document.getElementById('category').addEventListener('change', function(e) {
    document.getElementById('rec-category').value = e.target.value;
  });
  document.getElementById('rec-category').addEventListener('change', function(e) {
    document.getElementById('category').value = e.target.value;
  });
}

// Counselling UI helpers
function initCounsellingUI() {
  // FAQ accordion
  document.querySelectorAll('.faq-question').forEach(function(btn) {
    btn.addEventListener('click', function() {
      const ans = btn.nextElementSibling;
      if (!ans) return;
      ans.classList.toggle('hidden');
      const toggle = btn.querySelector('.faq-toggle');
      if (toggle) {
        toggle.textContent = ans.classList.contains('hidden') ? '▸' : '▾';
      }
    });
  });

  // Checklist actions
  const copyBtn = document.getElementById('copy-checklist');
  const downloadBtn = document.getElementById('download-checklist');
  const resetBtn = document.getElementById('reset-checklist');

  function getChecklistText() {
    return Array.from(document.querySelectorAll('.check-item'))
      .map(function(cb) { return (cb.checked ? '[x]' : '[ ]') + ' ' + (cb.dataset.text || cb.parentNode.textContent.trim()); })
      .join('\n');
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', async function() {
      try {
        await navigator.clipboard.writeText(getChecklistText());
        showSuccess('Checklist copied');
      } catch (e) {
        showError('Copy failed');
      }
    });
  }

  if (downloadBtn) {
    downloadBtn.addEventListener('click', function() {
      const blob = new Blob([getChecklistText()], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'kcet_checklist.txt';
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      showSuccess('Checklist downloaded');
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener('click', function() {
      document.querySelectorAll('.check-item').forEach(function(cb) { cb.checked = false; });
      showSuccess('Checklist reset');
    });
  }

  // College card expand/collapse (event delegation)
  document.body.addEventListener('click', function(e) {
    const card = e.target.closest('.college-card');
    if (card) {
      card.classList.toggle('expanded');
    }
  });
}

// On page load
window.addEventListener('DOMContentLoaded', async function() {
  initForms();
  initCounsellingUI();

  // Health check
  try {
    const res = await fetch(API_BASE_URL + '/health');
    const data = await res.json();
    if (!data.model_loaded) console.warn('⚠️ Model not loaded');
    if (!data.cutoff_data_loaded) console.warn('⚠️ Cutoff data not loaded');
  } catch (e) {
    showError('Cannot reach backend — start it to use features');
  }

  console.log('✓ Frontend initialized');
});
