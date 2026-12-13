// backend/services/shop.js
// ============================================================
// 🔥 TIENDA — RoyalBet
// Vende EMOJIS (para usar en las mesas mientras se juega),
// REGALOS interactivos (se consumen al enviarlos, estilo Mall
// de MTT Sports) y ESTILOS DE CARTAS.
//   Emojis        : precios de 1 a 4 NTX-20 (uso ilimitado)
//   Regalos       : precios de 5 a 100 NTX-20 (consumibles, qty)
//   Estilos cartas: precios de 1 a 3 NTX-20 (Clásico gratis)
// El NTX-20 pagado se acumula en el FONDO DEL PROYECTO (bank_reserves).
// ============================================================
const pool = require('../db');

// Validación local del catálogo (defensa en profundidad; el catálogo real
// vive en shop_items y se siembra con la base de datos).
const CATALOG_RULES = {
    emote:      { min: 1, max: 4 },
    card_style: { min: 0, max: 50 },
    gift:       { min: 1, max: 100 },
};

// 🔥 MIGRACIÓN IDEMPOTENTE: instancias previas no tienen icon/description/
// consumable (shop_items) ni qty (user_items). Se agregan una sola vez.
let schemaReady = null;
async function ensureShopColumns() {
    if (schemaReady) return schemaReady;
    schemaReady = (async () => {
        const [colsShop] = await pool.query(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'shop_items'"
        );
        const have = new Set(colsShop.map(c => c.COLUMN_NAME));
        if (!have.has('icon')) await pool.query("ALTER TABLE shop_items ADD COLUMN icon VARCHAR(32) NULL AFTER value");
        if (!have.has('description')) await pool.query("ALTER TABLE shop_items ADD COLUMN description VARCHAR(160) NULL AFTER icon");
        if (!have.has('consumable')) await pool.query("ALTER TABLE shop_items ADD COLUMN consumable TINYINT(1) NOT NULL DEFAULT 0 AFTER description");
        const [colsUi] = await pool.query(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'user_items'"
        );
        const haveUi = new Set(colsUi.map(c => c.COLUMN_NAME));
        if (!haveUi.has('qty')) await pool.query("ALTER TABLE user_items ADD COLUMN qty INT NOT NULL DEFAULT 1 AFTER item_id");
    })().catch(err => { schemaReady = null; throw err; });
    return schemaReady;
}

const OWNERSHIP_CACHE_TTL_MS = 30 * 1000;
const ownershipCache = new Map(); // `${userId}:${value}` -> { owned, at }

// 🔥 AUTO-SEED DEL CATÁLOGO (13-dic): el seed anterior solo corría al
// re-importar init_db.sql, así que la Tienda salía VACÍA (sección de emojis
// sin nada). Ahora el backend siembra el catálogo solo al arrancar.
// INSERT IGNORE con IDs fijos: no duplica si ya existen las filas.
const CATALOG_SEED = [
    // Estilos de cartas (value = clave de CARD_STYLES en PokerTable.jsx)
    [1, 'card_style', 'Clásico', 'clasico', '🃏', 'El estilo original, gratis para todos.', 0, 0, 0],
    [2, 'card_style', 'Neón', 'neon', '💠', 'Cartas oscuras con borde cian brillante.', 0, 5, 1],
    [3, 'card_style', 'Vintage', 'vintage', '🎩', 'Papel antiguo estilo salón del oeste.', 0, 8, 2],
    [4, 'card_style', 'Esmeralda', 'esmeralda', '🍀', 'Verde casino con brillo esmeralda.', 0, 12, 3],
    [5, 'card_style', 'Real Púrpura', 'royal', '👑', 'Estilo de la realeza, púrpura brillante.', 0, 20, 4],
    [6, 'card_style', 'Dorado', 'dorado', '🏆', 'Oro puro en cada mano que ganes.', 0, 30, 5],
    // 🎭 Emojis con efecto (reacción en la mesa, animación al enviar)
    [10, 'emote', 'Palmadita', '🤣', '🤣', 'Risas a carcajadas', 0, 1, 1],
    [11, 'emote', 'Vergüenza', '😅', '😅', 'Uy... qué momento', 0, 1, 2],
    [12, 'emote', 'Pensando', '🤔', '🤔', 'Estoy calculando tu bluff', 0, 1, 3],
    [13, 'emote', 'Fiesta', '🎉', '🎉', '¡Celebra la mano ganada!', 0, 2, 4],
    [14, 'emote', 'Corazón', '😍', '😍', 'Qué jugada tan hermosa', 0, 2, 5],
    [15, 'emote', 'Llorando', '😭', '😭', 'Bad beat... otra vez', 0, 1, 6],
    [16, 'emote', 'Cool', '😎', '😎', 'Todo bajo control', 0, 2, 7],
    [17, 'emote', 'Cara de póker', '😐', '😐', 'Sin expresión. Nada que ver.', 0, 3, 8],
    [18, 'emote', 'Sorpresa', '😲', '😲', '¡No lo puedo creer!', 0, 1, 9],
    [19, 'emote', 'Pulgares', '👍', '👍', 'Bien jugado', 0, 1, 10],
    [20, 'emote', 'Saludo', '👋', '👋', 'Hola a todos en la mesa', 0, 1, 11],
    [21, 'emote', 'Furia', '😡', '😡', '¡Ese river fue injusto!', 0, 2, 12],
    [22, 'emote', 'Bostezo', '🥱', '🥱', 'Rápido con la acción...', 0, 1, 13],
    [23, 'emote', 'Dinero', '🤑', '🤑', 'Ese pot es mío', 0, 2, 14],
    [24, 'emote', 'Espíritu', '👻', '👻', 'Soy invisible, no me veis', 0, 2, 15],
    [25, 'emote', 'Truco', '🃏', '🃏', 'Carta comodín en la manga', 0, 3, 16],
    [26, 'emote', 'Fuego', '🔥', '🔥', '¡Estoy en racha!', 0, 3, 17],
    [27, 'emote', 'Cien', '💯', '💯', 'Perfecto, ni un error', 0, 2, 18],
    [28, 'emote', 'Vomitooo', '🤮', '🤮', 'Qué mano tan fea', 0, 2, 19],
    [29, 'emote', 'Risa', '😂', '😂', 'Me muero de risa', 0, 1, 20],
    [30, 'emote', 'Cohete', '🚀', '🚀', '¡Subiendo como un cohete!', 0, 3, 21],
    [31, 'emote', 'Medita', '🧘', '🧘', 'Paciencia, ya llegará la mano', 0, 2, 22],
    [32, 'emote', 'Popcorn', '🍿', '🍿', 'Viendo el espectáculo', 0, 2, 23],
    // 🎁 Regalos interactivos (consumibles: se envían a toda la mesa)
    [50, 'gift', 'Cerveza', 'beer', '🍺', '¡Brindemos por la victoria!', 1, 8, 1],
    [51, 'gift', 'Balón', 'football', '⚽', 'Un clásico porró de fútbol', 1, 8, 2],
    [52, 'gift', 'Apretón', 'handshake', '🤝', 'Saludo deportivo entre rivales', 1, 6, 3],
    [53, 'gift', 'Rosas', 'roses', '🌹', 'Transmite amor sin fin', 1, 10, 4],
    [54, 'gift', 'Navidad', 'christmas', '🎄', '¡Feliz navidad en la mesa!', 1, 12, 5],
    [55, 'gift', 'Cohete auto', 'racecar', '🏎️', '¡Velocidad y adrenalina!', 1, 25, 6],
    [56, 'gift', 'Ramo', 'bouquet', '💐', 'Un ramo espectacular', 1, 20, 7],
    [57, 'gift', 'Torta', 'cake', '🎂', '¡Felicidades en tu día!', 1, 12, 8],
];

let catalogReady = null;
async function ensureCatalog() {
    if (!catalogReady) {
        catalogReady = (async () => {
            await ensureShopColumns();
            await pool.query(
                `INSERT IGNORE INTO shop_items (id, item_type, name, value, icon, description, consumable, price_ntx, sort_order, active)
                 VALUES ${CATALOG_SEED.map(() => '(?, ?, ?, ?, ?, ?, ?, ?, ?, 1)').join(', ')}`,
                CATALOG_SEED.flat()
            );
            // Corrige el desajuste viejo: el seed inicial guardaba 'classic' (EN)
            // pero la mesa usa la clave 'clasico' (ES) → el estilo equipado no pegaba.
            await pool.query("UPDATE shop_items SET value = 'clasico' WHERE item_type = 'card_style' AND value = 'classic'");
        })().catch(err => { catalogReady = null; throw err; });
    }
    return catalogReady;
}
ensureCatalog().catch(e => console.error('[shop] ensureCatalog:', e.message));

function invalidateOwnershipCache(userId = null) {
    if (userId === null) return ownershipCache.clear();
    for (const key of ownershipCache.keys()) {
        if (key.startsWith(`${userId}:`)) ownershipCache.delete(key);
    }
}

// Reparto puro (testeable sin BD): precio válido por tipo de artículo
function isPriceValidForType(itemType, price) {
    const rule = CATALOG_RULES[itemType];
    if (!rule) return false;
    const p = Number(price);
    return Number.isFinite(p) && p >= rule.min && p <= rule.max;
}

// Lista el catálogo activo + marca lo que el usuario ya posee (y qty de regalos)
async function listShop(userId = null) {
    await ensureCatalog();
    const [items] = await pool.query(
        'SELECT id, item_type, name, value, icon, description, consumable, price_ntx, sort_order FROM shop_items WHERE active = 1 ORDER BY item_type, sort_order'
    );
    let owned = new Map(); // item_id -> qty
    let equippedCardStyle = null;
    if (userId) {
        const [rows] = await pool.query('SELECT item_id, qty FROM user_items WHERE user_id = ? AND qty > 0', [userId]);
        owned = new Map(rows.map(r => [r.item_id, r.qty]));
        const [prefs] = await pool.query('SELECT equipped_card_style FROM user_preferences WHERE user_id = ?', [userId]);
        equippedCardStyle = prefs[0]?.equipped_card_style ?? null;
    }
    return {
        emotes: items.filter(i => i.item_type === 'emote').map(i => ({ ...i, owned: owned.has(i.id) })),
        gifts: items.filter(i => i.item_type === 'gift').map(i => ({
            ...i,
            owned: owned.has(i.id),
            qty: owned.get(i.id) || 0,
        })),
        cardStyles: items.filter(i => i.item_type === 'card_style').map(i => ({
            ...i,
            owned: owned.has(i.id) || Number(i.price_ntx) === 0,
            equipped: equippedCardStyle === i.id,
        })),
        equippedCardStyle,
    };
}

// Compra: transacción — descuenta NTX-20, registra inventario y suma al Fondo del Proyecto
async function purchaseItem(userId, itemId) {
    const connection = await pool.getConnection();
    try {
        await connection.beginTransaction();

        const [items] = await connection.query(
            'SELECT id, item_type, name, value, price_ntx FROM shop_items WHERE id = ? AND active = 1 FOR UPDATE',
            [itemId]
        );
        const item = items[0];
        if (!item) throw new Error('Artículo no encontrado');
        if (!isPriceValidForType(item.item_type, item.price_ntx)) {
            throw new Error('Precio del artículo fuera de rango permitido');
        }

        const [dupe] = await connection.query(
            'SELECT id, qty FROM user_items WHERE user_id = ? AND item_id = ? FOR UPDATE',
            [userId, itemId]
        );
        // 🔥 REGALOS CONSUMIBLES: se pueden recomprar (qty+1), como los props
        // de MTT. Emotes/estilos siguen siendo únicos.
        if (dupe.length > 0 && !item.consumable) throw new Error('Ya tienes este artículo');

        // El estilo Clásico es gratis y lo tiene todo el mundo: no se compra
        if (item.item_type === 'card_style' && Number(item.price_ntx) === 0) {
            throw new Error('Este estilo ya viene incluido por defecto');
        }

        const [wallets] = await connection.query(
            'SELECT balance_ntx FROM wallets WHERE user_id = ? FOR UPDATE',
            [userId]
        );
        if (!wallets[0]) throw new Error('Billetera no encontrada');
        const price = Number(item.price_ntx);
        if (Number(wallets[0].balance_ntx) < price) {
            throw new Error('Saldo NTX-20 insuficiente');
        }

        await connection.query(
            'UPDATE wallets SET balance_ntx = balance_ntx - ? WHERE user_id = ?',
            [price, userId]
        );
        if (dupe.length > 0) {
            // Regalo que ya tenía: incrementa cantidad
            await connection.query(
                'UPDATE user_items SET qty = qty + 1 WHERE user_id = ? AND item_id = ?',
                [userId, itemId]
            );
        } else {
            await connection.query(
                'INSERT INTO user_items (user_id, item_id, qty) VALUES (?, ?, 1)',
                [userId, itemId]
            );
        }
        // El dinero de la Tienda entra al FONDO DEL PROYECTO
        await connection.query(
            'UPDATE bank_reserves SET balance_ntx = balance_ntx + ? WHERE id = 1',
            [price]
        );

        await connection.commit();
        invalidateOwnershipCache(userId);
        return { ok: true, item: { id: item.id, name: item.name, type: item.item_type }, price };
    } catch (err) {
        await connection.rollback();
        throw err;
    } finally {
        connection.release();
    }
}

// Equipa un estilo de cartas (debe ser suyo, o el Clásico gratis)
async function equipCardStyle(userId, itemId) {
    const [items] = await pool.query(
        "SELECT id, value FROM shop_items WHERE id = ? AND item_type = 'card_style' AND active = 1",
        [itemId]
    );
    const item = items[0];
    if (!item) throw new Error('Estilo de cartas no encontrado');

    if (Number((await pool.query('SELECT price_ntx FROM shop_items WHERE id = ?', [itemId]))[0][0].price_ntx) > 0) {
        const [owned] = await pool.query(
            'SELECT id FROM user_items WHERE user_id = ? AND item_id = ?',
            [userId, itemId]
        );
        if (owned.length === 0) throw new Error('Debes comprar este estilo antes de equiparlo');
    }

    await pool.query(
        `INSERT INTO user_preferences (user_id, equipped_card_style) VALUES (?, ?)
         ON DUPLICATE KEY UPDATE equipped_card_style = VALUES(equipped_card_style)`,
        [userId, itemId]
    );
    return { ok: true, style: item.value };
}

// Estilo equipado (para el motor visual de las cartas); null => Clásico
async function getEquippedStyle(userId) {
    const [rows] = await pool.query(
        `SELECT sp.value FROM user_preferences up
         JOIN shop_items sp ON sp.id = up.equipped_card_style
         WHERE up.user_id = ?`,
        [userId]
    );
    return rows[0]?.value || 'clasico';
}

// ¿El jugador posee este emoji? (usado por los sockets al enviar un emote)
async function ownsEmote(userId, emoteValue) {
    const key = `${userId}:${emoteValue}`;
    const cached = ownershipCache.get(key);
    if (cached && (Date.now() - cached.at) < OWNERSHIP_CACHE_TTL_MS) return cached.owned;

    const [rows] = await pool.query(
        `SELECT ui.id FROM user_items ui
         JOIN shop_items si ON si.id = ui.item_id
         WHERE ui.user_id = ? AND si.value = ? AND si.item_type = 'emote' AND si.active = 1`,
        [userId, String(emoteValue).slice(0, 40)]
    );
    const owned = rows.length > 0;
    ownershipCache.set(key, { owned, at: Date.now() });
    return owned;
}

// 🔥 REGALO: valida y consume 1 unidad del inventario (estilo props de MTT).
// Devuelve el ítem enviado para que el socket lo difunda.
async function consumeGift(userId, giftValue) {
    await ensureShopColumns();
    invalidateOwnershipCache(userId);
    const connection = await pool.getConnection();
    try {
        await connection.beginTransaction();
        const [items] = await connection.query(
            "SELECT id, name, value, icon, consumable FROM shop_items WHERE value = ? AND item_type = 'gift' AND active = 1 FOR UPDATE",
            [String(giftValue).slice(0, 40)]
        );
        const item = items[0];
        if (!item) throw new Error('Regalo no encontrado');
        if (!item.consumable) throw new Error('Regalo inválido');

        const [rows] = await connection.query(
            'SELECT id, qty FROM user_items WHERE user_id = ? AND item_id = ? FOR UPDATE',
            [userId, item.id]
        );
        if (!rows[0] || rows[0].qty < 1) {
            throw new Error('No tienes unidades de este regalo. Cómpralo en la Tienda.');
        }
        if (rows[0].qty === 1) {
            await connection.query('DELETE FROM user_items WHERE id = ?', [rows[0].id]);
        } else {
            await connection.query('UPDATE user_items SET qty = qty - 1 WHERE id = ?', [rows[0].id]);
        }
        await connection.commit();
        invalidateOwnershipCache(userId);
        return { ok: true, id: item.id, name: item.name, icon: item.icon || '🎁', value: item.value };
    } catch (err) {
        await connection.rollback();
        invalidateOwnershipCache(userId);
        throw err;
    } finally {
        connection.release();
    }
}

module.exports = {
    CATALOG_RULES,
    isPriceValidForType,
    ensureShopColumns,
    listShop,
    purchaseItem,
    equipCardStyle,
    getEquippedStyle,
    ownsEmote,
    consumeGift,
    invalidateOwnershipCache,
};
