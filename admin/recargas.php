<?php
/**
 * Las recargas antiguas se retiraron: su tabla (topups) ya no existe y el
 * sistema de saldo se unificó con las INVERSIONES. El saldo solo lo usan
 * los dueños de mini tiendas para pagar el alquiler de su tienda.
 * Se redirige al panel de inversiones, donde se aceptan y acreditan.
 */
require_once __DIR__ . '/../includes/auth.php';
$admin = require_admin();
redirect('inversiones.php');
