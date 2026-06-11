<?php
header("Content-Type: application/json");
echo json_encode([
    "nn" => ["available" => true, "scaler" => true],
    "svr" => ["available" => true, "scaler" => true],
    "dt" => ["available" => true, "scaler" => false]
]);
?>
