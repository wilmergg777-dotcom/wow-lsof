<?php
/**
 * La billetera antigua se retiró: su tabla (topups) ya no existe y las
 * recargas se unificaron con las inversiones. Además, el saldo SOLO sirve
 * a los dueños de mini tiendas para pagar el alquiler (suscripción) de su
 * tienda — no para comprar productos. Se redirige a Saldo e inversiones.
 */
require_once __DIR__ . '/includes/auth.php';
if (!current_user()) redirect('login.php?volver=' . urlencode('invertir.php'));
redirect('invertir.php');
