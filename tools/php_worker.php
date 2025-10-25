<?php
// Минимален JSON-RPC мост за ЖАР.
// Чете JSON редове от STDIN и връща {"ok":true,"result":...} или {"ok":false,"error":"..."}.
ini_set('display_errors', 'stderr');
stream_set_blocking(STDIN, true);
$autoloaded = false;

while (!feof(STDIN)) {
  $line = fgets(STDIN);
  if ($line === false) { break; }
  $req = json_decode($line, true);
  if (!is_array($req)) { echo json_encode(["ok"=>false,"error"=>"invalid json"], JSON_UNESCAPED_UNICODE)."\n"; continue; }

  if (($req['cmd'] ?? null) === 'autoload') {
    $path = $req['path'] ?? null;
    if ($path && file_exists($path)) {
      require_once $path;
      $autoloaded = true;
      echo json_encode(["ok"=>true], JSON_UNESCAPED_UNICODE)."\n";
    } else {
      echo json_encode(["ok"=>false,"error"=>"autoload not found"], JSON_UNESCAPED_UNICODE)."\n";
    }
    continue;
  }

  $method = $req['method'] ?? null;
  $args   = $req['args']   ?? [];
  try {
    if (!$method) { throw new \RuntimeException("no method"); }
    if (strpos($method, '::') !== false) {
      [$cls, $m] = explode('::', $method, 2);
      if (!method_exists($cls, $m)) { throw new \RuntimeException("method not found: $method"); }
      $res = call_user_func_array([$cls, $m], $args);
    } else {
      if (!function_exists($method)) { throw new \RuntimeException("function not found: $method"); }
      $res = call_user_func_array($method, $args);
    }
    echo json_encode(["ok"=>true,"result"=>$res], JSON_UNESCAPED_UNICODE)."\n";
  } catch (\Throwable $e) {
    echo json_encode(["ok"=>false,"error"=>$e->getMessage()], JSON_UNESCAPED_UNICODE)."\n";
  }
}
