<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HealthCare Cost Predictor - Tubes Dasildat</title>
    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <!-- FontAwesome Icons -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <!-- Custom CSS -->
    <link rel="stylesheet" href="static/css/style.css">
</head>
<body>
    <div class="app-wrapper">
        <div class="simplified-container">
            <header class="app-header">
                <div class="header-content">
                    <div class="logo-section">
                        <div class="logo-badge">
                            <i class="fa-solid fa-shield-check"></i>
                        </div>
                        <div class="logo-text">
                            <h1 class="brand-name">InsurShield</h1>
                            <p class="brand-tagline">Prediksi biaya asuransi medis profesional</p>
                        </div>
                    </div>
                    <p class="header-subtitle">
                        Visualisasi elegan dengan tema navy untuk presentasi laporan dan penggunaan profesional.
                    </p>
                </div>
            </header>

            <main class="card main-card">
                <div class="card-header">
                    <div class="card-header-content">
                        <h2><i class="fa-solid fa-gear"></i> Pengaturan Prediksi</h2>
                        <p>Masukkan data berikut untuk mendapatkan estimasi biaya asuransi medis yang lebih akurat.</p>
                    </div>
                </div>

                <form id="prediction-form" class="prediction-form">
                    <div class="form-info">
                        <p>Lengkapi semua kolom dengan data yang valid. Pastikan pilihan model sesuai kebutuhan.</p>
                    </div>

                    <div class="form-grid">
                        <!-- Age -->
                        <div class="form-group">
                            <label for="age"><i class="fa-solid fa-calendar-days"></i> Umur</label>
                            <input type="number" id="age" name="age" min="18" max="65" value="30" required>
                        </div>

                        <!-- Gender -->
                        <div class="form-group">
                            <label for="gender"><i class="fa-solid fa-venus-mars"></i> Jenis Kelamin</label>
                            <select id="gender" name="gender" required>
                                <option value="Male">Laki-Laki</option>
                                <option value="Female">Perempuan</option>
                            </select>
                        </div>
                        
                        <!-- BMI -->
                        <div class="form-group">
                            <label for="bmi"><i class="fa-solid fa-weight-scale"></i> Indeks Massa Tubuh (BMI)</label>
                            <input type="number" id="bmi" name="bmi" min="16" max="45" step="0.1" value="25.5" required>
                        </div>

                        <!-- Children -->
                        <div class="form-group">
                            <label for="children"><i class="fa-solid fa-child"></i> Tanggungan Anak</label>
                            <select id="children" name="children" required>
                                <option value="0">0 (Tidak ada)</option>
                                <option value="1">1 Anak</option>
                                <option value="2">2 Anak</option>
                                <option value="3">3 Anak</option>
                                <option value="4">4 Anak</option>
                                <option value="5">5 Anak</option>
                            </select>
                        </div>

                        <!-- Smoker -->
                        <div class="form-group">
                            <label for="smoker"><i class="fa-solid fa-smoking"></i> Status Merokok</label>
                            <select id="smoker" name="smoker" required>
                                <option value="No">Tidak Merokok</option>
                                <option value="Yes">Perokok</option>
                            </select>
                        </div>

                        <!-- Region -->
                        <div class="form-group">
                            <label for="region"><i class="fa-solid fa-location-dot"></i> Wilayah</label>
                            <select id="region" name="region" required>
                                <option value="Central">Central</option>
                                <option value="Northeast">Northeast</option>
                                <option value="Northwest">Northwest</option>
                                <option value="Southeast">Southeast</option>
                                <option value="Southwest">Southwest</option>
                            </select>
                        </div>

                        <!-- Occupation -->
                        <div class="form-group">
                            <label for="occupation"><i class="fa-solid fa-briefcase"></i> Pekerjaan</label>
                            <select id="occupation" name="occupation" required>
                                <option value="Driver">Sopir (Driver)</option>
                                <option value="Doctor">Dokter (Doctor)</option>
                                <option value="Teacher">Guru (Teacher)</option>
                                <option value="Engineer">Insinyur (Engineer)</option>
                                <option value="Nurse">Perawat (Nurse)</option>
                                <option value="Lawyer">Pengacara (Lawyer)</option>
                                <option value="Office Worker">Pegawai Kantor (Office Worker)</option>
                                <option value="Construction Worker">Pekerja Konstruksi (Construction Worker)</option>
                                <option value="Technician">Teknisi (Technician)</option>
                                <option value="Manager">Manajer (Manager)</option>
                                <option value="Retail Worker">Pekerja Ritel (Retail Worker)</option>
                            </select>
                        </div>

                        <!-- Annual Income -->
                        <div class="form-group">
                            <label for="annual_income_usd"><i class="fa-solid fa-money-bill-wave"></i> Pendapatan Tahunan ($)</label>
                            <input type="number" id="annual_income_usd" name="annual_income_usd" min="18000" max="180000" value="50000" required>
                        </div>

                        <!-- Exercise Level -->
                        <div class="form-group">
                            <label for="exercise_level"><i class="fa-solid fa-dumbbell"></i> Aktivitas Fisik</label>
                            <select id="exercise_level" name="exercise_level" required>
                                <option value="Low">Rendah</option>
                                <option value="Moderate" selected>Sedang</option>
                                <option value="High">Tinggi</option>
                            </select>
                        </div>

                        <!-- Chronic Diseases -->
                        <div class="form-group">
                            <label for="chronic_diseases"><i class="fa-solid fa-virus"></i> Penyakit Kronis</label>
                            <select id="chronic_diseases" name="chronic_diseases" required>
                                <option value="0">0 (Tidak ada)</option>
                                <option value="1">1 Penyakit</option>
                                <option value="2">2 Penyakit</option>
                                <option value="3">3 Penyakit</option>
                                <option value="4">4 Penyakit</option>
                                <option value="5">5 Penyakit</option>
                            </select>
                        </div>

                        <!-- Doctor Visits per Year -->
                        <div class="form-group">
                            <label for="doctor_visits_per_year"><i class="fa-solid fa-user-doctor"></i> Kunjungan Dokter / Tahun</label>
                            <input type="number" id="doctor_visits_per_year" name="doctor_visits_per_year" min="0" max="20" value="4" required>
                        </div>

                        <!-- Hospitalizations Last Year -->
                        <div class="form-group">
                            <label for="hospitalizations_last_year"><i class="fa-solid fa-square-h"></i> Rawat Inap Tahun Lalu</label>
                            <select id="hospitalizations_last_year" name="hospitalizations_last_year" required>
                                <option value="0">0 Kali</option>
                                <option value="1">1 Kali</option>
                                <option value="2">2 Kali</option>
                                <option value="3">3 Kali</option>
                            </select>
                        </div>

                        <!-- Alcohol Consumption per Week -->
                        <div class="form-group">
                            <label for="alcohol_consumption_per_week"><i class="fa-solid fa-wine-glass"></i> Konsumsi Alkohol / Minggu</label>
                            <input type="number" id="alcohol_consumption_per_week" name="alcohol_consumption_per_week" min="0" max="20" value="2" required>
                        </div>

                        <!-- Insurance Plan -->
                        <div class="form-group">
                            <label for="insurance_plan"><i class="fa-solid fa-file-medical"></i> Rencana Asuransi</label>
                            <select id="insurance_plan" name="insurance_plan" required>
                                <option value="Basic">Basic</option>
                                <option value="Standard" selected>Standard</option>
                                <option value="Premium">Premium</option>
                                <option value="Gold">Gold</option>
                            </select>
                        </div>

                        <!-- Model Choice Dropdown -->
                        <div class="form-group model-group full-width">
                            <label for="model-choice"><i class="fa-solid fa-microchip"></i> Pilih Metode Algoritma</label>
                            <select id="model-choice" name="model" required>
                                <option value="nn" selected>Neural Network (MLP) (Keisya)</option>
                                <option value="svr" id="opt-svr">Support Vector Regression (SVR) (Rizky)</option>
                                <option value="dt" id="opt-dt">Decision Tree (Nanda)</option>
                            </select>
                        </div>
                    </div>

                    <button type="submit" class="btn btn-primary btn-lg" id="btn-predict">
                        <i class="fa-solid fa-calculator"></i> Hitung Estimasi Biaya
                    </button>
                </form>
            </main>

            <section class="card result-card" id="result-box" style="display: none;">
                <div class="result-header">
                    <i class="fa-solid fa-chart-line"></i>
                    <div>
                        <h2 class="result-title">Estimasi Terakhir</h2>
                        <p class="result-desc">Biaya prediksi berdasarkan data input dan model yang dipilih.</p>
                    </div>
                </div>
                <span class="result-label">Hasil Estimasi Biaya Medis Tahunan</span>
                <div class="result-price">
                    <span class="currency">$</span>
                    <span id="price-value" class="price">0.00</span>
                    <span class="usd-label">USD</span>
                </div>
                <div class="result-meta">
                    <span class="badge badge-primary" id="model-badge-used">Model: Neural Network</span>
                    <span class="badge badge-secondary" id="predict-time"><i class="fa-regular fa-clock"></i> 0 ms</span>
                </div>
            </section>
        </div>
    </div>

    <!-- Error Toast -->
    <div id="error-toast" class="toast">
        <i class="fa-solid fa-circle-exclamation toast-icon"></i>
        <div class="toast-body">
            <h5 id="toast-title">Error</h5>
            <p id="toast-message">Something went wrong.</p>
        </div>
        <button class="toast-close" id="btn-close-toast"><i class="fa-solid fa-xmark"></i></button>
    </div>

    <script src="static/js/main.js"></script>
</body>
</html>
