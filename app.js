/**
 * IKYA SCHOLARS - FRONTEND SPA APPLICATION
 * One Platform. 200+ Scholarships. Countless Opportunities.
 */

// Global Application State
const AppState = {
    user: null,
    currentView: 'home',
    scholarships: [],
    filteredScholarships: [],
    categories: [],
    stats: {},
    notifications: [],
    activeCategory: 'All',
    searchQuery: '',
    dashboardData: null,
    eligibilityForm: {
        name: '',
        dob: '',
        age: 20,
        gender: '',
        state: '',
        district: '',
        domicile_state: '',
        qualification: 'PUC / 12th Passed',
        education_level: '',
        course: '',
        year_of_study: '1st Year',
        institution_name: '',
        institution_type: 'Government-Aided',
        annual_income: null,
        income_cert_available: 'Yes',
        financial_background: 'Low Income',
        category: '',
        minority_status: 'No',
        minority_community: 'None',
        disability_status: 'No',
        disability_percentage: 0,
        special_category: 'None',
        score_type: 'Percentage',
        academic_score: null,
        backlogs: 0,
        is_defence_related: 0,
        defence_service: '',
        defence_relationship: '',
        defence_status: '',
        defence_rank: '',
        sports_achievement: 'None'
    },
    currentWizardStep: 1,
    eligibilityResults: null,
    otpTimer: null,
    otpCountdown: 0,
    authContext: {
        mobile: '',
        name: '',
        password: '',
        mode: 'login' // 'login' | 'register' | 'forgot'
    }
};

// Document types supported by the Vault
const DOCUMENT_TYPES = [
    "Aadhaar Card",
    "SSLC / 10th Marks Card",
    "PUC / 12th Marks Card",
    "Previous Semester Marks Cards",
    "Income Certificate",
    "Caste Certificate",
    "Domicile Certificate",
    "Bank Passbook",
    "Passport-size Photograph",
    "Student Signature",
    "Disability Certificate (UDID)",
    "Bonafide Certificate",
    "College ID Card",
    "Fee Receipt",
    "Defence Service / Discharge Book",
    "Sports Achievement Certificate"
];

// Document descriptions for user guidance
const DOCUMENT_DESCRIPTIONS = {
    "Aadhaar Card": "Government issued 12-digit identity card.",
    "SSLC / 10th Marks Card": "Proof of date of birth and secondary school qualification.",
    "PUC / 12th Marks Card": "Higher secondary examination marks card.",
    "Previous Semester Marks Cards": "Recent marks sheets from college/university.",
    "Income Certificate": "Issued by Tahshildar/Revenue Authority (valid for 1-3 years).",
    "Caste Certificate": "Caste/Community verification certificate.",
    "Domicile Certificate": "Proof of permanent residence in state.",
    "Bank Passbook": "First page showing Account Number & IFSC code.",
    "Passport-size Photograph": "Recent passport photo with white background.",
    "Student Signature": "Clear signature on white paper.",
    "Disability Certificate (UDID)": "UDID card showing benchmark disability percentage.",
    "Bonafide Certificate": "Issued by current school/college head.",
    "College ID Card": "Valid identity card for current academic year.",
    "Fee Receipt": "Official fee receipt of current academic semester/year.",
    "Defence Service / Discharge Book": "PPO or discharge certificate of defence personnel parent.",
    "Sports Achievement Certificate": "State or National sports federation participation/medal certificate."
};

// =========================================================================
// TOAST NOTIFICATION UTILITY
// =========================================================================
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    let icon = 'ℹ️';
    if (type === 'success') icon = '✅';
    if (type === 'error') icon = '⚠️';
    
    toast.innerHTML = `<span>${icon}</span> <div><strong>${message}</strong></div>`;
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        setTimeout(() => toast.remove(), 300);
    }, 4500);
}

// =========================================================================
// ROUTING & VIEW CONTROLLER
// =========================================================================
function navigateTo(viewName, data = null) {
    AppState.currentView = viewName;
    window.location.hash = viewName;
    
    // Update active nav link
    document.querySelectorAll('.nav-links a').forEach(el => {
        el.classList.remove('active');
        if (el.getAttribute('href') === `#${viewName}`) {
            el.classList.add('active');
        }
    });
    
    // Hide all view containers
    document.querySelectorAll('.view-container').forEach(el => el.style.display = 'none');
    
    // Show selected view
    const target = document.getElementById(`view-${viewName}`);
    if (target) {
        target.style.display = 'block';
    }
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    // View-specific loaders
    if (viewName === 'home') {
        renderHomePage();
    } else if (viewName === 'scholarships') {
        renderScholarshipsPage();
    } else if (viewName === 'eligibility') {
        renderEligibilityPage();
    } else if (viewName === 'dashboard') {
        loadStudentDashboard();
    } else if (viewName === 'admin') {
        loadAdminDashboard();
    }
}

// Handle Hash Changes
window.addEventListener('hashchange', () => {
    const hash = window.location.hash.replace('#', '') || 'home';
    if (hash !== AppState.currentView) {
        navigateTo(hash);
    }
});

// =========================================================================
// APP INITIALIZATION
// =========================================================================
document.addEventListener('DOMContentLoaded', async () => {
    await checkAuthStatus();
    await loadInitialScholarships();
    
    // Wire up eligibility check form and buttons
    const elForm = document.getElementById('eligibility-wizard-form');
    if (elForm) {
        elForm.addEventListener('submit', (e) => {
            e.preventDefault();
            submitEligibilityChecker(e);
        });
    }

    const checkBtns = document.querySelectorAll('.check-eligibility-btn, #btn-submit-eligibility, #btn-check-eligibility');
    checkBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            submitEligibilityChecker(e);
        });
    });
    
    // Initial routing
    const initialHash = window.location.hash.replace('#', '') || 'home';
    navigateTo(initialHash);
});

// Check if user is authenticated
async function checkAuthStatus() {
    try {
        const res = await fetch('/api/auth/me');
        const data = await res.json();
        
        if (data.authenticated) {
            AppState.user = data.user;
            if (data.profile) {
                Object.keys(data.profile).forEach(k => {
                    if (data.profile[k] !== null && data.profile[k] !== undefined && data.profile[k] !== '') {
                        AppState.eligibilityForm[k] = data.profile[k];
                    }
                });
            }
            if (data.user.name && !AppState.eligibilityForm.name) {
                AppState.eligibilityForm.name = data.user.name;
            }
            populateEligibilityFormFromProfile(AppState.eligibilityForm);
            updateNavbarForUser(data.user, data.unread_notifications || 0);
        } else {
            AppState.user = null;
            updateNavbarForGuest();
        }
    } catch (err) {
        console.error("Auth check error:", err);
    }
}

function updateNavbarForUser(user, unreadCount) {
    const authActions = document.getElementById('nav-auth-actions');
    const adminLink = document.getElementById('nav-admin-link');
    const dashboardLink = document.getElementById('nav-dashboard-link');
    
    if (adminLink) adminLink.style.display = user.role === 'admin' ? 'block' : 'none';
    if (dashboardLink) dashboardLink.style.display = user.role === 'student' ? 'block' : 'none';
    
    if (authActions) {
        authActions.innerHTML = `
            <div style="display: flex; align-items: center; gap: 12px;">
                <button onclick="openNotificationModal()" class="btn btn-secondary btn-sm" style="position: relative;" title="Notifications">
                    🔔 ${unreadCount > 0 ? `<span class="badge badge-coral" style="position: absolute; top: -6px; right: -6px; padding: 2px 6px; font-size: 10px;">${unreadCount}</span>` : ''}
                </button>
                <div style="display: flex; align-items: center; gap: 8px; background: #fff; border: 1px solid var(--border-light); padding: 5px 12px; border-radius: 30px;">
                    <div style="width: 28px; height: 28px; border-radius: 50%; background: var(--muted-blue); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 700;">
                        ${user.name.charAt(0).toUpperCase()}
                    </div>
                    <span style="font-size: 13.5px; font-weight: 600; color: var(--dark-navy);">${user.name.split(' ')[0]}</span>
                </div>
                ${user.role === 'admin' ? 
                    `<button onclick="navigateTo('admin')" class="btn btn-lavender btn-sm">Admin</button>` : 
                    `<button onclick="navigateTo('dashboard')" class="btn btn-secondary btn-sm">Dashboard</button>`
                }
                <button onclick="handleLogout()" class="btn btn-outline btn-sm">Logout</button>
            </div>
        `;
    }
}

function updateNavbarForGuest() {
    const authActions = document.getElementById('nav-auth-actions');
    const adminLink = document.getElementById('nav-admin-link');
    const dashboardLink = document.getElementById('nav-dashboard-link');
    
    if (adminLink) adminLink.style.display = 'none';
    if (dashboardLink) dashboardLink.style.display = 'none';
    
    if (authActions) {
        authActions.innerHTML = `
            <button onclick="openAuthModal('login')" class="btn btn-outline btn-sm">Login</button>
            <button onclick="openAuthModal('register')" class="btn btn-primary btn-sm">Register</button>
        `;
    }
}

async function handleLogout() {
    try {
        await fetch('/api/auth/logout', { method: 'POST' });
        AppState.user = null;
        updateNavbarForGuest();
        showToast("Logged out successfully.", "info");
        navigateTo('home');
    } catch (err) {
        console.error(err);
    }
}

// Load Initial Featured and List of Scholarships
async function loadInitialScholarships() {
    try {
        const res = await fetch('/api/scholarships/featured');
        const data = await res.json();
        if (data.success) {
            AppState.stats = data.stats;
            AppState.featured = data.featured;
            AppState.recent = data.recently_added;
            AppState.upcoming = data.upcoming_deadlines;
        }
        
        const allRes = await fetch('/api/scholarships');
        const allData = await allRes.json();
        if (allData.success) {
            AppState.scholarships = allData.scholarships;
            AppState.filteredScholarships = allData.scholarships;
        }
    } catch (err) {
        console.error("Failed to load scholarships:", err);
    }
}

// =========================================================================
// VIEW: HOME PAGE
// =========================================================================
function renderHomePage() {
    const heroStatsEl = document.getElementById('hero-stats-grid');
    if (heroStatsEl && AppState.stats) {
        heroStatsEl.innerHTML = `
            <div class="stat-item">
                <div class="stat-number">${AppState.stats.total_scholarships || '217'}+</div>
                <div class="stat-label">Genuine Scholarships</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">₹50+ Cr</div>
                <div class="stat-label">Total Financial Aid</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">${AppState.stats.total_providers || '80'}+</div>
                <div class="stat-label">Verified Providers</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">100%</div>
                <div class="stat-label">Free & Direct Official Links</div>
            </div>
        `;
    }
    
    // Render featured scholarships on home
    const featuredGrid = document.getElementById('home-featured-grid');
    if (featuredGrid && AppState.featured) {
        featuredGrid.innerHTML = AppState.featured.map(sch => createScholarshipCard(sch)).join('');
    }
    
    // Render upcoming deadlines
    const upcomingList = document.getElementById('home-upcoming-list');
    if (upcomingList && AppState.upcoming) {
        upcomingList.innerHTML = AppState.upcoming.map(sch => `
            <div style="background: #fff; border: 1px solid var(--border-subtle); padding: 14px 18px; border-radius: 12px; display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 10px;">
                <div>
                    <h5 style="font-size: 14.5px; font-weight: 700; margin-bottom: 2px;">${sch.name}</h5>
                    <span style="font-size: 12px; color: #64748b;">${sch.provider_name} • <strong>${sch.amount}</strong></span>
                </div>
                <div style="text-align: right;">
                    <span class="badge badge-amber" style="margin-bottom: 4px;">Deadline: ${sch.deadline || 'Approaching'}</span>
                    <div>
                        <button onclick="openScholarshipDetail(${sch.id})" class="btn btn-secondary btn-sm" style="padding: 4px 10px; font-size: 12px;">View Details</button>
                    </div>
                </div>
            </div>
        `).join('');
    }
}

// Quick Search on Home Hero
function handleHomeSearch(event) {
    if (event.key === 'Enter') {
        executeHomeSearch();
    }
}

function executeHomeSearch() {
    const input = document.getElementById('home-search-input');
    if (!input) return;
    const query = input.value.trim();
    AppState.searchQuery = query;
    navigateTo('scholarships');
}

// =========================================================================
// VIEW: SCHOLARSHIPS DIRECTORY
// =========================================================================
function renderScholarshipsPage() {
    const searchInput = document.getElementById('sch-search-input');
    if (searchInput && AppState.searchQuery) {
        searchInput.value = AppState.searchQuery;
    }
    filterScholarships();
}

function handleFilterChange() {
    const searchInput = document.getElementById('sch-search-input');
    const categorySelect = document.getElementById('sch-filter-category');
    const levelSelect = document.getElementById('sch-filter-level');
    const stateSelect = document.getElementById('sch-filter-state');
    const genderSelect = document.getElementById('sch-filter-gender');
    const sortSelect = document.getElementById('sch-filter-sort');
    
    AppState.searchQuery = searchInput ? searchInput.value.trim() : '';
    const category = categorySelect ? categorySelect.value : 'All';
    const level = levelSelect ? levelSelect.value : 'All';
    const state = stateSelect ? stateSelect.value : 'All';
    const gender = genderSelect ? genderSelect.value : 'All';
    const sort = sortSelect ? sortSelect.value : 'default';
    
    filterScholarships(category, level, state, gender, sort);
}

function filterByCategoryPill(category) {
    AppState.activeCategory = category;
    
    // Update pills UI
    document.querySelectorAll('.cat-pill').forEach(el => {
        el.classList.remove('active');
        if (el.textContent.trim().includes(category)) {
            el.classList.add('active');
        }
    });
    
    const catSelect = document.getElementById('sch-filter-category');
    if (catSelect) catSelect.value = category;
    
    handleFilterChange();
}

function filterScholarships(category = 'All', level = 'All', state = 'All', gender = 'All', sort = 'default') {
    let list = [...AppState.scholarships];
    
    if (AppState.searchQuery) {
        const q = AppState.searchQuery.toLowerCase();
        list = list.filter(s => 
            s.name.toLowerCase().includes(q) || 
            s.provider_name.toLowerCase().includes(q) || 
            s.detailed_eligibility.toLowerCase().includes(q) ||
            s.eligible_courses.toLowerCase().includes(q)
        );
    }
    
    if (category !== 'All') {
        list = list.filter(s => s.category.toLowerCase().includes(category.toLowerCase()));
    }
    
    if (level !== 'All') {
        list = list.filter(s => s.education_level === 'All' || s.education_level.toLowerCase().includes(level.toLowerCase()));
    }
    
    if (state !== 'All') {
        list = list.filter(s => s.eligible_states === 'All India' || s.eligible_states.toLowerCase().includes(state.toLowerCase()));
    }
    
    if (gender !== 'All') {
        if (gender === 'Female') list = list.filter(s => s.gender_requirement === 'Female' || s.gender_requirement === 'Any');
    }
    
    // Sorting
    if (sort === 'deadline') {
        list.sort((a, b) => (a.deadline || '').localeCompare(b.deadline || ''));
    } else if (sort === 'name') {
        list.sort((a, b) => a.name.localeCompare(b.name));
    }
    
    AppState.filteredScholarships = list;
    
    // Update counter
    const countEl = document.getElementById('sch-results-count');
    if (countEl) countEl.textContent = `${list.length} Scholarships Found`;
    
    // Render Grid
    const grid = document.getElementById('scholarships-list-grid');
    if (grid) {
        if (list.length === 0) {
            grid.innerHTML = `
                <div style="grid-column: 1 / -1; text-align: center; padding: 48px; background: #fff; border-radius: var(--radius-lg); border: 1px solid var(--border-subtle);">
                    <div style="font-size: 40px; margin-bottom: 12px;">🔍</div>
                    <h3 style="margin-bottom: 8px;">No matching scholarships found</h3>
                    <p style="color: #64748b; margin-bottom: 20px;">Try clearing filters or searching with different keywords.</p>
                    <button onclick="resetScholarshipFilters()" class="btn btn-secondary">Reset All Filters</button>
                </div>
            `;
        } else {
            grid.innerHTML = list.map(sch => createScholarshipCard(sch)).join('');
        }
    }
}

function resetScholarshipFilters() {
    AppState.searchQuery = '';
    AppState.activeCategory = 'All';
    
    const sIn = document.getElementById('sch-search-input');
    const cSel = document.getElementById('sch-filter-category');
    const lSel = document.getElementById('sch-filter-level');
    const stSel = document.getElementById('sch-filter-state');
    const gSel = document.getElementById('sch-filter-gender');
    
    if (sIn) sIn.value = '';
    if (cSel) cSel.value = 'All';
    if (lSel) lSel.value = 'All';
    if (stSel) stSel.value = 'All';
    if (gSel) gSel.value = 'All';
    
    filterScholarships();
}

// Generate Individual Scholarship Card HTML
function createScholarshipCard(sch, extraMatchBadge = null) {
    let catBadgeClass = 'badge-blue';
    if (sch.category === 'Defence Welfare') catBadgeClass = 'badge-coral';
    else if (sch.category === 'Girls Education') catBadgeClass = 'badge-lavender';
    else if (sch.category === 'State Government') catBadgeClass = 'badge-mint';
    else if (sch.category === 'Private & CSR') catBadgeClass = 'badge-amber';
    
    const isSaved = AppState.dashboardData?.saved_scholarships?.some(s => s.id === sch.id);
    
    return `
        <div class="sch-card">
            <div>
                <div class="sch-header">
                    <span class="badge ${catBadgeClass}">${sch.category}</span>
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span class="badge ${sch.status === 'Open' ? 'badge-mint' : 'badge-amber'}">${sch.status}</span>
                        ${AppState.user ? `
                            <button onclick="toggleSaveScholarship(${sch.id}, event)" style="background: none; border: none; cursor: pointer; font-size: 18px;" title="Save / Bookmark">
                                ${isSaved ? '❤️' : '🤍'}
                            </button>
                        ` : ''}
                    </div>
                </div>
                
                <h4 class="sch-title" style="margin-bottom: 6px;">${sch.name}</h4>
                <div class="sch-provider">🏛️ ${sch.provider_name}</div>
                
                <div class="sch-details-row">
                    <div class="sch-detail-item">
                        <div class="lbl">Scholarship Amount</div>
                        <div class="val" style="color: #1e3a8a;">${sch.amount}</div>
                    </div>
                    <div class="sch-detail-item">
                        <div class="lbl">Application Deadline</div>
                        <div class="val" style="color: #b45309;">${sch.deadline || 'Open'}</div>
                    </div>
                    <div class="sch-detail-item">
                        <div class="lbl">Education Level</div>
                        <div class="val">${sch.education_level}</div>
                    </div>
                    <div class="sch-detail-item">
                        <div class="lbl">Min Marks Req.</div>
                        <div class="val">${sch.min_percentage > 0 ? `${sch.min_percentage}%` : 'Passing Marks'}</div>
                    </div>
                </div>
                
                ${extraMatchBadge ? `
                    <div style="margin-bottom: 14px; padding: 8px 12px; border-radius: 8px; font-size: 12.5px; background: ${extraMatchBadge.bg}; color: ${extraMatchBadge.color}; border: 1px solid ${extraMatchBadge.border};">
                        ${extraMatchBadge.html}
                    </div>
                ` : ''}
            </div>
            
            <div class="sch-footer">
                <button onclick="openScholarshipDetail(${sch.id})" class="btn btn-secondary btn-sm">
                    View Criteria & Docs
                </button>
                <button onclick="handleApplyDirect('${sch.official_website}', ${sch.id})" class="btn btn-primary btn-sm">
                    Apply Now ↗
                </button>
            </div>
        </div>
    `;
}

// =========================================================================
// VIEW: SMART ELIGIBILITY CHECKER (MAIN FLAGSHIP FEATURE)
// =========================================================================
function populateEligibilityFormFromProfile(profile) {
    if (!profile) return;
    const map = [
        ['el-name', profile.name],
        ['el-dob', profile.dob],
        ['el-gender', profile.gender],
        ['el-state', profile.state],
        ['el-district', profile.district],
        ['el-domicile', profile.domicile_state],
        ['el-qualification', profile.qualification],
        ['el-level', profile.education_level],
        ['el-course', profile.course],
        ['el-year', profile.year_of_study],
        ['el-institution', profile.institution_name],
        ['el-inst-type', profile.institution_type],
        ['el-income', profile.annual_income],
        ['el-income-cert', profile.income_cert_available],
        ['el-financial-bg', profile.financial_background],
        ['el-category', profile.category],
        ['el-minority', profile.minority_status],
        ['el-minority-comm', profile.minority_community],
        ['el-disability', profile.disability_status],
        ['el-disability-pct', profile.disability_percentage],
        ['el-special-cat', profile.special_category],
        ['el-score-type', profile.score_type],
        ['el-score', profile.academic_score],
        ['el-backlogs', profile.backlogs],
        ['el-sports', profile.sports_achievement]
    ];
    map.forEach(([id, val]) => {
        const el = document.getElementById(id);
        if (el && (el.value === '' || el.value === null) && val !== null && val !== undefined && val !== '') {
            el.value = val;
        }
    });
    if (profile.minority_status === 'Yes') toggleMinorityFields('Yes');
    if (profile.disability_status === 'Yes') toggleDisabilityFields('Yes');
    if (parseInt(profile.is_defence_related || 0) === 1) {
        const defYes = document.querySelector('input[name="el-is-defence"][value="1"]');
        if (defYes) {
            defYes.checked = true;
            toggleDefenceFields('1');
        }
    }
}

function renderEligibilityPage() {
    populateEligibilityFormFromProfile(AppState.eligibilityForm);
    renderWizardStep(AppState.currentWizardStep);
}

function renderWizardStep(step) {
    AppState.currentWizardStep = step;
    
    // Update step indicators
    for (let i = 1; i <= 5; i++) {
        const ind = document.getElementById(`step-indicator-${i}`);
        if (ind) {
            ind.classList.remove('active', 'completed');
            if (i === step) ind.classList.add('active');
            else if (i < step) ind.classList.add('completed');
        }
    }
    
    // Toggle step content
    for (let i = 1; i <= 5; i++) {
        const content = document.getElementById(`wizard-step-${i}`);
        if (content) {
            content.style.display = i === step ? 'block' : 'none';
        }
    }
}

function nextWizardStep(step) {
    if (step < 5) {
        renderWizardStep(step + 1);
    }
}

function prevWizardStep(step) {
    if (step > 1) {
        renderWizardStep(step - 1);
    }
}

function toggleDefenceFields(value) {
    const fields = document.getElementById('defence-conditional-fields');
    if (fields) {
        fields.style.display = value === '1' ? 'block' : 'none';
    }
}

function toggleDisabilityFields(value) {
    const fields = document.getElementById('disability-conditional-fields');
    if (fields) {
        fields.style.display = value === 'Yes' ? 'block' : 'none';
    }
}

function toggleMinorityFields(value) {
    const fields = document.getElementById('minority-conditional-fields');
    if (fields) {
        fields.style.display = value === 'Yes' ? 'block' : 'none';
    }
}

async function submitEligibilityChecker(event) {
    if (event) {
        event.preventDefault();
        if (typeof event.stopPropagation === 'function') event.stopPropagation();
    }
    
    // Ensure the eligibility view is active and visible
    if (AppState.currentView !== 'eligibility') {
        navigateTo('eligibility');
    }
    
    // Helper to safely get value strictly from form elements
    const getVal = (id, nameFallback) => {
        const el = document.getElementById(id) || (nameFallback ? document.querySelector(`[name="${nameFallback}"]`) : null);
        return el ? el.value : '';
    };
    
    // Validate required fields across the 5 steps so results strictly match user-filled details
    const requiredChecks = [
        { id: 'el-name', step: 1, label: 'Full Name' },
        { id: 'el-gender', step: 1, label: 'Gender' },
        { id: 'el-state', step: 1, label: 'State of Residence' },
        { id: 'el-level', step: 1, label: 'Current Education Level' },
        { id: 'el-course', step: 1, label: 'Current Course / Stream' },
        { id: 'el-income', step: 2, label: 'Annual Family Gross Income' },
        { id: 'el-category', step: 3, label: 'Social Category / Reservation' },
        { id: 'el-score', step: 4, label: 'Previous Examination Score' }
    ];
    
    for (const check of requiredChecks) {
        const val = String(getVal(check.id) || '').trim();
        if (val === '') {
            renderWizardStep(check.step);
            const targetEl = document.getElementById(check.id);
            if (targetEl) {
                targetEl.focus();
                targetEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
            showToast(`Please fill in "${check.label}" (Step ${check.step}) to see accurate matching scholarships.`, 'error');
            return;
        }
    }
    
    const stateVal = getVal('el-state', 'state').trim();
    const domVal = getVal('el-domicile', 'domicile_state').trim() || stateVal;
    const incomeRaw = String(getVal('el-income', 'annual_income')).replace(/[^0-9.]/g, '');
    const scoreRaw = String(getVal('el-score', 'academic_score')).replace(/[^0-9.]/g, '');
    const disPctRaw = String(getVal('el-disability-pct', 'disability_percentage')).replace(/[^0-9.]/g, '');
    const defRadio = document.querySelector('input[name="el-is-defence"]:checked') || document.querySelector('input[name="is_defence_related"]:checked');
    const isDefence = defRadio ? parseInt(defRadio.value) : 0;
    
    // Build payload strictly from the user's entered form details
    const form = {
        name: getVal('el-name', 'name').trim(),
        dob: getVal('el-dob', 'dob').trim(),
        age: AppState.eligibilityForm.age || 20,
        gender: getVal('el-gender', 'gender').trim(),
        state: stateVal,
        district: getVal('el-district', 'district').trim(),
        domicile_state: domVal,
        qualification: getVal('el-qualification', 'qualification').trim(),
        education_level: getVal('el-level', 'education_level').trim(),
        course: getVal('el-course', 'course').trim(),
        year_of_study: getVal('el-year', 'year_of_study').trim(),
        institution_name: getVal('el-institution', 'institution_name').trim(),
        institution_type: getVal('el-inst-type', 'institution_type').trim(),
        annual_income: incomeRaw !== '' ? parseFloat(incomeRaw) : 0,
        income_cert_available: getVal('el-income-cert', 'income_cert_available').trim() || 'Yes',
        financial_background: getVal('el-financial-bg', 'financial_background').trim(),
        category: getVal('el-category', 'category').trim(),
        minority_status: getVal('el-minority', 'minority_status').trim() || 'No',
        minority_community: getVal('el-minority', 'minority_status') === 'Yes' ? (getVal('el-minority-comm', 'minority_community').trim() || 'None') : 'None',
        disability_status: getVal('el-disability', 'disability_status').trim() || 'No',
        disability_percentage: getVal('el-disability', 'disability_status') === 'Yes' && disPctRaw !== '' ? parseFloat(disPctRaw) : 0,
        special_category: getVal('el-special-cat', 'special_category').trim() || 'None',
        score_type: getVal('el-score-type', 'score_type').trim() || 'Percentage',
        academic_score: scoreRaw !== '' ? parseFloat(scoreRaw) : 0,
        backlogs: parseInt(getVal('el-backlogs', 'backlogs')) || 0,
        is_defence_related: isDefence,
        defence_service: isDefence === 1 ? (getVal('el-defence-service', 'defence_service') || '') : '',
        defence_relationship: isDefence === 1 ? (getVal('el-defence-rel', 'defence_relationship') || '') : '',
        defence_status: isDefence === 1 ? (getVal('el-defence-status', 'defence_status') || '') : '',
        defence_rank: isDefence === 1 ? (getVal('el-defence-rank', 'defence_rank') || '') : '',
        sports_achievement: getVal('el-sports', 'sports_achievement').trim() || 'None'
    };
    
    // Sync back to AppState
    Object.assign(AppState.eligibilityForm, form);
    
    // Update button states
    const allCheckButtons = document.querySelectorAll('.check-eligibility-btn, #btn-submit-eligibility, #btn-check-eligibility');
    allCheckButtons.forEach(btn => {
        btn.disabled = true;
        btn.dataset.originalText = btn.innerHTML;
        btn.innerHTML = 'Evaluating Scholarships... ⏳';
    });
    
    try {
        const res = await fetch('/api/eligibility/check', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(form)
        });
        
        if (!res.ok) {
            throw new Error(`Server returned status ${res.status}`);
        }
        
        const data = await res.json();
        if (data.success) {
            AppState.eligibilityResults = data.results;
            renderEligibilityResults(data.results, data.student);
            showToast(`Evaluation complete! Found ${data.results.stats.eligible_count} eligible scholarships matching your details.`, 'success');
        } else {
            showToast(data.message || 'Evaluation error', 'error');
        }
    } catch (err) {
        console.error("Eligibility check error:", err);
        showToast('Server evaluation failed. Please try again.', 'error');
    } finally {
        allCheckButtons.forEach(btn => {
            btn.disabled = false;
            if (btn.dataset.originalText) {
                btn.innerHTML = btn.dataset.originalText;
            } else {
                btn.innerHTML = '🎯 Check Eligibility Now 🚀';
            }
        });
    }
}

function renderEligibilityResults(results, student) {
    const container = document.getElementById('eligibility-results-container');
    if (!container) return;
    
    container.style.display = 'block';
    setTimeout(() => {
        container.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 50);
    container.scrollIntoView({ behavior: 'smooth' });
    
    const stats = results.stats;
    
    container.innerHTML = `
        <div style="background: #ffffff; border: 2px solid var(--primary-blue); border-radius: var(--radius-xl); padding: 32px; box-shadow: var(--shadow-md); margin-top: 36px;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 16px; margin-bottom: 24px; padding-bottom: 20px; border-bottom: 1px solid var(--border-subtle);">
                <div>
                    <span class="badge badge-mint" style="font-size: 13px; margin-bottom: 8px;">✅ Evaluation Complete</span>
                    <h3 style="font-size: 26px; font-weight: 800; color: var(--dark-navy);">Eligibility Results for ${student.name}</h3>
                    <p style="color: #64748b; font-size: 14px;">
                        Profile summary: ${student.education_level} (${student.course}) • Normalized Score: <strong>${student.normalized_percentage.toFixed(1)}%</strong> • Category: <strong>${student.category}</strong> • Income: <strong>₹${student.annual_income.toLocaleString()}</strong>
                    </p>
                </div>
                <div style="display: flex; gap: 10px;">
                    <button onclick="window.print()" class="btn btn-outline btn-sm">🖨️ Print Results</button>
                    <button onclick="renderWizardStep(1)" class="btn btn-secondary btn-sm">✏️ Edit Details</button>
                </div>
            </div>
            
            <!-- Result Tabs -->
            <div style="display: flex; gap: 12px; margin-bottom: 24px; border-bottom: 1px solid #e2e8f0; padding-bottom: 12px; overflow-x: auto;">
                <button onclick="switchResultTab('eligible')" id="tab-btn-eligible" class="btn btn-mint btn-sm" style="font-size: 14px; font-weight: 700;">
                    🎯 Eligible Scholarships (${stats.eligible_count})
                </button>
                <button onclick="switchResultTab('potential')" id="tab-btn-potential" class="btn btn-secondary btn-sm" style="font-size: 14px; font-weight: 700;">
                    ⏳ Potentially Eligible (${stats.potential_count})
                </button>
                <button onclick="switchResultTab('ineligible')" id="tab-btn-ineligible" class="btn btn-outline btn-sm" style="font-size: 14px; font-weight: 700;">
                    ❌ Not Eligible (${stats.not_eligible_count})
                </button>
            </div>
            
            <!-- Disclaimer Box -->
            <div style="background: #f8fafc; border-left: 4px solid var(--muted-blue); padding: 12px 16px; border-radius: 4px; font-size: 13px; color: #475569; margin-bottom: 24px;">
                ℹ️ <strong>Legal Notice:</strong> Scholarship matching is based on verified official scheme criteria and student-provided inputs. IKYA SCHOLARS does not guarantee approvals; final selection and award decisions rest solely with the respective government bodies, universities, or corporate foundations.
            </div>
            
            <!-- Tab Contents -->
            <div id="result-tab-eligible" class="scholarship-grid">
                ${results.eligible.length > 0 ? 
                    results.eligible.map(sch => createScholarshipCard(sch, {
                        bg: '#f0fdf4', color: '#166534', border: '#bbf7d0',
                        html: `<strong>Why You Qualify:</strong> Satisfies academic (${student.normalized_percentage.toFixed(0)}%), income, category, and domicile conditions.`
                    })).join('') : 
                    `<p style="grid-column: 1/-1; text-align: center; color: #64748b; padding: 24px;">No fully confirmed scholarships based on current filters. Check Potentially Eligible schemes below.</p>`
                }
            </div>
            
            <div id="result-tab-potential" class="scholarship-grid" style="display: none;">
                ${results.potentially_eligible.length > 0 ? 
                    results.potentially_eligible.map(sch => createScholarshipCard(sch, {
                        bg: '#fefce8', color: '#854d0e', border: '#fef08a',
                        html: `<strong>Pending Verification:</strong> ${sch.match_reasons.join(' ')}`
                    })).join('') : 
                    `<p style="grid-column: 1/-1; text-align: center; color: #64748b; padding: 24px;">No pending verifications.</p>`
                }
            </div>
            
            <div id="result-tab-ineligible" class="scholarship-grid" style="display: none;">
                ${results.not_eligible.map(sch => createScholarshipCard(sch, {
                    bg: '#fef2f2', color: '#991b1b', border: '#fecaca',
                    html: `<strong>Exact Reason Not Eligible:</strong><ul style="margin: 4px 0 0 16px;">${sch.match_reasons.map(r => `<li>${r}</li>`).join('')}</ul>`
                })).join('')}
            </div>
        </div>
    `;
}

function switchResultTab(tabName) {
    const elTab = document.getElementById('result-tab-eligible');
    const potTab = document.getElementById('result-tab-potential');
    const inelTab = document.getElementById('result-tab-ineligible');
    
    const btnEl = document.getElementById('tab-btn-eligible');
    const btnPot = document.getElementById('tab-btn-potential');
    const btnInel = document.getElementById('tab-btn-ineligible');
    
    if (elTab) elTab.style.display = tabName === 'eligible' ? 'grid' : 'none';
    if (potTab) potTab.style.display = tabName === 'potential' ? 'grid' : 'none';
    if (inelTab) inelTab.style.display = tabName === 'ineligible' ? 'grid' : 'none';
    
    if (btnEl) btnEl.className = tabName === 'eligible' ? 'btn btn-mint btn-sm' : 'btn btn-outline btn-sm';
    if (btnPot) btnPot.className = tabName === 'potential' ? 'btn btn-amber btn-sm' : 'btn btn-outline btn-sm';
    if (btnInel) btnInel.className = tabName === 'ineligible' ? 'btn btn-secondary btn-sm' : 'btn btn-outline btn-sm';
}

// =========================================================================
// VIEW: PERSONALIZED STUDENT DASHBOARD & TRACKER
// =========================================================================
async function loadStudentDashboard() {
    if (!AppState.user) {
        openAuthModal('login');
        return;
    }
    
    try {
        const res = await fetch('/api/student/dashboard');
        const data = await res.json();
        
        if (data.success) {
            AppState.dashboardData = data;
            renderStudentDashboard(data);
        }
    } catch (err) {
        console.error(err);
        showToast("Error loading student dashboard.", "error");
    }
}

function renderStudentDashboard(data) {
    const container = document.getElementById('view-dashboard');
    if (!container) return;
    
    const m = data.metrics;
    const p = data.profile;
    
    container.innerHTML = `
        <div class="container" style="padding-top: 36px; padding-bottom: 60px;">
            <!-- Student Header Profile Card -->
            <div style="background: linear-gradient(135deg, #ffffff 0%, var(--primary-blue) 100%); border: 1px solid var(--border-light); border-radius: var(--radius-xl); padding: 28px; box-shadow: var(--shadow-sm); display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 20px; margin-bottom: 32px;">
                <div style="display: flex; align-items: center; gap: 20px;">
                    <div style="width: 76px; height: 76px; border-radius: 50%; background: linear-gradient(135deg, var(--muted-blue), #3b82f6); color: #ffffff; display: flex; align-items: center; justify-content: center; font-size: 30px; font-weight: 800; box-shadow: 0 8px 16px rgba(120, 155, 203, 0.4);">
                        ${p.name ? p.name.charAt(0).toUpperCase() : 'S'}
                    </div>
                    <div>
                        <div style="display: flex; align-items: center; gap: 8px;">
                            <h2 style="font-size: 24px; font-weight: 800; color: var(--dark-navy);">${p.name || 'Student'}</h2>
                            <span class="badge badge-mint">Active Student</span>
                        </div>
                        <p style="color: #64748b; font-size: 14px; margin-top: 2px;">
                            📱 +91 ${p.mobile || ''} • 🎓 ${p.education_level || 'Undergraduate'} • ${p.course || 'Degree'}
                        </p>
                        <p style="color: #64748b; font-size: 13px;">
                            🏛️ ${p.institution_name || 'College Not Specified'} • 📍 ${p.state || 'Karnataka'}
                        </p>
                    </div>
                </div>
                <div style="display: flex; gap: 10px;">
                    <button onclick="navigateTo('eligibility')" class="btn btn-primary btn-sm">🎯 Run Eligibility Checker</button>
                    <button onclick="openFeedbackModal()" class="btn btn-secondary btn-sm">⭐ Feedback</button>
                </div>
            </div>
            
            <!-- Dashboard Metric Cards -->
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 36px;">
                <div class="card" style="border-left: 4px solid var(--muted-blue);">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">Total Eligible</div>
                    <div style="font-size: 32px; font-weight: 800; color: #1e3a8a;">${m.eligible_scholarships}</div>
                    <div style="font-size: 12px; color: #64748b;">Schemes you qualify for</div>
                </div>
                <div class="card" style="border-left: 4px solid #10b981;">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">Applied</div>
                    <div style="font-size: 32px; font-weight: 800; color: #10b981;">${m.applied_scholarships}</div>
                    <div style="font-size: 12px; color: #64748b;">Tracked submissions</div>
                </div>
                <div class="card" style="border-left: 4px solid #f59e0b;">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">In Progress</div>
                    <div style="font-size: 32px; font-weight: 800; color: #f59e0b;">${m.pending_applications}</div>
                    <div style="font-size: 12px; color: #64748b;">Documents pending</div>
                </div>
                <div class="card" style="border-left: 4px solid #6366f1;">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">Not Yet Applied</div>
                    <div style="font-size: 32px; font-weight: 800; color: #6366f1;">${m.not_yet_applied}</div>
                    <div style="font-size: 12px; color: #64748b;">Open opportunities</div>
                </div>
                <div class="card" style="border-left: 4px solid #059669;">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">Approved</div>
                    <div style="font-size: 32px; font-weight: 800; color: #059669;">${m.approved_scholarships}</div>
                    <div style="font-size: 12px; color: #64748b;">Sanctioned awards</div>
                </div>
            </div>
            
            <!-- Section 1: Application Progress Tracker -->
            <div style="margin-bottom: 40px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                    <div>
                        <h3 style="font-size: 20px; font-weight: 800;">Application Progress Tracker</h3>
                        <p style="font-size: 13.5px; color: #64748b;">Multi-stage tracking for your scholarship applications</p>
                    </div>
                    <span class="badge badge-blue">IKYA Self-Reported Tracker</span>
                </div>
                
                ${data.tracked_applications.length === 0 ? `
                    <div class="card" style="text-align: center; padding: 36px;">
                        <p style="color: #64748b; margin-bottom: 12px;">You haven't tracked any scholarship applications yet.</p>
                        <button onclick="navigateTo('scholarships')" class="btn btn-secondary btn-sm">Browse Scholarships to Track</button>
                    </div>
                ` : `
                    <div style="display: grid; gap: 16px;">
                        ${data.tracked_applications.map(app => renderTrackerCard(app)).join('')}
                    </div>
                `}
            </div>
            
            <!-- Section 2: Personal Document Storage (Vault) -->
            <div style="margin-bottom: 40px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                    <div>
                        <h3 style="font-size: 20px; font-weight: 800;">Personal Document Storage (Vault)</h3>
                        <p style="font-size: 13.5px; color: #64748b;">Securely upload your certificates once; retrieve and cross-check anytime</p>
                    </div>
                    <button onclick="openUploadDocumentModal()" class="btn btn-primary btn-sm">+ Upload New Document</button>
                </div>
                
                <div class="doc-vault-grid">
                    ${DOCUMENT_TYPES.map(docType => {
                        const existing = data.documents.find(d => d.doc_type === docType);
                        return renderDocVaultSlot(docType, existing);
                    }).join('')}
                </div>
            </div>
            
            <!-- Section 3: Saved / Bookmarked Scholarships -->
            <div style="margin-bottom: 40px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                    <h3 style="font-size: 20px; font-weight: 800;">Saved Scholarships (${data.saved_scholarships.length})</h3>
                </div>
                ${data.saved_scholarships.length === 0 ? `
                    <div class="card" style="text-align: center; color: #64748b; padding: 24px;">No bookmarked scholarships yet. Click ❤️ on any card to save it.</div>
                ` : `
                    <div class="scholarship-grid">
                        ${data.saved_scholarships.map(sch => createScholarshipCard(sch)).join('')}
                    </div>
                `}
            </div>
        </div>
    `;
}

function renderTrackerCard(app) {
    return `
        <div class="card" style="padding: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 12px; margin-bottom: 12px;">
                <div>
                    <h4 style="font-size: 16px; font-weight: 700;">${app.scholarship_name}</h4>
                    <span style="font-size: 12.5px; color: #64748b;">🏛️ ${app.provider_name} • 💰 ${app.amount}</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span class="badge ${app.status === 'Approved' ? 'badge-mint' : (app.status === 'Rejected' ? 'badge-coral' : 'badge-blue')}">
                        ${app.status} (${app.progress_percentage}%)
                    </span>
                    <button onclick="openUpdateTrackerModal(${app.scholarship_id}, '${app.status}', '${app.application_reference_no || ''}', '${app.notes || ''}')" class="btn btn-secondary btn-sm" style="padding: 4px 10px; font-size: 12px;">
                        Update Stage
                    </button>
                    <button onclick="handleUntrackApplication(${app.scholarship_id})" style="background: none; border: none; cursor: pointer; color: #94a3b8; font-size: 16px;" title="Untrack">
                        🗑️
                    </button>
                </div>
            </div>
            
            <!-- Visual Progress Bar -->
            <div class="progress-bar-container">
                <div class="progress-bar-fill" style="width: ${app.progress_percentage}%;"></div>
            </div>
            
            <div style="display: flex; justify-content: space-between; font-size: 11.5px; color: #64748b; margin-top: 6px;">
                <span>Started (20%)</span>
                <span>Personal Info (40%)</span>
                <span>Docs Ready (70%)</span>
                <span>Submitted (100%)</span>
            </div>
            
            ${app.application_reference_no ? `
                <div style="margin-top: 10px; font-size: 12.5px; color: #475569;">
                    Ref / Application No: <strong>${app.application_reference_no}</strong> • Applied: ${app.applied_date || 'N/A'}
                </div>
            ` : ''}
            
            ${app.notes ? `
                <div style="margin-top: 6px; font-size: 12.5px; color: #64748b; font-style: italic;">
                    Notes: "${app.notes}"
                </div>
            ` : ''}
            
            <div style="margin-top: 12px; display: flex; gap: 10px;">
                <button onclick="handleApplyDirect('${app.official_website}', ${app.scholarship_id})" class="btn btn-outline btn-sm" style="padding: 4px 10px; font-size: 12px;">
                    Open Official Portal ↗
                </button>
                <button onclick="openRequiredDocumentsModal(${app.scholarship_id})" class="btn btn-secondary btn-sm" style="padding: 4px 10px; font-size: 12px;">
                    Check Required Docs
                </button>
            </div>
        </div>
    `;
}

function renderDocVaultSlot(docType, doc) {
    if (doc) {
        return `
            <div class="doc-vault-card uploaded">
                <div>
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <span class="badge badge-mint" style="font-size: 11px;">✓ Uploaded</span>
                        <button onclick="handleDeleteDocument(${doc.id})" style="background: none; border: none; cursor: pointer; color: #ef4444; font-size: 14px;" title="Delete">🗑️</button>
                    </div>
                    <h5 style="font-size: 14px; font-weight: 700; margin-top: 8px; margin-bottom: 2px;">${docType}</h5>
                    <p style="font-size: 12px; color: #475569; word-break: break-all;">📄 ${doc.file_name}</p>
                    <span style="font-size: 11px; color: #64748b;">Uploaded: ${doc.upload_date ? doc.upload_date.split(' ')[0] : 'Recently'}</span>
                </div>
                <div style="margin-top: 12px; display: flex; gap: 8px;">
                    <a href="/static/uploads/${doc.file_path}" target="_blank" class="btn btn-mint btn-sm" style="padding: 4px 10px; font-size: 11.5px; text-decoration: none;">Preview 👁️</a>
                    <button onclick="openUploadDocumentModal('${docType}')" class="btn btn-secondary btn-sm" style="padding: 4px 10px; font-size: 11.5px;">Replace</button>
                </div>
            </div>
        `;
    } else {
        return `
            <div class="doc-vault-card">
                <div>
                    <span class="badge badge-amber" style="font-size: 11px;">Not Uploaded</span>
                    <h5 style="font-size: 14px; font-weight: 700; margin-top: 8px; margin-bottom: 2px;">${docType}</h5>
                    <p style="font-size: 11.5px; color: #64748b;">${DOCUMENT_DESCRIPTIONS[docType] || 'Standard identity/academic certificate.'}</p>
                </div>
                <div style="margin-top: 12px;">
                    <button onclick="openUploadDocumentModal('${docType}')" class="btn btn-outline btn-sm" style="width: 100%; padding: 4px 10px; font-size: 12px;">
                        + Upload Now
                    </button>
                </div>
            </div>
        `;
    }
}

// =========================================================================
// MODALS AND ACTIONS
// =========================================================================

// 1. Scholarship Details Modal
async function openScholarshipDetail(scholarshipId) {
    try {
        const res = await fetch(`/api/scholarships/${scholarshipId}`);
        const data = await res.json();
        if (!data.success) return;
        
        const sch = data.scholarship;
        const modalContainer = document.getElementById('modal-container');
        
        modalContainer.innerHTML = `
            <div class="modal-backdrop" onclick="closeModal(event)">
                <div class="modal-content" onclick="event.stopPropagation()">
                    <div class="modal-header">
                        <div>
                            <span class="badge badge-blue" style="margin-bottom: 6px;">${sch.category}</span>
                            <h3 style="font-size: 22px; font-weight: 800; color: var(--dark-navy);">${sch.name}</h3>
                            <span style="font-size: 13.5px; color: #64748b;">🏛️ ${sch.provider_name}</span>
                        </div>
                        <button class="modal-close" onclick="closeModal()">✕</button>
                    </div>
                    
                    <div style="margin-bottom: 20px;">
                        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; background: #f8fafc; padding: 16px; border-radius: var(--radius-md); margin-bottom: 20px;">
                            <div>
                                <span style="font-size: 11px; text-transform: uppercase; color: #64748b; font-weight: 700;">Scholarship Amount</span>
                                <div style="font-size: 16px; font-weight: 800; color: #1e3a8a;">${sch.amount}</div>
                            </div>
                            <div>
                                <span style="font-size: 11px; text-transform: uppercase; color: #64748b; font-weight: 700;">Application Deadline</span>
                                <div style="font-size: 16px; font-weight: 800; color: #b45309;">${sch.deadline || 'Open Scheme'}</div>
                            </div>
                            <div>
                                <span style="font-size: 11px; text-transform: uppercase; color: #64748b; font-weight: 700;">Eligible Level & Courses</span>
                                <div style="font-size: 13.5px; font-weight: 600;">${sch.education_level} • ${sch.eligible_courses}</div>
                            </div>
                            <div>
                                <span style="font-size: 11px; text-transform: uppercase; color: #64748b; font-weight: 700;">Income Limit</span>
                                <div style="font-size: 13.5px; font-weight: 600;">${sch.max_income < 90000000 ? `Max ₹${sch.max_income.toLocaleString()}` : 'No Income Ceiling'}</div>
                            </div>
                        </div>
                        
                        <h4 style="font-size: 16px; font-weight: 700; margin-bottom: 8px;">Detailed Eligibility Criteria</h4>
                        <p style="font-size: 14.5px; color: #334155; line-height: 1.6; margin-bottom: 20px;">${sch.detailed_eligibility}</p>
                        
                        <h4 style="font-size: 16px; font-weight: 700; margin-bottom: 8px;">Application Procedure</h4>
                        <p style="font-size: 14px; color: #475569; line-height: 1.5; margin-bottom: 20px;">${sch.application_procedure}</p>
                        
                        <h4 style="font-size: 16px; font-weight: 700; margin-bottom: 8px;">Required Documents</h4>
                        <ul style="margin-left: 20px; font-size: 13.5px; color: #475569; margin-bottom: 24px;">
                            ${sch.required_documents.map(d => `<li style="margin-bottom: 4px;">${d}</li>`).join('')}
                        </ul>
                    </div>
                    
                    <div style="display: flex; justify-content: space-between; align-items: center; padding-top: 16px; border-top: 1px solid var(--border-subtle);">
                        <button onclick="openRequiredDocumentsModal(${sch.id})" class="btn btn-secondary">
                            📋 View Required Documents Checklist
                        </button>
                        <button onclick="handleApplyDirect('${sch.official_website}', ${sch.id})" class="btn btn-primary btn-lg">
                            Apply on Official Website ↗
                        </button>
                    </div>
                </div>
            </div>
        `;
    } catch (err) {
        console.error(err);
    }
}

// 2. Dynamic Required Documents Checklist with Vault Cross-Check
async function openRequiredDocumentsModal(scholarshipId) {
    if (!AppState.user) {
        openAuthModal('login');
        return;
    }
    
    try {
        const res = await fetch(`/api/documents/cross-check/${scholarshipId}`);
        const data = await res.json();
        if (!data.success) return;
        
        const modalContainer = document.getElementById('modal-container');
        modalContainer.innerHTML = `
            <div class="modal-backdrop" onclick="closeModal(event)">
                <div class="modal-content" onclick="event.stopPropagation()">
                    <div class="modal-header">
                        <div>
                            <span class="badge badge-blue">Document Readiness Checklist</span>
                            <h3 style="font-size: 20px; font-weight: 800; margin-top: 4px;">Vault Cross-Check</h3>
                            <p style="font-size: 13px; color: #64748b;">Comparing required scheme documents with your uploaded vault files</p>
                        </div>
                        <button class="modal-close" onclick="closeModal()">✕</button>
                    </div>
                    
                    <div style="background: ${data.all_ready ? '#f0fdf4' : '#fefce8'}; border: 1px solid ${data.all_ready ? '#86efac' : '#fef08a'}; border-radius: var(--radius-md); padding: 14px; margin-bottom: 20px;">
                        <strong>${data.all_ready ? '✅ You are 100% Ready to Apply!' : `⚠️ ${data.total_required - data.total_available} Missing Document(s)`}</strong>
                        <p style="font-size: 13px; color: #475569; margin-top: 2px;">
                            ${data.total_available} of ${data.total_required} required documents are verified and available in your Document Vault.
                        </p>
                    </div>
                    
                    <div style="display: grid; gap: 12px; margin-bottom: 24px;">
                        ${data.checklist.map(item => `
                            <div style="display: flex; justify-content: space-between; align-items: center; padding: 12px; border: 1px solid var(--border-subtle); border-radius: var(--radius-md); background: #ffffff;">
                                <div>
                                    <h5 style="font-size: 14px; font-weight: 700; margin-bottom: 2px;">${item.document_name}</h5>
                                    <span style="font-size: 12px; color: #64748b;">
                                        ${item.is_available ? `📄 Attached: ${item.uploaded_file}` : '❌ Not uploaded in your vault'}
                                    </span>
                                </div>
                                <div>
                                    ${item.is_available ? `
                                        <span class="badge badge-mint">Ready in Vault</span>
                                    ` : `
                                        <button onclick="openUploadDocumentModal('${item.document_name}')" class="btn btn-outline btn-sm" style="font-size: 11.5px; padding: 3px 8px;">Upload</button>
                                    `}
                                </div>
                            </div>
                        `).join('')}
                    </div>
                    
                    <div style="text-align: right;">
                        <button onclick="closeModal()" class="btn btn-secondary">Close Checklist</button>
                    </div>
                </div>
            </div>
        `;
    } catch (err) {
        console.error(err);
    }
}

// 3. Apply Now Redirection & Auto-Tracker Prompt
function handleApplyDirect(officialUrl, scholarshipId) {
    // Open genuine verified official URL in a new window/tab
    window.open(officialUrl, '_blank', 'noopener,noreferrer');
    
    // Prompt to track if logged in
    if (AppState.user) {
        setTimeout(() => {
            if (confirm("You have been redirected to the official scholarship portal! Would you like to record this application in your IKYA Application Tracker?")) {
                openUpdateTrackerModal(scholarshipId, 'Application Started');
            }
        }, 1000);
    }
}

// 4. Update Tracker Modal
function openUpdateTrackerModal(scholarshipId, defaultStatus = 'Application Started', defaultRef = '', defaultNotes = '') {
    const modalContainer = document.getElementById('modal-container');
    modalContainer.innerHTML = `
        <div class="modal-backdrop" onclick="closeModal(event)">
            <div class="modal-content" onclick="event.stopPropagation()">
                <div class="modal-header">
                    <h3 style="font-size: 18px; font-weight: 800;">Update Application Progress</h3>
                    <button class="modal-close" onclick="closeModal()">✕</button>
                </div>
                
                <form onsubmit="handleSaveTracker(event, ${scholarshipId})">
                    <div class="form-group">
                        <label class="form-label">Current Application Stage</label>
                        <select id="tracker-status-select" class="form-control">
                            <option value="Application Started" ${defaultStatus === 'Application Started' ? 'selected' : ''}>Application Started (20%)</option>
                            <option value="Personal Information Completed" ${defaultStatus === 'Personal Information Completed' ? 'selected' : ''}>Personal Information Completed (40%)</option>
                            <option value="Documents Uploaded" ${defaultStatus === 'Documents Uploaded' ? 'selected' : ''}>Documents Uploaded (70%)</option>
                            <option value="Application Submitted" ${defaultStatus === 'Application Submitted' ? 'selected' : ''}>Application Submitted (100%)</option>
                            <option value="Under Verification" ${defaultStatus === 'Under Verification' ? 'selected' : ''}>Under Verification by Authority</option>
                            <option value="Approved" ${defaultStatus === 'Approved' ? 'selected' : ''}>Approved & Sanctioned ✅</option>
                            <option value="Rejected" ${defaultStatus === 'Rejected' ? 'selected' : ''}>Rejected / Ineligible ❌</option>
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">Official Application / Registration Reference Number (Optional)</label>
                        <input type="text" id="tracker-ref-input" class="form-control" placeholder="e.g. NSP/2026/849204 or SSP-29384" value="${defaultRef}">
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">Personal Tracking Notes</label>
                        <textarea id="tracker-notes-input" class="form-control" rows="3" placeholder="e.g. Applied via official portal; waiting for college nodal officer verification.">${defaultNotes}</textarea>
                    </div>
                    
                    <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 20px;">
                        <button type="button" onclick="closeModal()" class="btn btn-outline">Cancel</button>
                        <button type="submit" class="btn btn-primary">Save to Tracker</button>
                    </div>
                </form>
            </div>
        </div>
    `;
}

async function handleSaveTracker(event, scholarshipId) {
    event.preventDefault();
    const status = document.getElementById('tracker-status-select').value;
    const ref = document.getElementById('tracker-ref-input').value.trim();
    const notes = document.getElementById('tracker-notes-input').value.trim();
    
    try {
        const res = await fetch('/api/student/track-application', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                scholarship_id: scholarshipId,
                status: status,
                application_reference_no: ref,
                notes: notes
            })
        });
        const data = await res.json();
        if (data.success) {
            closeModal();
            showToast(data.message, 'success');
            if (AppState.currentView === 'dashboard') {
                loadStudentDashboard();
            }
        }
    } catch (err) {
        console.error(err);
    }
}

async function handleUntrackApplication(scholarshipId) {
    if (!confirm("Are you sure you want to stop tracking this scholarship?")) return;
    try {
        const res = await fetch(`/api/student/track-application/${scholarshipId}`, { method: 'DELETE' });
        const data = await res.json();
        if (data.success) {
            showToast(data.message, 'info');
            loadStudentDashboard();
        }
    } catch (err) {
        console.error(err);
    }
}

// 5. Bookmark / Save Scholarship
async function toggleSaveScholarship(scholarshipId, event) {
    if (event) event.stopPropagation();
    if (!AppState.user) {
        openAuthModal('login');
        return;
    }
    
    try {
        const res = await fetch('/api/student/save-scholarship', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ scholarship_id: scholarshipId })
        });
        const data = await res.json();
        if (data.success) {
            showToast(data.message, 'info');
            if (AppState.currentView === 'dashboard') loadStudentDashboard();
            else filterScholarships();
        }
    } catch (err) {
        console.error(err);
    }
}

// 6. Upload Document Modal
function openUploadDocumentModal(preselectedType = '') {
    if (!AppState.user) {
        openAuthModal('login');
        return;
    }
    
    const modalContainer = document.getElementById('modal-container');
    modalContainer.innerHTML = `
        <div class="modal-backdrop" onclick="closeModal(event)">
            <div class="modal-content" onclick="event.stopPropagation()">
                <div class="modal-header">
                    <div>
                        <span class="badge badge-mint">Secure Document Vault</span>
                        <h3 style="font-size: 19px; font-weight: 800; margin-top: 4px;">Upload Document</h3>
                    </div>
                    <button class="modal-close" onclick="closeModal()">✕</button>
                </div>
                
                <form onsubmit="handleDocumentUpload(event)" enctype="multipart/form-data">
                    <div class="form-group">
                        <label class="form-label">Document Category / Type</label>
                        <select id="upload-doc-type" class="form-control" required>
                            ${DOCUMENT_TYPES.map(dt => `
                                <option value="${dt}" ${dt === preselectedType ? 'selected' : ''}>${dt}</option>
                            `).join('')}
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">Select File (PDF, PNG, JPG - Max 16MB)</label>
                        <input type="file" id="upload-file-input" class="form-control" accept=".pdf,.png,.jpg,.jpeg" required>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">Document Expiry Date (Optional, e.g. for Income Certificate)</label>
                        <input type="date" id="upload-doc-expiry" class="form-control">
                    </div>
                    
                    <div style="background: #f8fafc; border-radius: var(--radius-sm); padding: 12px; font-size: 12.5px; color: #64748b; margin-bottom: 20px;">
                        🔒 <strong>Privacy Guarantee:</strong> Documents stored in IKYA Vault are encrypted and stored in private local storage. They are never shared publicly.
                    </div>
                    
                    <div style="display: flex; justify-content: flex-end; gap: 10px;">
                        <button type="button" onclick="closeModal()" class="btn btn-outline">Cancel</button>
                        <button type="submit" id="btn-upload-file" class="btn btn-primary">Upload to Vault 📤</button>
                    </div>
                </form>
            </div>
        </div>
    `;
}

async function handleDocumentUpload(event) {
    event.preventDefault();
    const docType = document.getElementById('upload-doc-type').value;
    const fileInput = document.getElementById('upload-file-input');
    const expiry = document.getElementById('upload-doc-expiry').value;
    
    if (!fileInput.files || fileInput.files.length === 0) {
        showToast("Please choose a file.", "error");
        return;
    }
    
    const formData = new FormData();
    formData.append('doc_type', docType);
    formData.append('file', fileInput.files[0]);
    formData.append('expiry_date', expiry);
    
    const btn = document.getElementById('btn-upload-file');
    btn.disabled = true;
    btn.textContent = "Uploading... ⏳";
    
    try {
        const res = await fetch('/api/documents/upload', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        if (data.success) {
            closeModal();
            showToast(data.message, 'success');
            if (AppState.currentView === 'dashboard') {
                loadStudentDashboard();
            }
        } else {
            showToast(data.message || 'Upload error', 'error');
        }
    } catch (err) {
        console.error(err);
        showToast("File upload failed.", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "Upload to Vault 📤";
    }
}

async function handleDeleteDocument(docId) {
    if (!confirm("Are you sure you want to delete this document from your vault?")) return;
    try {
        const res = await fetch(`/api/documents/${docId}`, { method: 'DELETE' });
        const data = await res.json();
        if (data.success) {
            showToast(data.message, 'info');
            loadStudentDashboard();
        }
    } catch (err) {
        console.error(err);
    }
}

// 7. Notification Center Modal
async function openNotificationModal() {
    try {
        const res = await fetch('/api/notifications');
        const data = await res.json();
        if (!data.success) return;
        
        const modalContainer = document.getElementById('modal-container');
        modalContainer.innerHTML = `
            <div class="modal-backdrop" onclick="closeModal(event)">
                <div class="modal-content" onclick="event.stopPropagation()">
                    <div class="modal-header">
                        <div>
                            <span class="badge badge-blue">Notification Center</span>
                            <h3 style="font-size: 19px; font-weight: 800; margin-top: 4px;">Recent Alerts</h3>
                        </div>
                        <button class="modal-close" onclick="closeModal()">✕</button>
                    </div>
                    
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                        <span style="font-size: 13px; color: #64748b;">${data.notifications.length} Total Alerts</span>
                        <button onclick="handleMarkAllNotificationsRead()" class="btn btn-outline btn-sm" style="font-size: 12px; padding: 4px 10px;">Mark All Read</button>
                    </div>
                    
                    <div style="display: grid; gap: 10px; max-height: 400px; overflow-y: auto;">
                        ${data.notifications.length === 0 ? `
                            <p style="text-align: center; color: #64748b; padding: 24px;">No notifications yet.</p>
                        ` : data.notifications.map(n => `
                            <div style="background: ${n.is_read ? '#f8fafc' : '#eff6ff'}; border: 1px solid var(--border-subtle); padding: 12px 16px; border-radius: var(--radius-md);">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                                    <strong style="font-size: 14px; color: var(--dark-navy);">${n.title}</strong>
                                    <span style="font-size: 11px; color: #94a3b8;">${n.created_at ? n.created_at.split(' ')[0] : 'Today'}</span>
                                </div>
                                <p style="font-size: 13px; color: #475569; margin-bottom: 6px;">${n.message}</p>
                                ${n.link ? `<a href="${n.link}" onclick="closeModal()" style="font-size: 12px; font-weight: 600;">View Scheme / Checker →</a>` : ''}
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>
        `;
    } catch (err) {
        console.error(err);
    }
}

async function handleMarkAllNotificationsRead() {
    try {
        await fetch('/api/notifications/mark-all-read', { method: 'POST' });
        checkAuthStatus();
        closeModal();
        showToast("All notifications marked as read.", "info");
    } catch (err) {
        console.error(err);
    }
}

// 8. Feedback Modal
function openFeedbackModal() {
    const modalContainer = document.getElementById('modal-container');
    modalContainer.innerHTML = `
        <div class="modal-backdrop" onclick="closeModal(event)">
            <div class="modal-content" onclick="event.stopPropagation()">
                <div class="modal-header">
                    <div>
                        <span class="badge badge-lavender">Optional Student Feedback</span>
                        <h3 style="font-size: 20px; font-weight: 800; margin-top: 4px;">Help Us Improve IKYA SCHOLARS</h3>
                    </div>
                    <button class="modal-close" onclick="closeModal()">✕</button>
                </div>
                
                <form onsubmit="handleSubmitFeedback(event)">
                    <div class="form-group">
                        <label class="form-label">1. Overall, was IKYA SCHOLARS helpful to you?</label>
                        <div style="display: flex; gap: 12px; font-size: 28px; cursor: pointer;" id="feedback-stars">
                            <span onclick="setRating(1)">⭐</span>
                            <span onclick="setRating(2)">⭐</span>
                            <span onclick="setRating(3)">⭐</span>
                            <span onclick="setRating(4)">⭐</span>
                            <span onclick="setRating(5)">⭐</span>
                        </div>
                        <input type="hidden" id="feedback-rating" value="5">
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">2. Was the Smart Eligibility Checker easy to use?</label>
                        <select id="fb-easy" class="form-control">
                            <option value="Very Easy">Very Easy</option>
                            <option value="Easy">Easy</option>
                            <option value="Neutral">Neutral</option>
                            <option value="Difficult">Difficult</option>
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">3. Did you find suitable scholarships matching your qualification?</label>
                        <select id="fb-suitable" class="form-control">
                            <option value="Yes">Yes, found great matches</option>
                            <option value="Partially">Partially suitable</option>
                            <option value="No">No matching schemes</option>
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">4. Was the eligibility and document information clear?</label>
                        <select id="fb-clear" class="form-control">
                            <option value="Very Clear">Very Clear & Transparent</option>
                            <option value="Clear">Clear</option>
                            <option value="Needs More Details">Needs More Details</option>
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">5. What improvements would you suggest? (Optional)</label>
                        <textarea id="fb-suggestions" class="form-control" rows="3" placeholder="Tell us what new features or scholarships you'd like to see..."></textarea>
                    </div>
                    
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 24px;">
                        <button type="button" onclick="closeModal()" class="btn btn-outline">Skip Feedback</button>
                        <button type="submit" class="btn btn-primary">Submit Feedback</button>
                    </div>
                </form>
            </div>
        </div>
    `;
}

function setRating(r) {
    document.getElementById('feedback-rating').value = r;
    const stars = document.getElementById('feedback-stars').children;
    for (let i = 0; i < 5; i++) {
        stars[i].style.opacity = i < r ? '1' : '0.3';
    }
}

async function handleSubmitFeedback(event) {
    event.preventDefault();
    const rating = document.getElementById('feedback-rating').value;
    const easy = document.getElementById('fb-easy').value;
    const suitable = document.getElementById('fb-suitable').value;
    const clear = document.getElementById('fb-clear').value;
    const suggestions = document.getElementById('fb-suggestions').value.trim();
    
    try {
        await fetch('/api/feedback', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                rating: rating,
                easy_to_use: easy,
                found_scholarships: suitable,
                information_clear: clear,
                suggestions: suggestions
            })
        });
        closeModal();
        showToast("Thank you for your valuable feedback!", "success");
    } catch (err) {
        console.error(err);
    }
}

// 9. Auth Modal (Login / Register / Forgot Password)
function openAuthModal(mode = 'login') {
    AppState.authContext.mode = mode;
    const modalContainer = document.getElementById('modal-container');
    
    modalContainer.innerHTML = `
        <div class="modal-backdrop" onclick="closeModal(event)">
            <div class="modal-content" onclick="event.stopPropagation()" style="max-width: 480px;">
                <div class="modal-header">
                    <div>
                        <span class="badge badge-blue">Student & Admin Portal</span>
                        <h3 style="font-size: 22px; font-weight: 800; margin-top: 4px;" id="auth-modal-title">
                            ${mode === 'login' ? 'Login to Your Portal' : 'Student Registration'}
                        </h3>
                    </div>
                    <button class="modal-close" onclick="closeModal()">✕</button>
                </div>
                
                <!-- Auth Forms Container -->
                <div id="auth-form-body">
                    ${mode === 'login' ? renderLoginForm() : renderRegisterForm()}
                </div>
            </div>
        </div>
    `;
}

function renderLoginForm() {
    return `
        <form onsubmit="handleLoginSubmit(event)">
            <div id="auth-login-error" style="display: none; background: #fef2f2; border: 1px solid #fecaca; color: #991b1b; padding: 10px 12px; border-radius: var(--radius-md); font-size: 13px; font-weight: 600; margin-bottom: 16px;"></div>
            
            <div class="form-group">
                <label class="form-label">Registered Full Name</label>
                <input type="text" id="auth-login-name" class="form-control" placeholder="Enter your registered full name" required autofocus>
            </div>
            
            <div class="form-group">
                <label class="form-label">Password</label>
                <input type="password" id="auth-login-password" class="form-control" placeholder="Enter your password" required>
            </div>
            
            <div style="display: flex; justify-content: flex-end; margin-bottom: 20px;">
                <a href="javascript:void(0)" onclick="renderForgotPasswordForm()" style="font-size: 12.5px; font-weight: 600;">Forgot Password?</a>
            </div>
            
            <button type="submit" id="btn-login-submit" class="btn btn-primary" style="width: 100%; margin-bottom: 16px;">
                Login to Portal 🔓
            </button>
            
            <div style="text-align: center; font-size: 13.5px; color: #64748b;">
                Don't have an account? <a href="javascript:void(0)" onclick="switchAuthMode('register')" style="font-weight: 700;">Register Now</a>
            </div>
        </form>
    `;
}

function renderRegisterForm() {
    return `
        <form onsubmit="handleRegisterSubmit(event)">
            <div id="auth-reg-error" style="display: none; background: #fef2f2; border: 1px solid #fecaca; color: #991b1b; padding: 10px 12px; border-radius: var(--radius-md); font-size: 13px; font-weight: 600; margin-bottom: 16px;"></div>
            
            <div class="form-group">
                <label class="form-label">Full Name</label>
                <input type="text" id="auth-reg-name" class="form-control" placeholder="e.g. Rahul Patil" required>
            </div>
            
            <div class="form-group">
                <label class="form-label">10-Digit Mobile Number</label>
                <div style="display: flex;">
                    <span style="display: inline-flex; align-items: center; padding: 0 12px; background: #f1f5f9; border: 1.5px solid #d1d5db; border-right: none; border-radius: var(--radius-md) 0 0 var(--radius-md); font-weight: 600; color: #64748b;">+91</span>
                    <input type="tel" id="auth-reg-mobile" class="form-control" style="border-radius: 0 var(--radius-md) var(--radius-md) 0;" placeholder="98XXXXXXXX" pattern="[0-9]{10}" maxlength="10" required>
                </div>
            </div>
            
            <div class="form-group">
                <label class="form-label">Create Password (Min 6 chars)</label>
                <input type="password" id="auth-reg-password" class="form-control" placeholder="Create password" minlength="6" required>
            </div>
            
            <div class="form-group">
                <label class="form-label">Confirm Password</label>
                <input type="password" id="auth-reg-confirm" class="form-control" placeholder="Confirm password" minlength="6" required>
            </div>
            
            <button type="submit" id="btn-reg-submit" class="btn btn-primary" style="width: 100%; margin-bottom: 16px;">
                Get Verification SMS OTP 📲
            </button>
            
            <div style="text-align: center; font-size: 13.5px; color: #64748b;">
                Already registered? <a href="javascript:void(0)" onclick="switchAuthMode('login')" style="font-weight: 700;">Login Here</a>
            </div>
        </form>
    `;
}

function renderOtpVerificationForm(mobile, purpose, devOtp = null, smsMode = 'live') {
    const isMock = smsMode === 'mock';
    return `
        <form onsubmit="handleOtpSubmit(event, '${mobile}', '${purpose}')">
            <div style="text-align: center; margin-bottom: 20px;">
                <div style="font-size: 40px; margin-bottom: 8px;">📲</div>
                <h4 style="font-size: 18px; font-weight: 800;">Verify Registration OTP</h4>
                <p style="font-size: 13.5px; color: #64748b;">
                    ${isMock ? 
                        `An OTP was generated for <strong>+91 ${mobile}</strong>. Enter the OTP manually below to complete registration.` :
                        `Enter the 6-digit OTP code sent via SMS to <strong>+91 ${mobile}</strong>.`
                    }
                </p>
                ${isMock && devOtp ? `
                    <div id="demo-sms-notice" style="margin-top: 10px; background: #fef9c3; border: 1px solid #facc15; padding: 10px 12px; border-radius: 8px; font-size: 12.5px; color: #854d0e; text-align: left;">
                        ℹ️ <strong>Local Demo SMS Mode:</strong> No live SMS gateway API key (Fast2SMS/Twilio) is configured on this server, so carrier SMS cannot reach your phone.<br>
                        Your verification OTP is <strong style="letter-spacing: 2px; font-size: 14px;">${devOtp}</strong> — please enter it yourself below.
                    </div>
                ` : ''}
            </div>
            
            <div id="auth-otp-error" style="display: none; background: #fef2f2; border: 1.5px solid #ef4444; color: #991b1b; padding: 10px 12px; border-radius: var(--radius-md); font-size: 13px; font-weight: 700; margin-bottom: 14px; text-align: center;"></div>
            
            <div class="form-group">
                <label class="form-label" style="text-align: center; display: block;">Enter 6-Digit OTP</label>
                <input type="text" id="auth-otp-input" class="form-control" style="text-align: center; font-size: 24px; letter-spacing: 8px; font-weight: 800;" placeholder="------" maxlength="6" pattern="[0-9]{6}" autocomplete="one-time-code" required autofocus value="">
            </div>
            
            <button type="submit" id="btn-otp-submit" class="btn btn-primary" style="width: 100%; margin-bottom: 16px;">
                Verify OTP & Create Account 🚀
            </button>
            
            <div style="text-align: center; font-size: 12.5px; color: #64748b;">
                Didn't receive the SMS? <a href="javascript:void(0)" onclick="resendOtp('${mobile}', '${purpose}')" id="resend-otp-btn">Resend OTP</a>
            </div>
        </form>
    `;
}

function renderForgotPasswordForm() {
    const titleEl = document.getElementById('auth-modal-title');
    const bodyEl = document.getElementById('auth-form-body');
    if (titleEl) titleEl.textContent = 'Reset Your Password';
    if (!bodyEl) return;
    
    bodyEl.innerHTML = `
        <form onsubmit="handleForgotPasswordSubmit(event)">
            <div id="auth-forgot-error" style="display: none; background: #fef2f2; border: 1px solid #fecaca; color: #991b1b; padding: 10px 12px; border-radius: var(--radius-md); font-size: 13px; font-weight: 600; margin-bottom: 16px;"></div>
            <p style="font-size: 13.5px; color: #64748b; margin-bottom: 16px;">
                Enter your registered 10-digit mobile number to receive a password reset OTP.
            </p>
            <div class="form-group">
                <label class="form-label">Registered 10-Digit Mobile Number</label>
                <div style="display: flex;">
                    <span style="display: inline-flex; align-items: center; padding: 0 12px; background: #f1f5f9; border: 1.5px solid #d1d5db; border-right: none; border-radius: var(--radius-md) 0 0 var(--radius-md); font-weight: 600; color: #64748b;">+91</span>
                    <input type="tel" id="auth-forgot-mobile" class="form-control" style="border-radius: 0 var(--radius-md) var(--radius-md) 0;" placeholder="98XXXXXXXX" pattern="[0-9]{10}" maxlength="10" required>
                </div>
            </div>
            <button type="submit" id="btn-forgot-submit" class="btn btn-primary" style="width: 100%; margin-bottom: 16px;">
                Send Reset OTP 📲
            </button>
            <div style="text-align: center; font-size: 13.5px; color: #64748b;">
                Remembered your password? <a href="javascript:void(0)" onclick="switchAuthMode('login')" style="font-weight: 700;">Back to Login</a>
            </div>
        </form>
    `;
}

async function handleForgotPasswordSubmit(event) {
    event.preventDefault();
    const mobile = document.getElementById('auth-forgot-mobile').value.trim();
    const errEl = document.getElementById('auth-forgot-error');
    const btn = document.getElementById('btn-forgot-submit');
    if (errEl) errEl.style.display = 'none';
    btn.disabled = true;
    btn.textContent = "Sending OTP... ⏳";
    
    try {
        const res = await fetch('/api/auth/forgot-password-otp', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mobile })
        });
        const data = await res.json();
        if (data.success) {
            showToast(data.message, "success");
            const isMock = data.sms_mode === 'mock';
            document.getElementById('auth-form-body').innerHTML = `
                <form onsubmit="handleResetPasswordSubmit(event, '${mobile}')">
                    <p style="font-size: 13px; color: #64748b; margin-bottom: 12px;">
                        Enter the OTP sent to <strong>+91 ${mobile}</strong> and choose a new password.
                    </p>
                    ${isMock && data.dev_otp ? `
                        <div style="margin-bottom: 12px; background: #fef9c3; border: 1px solid #facc15; padding: 8px 12px; border-radius: 6px; font-size: 12.5px; color: #854d0e;">
                            ℹ️ Demo SMS Mode OTP: <strong>${data.dev_otp}</strong> — enter it manually below.
                        </div>
                    ` : ''}
                    <div id="auth-reset-error" style="display: none; background: #fef2f2; border: 1.5px solid #ef4444; color: #991b1b; padding: 10px 12px; border-radius: var(--radius-md); font-size: 13px; font-weight: 700; margin-bottom: 12px;"></div>
                    <div class="form-group">
                        <label class="form-label">6-Digit OTP</label>
                        <input type="text" id="auth-reset-otp" class="form-control" maxlength="6" pattern="[0-9]{6}" placeholder="Enter 6-digit OTP" required value="">
                    </div>
                    <div class="form-group">
                        <label class="form-label">New Password (Min 6 chars)</label>
                        <input type="password" id="auth-reset-password" class="form-control" minlength="6" placeholder="Create new password" required>
                    </div>
                    <button type="submit" id="btn-reset-submit" class="btn btn-primary" style="width: 100%; margin-bottom: 12px;">Reset Password</button>
                    <div style="text-align: center; font-size: 13px;"><a href="javascript:void(0)" onclick="switchAuthMode('login')">Back to Login</a></div>
                </form>
            `;
        } else {
            if (errEl) {
                errEl.textContent = data.message || "Could not send reset OTP.";
                errEl.style.display = 'block';
            }
            showToast(data.message || "Error", "error");
        }
    } catch (err) {
        console.error(err);
        showToast("Request failed.", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "Send Reset OTP 📲";
    }
}

async function handleResetPasswordSubmit(event, mobile) {
    event.preventDefault();
    const otp = document.getElementById('auth-reset-otp').value.trim();
    const new_password = document.getElementById('auth-reset-password').value.trim();
    const errEl = document.getElementById('auth-reset-error');
    const btn = document.getElementById('btn-reset-submit');
    if (errEl) errEl.style.display = 'none';
    btn.disabled = true;
    btn.textContent = "Updating Password... ⏳";
    
    try {
        const res = await fetch('/api/auth/reset-password', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mobile, otp, new_password })
        });
        const data = await res.json();
        if (data.success) {
            showToast(data.message, "success");
            switchAuthMode('login');
        } else {
            const msg = data.message || "OTP is wrong. Please fill the correct one.";
            if (errEl) {
                errEl.textContent = msg;
                errEl.style.display = 'block';
            }
            const otpEl = document.getElementById('auth-reset-otp');
            if (otpEl) { otpEl.value = ''; otpEl.focus(); }
            showToast(msg, "error");
        }
    } catch (err) {
        console.error(err);
        showToast("Reset failed.", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "Reset Password";
    }
}

function switchAuthMode(mode) {
    AppState.authContext.mode = mode;
    const titleEl = document.getElementById('auth-modal-title');
    const bodyEl = document.getElementById('auth-form-body');
    if (titleEl) titleEl.textContent = mode === 'login' ? 'Login to Your Portal' : 'Student Registration';
    if (bodyEl) bodyEl.innerHTML = mode === 'login' ? renderLoginForm() : renderRegisterForm();
}

async function handleLoginSubmit(event) {
    event.preventDefault();
    const name = document.getElementById('auth-login-name').value.trim();
    const password = document.getElementById('auth-login-password').value.trim();
    const errEl = document.getElementById('auth-login-error');
    if (errEl) errEl.style.display = 'none';
    
    const btn = document.getElementById('btn-login-submit');
    btn.disabled = true;
    btn.textContent = "Logging in... ⏳";
    
    try {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, password })
        });
        const data = await res.json();
        
        if (data.success) {
            closeModal();
            showToast(data.message || "Login successful!", "success");
            await checkAuthStatus();
            
            if (data.user.role === 'admin') {
                navigateTo('admin');
            } else {
                navigateTo('dashboard');
            }
        } else {
            const msg = data.message || "Invalid name or password.";
            if (errEl) {
                errEl.textContent = msg;
                errEl.style.display = 'block';
            }
            showToast(msg, "error");
        }
    } catch (err) {
        console.error(err);
        showToast("Login request failed.", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "Login to Portal 🔓";
    }
}

async function handleRegisterSubmit(event) {
    event.preventDefault();
    const name = document.getElementById('auth-reg-name').value.trim();
    const mobile = document.getElementById('auth-reg-mobile').value.trim();
    const password = document.getElementById('auth-reg-password').value.trim();
    const confirm = document.getElementById('auth-reg-confirm').value.trim();
    const errEl = document.getElementById('auth-reg-error');
    if (errEl) errEl.style.display = 'none';
    
    if (password !== confirm) {
        const msg = "Passwords do not match.";
        if (errEl) { errEl.textContent = msg; errEl.style.display = 'block'; }
        showToast(msg, "error");
        return;
    }
    
    AppState.authContext.name = name;
    AppState.authContext.mobile = mobile;
    AppState.authContext.password = password;
    
    const btn = document.getElementById('btn-reg-submit');
    btn.disabled = true;
    btn.textContent = "Sending Verification SMS OTP... ⏳";
    
    try {
        const res = await fetch('/api/auth/register-otp', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, mobile, password })
        });
        const data = await res.json();
        
        if (data.success) {
            showToast(data.message, "success");
            document.getElementById('auth-form-body').innerHTML = renderOtpVerificationForm(
                data.mobile || mobile,
                'register',
                data.dev_otp || null,
                data.sms_mode || 'mock'
            );
        } else {
            const msg = data.message || "Registration failed.";
            if (errEl) { errEl.textContent = msg; errEl.style.display = 'block'; }
            showToast(msg, "error");
        }
    } catch (err) {
        console.error(err);
        showToast("Registration error.", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "Get Verification SMS OTP 📲";
    }
}

async function handleOtpSubmit(event, mobile, purpose) {
    event.preventDefault();
    const otpInput = document.getElementById('auth-otp-input');
    const otp = otpInput ? otpInput.value.trim() : '';
    const errEl = document.getElementById('auth-otp-error');
    if (errEl) errEl.style.display = 'none';
    
    if (!otp || otp.length !== 6) {
        const msg = "Please enter the 6-digit OTP code.";
        if (errEl) { errEl.textContent = msg; errEl.style.display = 'block'; }
        showToast(msg, "error");
        return;
    }
    
    const btn = document.getElementById('btn-otp-submit');
    btn.disabled = true;
    btn.textContent = "Verifying OTP... ⏳";
    
    try {
        let endpoint = '/api/auth/verify-register-otp';
        let payload = {
            mobile,
            otp,
            name: AppState.authContext.name,
            password: AppState.authContext.password
        };
        
        if (purpose === 'login') {
            endpoint = '/api/auth/verify-login-otp';
            payload = { mobile, otp };
        }
        
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        if (data.success) {
            closeModal();
            showToast(data.message, "success");
            await checkAuthStatus();
            
            if (data.user.role === 'admin') {
                navigateTo('admin');
            } else {
                navigateTo('dashboard');
            }
        } else {
            const msg = data.message || "OTP is wrong. Please fill the correct one.";
            if (errEl) {
                errEl.textContent = msg;
                errEl.style.display = 'block';
            }
            if (otpInput) {
                otpInput.value = '';
                otpInput.focus();
            }
            showToast(msg, "error");
        }
    } catch (err) {
        console.error(err);
        showToast("OTP verification failed.", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "Verify OTP & Create Account 🚀";
    }
}

async function resendOtp(mobile, purpose) {
    const errEl = document.getElementById('auth-otp-error');
    if (errEl) errEl.style.display = 'none';
    try {
        const res = await fetch('/api/auth/resend-otp', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mobile, purpose })
        });
        const data = await res.json();
        if (data.success) {
            showToast(data.message || "New OTP sent via SMS.", "info");
            const notice = document.getElementById('demo-sms-notice');
            if (notice && data.sms_mode === 'mock' && data.dev_otp) {
                notice.innerHTML = `ℹ️ <strong>Local Demo SMS Mode:</strong> New OTP generated for +91 ${mobile}: <strong style="letter-spacing: 2px; font-size: 14px;">${data.dev_otp}</strong> — please enter it yourself below.`;
            }
            const input = document.getElementById('auth-otp-input');
            if (input) {
                input.value = '';
                input.focus();
            }
        } else {
            showToast(data.message || "Failed to resend OTP.", "error");
        }
    } catch (err) {
        console.error(err);
        showToast("Could not resend OTP.", "error");
    }
}

function closeModal(event) {
    if (event && event.target !== event.currentTarget) return;
    const container = document.getElementById('modal-container');
    if (container) container.innerHTML = '';
}

// =========================================================================
// VIEW: ADMINISTRATOR DASHBOARD
// =========================================================================
async function loadAdminDashboard() {
    if (!AppState.user || AppState.user.role !== 'admin') {
        showToast("Administrator authorization required.", "error");
        navigateTo('home');
        return;
    }
    
    try {
        const res = await fetch('/api/admin/stats');
        const data = await res.json();
        
        if (data.success) {
            renderAdminDashboard(data.stats);
        }
    } catch (err) {
        console.error(err);
    }
}

function renderAdminDashboard(stats) {
    const container = document.getElementById('view-admin');
    if (!container) return;
    
    container.innerHTML = `
        <div class="container" style="padding-top: 36px; padding-bottom: 60px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 28px; flex-wrap: wrap; gap: 16px;">
                <div>
                    <span class="badge badge-lavender">Platform Administration</span>
                    <h2 style="font-size: 26px; font-weight: 800; color: var(--dark-navy); margin-top: 4px;">IKYA SCHOLARS Administrator Control Center</h2>
                </div>
                <div style="display: flex; gap: 10px;">
                    <button onclick="openAdminAddScholarshipModal()" class="btn btn-primary btn-sm">+ Add New Scholarship</button>
                    <button onclick="openBroadcastModal()" class="btn btn-secondary btn-sm">📢 Broadcast Notification</button>
                </div>
            </div>
            
            <!-- Platform Metrics -->
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 36px;">
                <div class="card" style="border-left: 4px solid var(--muted-blue);">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">Total Active Scholarships</div>
                    <div style="font-size: 32px; font-weight: 800; color: #1e3a8a;">${stats.total_scholarships}</div>
                    <div style="font-size: 12px; color: #10b981;">100% Verified Schemes</div>
                </div>
                <div class="card" style="border-left: 4px solid #10b981;">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">Registered Students</div>
                    <div style="font-size: 32px; font-weight: 800; color: #10b981;">${stats.total_students}</div>
                    <div style="font-size: 12px; color: #64748b;">SMS Verified Profiles</div>
                </div>
                <div class="card" style="border-left: 4px solid #f59e0b;">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">Applications Tracked</div>
                    <div style="font-size: 32px; font-weight: 800; color: #f59e0b;">${stats.total_applications_tracked}</div>
                    <div style="font-size: 12px; color: #64748b;">In-Progress Submissions</div>
                </div>
                <div class="card" style="border-left: 4px solid #8b5cf6;">
                    <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase;">Feedback Received</div>
                    <div style="font-size: 32px; font-weight: 800; color: #8b5cf6;">${stats.total_feedback_submissions}</div>
                    <div style="font-size: 12px; color: #64748b;">Student Ratings</div>
                </div>
            </div>
            
            <!-- Admin Tabs -->
            <div style="display: flex; gap: 12px; margin-bottom: 24px; border-bottom: 1px solid #e2e8f0; padding-bottom: 12px;">
                <button onclick="switchAdminTab('scholarships')" id="admin-tab-btn-sch" class="btn btn-secondary btn-sm" style="font-weight: 700;">Scholarships Manager</button>
                <button onclick="switchAdminTab('students')" id="admin-tab-btn-stu" class="btn btn-outline btn-sm" style="font-weight: 700;">Registered Students</button>
                <button onclick="switchAdminTab('feedback')" id="admin-tab-btn-fb" class="btn btn-outline btn-sm" style="font-weight: 700;">Student Feedback</button>
            </div>
            
            <div id="admin-content-scholarships">
                ${renderAdminScholarshipsTable()}
            </div>
            
            <div id="admin-content-students" style="display: none;">
                <div id="admin-students-container" style="text-align: center; padding: 20px;">Loading students...</div>
            </div>
            
            <div id="admin-content-feedback" style="display: none;">
                <div id="admin-feedback-container" style="text-align: center; padding: 20px;">Loading feedback...</div>
            </div>
        </div>
    `;
}

function renderAdminScholarshipsTable() {
    return `
        <div class="card" style="padding: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                <h4 style="font-size: 17px; font-weight: 700;">Database Inventory (${AppState.scholarships.length} Entries)</h4>
                <input type="text" onkeyup="filterAdminScholarshipTable(this.value)" placeholder="Search database entries..." class="form-control" style="max-width: 300px; padding: 6px 12px;">
            </div>
            <div style="overflow-x: auto;">
                <table style="width: 100%; border-collapse: collapse; font-size: 13.5px;" id="admin-sch-table">
                    <thead>
                        <tr style="background: #f8fafc; border-bottom: 2px solid var(--border-subtle); text-align: left;">
                            <th style="padding: 10px;">ID</th>
                            <th style="padding: 10px;">Scholarship Name</th>
                            <th style="padding: 10px;">Category</th>
                            <th style="padding: 10px;">Education Level</th>
                            <th style="padding: 10px;">Deadline</th>
                            <th style="padding: 10px;">Status</th>
                            <th style="padding: 10px;">Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${AppState.scholarships.slice(0, 30).map(s => `
                            <tr style="border-bottom: 1px solid var(--border-subtle);">
                                <td style="padding: 10px; color: #64748b;">#${s.id}</td>
                                <td style="padding: 10px; font-weight: 600;">${s.name}</td>
                                <td style="padding: 10px;"><span class="badge badge-blue">${s.category}</span></td>
                                <td style="padding: 10px;">${s.education_level}</td>
                                <td style="padding: 10px; color: #b45309;">${s.deadline || 'Open'}</td>
                                <td style="padding: 10px;"><span class="badge ${s.status === 'Open' ? 'badge-mint' : 'badge-amber'}">${s.status}</span></td>
                                <td style="padding: 10px;">
                                    <button onclick="openScholarshipDetail(${s.id})" class="btn btn-secondary btn-sm" style="padding: 2px 8px; font-size: 11px;">View</button>
                                    <button onclick="handleDeleteScholarship(${s.id})" class="btn btn-outline btn-sm" style="padding: 2px 8px; font-size: 11px; color: #ef4444; border-color: #ef4444;">Delete</button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        </div>
    `;
}

function filterAdminScholarshipTable(val) {
    const q = val.toLowerCase();
    const rows = document.querySelectorAll('#admin-sch-table tbody tr');
    rows.forEach(r => {
        r.style.display = r.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
}

function switchAdminTab(tab) {
    const schTab = document.getElementById('admin-content-scholarships');
    const stuTab = document.getElementById('admin-content-students');
    const fbTab = document.getElementById('admin-content-feedback');
    
    const btnSch = document.getElementById('admin-tab-btn-sch');
    const btnStu = document.getElementById('admin-tab-btn-stu');
    const btnFb = document.getElementById('admin-tab-btn-fb');
    
    if (schTab) schTab.style.display = tab === 'scholarships' ? 'block' : 'none';
    if (stuTab) stuTab.style.display = tab === 'students' ? 'block' : 'none';
    if (fbTab) fbTab.style.display = tab === 'feedback' ? 'block' : 'none';
    
    if (btnSch) btnSch.className = tab === 'scholarships' ? 'btn btn-secondary btn-sm' : 'btn btn-outline btn-sm';
    if (btnStu) btnStu.className = tab === 'students' ? 'btn btn-secondary btn-sm' : 'btn btn-outline btn-sm';
    if (btnFb) btnFb.className = tab === 'feedback' ? 'btn btn-secondary btn-sm' : 'btn btn-outline btn-sm';
    
    if (tab === 'students') loadAdminStudents();
    if (tab === 'feedback') loadAdminFeedback();
}

async function loadAdminStudents() {
    const container = document.getElementById('admin-students-container');
    try {
        const res = await fetch('/api/admin/students');
        const data = await res.json();
        if (data.success) {
            container.innerHTML = `
                <div class="card" style="padding: 20px; text-align: left;">
                    <h4 style="font-size: 16px; font-weight: 700; margin-bottom: 16px;">Registered Student Accounts (${data.students.length})</h4>
                    <table style="width: 100%; border-collapse: collapse; font-size: 13.5px;">
                        <thead>
                            <tr style="background: #f8fafc; border-bottom: 2px solid var(--border-subtle);">
                                <th style="padding: 8px;">Name</th>
                                <th style="padding: 8px;">Mobile</th>
                                <th style="padding: 8px;">Education Level</th>
                                <th style="padding: 8px;">Institution</th>
                                <th style="padding: 8px;">State</th>
                                <th style="padding: 8px;">Academic Score</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${data.students.map(s => `
                                <tr style="border-bottom: 1px solid var(--border-subtle);">
                                    <td style="padding: 8px; font-weight: 600;">${s.name}</td>
                                    <td style="padding: 8px;">+91 ${s.mobile}</td>
                                    <td style="padding: 8px;">${s.education_level || 'N/A'}</td>
                                    <td style="padding: 8px;">${s.institution_name || 'N/A'}</td>
                                    <td style="padding: 8px;">${s.state || 'N/A'}</td>
                                    <td style="padding: 8px;">${s.normalized_percentage ? `${s.normalized_percentage.toFixed(1)}%` : 'N/A'}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        }
    } catch (err) {
        console.error(err);
    }
}

async function loadAdminFeedback() {
    const container = document.getElementById('admin-feedback-container');
    try {
        const res = await fetch('/api/admin/feedback');
        const data = await res.json();
        if (data.success) {
            container.innerHTML = `
                <div class="card" style="padding: 20px; text-align: left;">
                    <h4 style="font-size: 16px; font-weight: 700; margin-bottom: 16px;">Student Feedback & Suggestions (${data.feedback.length})</h4>
                    <div style="display: grid; gap: 12px;">
                        ${data.feedback.map(f => `
                            <div style="background: #f8fafc; border: 1px solid var(--border-subtle); padding: 14px; border-radius: var(--radius-md);">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                                    <div>
                                        <strong>${f.name || 'Anonymous Student'}</strong>
                                        <span style="font-size: 12px; color: #64748b;">(${f.mobile || 'No contact'})</span>
                                    </div>
                                    <span style="font-size: 16px;">${'⭐'.repeat(f.rating)}</span>
                                </div>
                                <div style="font-size: 13px; color: #475569; margin-bottom: 4px;">
                                    Checker Easy: <strong>${f.easy_to_use}</strong> • Found Schemes: <strong>${f.found_scholarships}</strong> • Clear: <strong>${f.information_clear}</strong>
                                </div>
                                ${f.suggestions ? `<p style="font-size: 13px; color: #1e293b; font-style: italic; margin-top: 6px;">"${f.suggestions}"</p>` : ''}
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }
    } catch (err) {
        console.error(err);
    }
}

async function handleDeleteScholarship(schId) {
    if (!confirm(`Are you sure you want to delete scholarship entry #${schId}?`)) return;
    try {
        const res = await fetch(`/api/admin/scholarships/${schId}`, { method: 'DELETE' });
        const data = await res.json();
        if (data.success) {
            showToast(data.message, 'success');
            await loadInitialScholarships();
            loadAdminDashboard();
        }
    } catch (err) {
        console.error(err);
    }
}

function openAdminAddScholarshipModal() {
    const modalContainer = document.getElementById('modal-container');
    modalContainer.innerHTML = `
        <div class="modal-backdrop" onclick="closeModal(event)">
            <div class="modal-content" onclick="event.stopPropagation()" style="max-width: 650px;">
                <div class="modal-header">
                    <h3 style="font-size: 19px; font-weight: 800;">Add New Scholarship to Database</h3>
                    <button class="modal-close" onclick="closeModal()">✕</button>
                </div>
                
                <form onsubmit="handleAddScholarshipSubmit(event)">
                    <div class="form-group">
                        <label class="form-label">Scholarship Name *</label>
                        <input type="text" id="add-sch-name" class="form-control" placeholder="e.g. Reliance Foundation Scholarship" required>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">Provider Name *</label>
                        <input type="text" id="add-sch-provider" class="form-control" placeholder="e.g. Ministry of Education" required>
                    </div>
                    
                    <div class="form-grid-2">
                        <div class="form-group">
                            <label class="form-label">Category</label>
                            <select id="add-sch-category" class="form-control">
                                <option value="National Government">National Government</option>
                                <option value="State Government">State Government</option>
                                <option value="Private & CSR">Private & CSR</option>
                                <option value="Defence Welfare">Defence Welfare</option>
                                <option value="Girls Education">Girls Education</option>
                                <option value="Disability">Disability</option>
                                <option value="Sports">Sports</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Education Level</label>
                            <select id="add-sch-level" class="form-control">
                                <option value="Undergraduate">Undergraduate</option>
                                <option value="School">School</option>
                                <option value="PUC">PUC / 12th</option>
                                <option value="Diploma">Diploma</option>
                                <option value="Engineering">Engineering</option>
                                <option value="Medical">Medical</option>
                                <option value="Postgraduate">Postgraduate</option>
                                <option value="PhD">PhD / Research</option>
                            </select>
                        </div>
                    </div>
                    
                    <div class="form-grid-2">
                        <div class="form-group">
                            <label class="form-label">Amount & Benefit *</label>
                            <input type="text" id="add-sch-amount" class="form-control" placeholder="e.g. ₹50,000 per annum" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Deadline</label>
                            <input type="date" id="add-sch-deadline" class="form-control">
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">Official Portal Website Link *</label>
                        <input type="url" id="add-sch-url" class="form-control" placeholder="https://scholarships.gov.in" required>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">Detailed Eligibility Criteria *</label>
                        <textarea id="add-sch-criteria" class="form-control" rows="3" placeholder="Specify marks, income limit, and community details..." required></textarea>
                    </div>
                    
                    <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 20px;">
                        <button type="button" onclick="closeModal()" class="btn btn-outline">Cancel</button>
                        <button type="submit" class="btn btn-primary">Save to Database</button>
                    </div>
                </form>
            </div>
        </div>
    `;
}

async function handleAddScholarshipSubmit(event) {
    event.preventDefault();
    const payload = {
        name: document.getElementById('add-sch-name').value.trim(),
        provider_name: document.getElementById('add-sch-provider').value.trim(),
        category: document.getElementById('add-sch-category').value,
        education_level: document.getElementById('add-sch-level').value,
        amount: document.getElementById('add-sch-amount').value.trim(),
        deadline: document.getElementById('add-sch-deadline').value,
        official_website: document.getElementById('add-sch-url').value.trim(),
        detailed_eligibility: document.getElementById('add-sch-criteria').value.trim(),
        application_procedure: 'Apply online through the verified official portal.',
        required_documents: ["Aadhaar Card", "Marksheet", "Income Certificate", "College Bonafide"]
    };
    
    try {
        const res = await fetch('/api/admin/scholarships', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (data.success) {
            closeModal();
            showToast("Scholarship successfully added!", "success");
            await loadInitialScholarships();
            loadAdminDashboard();
        } else {
            showToast(data.message || 'Error adding entry', 'error');
        }
    } catch (err) {
        console.error(err);
    }
}

function openBroadcastModal() {
    const modalContainer = document.getElementById('modal-container');
    modalContainer.innerHTML = `
        <div class="modal-backdrop" onclick="closeModal(event)">
            <div class="modal-content" onclick="event.stopPropagation()">
                <div class="modal-header">
                    <h3 style="font-size: 19px; font-weight: 800;">Broadcast Notification</h3>
                    <button class="modal-close" onclick="closeModal()">✕</button>
                </div>
                
                <form onsubmit="handleBroadcastSubmit(event)">
                    <div class="form-group">
                        <label class="form-label">Alert Title</label>
                        <input type="text" id="bc-title" class="form-control" placeholder="e.g. NSP Portal Deadline Extended" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label">Notification Message</label>
                        <textarea id="bc-msg" class="form-control" rows="3" placeholder="Enter message text sent to all registered students..." required></textarea>
                    </div>
                    <div style="display: flex; justify-content: flex-end; gap: 10px;">
                        <button type="button" onclick="closeModal()" class="btn btn-outline">Cancel</button>
                        <button type="submit" class="btn btn-primary">Send Broadcast Alert 📢</button>
                    </div>
                </form>
            </div>
        </div>
    `;
}

async function handleBroadcastSubmit(event) {
    event.preventDefault();
    const title = document.getElementById('bc-title').value.trim();
    const message = document.getElementById('bc-msg').value.trim();
    
    try {
        const res = await fetch('/api/admin/broadcast-notification', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, message })
        });
        const data = await res.json();
        if (data.success) {
            closeModal();
            showToast(data.message, "success");
        }
    } catch (err) {
        console.error(err);
    }
}
