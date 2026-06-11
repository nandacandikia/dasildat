// ============================================
// DASHBOARD MANAGER
// ============================================

class DashboardManager {
    constructor() {
        this.initElements();
        this.initEventListeners();
        this.updateDate();
        this.loadHistory();
        this.setInterval(() => this.updateDate(), 60000);
    }

    initElements() {
        this.form = document.getElementById('prediction-form');
        this.resultPanel = document.getElementById('result-panel');
        this.resultPrice = document.getElementById('result-price');
        this.modelUsed = document.getElementById('model-used');
        this.predictTime = document.getElementById('predict-time');
        this.toast = document.getElementById('toast');
        this.historyList = document.getElementById('history-list');
        this.historyCount = document.getElementById('history-count');
        this.navItems = document.querySelectorAll('.nav-item');
        this.tabContents = document.querySelectorAll('.tab-content');
        this.currentDate = document.getElementById('current-date');
        this.themeToggle = document.getElementById('theme-toggle');
        this.clearHistoryBtn = document.getElementById('clear-history-btn');
    }

    initEventListeners() {
        // Form submission
        this.form.addEventListener('submit', (e) => this.handleFormSubmit(e));

        // Navigation tabs
        this.navItems.forEach(item => {
            item.addEventListener('click', (e) => this.handleTabSwitch(e));
        });

        // Theme toggle
        this.themeToggle.addEventListener('click', () => this.toggleTheme());

        // Clear history
        this.clearHistoryBtn.addEventListener('click', () => this.clearHistory());
    }

    // ============================================
    // DATE & TIME
    // ============================================
    updateDate() {
        const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
        const today = new Date().toLocaleDateString('id-ID', options);
        this.currentDate.textContent = today;
    }

    // ============================================
    // TAB NAVIGATION
    // ============================================
    handleTabSwitch(e) {
        e.preventDefault();
        const tabName = e.currentTarget.dataset.tab;

        // Update active nav item
        this.navItems.forEach(item => item.classList.remove('active'));
        e.currentTarget.classList.add('active');

        // Update page title
        const titleMap = {
            'dashboard': 'Dashboard',
            'histori': 'Riwayat Prediksi',
            'info': 'Tentang Model'
        };
        document.getElementById('page-title').textContent = titleMap[tabName] || 'Dashboard';

        // Switch tab content
        this.tabContents.forEach(tab => tab.classList.remove('active'));
        const tab = document.getElementById(`${tabName}-tab`);
        if (tab) {
            tab.classList.add('active');
        }
    }

    // ============================================
    // FORM HANDLING
    // ============================================
    async handleFormSubmit(e) {
        e.preventDefault();

        // Collect form data
        const formData = new FormData(this.form);
        const data = Object.fromEntries(formData);

        try {
            // Show loading state
            const submitBtn = this.form.querySelector('.btn-submit');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Menghitung...';
            submitBtn.disabled = true;

            // Make prediction
            const startTime = performance.now();
            const response = await fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const predictTime = Math.round(performance.now() - startTime);

            if (!response.ok) {
                throw new Error('Prediksi gagal');
            }

            const result = await response.json();

            // Display result
            this.displayResult(result, data, predictTime);

            // Save to history
            this.saveToHistory({
                ...data,
                prediction: result.prediction,
                model_used: result.model_used,
                timestamp: new Date().toISOString()
            });

            // Show success message
            this.showToast('Sukses', 'Prediksi berhasil dihitung!', 'success');

            // Restore button
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;

        } catch (error) {
            console.error('Error:', error);
            this.showToast('Error', error.message || 'Terjadi kesalahan saat prediksi', 'error');

            // Restore button
            const submitBtn = this.form.querySelector('.btn-submit');
            submitBtn.innerHTML = originalText || '<i class="fas fa-calculator"></i> Hitung Estimasi Biaya';
            submitBtn.disabled = false;
        }
    }

    displayResult(result, inputData, predictTime) {
        // Animate price
        this.animatePrice(result.prediction);

        // Update model and time
        const modelNames = {
            'nn': 'Neural Network (Keisya)',
            'svr': 'SVR (Rizky)',
            'dt': 'Decision Tree (Nanda)'
        };

        this.modelUsed.textContent = `Model: ${modelNames[result.model_used] || result.model_used}`;
        this.predictTime.innerHTML = `<i class="fas fa-clock"></i> ${predictTime}ms`;

        // Show result panel
        this.resultPanel.classList.remove('hidden');
        this.resultPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    animatePrice(targetValue) {
        const duration = 800;
        const startValue = 0;
        const startTime = performance.now();

        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);

            // Easing function: easeOutQuad
            const easeProgress = 1 - (1 - progress) * (1 - progress);

            const currentValue = Math.round(startValue + (targetValue - startValue) * easeProgress);
            this.resultPrice.textContent = currentValue.toLocaleString('en-US');

            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };

        requestAnimationFrame(animate);
    }

    // ============================================
    // HISTORY MANAGEMENT
    // ============================================
    saveToHistory(data) {
        let history = JSON.parse(localStorage.getItem('predictionHistory') || '[]');

        // Keep only last 50 entries
        if (history.length >= 50) {
            history.pop();
        }

        history.unshift({
            age: data.age,
            gender: data.gender,
            bmi: data.bmi,
            children: data.children,
            smoker: data.smoker,
            region: data.region,
            occupation: data.occupation,
            annual_income_usd: data.annual_income_usd,
            exercise_level: data.exercise_level,
            chronic_diseases: data.chronic_diseases,
            doctor_visits_per_year: data.doctor_visits_per_year,
            hospitalizations_last_year: data.hospitalizations_last_year,
            alcohol_consumption_per_week: data.alcohol_consumption_per_week,
            insurance_plan: data.insurance_plan,
            model: data.model,
            prediction: data.prediction,
            model_used: data.model_used,
            timestamp: data.timestamp
        });

        localStorage.setItem('predictionHistory', JSON.stringify(history));
        this.loadHistory();
    }

    loadHistory() {
        const history = JSON.parse(localStorage.getItem('predictionHistory') || '[]');

        // Update count
        this.historyCount.textContent = `${history.length} data tersimpan`;

        if (history.length === 0) {
            this.historyList.innerHTML = '<p class="empty-state">Belum ada riwayat prediksi. Lakukan prediksi terlebih dahulu.</p>';
            return;
        }

        // Display history items
        this.historyList.innerHTML = history.map((item, index) => this.createHistoryItem(item, index)).join('');
    }

    createHistoryItem(item, index) {
        const date = new Date(item.timestamp);
        const dateStr = date.toLocaleDateString('id-ID', { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });

        const modelNames = {
            'nn': 'Neural Network',
            'svr': 'SVR',
            'dt': 'Decision Tree'
        };

        return `
            <div class="history-item">
                <div class="history-item-top">
                    <div class="history-price">$${Math.round(item.prediction).toLocaleString('en-US')}</div>
                    <div class="history-model">${modelNames[item.model] || item.model}</div>
                </div>
                <div class="history-details">
                    <div class="history-detail">
                        <strong>Umur:</strong> ${item.age} tahun
                    </div>
                    <div class="history-detail">
                        <strong>BMI:</strong> ${parseFloat(item.bmi).toFixed(1)}
                    </div>
                    <div class="history-detail">
                        <strong>Jenis Kelamin:</strong> ${item.gender === 'Male' ? 'Laki-Laki' : 'Perempuan'}
                    </div>
                    <div class="history-detail">
                        <strong>Status Merokok:</strong> ${item.smoker === 'No' ? 'Tidak' : 'Ya'}
                    </div>
                    <div class="history-detail">
                        <strong>Pekerjaan:</strong> ${item.occupation}
                    </div>
                    <div class="history-detail">
                        <strong>Pendapatan:</strong> $${parseInt(item.annual_income_usd).toLocaleString('en-US')}
                    </div>
                </div>
                <div class="history-date">
                    <i class="fas fa-calendar-alt"></i> ${dateStr}
                </div>
            </div>
        `;
    }

    clearHistory() {
        if (confirm('Apakah Anda yakin ingin menghapus semua riwayat prediksi?')) {
            localStorage.removeItem('predictionHistory');
            this.loadHistory();
            this.showToast('Sukses', 'Riwayat prediksi telah dihapus', 'success');
        }
    }

    // ============================================
    // THEME MANAGEMENT
    // ============================================
    toggleTheme() {
        const html = document.documentElement;
        const isDark = html.style.colorScheme === 'dark';

        if (isDark) {
            html.style.colorScheme = 'light';
            document.body.style.background = 'var(--slate-50)';
            this.themeToggle.innerHTML = '<i class="fas fa-moon"></i>';
            localStorage.setItem('theme', 'light');
        } else {
            html.style.colorScheme = 'dark';
            document.body.style.background = '#1a1a1a';
            this.themeToggle.innerHTML = '<i class="fas fa-sun"></i>';
            localStorage.setItem('theme', 'dark');
        }
    }

    // ============================================
    // NOTIFICATION
    // ============================================
    showToast(title, message, type = 'error') {
        const toastTitle = document.getElementById('toast-title');
        const toastMessage = document.getElementById('toast-message');
        const toastIcon = this.toast.querySelector('.toast-icon');

        toastTitle.textContent = title;
        toastMessage.textContent = message;

        // Set icon based on type
        if (type === 'success') {
            toastIcon.innerHTML = '<i class="fas fa-circle-check" style="color: #10b981;"></i>';
        } else {
            toastIcon.innerHTML = '<i class="fas fa-circle-exclamation"></i>';
        }

        // Show toast
        this.toast.classList.remove('hidden');

        // Auto hide after 4 seconds
        setTimeout(() => {
            this.toast.classList.add('hidden');
        }, 4000);
    }
}

// ============================================
// INITIALIZE ON LOAD
// ============================================
document.addEventListener('DOMContentLoaded', () => {
    new DashboardManager();
});
