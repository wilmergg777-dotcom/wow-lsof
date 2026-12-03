<?php
/**
 * SugerenciasHelper — Sistema de Sugerencias (Centro de Soporte v2.5.1)
 * AstroIO
 *
 * Estados (v2.5.1 — visibilidad controlada por el admin):
 *   pendiente     → Recién creada. SOLO la ve el autor y los admins.
 *                     Cuando el admin la aprueba pasa a 'aceptada'.
 *   aceptada      → APROBADA por el admin: visible para TODOS los jugadores,
 *                     se puede votar y comentar (tipo foro).
 *   implementada  → Ya está en el juego. Visible para todos, comentarios abiertos.
 *   rechazada     → No se va a hacer. SOLO la ve el autor (con el motivo).
 *
 * Jugador: crea (con anti-spam), vota una vez por sugerencia aprobada (no la
 *          propia) y comenta en las sugerencias públicas como un foro.
 * Admin:   aceptar / rechazar / implementar (con nota) → notifica al jugador,
 *          y modera (borra) comentarios.
 *
 * Tablas: uni1_sugerencias, uni1_sugerencias_votos, uni1_sugerencias_log,
 *         uni1_sugerencias_comentarios (ver install-sugerencias.sql)
 */

if (!defined('MODE')) die('Hacking attempt');

class SugerenciasHelper
{
    /* ============================================================
     * CONSTANTES — LÍMITES ANTI-SPAM (más estrictos que bugs:
     * las sugerencias son ideas, no reportes de fallos)
     * ============================================================ */
    /* v2.5.2: el usuario pide hasta 10 sugerencias activas a la vez */
    const MAX_SUGERENCIAS_ACTIVAS = 10;
    const MAX_SUGERENCIAS_POR_DIA = 3;
    const COOLDOWN_SEGUNDOS       = 600; // 10 minutos
    const TITULO_MIN              = 5;
    const TITULO_MAX              = 200;
    const DESCRIPCION_MIN         = 30;

    /* 🆕 v2.5.1 — Límites anti-spam de los comentarios tipo foro */
    const COMENTARIO_MIN          = 5;
    const COMENTARIO_MAX          = 1000;
    const MAX_COMENTARIOS_POR_DIA = 20;
    const COMENTARIO_COOLDOWN     = 45; // segundos entre comentarios

    /* Tipo de mensaje interno (4 = Mensajes del Sistema, como en bugs) */
    const MSG_TYPE_SYSTEM = 4;

    /* ============================================================
     * UTILIDADES
     * ============================================================ */
    private static function prefix()
    {
        if (defined('DB_PREFIX')) return DB_PREFIX;
        if (defined('PREFIX'))    return PREFIX;
        return 'uni1_';
    }

    private static function db()
    {
        return Database::get();
    }

    private static function now()
    {
        return defined('TIMESTAMP') ? TIMESTAMP : time();
    }

    /* ============================================================
     * MAPA DE ESTADOS — Estado => Info visual
     * ============================================================ */
    public static function getEstadoInfo($estado)
    {
        /* v2.5.1: pendiente = esperando aprobación del admin (ya no vota la comunidad) */
        $mapa = [
            'pendiente'    => ['color' => '#ffdd88', 'icono' => '🟡', 'texto' => 'En Revisión'],
            'aceptada'     => ['color' => '#00ccff', 'icono' => '🔵', 'texto' => 'Aprobada'],
            'implementada' => ['color' => '#4aff88', 'icono' => '🟢', 'texto' => 'Implementada'],
            'rechazada'    => ['color' => '#ff4488', 'icono' => '🔴', 'texto' => 'Rechazada']
        ];
        return isset($mapa[$estado]) ? $mapa[$estado] : ['color' => '#888', 'icono' => '❓', 'texto' => 'Desconocido'];
    }

    /* ============================================================
     * VALIDAR SUGERENCIA (ANTI-SPAM)
     * ============================================================ */
    public static function validarSugerencia($userId, $titulo, $descripcion)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $userId = (int)$userId;

        $titulo = trim($titulo);
        if (strlen($titulo) < self::TITULO_MIN) {
            return ['success' => false, 'message' => '❌ El título es demasiado corto (mínimo '.self::TITULO_MIN.' caracteres).'];
        }
        if (strlen($titulo) > self::TITULO_MAX) {
            return ['success' => false, 'message' => '❌ El título es demasiado largo (máximo '.self::TITULO_MAX.' caracteres).'];
        }

        $descripcion = trim($descripcion);
        if (strlen($descripcion) < self::DESCRIPCION_MIN) {
            return ['success' => false, 'message' => '❌ Explicá un poco más la idea (mínimo '.self::DESCRIPCION_MIN.' caracteres).'];
        }

        // ¿Cuántas sugerencias activas tiene? (pendiente, aceptada)
        $row = $db->selectSingle(
            "SELECT COUNT(*) AS total
             FROM ".$prefix."sugerencias
             WHERE user_id = :uid
               AND estado IN ('pendiente', 'aceptada')
               AND eliminada = 0",
            [':uid' => $userId]
        );
        $activas = (int)($row['total'] ?? 0);
        if ($activas >= self::MAX_SUGERENCIAS_ACTIVAS) {
            return ['success' => false, 'message' => '❌ Tenés '.$activas.' sugerencias activas. Máximo: '.self::MAX_SUGERENCIAS_ACTIVAS.'.'];
        }

        // ¿Cuántas creó hoy?
        $hace24h = self::now() - 86400;
        $row = $db->selectSingle(
            "SELECT COUNT(*) AS total
             FROM ".$prefix."sugerencias
             WHERE user_id = :uid
               AND fecha_creacion > :hace24h",
            [':uid' => $userId, ':hace24h' => $hace24h]
        );
        if ((int)($row['total'] ?? 0) >= self::MAX_SUGERENCIAS_POR_DIA) {
            return ['success' => false, 'message' => '❌ Ya enviaste '.self::MAX_SUGERENCIAS_POR_DIA.' sugerencias hoy. Esperá a mañana.'];
        }

        // Cooldown entre sugerencias
        $row = $db->selectSingle(
            "SELECT fecha_creacion
             FROM ".$prefix."sugerencias
             WHERE user_id = :uid
             ORDER BY fecha_creacion DESC
             LIMIT 1",
            [':uid' => $userId]
        );
        if ($row) {
            $diff = self::now() - (int)$row['fecha_creacion'];
            if ($diff < self::COOLDOWN_SEGUNDOS) {
                $mins = ceil((self::COOLDOWN_SEGUNDOS - $diff) / 60);
                return ['success' => false, 'message' => '⏳ Esperá '.$mins.' minuto(s) antes de enviar otra sugerencia.'];
            }
        }

        return ['success' => true];
    }

    /* ============================================================
     * CREAR SUGERENCIA
     * ============================================================ */
    public static function crearSugerencia($userId, $titulo, $descripcion)
    {
        $db = self::db();
        $prefix = self::prefix();
        $userId = (int)$userId;

        $validacion = self::validarSugerencia($userId, $titulo, $descripcion);
        if (!$validacion['success']) {
            return $validacion;
        }

        $now = self::now();

        $db->insert(
            "INSERT INTO ".$prefix."sugerencias
             (user_id, titulo, descripcion, estado, votos, fecha_creacion, eliminada)
             VALUES (:uid, :tit, :desc, 'pendiente', 0, :now, 0)",
            [
                ':uid'  => $userId,
                ':tit'  => trim($titulo),
                ':desc' => trim($descripcion),
                ':now'  => $now
            ]
        );

        $sugerenciaId = (int)$db->lastInsertId();

        self::log($sugerenciaId, $userId, null, 'creada', 'Sugerencia creada por el jugador');
        self::notificarAdmins($sugerenciaId, $userId, trim($titulo));

        return [
            'success'      => true,
            'message'      => '✅ Sugerencia enviada. La comunidad puede votarla ahora.',
            'sugerencia_id' => $sugerenciaId
        ];
    }

    /* ============================================================
     * LISTADO PÚBLICO — v2.5.1: SOLO las APROBADAS por el admin
     * (aceptada / implementada). Las pendientes y rechazadas NO son
     * públicas: solo las ven su autor y los admins.
     * ============================================================ */
    public static function getSugerenciasPublicas($limit = 100)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $limit  = (int)$limit;

        $rows = $db->select(
            "SELECT s.*, u.username AS autor
             FROM ".$prefix."sugerencias s
             LEFT JOIN ".$prefix."users u ON u.id = s.user_id
             WHERE s.eliminada = 0
               AND s.estado IN ('aceptada', 'implementada')
             ORDER BY
                FIELD(s.estado, 'implementada', 'aceptada'),
                s.votos DESC,
                s.fecha_creacion DESC
             LIMIT ".$limit
        );

        $rows = self::addInfoToRows($rows);
        self::attachComentarios($rows);
        return $rows;
    }

    /* ============================================================
     * MIS SUGERENCIAS — v2.5.1: todas las del jugador (cualquier
     * estado). Así el autor ve sus pendientes (En Revisión) y sus
     * rechazadas (con el motivo) aunque no sean públicas.
     * ============================================================ */
    public static function getMisSugerencias($userId, $limit = 100)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $userId = (int)$userId;
        $limit  = (int)$limit;

        $rows = $db->select(
            "SELECT s.*, u.username AS autor
             FROM ".$prefix."sugerencias s
             LEFT JOIN ".$prefix."users u ON u.id = s.user_id
             WHERE s.eliminada = 0
               AND s.user_id = :uid
             ORDER BY s.fecha_creacion DESC
             LIMIT ".$limit,
            [':uid' => $userId]
        );

        $rows = self::addInfoToRows($rows);
        self::attachComentarios($rows);
        return $rows;
    }

    /* ============================================================
     * COMENTARIOS TIPO FORO (v2.5.1)
     * Solo en sugerencias PÚBLICAS (aceptada / implementada).
     * ============================================================ */
    public static function comentar($sugerenciaId, $userId, $texto)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $id     = (int)$sugerenciaId;
        $userId = (int)$userId;
        $texto  = trim($texto);

        $row = $db->selectSingle(
            "SELECT id, user_id, estado, eliminada FROM ".$prefix."sugerencias WHERE id = :id LIMIT 1",
            [':id' => $id]
        );

        if (!$row || (int)$row['eliminada'] === 1) {
            return ['success' => false, 'message' => '❌ La sugerencia no existe.'];
        }
        if (!in_array($row['estado'], ['aceptada', 'implementada'])) {
            return ['success' => false, 'message' => '❌ Solo se puede comentar en sugerencias aprobadas por el equipo.'];
        }

        if (strlen($texto) < self::COMENTARIO_MIN) {
            return ['success' => false, 'message' => '❌ El comentario es demasiado corto (mínimo '.self::COMENTARIO_MIN.' caracteres).'];
        }
        if (strlen($texto) > self::COMENTARIO_MAX) {
            return ['success' => false, 'message' => '❌ El comentario es demasiado largo (máximo '.self::COMENTARIO_MAX.' caracteres).'];
        }

        // Anti-spam: máximo por día
        $hace24h = self::now() - 86400;
        $cnt = $db->selectSingle(
            "SELECT COUNT(*) AS total FROM ".$prefix."sugerencias_comentarios
             WHERE user_id = :uid AND fecha > :h24 AND eliminado = 0",
            [':uid' => $userId, ':h24' => $hace24h]
        );
        if ((int)($cnt['total'] ?? 0) >= self::MAX_COMENTARIOS_POR_DIA) {
            return ['success' => false, 'message' => '❌ Ya escribiste '.self::MAX_COMENTARIOS_POR_DIA.' comentarios hoy. Vuelve mañana.'];
        }

        // Cooldown entre comentarios
        $last = $db->selectSingle(
            "SELECT fecha FROM ".$prefix."sugerencias_comentarios WHERE user_id = :uid ORDER BY fecha DESC LIMIT 1",
            [':uid' => $userId]
        );
        if ($last) {
            $diff = self::now() - (int)$last['fecha'];
            if ($diff < self::COMENTARIO_COOLDOWN) {
                $secs = self::COMENTARIO_COOLDOWN - $diff;
                return ['success' => false, 'message' => '⏳ Espera '.$secs.' segundo(s) antes de comentar otra vez.'];
            }
        }

        $db->insert(
            "INSERT INTO ".$prefix."sugerencias_comentarios
             (sugerencia_id, user_id, comentario, fecha, eliminado)
             VALUES (:sid, :uid, :txt, :now, 0)",
            [':sid' => $id, ':uid' => $userId, ':txt' => $texto, ':now' => self::now()]
        );

        self::log($id, $userId, null, 'comentario', 'Nuevo comentario de un jugador');

        // Avisar al autor de la sugerencia (si no se auto-comenta)
        if ((int)$row['user_id'] !== $userId) {
            self::notificarComentario($id, (int)$row['user_id'], $userId);
        }

        return ['success' => true, 'message' => '💬 Comentario publicado.'];
    }

    public static function getComentarios($sugerenciaId)
    {
        $db     = self::db();
        $prefix = self::prefix();

        $rows = $db->select(
            "SELECT c.*, u.username AS autor
             FROM ".$prefix."sugerencias_comentarios c
             LEFT JOIN ".$prefix."users u ON u.id = c.user_id
             WHERE c.sugerencia_id = :sid
               AND c.eliminado = 0
             ORDER BY c.fecha ASC",
            [':sid' => (int)$sugerenciaId]
        );

        return $rows ? $rows : [];
    }

    public static function getComentarioById($comentarioId)
    {
        $db     = self::db();
        $prefix = self::prefix();
        return $db->selectSingle(
            "SELECT * FROM ".$prefix."sugerencias_comentarios WHERE id = :cid LIMIT 1",
            [':cid' => (int)$comentarioId]
        );
    }

    /* Moderación: el admin borra un comentario (se marca eliminado) */
    public static function eliminarComentario($comentarioId, $adminId)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $cid    = (int)$comentarioId;

        $row = self::getComentarioById($cid);
        if (!$row || (int)$row['eliminado'] === 1) {
            return ['success' => false, 'message' => '❌ El comentario no existe o ya está borrado.'];
        }

        $db->update(
            "UPDATE ".$prefix."sugerencias_comentarios SET eliminado = 1 WHERE id = :cid",
            [':cid' => $cid]
        );

        self::log((int)$row['sugerencia_id'], null, (int)$adminId, 'comentario_borrado', 'Comentario #'.$cid.' eliminado por moderación');
        return ['success' => true, 'message' => '🗑 Comentario eliminado.'];
    }

    /* Conteo de comentarios por sugerencia (para los badges de la lista) */
    private static function attachComentarios(&$rows)
    {
        if (!$rows || !is_array($rows) || count($rows) === 0) return;

        $ids = array();
        foreach ($rows as $r) { $ids[] = (int)$r['id']; }
        if (count($ids) === 0) return;

        $db     = self::db();
        $prefix = self::prefix();
        $in     = implode(',', $ids);

        $cntRows = $db->select(
            "SELECT sugerencia_id, COUNT(*) AS total
             FROM ".$prefix."sugerencias_comentarios
             WHERE sugerencia_id IN (".$in.") AND eliminado = 0
             GROUP BY sugerencia_id"
        );

        $mapa = array();
        if ($cntRows && is_array($cntRows)) {
            foreach ($cntRows as $c) {
                $mapa[(int)$c['sugerencia_id']] = (int)$c['total'];
            }
        }

        foreach ($rows as &$r) {
            $r['comentarios'] = isset($mapa[(int)$r['id']]) ? $mapa[(int)$r['id']] : 0;
        }
        unset($r);
    }

    /* Aviso interno al autor cuando alguien comenta su sugerencia */
    public static function notificarComentario($sugerenciaId, $autorId, $quienComenta)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $autorId = (int)$autorId;
        if ($autorId <= 0) return;

        $userRow = $db->selectSingle(
            "SELECT username FROM ".$prefix."users WHERE id = :uid LIMIT 1",
            [':uid' => (int)$quienComenta]
        );
        $quien = $userRow ? $userRow['username'] : 'Un jugador';

        $universe = defined('UNIVERSE') ? UNIVERSE : 1;

        $db->insert(
            "INSERT INTO ".$prefix."messages
             (message_owner, message_sender, message_time, message_type,
              message_from, message_subject, message_text,
              message_unread, message_universe)
             VALUES (:owner, 0, :time, :mtype, :from, :subj, :txt, 1, :uni)",
            [
                ':owner' => $autorId,
                ':time'  => self::now(),
                ':mtype' => self::MSG_TYPE_SYSTEM,
                ':from'  => 'Sistema de Sugerencias',
                ':subj'  => 'Nuevo comentario en tu sugerencia #'.$sugerenciaId,
                ':txt'   => $quien." comentó tu sugerencia #".$sugerenciaId.".\n\nLéelo y responde en el foro de la comunidad:\ngame.php?page=soporte&tab=sugerencias&mode=sugerVer&id=".$sugerenciaId,
                ':uni'   => (int)$universe
            ]
        );
    }

    /* ============================================================
     * OBTENER SUGERENCIA POR ID
     * ============================================================ */
    public static function getSugerenciaById($id)
    {
        $db     = self::db();
        $prefix = self::prefix();

        $row = $db->selectSingle(
            "SELECT s.*, u.username AS autor, a.username AS admin_nombre
             FROM ".$prefix."sugerencias s
             LEFT JOIN ".$prefix."users u ON u.id = s.user_id
             LEFT JOIN ".$prefix."users a ON a.id = s.admin_id
             WHERE s.id = :id
               AND s.eliminada = 0
             LIMIT 1",
            [':id' => (int)$id]
        );

        if (!$row) return null;

        $row['estado_info'] = self::getEstadoInfo($row['estado']);
        return $row;
    }

    /* ============================================================
     * VOTAR — toggle: si ya votó, quita el voto; si no, lo pone.
     * No se puede votar la propia sugerencia.
     * ============================================================ */
    public static function votar($sugerenciaId, $userId)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $id     = (int)$sugerenciaId;
        $userId = (int)$userId;

        $row = $db->selectSingle(
            "SELECT id, user_id, estado, eliminada
             FROM ".$prefix."sugerencias
             WHERE id = :id
             LIMIT 1",
            [':id' => $id]
        );

        if (!$row || (int)$row['eliminada'] === 1) {
            return ['success' => false, 'message' => '❌ La sugerencia no existe.'];
        }
        if ((int)$row['user_id'] === $userId) {
            return ['success' => false, 'message' => '❌ No podés votar tu propia sugerencia.'];
        }
        /* v2.5.1: solo se vota lo APROBADO y público (aceptada).
           pendiente no es pública; rechazada/implementada están cerradas. */
        if ($row['estado'] !== 'aceptada') {
            return ['success' => false, 'message' => '❌ Esta sugerencia no está abierta a votación.'];
        }

        $yaVoto = $db->selectSingle(
            "SELECT user_id FROM ".$prefix."sugerencias_votos
             WHERE sugerencia_id = :sid AND user_id = :uid LIMIT 1",
            [':sid' => $id, ':uid' => $userId]
        );

        if ($yaVoto) {
            $db->delete(
                "DELETE FROM ".$prefix."sugerencias_votos
                 WHERE sugerencia_id = :sid AND user_id = :uid",
                [':sid' => $id, ':uid' => $userId]
            );
            $msg = '👍 Voto retirado.';
        } else {
            $db->insert(
                "INSERT INTO ".$prefix."sugerencias_votos (sugerencia_id, user_id, fecha)
                 VALUES (:sid, :uid, :now)",
                [':sid' => $id, ':uid' => $userId, ':now' => self::now()]
            );
            $msg = '✅ ¡Voto sumado! Gracias por participar.';
        }

        // Recalcular el contador (fuente de verdad: la tabla de votos)
        $cnt = $db->selectSingle(
            "SELECT COUNT(*) AS total FROM ".$prefix."sugerencias_votos WHERE sugerencia_id = :sid",
            [':sid' => $id]
        );
        $db->update(
            "UPDATE ".$prefix."sugerencias SET votos = :v WHERE id = :id",
            [':v' => (int)($cnt['total'] ?? 0), ':id' => $id]
        );

        return ['success' => true, 'message' => $msg, 'votado' => $yaVoto ? 0 : 1];
    }

    /* ============================================================
     * VOTOS DEL USUARIO — mapa id => 1 para pintar "ya votaste"
     * ============================================================ */
    public static function getVotosDeUsuario($userId)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $userId = (int)$userId;

        $rows = $db->select(
            "SELECT sugerencia_id FROM ".$prefix."sugerencias_votos WHERE user_id = :uid",
            [':uid' => $userId]
        );

        $mapa = [];
        if ($rows && is_array($rows)) {
            foreach ($rows as $r) {
                $mapa[(int)$r['sugerencia_id']] = 1;
            }
        }
        return $mapa;
    }

    private static function addInfoToRows($rows)
    {
        if (!$rows || !is_array($rows)) return [];

        foreach ($rows as &$row) {
            $row['estado_info'] = self::getEstadoInfo($row['estado']);
        }
        return $rows;
    }

    /* ============================================================
     * ESTADÍSTICAS (toolbar del hub + dashboard admin)
     * ============================================================ */
    public static function getStats()
    {
        $db     = self::db();
        $prefix = self::prefix();

        $row = $db->selectSingle(
            "SELECT
                SUM(CASE WHEN estado = 'pendiente' THEN 1 ELSE 0 END) AS pendientes,
                SUM(CASE WHEN estado = 'aceptada' THEN 1 ELSE 0 END) AS aceptadas,
                SUM(CASE WHEN estado = 'implementada' THEN 1 ELSE 0 END) AS implementadas,
                SUM(CASE WHEN estado = 'rechazada' THEN 1 ELSE 0 END) AS rechazadas,
                COUNT(*) AS total
             FROM ".$prefix."sugerencias WHERE eliminada = 0"
        );

        return [
            'pendientes'    => (int)($row['pendientes'] ?? 0),
            'aceptadas'     => (int)($row['aceptadas'] ?? 0),
            'implementadas' => (int)($row['implementadas'] ?? 0),
            'rechazadas'    => (int)($row['rechazadas'] ?? 0),
            'total'         => (int)($row['total'] ?? 0)
        ];
    }

    /* ============================================================
     * LISTADOS DEL ADMIN
     * ============================================================ */
    public static function getPendientes()
    {
        return self::adminList("estado = 'pendiente'", "s.votos DESC, s.fecha_creacion ASC");
    }

    public static function getAceptadas()
    {
        return self::adminList("estado = 'aceptada'", "s.votos DESC, s.fecha_creacion ASC");
    }

    public static function getImplementadas()
    {
        return self::adminList("estado = 'implementada'", "s.fecha_cambio DESC");
    }

    public static function getRechazadas()
    {
        return self::adminList("estado = 'rechazada'", "s.fecha_cambio DESC");
    }

    private static function adminList($where, $order)
    {
        $db     = self::db();
        $prefix = self::prefix();

        $rows = $db->select(
            "SELECT s.*, u.username AS autor, a.username AS admin_nombre
             FROM ".$prefix."sugerencias s
             LEFT JOIN ".$prefix."users u ON u.id = s.user_id
             LEFT JOIN ".$prefix."users a ON a.id = s.admin_id
             WHERE s.eliminada = 0 AND ".$where."
             ORDER BY ".$order
        );

        return self::addInfoToRows($rows);
    }

    /* ============================================================
     * ACCIONES DEL ADMIN
     * ============================================================ */
    public static function aceptar($id, $adminId, $nota = '')
    {
        return self::cambiarEstado($id, $adminId, 'aceptada', $nota, ['pendiente'], 'aceptada');
    }

    public static function rechazar($id, $adminId, $motivo)
    {
        $motivo = trim($motivo);
        if (strlen($motivo) < 5) {
            return ['success' => false, 'message' => '❌ El motivo del rechazo es obligatorio (mínimo 5 caracteres).'];
        }
        return self::cambiarEstado($id, $adminId, 'rechazada', $motivo, ['pendiente', 'aceptada'], 'rechazada');
    }

    public static function implementar($id, $adminId, $nota = '')
    {
        return self::cambiarEstado($id, $adminId, 'implementada', $nota, ['pendiente', 'aceptada'], 'implementada');
    }

    private static function cambiarEstado($id, $adminId, $nuevoEstado, $nota, $estadosPermitidos, $tipoAviso)
    {
        $db     = self::db();
        $prefix = self::prefix();
        $id     = (int)$id;
        $adminId = (int)$adminId;

        $row = self::getSugerenciaById($id);
        if (!$row) {
            return ['success' => false, 'message' => '❌ Sugerencia no encontrada.'];
        }
        if (!in_array($row['estado'], $estadosPermitidos)) {
            return ['success' => false, 'message' => '❌ La sugerencia no está en un estado que permita esa acción.'];
        }

        $now = self::now();

        $db->update(
            "UPDATE ".$prefix."sugerencias
             SET estado = :est,
                 admin_id = :aid,
                 nota_admin = :nota,
                 fecha_cambio = :now
             WHERE id = :id",
            [
                ':est'  => $nuevoEstado,
                ':aid'  => $adminId,
                ':nota' => ($nota !== '' ? $nota : null),
                ':now'  => $now,
                ':id'   => $id
            ]
        );

        self::log($id, null, $adminId, $nuevoEstado, $nota !== '' ? $nota : 'Sin nota');
        self::notificarJugador($id, (int)$row['user_id'], $tipoAviso, $nota);

        return ['success' => true, 'message' => '✅ Sugerencia marcada como '.$row['estado_info']['texto'].' → '.$nuevoEstado.'.'];
    }

    /* ============================================================
     * NOTIFICACIONES (messages, tipo 4 = Sistema, sin emojis en BD)
     * ============================================================ */
    public static function notificarAdmins($sugerenciaId, $userId, $titulo)
    {
        $db     = self::db();
        $prefix = self::prefix();

        $userRow = $db->selectSingle(
            "SELECT username FROM ".$prefix."users WHERE id = :uid LIMIT 1",
            [':uid' => (int)$userId]
        );
        $username = $userRow ? $userRow['username'] : 'Desconocido';

        $admins = $db->select(
            "SELECT id FROM ".$prefix."users WHERE authlevel >= 1"
        );
        if (!$admins || !is_array($admins)) return;

        $universe = defined('UNIVERSE') ? UNIVERSE : 1;
        $now      = self::now();

        $subject = "Nueva sugerencia #".$sugerenciaId;
        $text    = "El jugador ".$username." ha enviado una nueva sugerencia para revisar.\n\n".
                   "Titulo: ".$titulo."\n\n".
                   "Aprobar o rechazar: admin.php?page=support&tab=sugerencias";

        foreach ($admins as $admin) {
            $db->insert(
                "INSERT INTO ".$prefix."messages
                 (message_owner, message_sender, message_time, message_type,
                  message_from, message_subject, message_text,
                  message_unread, message_universe)
                 VALUES (:owner, 0, :time, :mtype, :from, :subj, :txt, 1, :uni)",
                [
                    ':owner' => (int)$admin['id'],
                    ':time'  => $now,
                    ':mtype' => self::MSG_TYPE_SYSTEM,
                    ':from'  => 'Sistema de Sugerencias',
                    ':subj'  => $subject,
                    ':txt'   => $text,
                    ':uni'   => (int)$universe
                ]
            );
        }
    }

    public static function notificarJugador($sugerenciaId, $userId, $tipo, $nota = '')
    {
        $db     = self::db();
        $prefix = self::prefix();
        $userId = (int)$userId;

        if ($userId <= 0) return;

        switch ($tipo) {
            case 'aceptada':
                $subject = 'Sugerencia #'.$sugerenciaId.' aprobada';
                $text    = "Tu sugerencia #".$sugerenciaId." fue APROBADA por el equipo.\n\n".
                           "Ahora es pública: todos los jugadores pueden verla, votarla y comentarla como un foro en game.php?page=soporte&tab=sugerencias";
                break;
            case 'implementada':
                $subject = 'Sugerencia #'.$sugerenciaId.' implementada';
                $text    = "¡Buenas noticias! Tu sugerencia #".$sugerenciaId." ya fue IMPLEMENTADA en el juego.\n\n".
                           "Gracias por ayudar a mejorar AstroIO.";
                break;
            case 'rechazada':
                $subject = 'Sugerencia #'.$sugerenciaId.' rechazada';
                $text    = "Tu sugerencia #".$sugerenciaId." fue rechazada por el equipo.\n\n".
                           ($nota !== '' ? "Motivo: ".$nota."\n\n" : "").
                           "Gracias por participar igualmente.";
                break;
            default:
                return;
        }

        $universe = defined('UNIVERSE') ? UNIVERSE : 1;
        $now      = self::now();

        $db->insert(
            "INSERT INTO ".$prefix."messages
             (message_owner, message_sender, message_time, message_type,
              message_from, message_subject, message_text,
              message_unread, message_universe)
             VALUES (:owner, 0, :time, :mtype, :from, :subj, :txt, 1, :uni)",
            [
                ':owner' => $userId,
                ':time'  => $now,
                ':mtype' => self::MSG_TYPE_SYSTEM,
                ':from'  => 'Sistema de Sugerencias',
                ':subj'  => $subject,
                ':txt'   => $text,
                ':uni'   => (int)$universe
            ]
        );
    }

    /* ============================================================
     * LOG DE AUDITORÍA
     * ============================================================ */
    public static function log($sugerenciaId, $userId, $adminId, $accion, $detalle = '')
    {
        $db     = self::db();
        $prefix = self::prefix();

        try {
            $db->insert(
                "INSERT INTO ".$prefix."sugerencias_log
                 (sugerencia_id, user_id, admin_id, accion, detalle, ip, fecha)
                 VALUES (:sid, :uid, :aid, :acc, :det, :ip, :now)",
                [
                    ':sid' => (int)$sugerenciaId,
                    ':uid' => $userId ? (int)$userId : null,
                    ':aid' => $adminId ? (int)$adminId : null,
                    ':acc' => $accion,
                    ':det' => $detalle,
                    ':ip'  => isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : null,
                    ':now' => self::now()
                ]
            );
        } catch (Exception $e) {
            // Silencioso
        }
    }

    public static function getLogBySugerencia($sugerenciaId)
    {
        $db     = self::db();
        $prefix = self::prefix();

        $rows = $db->select(
            "SELECT l.*, u.username AS user_name, a.username AS admin_name
             FROM ".$prefix."sugerencias_log l
             LEFT JOIN ".$prefix."users u ON u.id = l.user_id
             LEFT JOIN ".$prefix."users a ON a.id = l.admin_id
             WHERE l.sugerencia_id = :sid
             ORDER BY l.fecha ASC",
            [':sid' => (int)$sugerenciaId]
        );

        return $rows ? $rows : [];
    }
}
