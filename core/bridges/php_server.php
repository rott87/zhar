#!/usr/bin/env php
<?php
declare(strict_types=1);

error_reporting(E_ALL);
ini_set('display_errors', '0');

function out(array $arr): void {
    echo json_encode($arr, JSON_UNESCAPED_UNICODE), "\n";
    @ob_flush(); @flush();
}

$OBJECTS = [];
$NEXT_ID = 1;

function make_handle(object $obj): array {
    global $OBJECTS, $NEXT_ID;
    $id = $NEXT_ID++;
    $OBJECTS[$id] = $obj;
    return ['__php_handle__' => $id, 'class' => get_class($obj)];
}

function is_handle($v): bool {
    return is_array($v) && array_key_exists('__php_handle__', $v);
}
function get_object_from_handle($h) {
    global $OBJECTS;
    if (!is_handle($h)) throw new RuntimeException("invalid handle");
    $id = $h['__php_handle__'];
    if (!isset($OBJECTS[$id])) throw new RuntimeException("unknown handle id $id");
    return $OBJECTS[$id];
}

/** Нормализира връщаните стойности до JSON-енкодируеми */
function normalize($v) {
    if (is_object($v)) {
        // ако е JsonSerializable – върни сериализирана стойност
        if ($v instanceof JsonSerializable) {
            return $v->jsonSerialize();
        }
        // иначе върни handle, за да можем да извикваме методи по-късно
        return make_handle($v);
    }
    if (is_resource($v)) {
        return (string)$v; // "resource of type stream"
    }
    return $v;
}

/** Зареди Composer autoloader, ако го намерим */
$root = getenv('ZHAR_ROOT') ?: getcwd();
$autoloads = [
    $root . '/vendor/autoload.php',
    dirname(__DIR__, 2) . '/vendor/autoload.php',
];
foreach ($autoloads as $aut) {
    if (is_file($aut)) { require_once $aut; break; }
}

while (($line = fgets(STDIN)) !== false) {
    $line = trim($line);
    if ($line === '') { continue; }
    try {
        $req = json_decode($line, true, 512, JSON_THROW_ON_ERROR);
        $spec = $req['method'] ?? null;
        $args = $req['args'] ?? [];
        if (!is_string($spec) || !is_array($args)) {
            throw new InvalidArgumentException("bad request");
        }

        // require/include на файл
        if ($spec === 'require' || $spec === 'include') {
            $file = (string)($args[0] ?? '');
            if ($file === '') throw new InvalidArgumentException("empty filename");
            $res = ($spec === 'require') ? require_once $file : include $file;
            out(['ok' => true, 'result' => (bool)$res]);
            continue;
        }

        // "new ClassName" или "ClassName#new"
        if (preg_match('/^new\s+(.+)$/', $spec, $m)) {
            $class = $m[1];
            if (!class_exists($class)) throw new RuntimeException("class not found: $class");
            $ref = new ReflectionClass($class);
            $obj = $ref->newInstanceArgs($args);
            out(['ok' => true, 'result' => make_handle($obj)]);
            continue;
        }
        if (preg_match('/^(?P<class>[\w\\\\]+)#new$/', $spec, $m)) {
            $class = $m['class'];
            if (!class_exists($class)) throw new RuntimeException("class not found: $class");
            $ref = new ReflectionClass($class);
            $obj = $ref->newInstanceArgs($args);
            out(['ok' => true, 'result' => make_handle($obj)]);
            continue;
        }

        // Разбор: Class::method | Class#method | namespace\func | func
        if (!preg_match('/^(?:(?P<ns>[\w\\\\]+)(?P<sep>::|#))?(?P<meth>\w+)$/', $spec, $m)) {
            throw new InvalidArgumentException("invalid method spec: $spec");
        }

        $ns = $m['ns'] ?? '';
        $sep = $m['sep'] ?? '';
        $meth = $m['meth'];

        if ($sep === '#') {
            if (empty($args)) throw new RuntimeException("receiver missing for instance method");
            $recv = array_shift($args);
            $obj = get_object_from_handle($recv);
            if (!method_exists($obj, $meth)) throw new RuntimeException("method not found: {$spec}");
            $res = $obj->$meth(...$args);
            out(['ok' => true, 'result' => normalize($res)]);
            continue;
        }

        if ($sep === '::' && $ns !== '') {
            if (!class_exists($ns)) throw new RuntimeException("class not found: $ns");
            if (!method_exists($ns, $meth)) throw new RuntimeException("static method not found: {$ns}::{$meth}");
            $res = $ns::$meth(...$args);
            out(['ok' => true, 'result' => normalize($res)]);
            continue;
        }

        // функция (може да е с namespace)
        $fname = $ns ? ($ns . '\\' . $meth) : $meth;
        if (!function_exists($fname)) {
            throw new RuntimeException("function not found: $fname");
        }
        $res = $fname(...$args);
        out(['ok' => true, 'result' => normalize($res)]);
    } catch (Throwable $e) {
        out(['ok' => false, 'error' => get_class($e).": ".$e->getMessage()]);
    }
}
