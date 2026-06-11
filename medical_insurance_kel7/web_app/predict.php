<?php
header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Headers: Content-Type");

// Helper function to traverse Decision Tree recursively
function predict_dt_recursive($node, $features) {
    if (isset($node['value'])) {
        return $node['value'];
    }
    $feature_idx = $node['feature'];
    $threshold = $node['threshold'];
    if ($features[$feature_idx] <= $threshold) {
        return predict_dt_recursive($node['left'], $features);
    } else {
        return predict_dt_recursive($node['right'], $features);
    }
}

// Read JSON input
$inputJSON = file_get_contents('php://input');
if (empty($inputJSON)) {
    $inputJSON = file_get_contents('php://stdin');
}
$input = json_decode($inputJSON, true);

if (!$input) {
    echo json_encode(["error" => "No data provided"]);
    exit;
}

$modelChoice = isset($input['model']) ? $input['model'] : 'nn';

try {
    // 1. Parse common input features (14 fields)
    $age = floatval($input['age']);
    $gender = ($input['gender'] === 'Male') ? 1.0 : 0.0;
    $bmi = floatval($input['bmi']);
    $children = intval($input['children']);
    $smoker = ($input['smoker'] === 'Yes') ? 1.0 : 0.0;
    $region = $input['region'];
    $occupation = $input['occupation'];
    $annual_income = floatval($input['annual_income_usd']);
    $exercise_level = $input['exercise_level'];
    $chronic_diseases = intval($input['chronic_diseases']);
    $doctor_visits = intval($input['doctor_visits_per_year']);
    $hospitalizations = intval($input['hospitalizations_last_year']);
    $alcohol = intval($input['alcohol_consumption_per_week']);
    $insurance_plan = $input['insurance_plan'];

    if ($modelChoice === 'dt') {
        // --- DECISION TREE (29 features, drop_first=True) ---
        $dtDataPath = __DIR__ . '/dt_model_data.json';
        if (!file_exists($dtDataPath)) {
            throw new Exception("Decision Tree parameters file not found.");
        }
        $jsonData = file_get_contents($dtDataPath);
        $dtData = json_decode($jsonData, true);

        // Build feature vector matching python training script order
        $features = [
            $age,
            $gender,
            $bmi,
            $children,
            $smoker,
            $annual_income,
            $chronic_diseases,
            $doctor_visits,
            $hospitalizations,
            $alcohol,
            ($region === 'Northeast') ? 1.0 : 0.0,
            ($region === 'Northwest') ? 1.0 : 0.0,
            ($region === 'Southeast') ? 1.0 : 0.0,
            ($region === 'Southwest') ? 1.0 : 0.0,
            ($occupation === 'Doctor') ? 1.0 : 0.0,
            ($occupation === 'Driver') ? 1.0 : 0.0,
            ($occupation === 'Engineer') ? 1.0 : 0.0,
            ($occupation === 'Lawyer') ? 1.0 : 0.0,
            ($occupation === 'Manager') ? 1.0 : 0.0,
            ($occupation === 'Nurse') ? 1.0 : 0.0,
            ($occupation === 'Office Worker') ? 1.0 : 0.0,
            ($occupation === 'Retail Worker') ? 1.0 : 0.0,
            ($occupation === 'Teacher') ? 1.0 : 0.0,
            ($occupation === 'Technician') ? 1.0 : 0.0,
            ($exercise_level === 'Low') ? 1.0 : 0.0,
            ($exercise_level === 'Moderate') ? 1.0 : 0.0,
            ($insurance_plan === 'Gold') ? 1.0 : 0.0,
            ($insurance_plan === 'Premium') ? 1.0 : 0.0,
            ($insurance_plan === 'Standard') ? 1.0 : 0.0
        ];

        $prediction = predict_dt_recursive($dtData, $features);

        echo json_encode([
            "prediction" => round($prediction, 2),
            "model_used" => "DT"
        ]);

    } elseif ($modelChoice === 'svr') {
        // --- SVR (31 features, drop_first=True + 2 Interaction features) ---
        $svrDataPath = __DIR__ . '/svr_model_data.json';
        if (!file_exists($svrDataPath)) {
            throw new Exception("SVR parameters file not found.");
        }
        $jsonData = file_get_contents($svrDataPath);
        $svrData = json_decode($jsonData, true);

        $coef = $svrData['coef'];
        $intercept = $svrData['intercept'];
        $means = $svrData['scaler_mean'];
        $scales = $svrData['scaler_scale'];

        $smoker_bmi = $smoker * $bmi;
        $age_smoker = $age * $smoker;

        // Build raw features vector matching python training script order
        $features_raw = [
            $age,
            $gender,
            $bmi,
            $children,
            $smoker,
            $annual_income,
            $chronic_diseases,
            $doctor_visits,
            $hospitalizations,
            $alcohol,
            $smoker_bmi,
            $age_smoker,
            ($region === 'Northeast') ? 1.0 : 0.0,
            ($region === 'Northwest') ? 1.0 : 0.0,
            ($region === 'Southeast') ? 1.0 : 0.0,
            ($region === 'Southwest') ? 1.0 : 0.0,
            ($occupation === 'Doctor') ? 1.0 : 0.0,
            ($occupation === 'Driver') ? 1.0 : 0.0,
            ($occupation === 'Engineer') ? 1.0 : 0.0,
            ($occupation === 'Lawyer') ? 1.0 : 0.0,
            ($occupation === 'Manager') ? 1.0 : 0.0,
            ($occupation === 'Nurse') ? 1.0 : 0.0,
            ($occupation === 'Office Worker') ? 1.0 : 0.0,
            ($occupation === 'Retail Worker') ? 1.0 : 0.0,
            ($occupation === 'Teacher') ? 1.0 : 0.0,
            ($occupation === 'Technician') ? 1.0 : 0.0,
            ($exercise_level === 'Low') ? 1.0 : 0.0,
            ($exercise_level === 'Moderate') ? 1.0 : 0.0,
            ($insurance_plan === 'Gold') ? 1.0 : 0.0,
            ($insurance_plan === 'Premium') ? 1.0 : 0.0,
            ($insurance_plan === 'Standard') ? 1.0 : 0.0
        ];

        // Standardize features
        $features_scaled = [];
        for ($i = 0; $i < count($features_raw); $i++) {
            $features_scaled[] = ($features_raw[$i] - $means[$i]) / $scales[$i];
        }

        // Compute dot product: X_scaled * coef + intercept
        $prediction = 0.0;
        for ($i = 0; $i < count($features_scaled); $i++) {
            $prediction += $features_scaled[$i] * $coef[$i];
        }
        $prediction += $intercept;

        echo json_encode([
            "prediction" => round($prediction, 2),
            "model_used" => "SVR"
        ]);

    } elseif ($modelChoice === 'nn') {
        // --- NEURAL NETWORK (33 features, drop_first=False) ---
        $nnDataPath = __DIR__ . '/neural_network_model_data.json';
        if (!file_exists($nnDataPath)) {
            throw new Exception("Neural Network parameters file not found.");
        }
        $jsonData = file_get_contents($nnDataPath);
        $nnData = json_decode($jsonData, true);

        $weights = $nnData['weights'];
        $biases = $nnData['biases'];
        $means = $nnData['scaler_mean'];
        $scales = $nnData['scaler_scale'];

        // Build raw features vector matching python training script order
        $features_raw = [
            $age,
            $gender,
            $bmi,
            $children,
            $smoker,
            $annual_income,
            $chronic_diseases,
            $doctor_visits,
            $hospitalizations,
            $alcohol,
            ($region === 'Central') ? 1.0 : 0.0,
            ($region === 'Northeast') ? 1.0 : 0.0,
            ($region === 'Northwest') ? 1.0 : 0.0,
            ($region === 'Southeast') ? 1.0 : 0.0,
            ($region === 'Southwest') ? 1.0 : 0.0,
            ($occupation === 'Construction Worker') ? 1.0 : 0.0,
            ($occupation === 'Doctor') ? 1.0 : 0.0,
            ($occupation === 'Driver') ? 1.0 : 0.0,
            ($occupation === 'Engineer') ? 1.0 : 0.0,
            ($occupation === 'Lawyer') ? 1.0 : 0.0,
            ($occupation === 'Manager') ? 1.0 : 0.0,
            ($occupation === 'Nurse') ? 1.0 : 0.0,
            ($occupation === 'Office Worker') ? 1.0 : 0.0,
            ($occupation === 'Retail Worker') ? 1.0 : 0.0,
            ($occupation === 'Teacher') ? 1.0 : 0.0,
            ($occupation === 'Technician') ? 1.0 : 0.0,
            ($exercise_level === 'High') ? 1.0 : 0.0,
            ($exercise_level === 'Low') ? 1.0 : 0.0,
            ($exercise_level === 'Moderate') ? 1.0 : 0.0,
            ($insurance_plan === 'Basic') ? 1.0 : 0.0,
            ($insurance_plan === 'Gold') ? 1.0 : 0.0,
            ($insurance_plan === 'Premium') ? 1.0 : 0.0,
            ($insurance_plan === 'Standard') ? 1.0 : 0.0
        ];

        // Standardize features
        $features_scaled = [];
        for ($i = 0; $i < count($features_raw); $i++) {
            $features_scaled[] = ($features_raw[$i] - $means[$i]) / $scales[$i];
        }

        // Forward propagation layer by layer
        // A0: Input Layer (33)
        $a = $features_scaled;

        // Hidden Layer 1: size 150
        $w1 = $weights[0];
        $b1 = $biases[0];
        $next_a = [];
        for ($j = 0; $j < 150; $j++) {
            $sum = 0.0;
            for ($i = 0; $i < 33; $i++) {
                $sum += $a[$i] * $w1[$i][$j];
            }
            $sum += $b1[$j];
            $next_a[] = max(0.0, $sum); // ReLU
        }
        $a = $next_a;

        // Hidden Layer 2: size 75
        $w2 = $weights[1];
        $b2 = $biases[1];
        $next_a = [];
        for ($j = 0; $j < 75; $j++) {
            $sum = 0.0;
            for ($i = 0; $i < 150; $i++) {
                $sum += $a[$i] * $w2[$i][$j];
            }
            $sum += $b2[$j];
            $next_a[] = max(0.0, $sum); // ReLU
        }
        $a = $next_a;

        // Hidden Layer 3: size 40
        $w3 = $weights[2];
        $b3 = $biases[2];
        $next_a = [];
        for ($j = 0; $j < 40; $j++) {
            $sum = 0.0;
            for ($i = 0; $i < 75; $i++) {
                $sum += $a[$i] * $w3[$i][$j];
            }
            $sum += $b3[$j];
            $next_a[] = max(0.0, $sum); // ReLU
        }
        $a = $next_a;

        // Output Layer: size 1
        $w4 = $weights[3];
        $b4 = $biases[3];
        $prediction = 0.0;
        for ($i = 0; $i < 40; $i++) {
            $prediction += $a[$i] * $w4[$i][0];
        }
        $prediction += $b4[0];

        echo json_encode([
            "prediction" => round($prediction, 2),
            "model_used" => "Neural Network (MLP)"
        ]);

    } else {
        throw new Exception("Unknown model selection.");
    }

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["error" => $e->getMessage()]);
}
?>
