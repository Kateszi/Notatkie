<?php
header("Content-Type: application/json; charset=UTF-8");

// 1. WCZYTANIE KONFIGURACJI
$config = require 'config.php';
$secret_api_key = $config['api_key'];
$headers = apache_request_headers();

// 2. WERYFIKACJA KLUCZA API
if (!isset($headers['X-API-Key']) || $headers['X-API-Key'] !== $secret_api_key) {
    header('HTTP/1.0 403 Forbidden');
    echo json_encode(["status" => "error", "message" => "Brak dostępu! Nieprawidłowy klucz API."]);
    exit;
}

// 3. WERYFIKACJA ID NOTESU (NOWOŚĆ)
if (!isset($headers['X-Notebook-ID']) || empty($headers['X-Notebook-ID'])) {
    header('HTTP/1.0 400 Bad Request');
    echo json_encode(["status" => "error", "message" => "Brak identyfikatora notesu (X-Notebook-ID)."]);
    exit;
}
$notebook_id = $headers['X-Notebook-ID'];

// 4. POŁĄCZENIE Z BAZĄ
try {
    $conn = new PDO("mysql:host={$config['db_host']};dbname={$config['db_name']};charset=utf8mb4", $config['db_user'], $config['db_pass']);
    $conn->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
} catch(PDOException $e) {
    http_response_code(500);
    echo json_encode(["status" => "error", "message" => "Błąd bazy: " . $e->getMessage()]);
    exit();
}

// ---------------------------------------------------------
// ZAPIS (POST)
// ---------------------------------------------------------
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // --- WGRYWANIE ZDJĘĆ ---
    if (isset($_FILES['image'])) {
        $target_dir = "Obrazki/";
        if (!file_exists($target_dir)) {
            mkdir($target_dir, 0777, true);
        }
        
        $ext = strtolower(pathinfo($_FILES['image']['name'], PATHINFO_EXTENSION));
        $allowed = ['jpg', 'jpeg', 'png', 'gif', 'webp'];
        if (!in_array($ext, $allowed)) {
            http_response_code(400);
            echo json_encode(["status" => "error", "message" => "Niedozwolony format pliku."]);
            exit;
        }

        $filename = uniqid('img_') . '.' . $ext;
        $target_file = $target_dir . $filename;
        
        if (move_uploaded_file($_FILES['image']['tmp_name'], $target_file)) {
            $protocol = isset($_SERVER['HTTPS']) && $_SERVER['HTTPS'] === 'on' ? 'https://' : 'http://';
            $fullUrl = $protocol . $_SERVER['HTTP_HOST'] . dirname($_SERVER['PHP_SELF']) . '/' . $target_file;
            http_response_code(200);
            echo json_encode(["status" => "success", "url" => $fullUrl]);
        } else {
            http_response_code(500);
            echo json_encode(["status" => "error", "message" => "Błąd zapisu pliku na serwerze."]);
        }
        exit;
    }

    $data = json_decode(file_get_contents("php://input"), true);
    if (is_array($data)) {
        try {
            $conn->beginTransaction();
            
            // BEZPIECZNE USUWANIE: usuwamy tylko dane przypisane do tego notesu!
            $stmtDel = $conn->prepare("DELETE FROM notatkie WHERE notebook_id = ?");
            $stmtDel->execute([$notebook_id]);
            
            function saveNode($node, $parentId, $pdo, $nbId) {
                // Wstawiamy dane z uwzględnieniem notebook_id
                $stmt = $pdo->prepare("INSERT INTO notatkie (notebook_id, parent_id, title, type, content, icon_base64, is_expanded) VALUES (?, ?, ?, ?, ?, ?, ?)");
                
                $itemType = isset($node['type']) && $node['type'] !== '' ? $node['type'] : 'note';

                $stmt->execute([
                    $nbId,
                    $parentId,
                    $node['name'],
                    $itemType,
                    $node['content'] ?? '',
                    $node['icon_base64'] ?? '',
                    $node['expanded'] ? 1 : 0
                ]);
                
                $newId = $pdo->lastInsertId();
                if (!empty($node['children'])) {
                    foreach ($node['children'] as $child) {
                        saveNode($child, $newId, $pdo, $nbId);
                    }
                }
            }

            foreach ($data as $topLevelNode) {
                saveNode($topLevelNode, null, $conn, $notebook_id);
            }

            $conn->commit();
            http_response_code(200);
            echo json_encode(["status" => "success", "message" => "Zapisano pomyślnie!"]);

        } catch (Exception $e) {
            if ($conn->inTransaction()) $conn->rollBack();
            http_response_code(500);
            echo json_encode(["status" => "error", "message" => "Błąd zapisu: " . $e->getMessage()]);
        }
    } else {
        http_response_code(400);
        echo json_encode(["status" => "error", "message" => "Zły format danych."]);
    }
}

// ---------------------------------------------------------
// POBIERANIE (GET)
// ---------------------------------------------------------
elseif ($_SERVER['REQUEST_METHOD'] === 'GET') {
    try {
        // BEZPIECZNE POBIERANIE: filtrujemy po ID notesu!
        $stmt = $conn->prepare("SELECT * FROM notatkie WHERE notebook_id = ?");
        $stmt->execute([$notebook_id]);
        $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);

        function buildTree(array $elements, $parentId = null) {
            $branch = array();
            foreach ($elements as $element) {
                // Rzutujemy oba na string, aby uniknąć problemów z typami (int vs string)
                if (strval($element['parent_id']) === strval($parentId)) {
                    $children = buildTree($elements, $element['id']);
                    $node = [
                        "name" => $element['title'],
                        "type" => $element['type'],
                        "content" => $element['content'],
                        "icon_base64" => $element['icon_base64'],
                        "expanded" => (bool)$element['is_expanded'],
                        "children" => $children
                    ];
                    $branch[] = $node;
                }
            }
            return $branch;
        }

        $tree = buildTree($rows);
        http_response_code(200);
        echo json_encode($tree, JSON_UNESCAPED_UNICODE);

    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode(["status" => "error", "message" => "Błąd odczytu: " . $e->getMessage()]);
    }
}
?>
