import React, { useState, useEffect, useCallback } from 'react';
import { API_URL } from './config';

// 🔥 TIENDA estilo Mall de MTT Sports:
//   - Chips de categoría (Todos / Emojis / Regalos / Cartas)
//   - Tarjetas de ítem con ícono, descripción y precio en píldora dorada
//   - Regalos consumibles con contador de unidades (x3), como los props de MTT
//   - Estilos de cartas equipables con mini-vista previa

// 🔥 PREVISUALIZACIÓN de los estilos de cartas (igual que en la mesa)
const STYLE_PREVIEWS = {
  clasico:   { face: 'linear-gradient(135deg, #ffffff 0%, #e0e0e0 100%)', back: 'repeating-linear-gradient(45deg, #1a202c, #1a202c 10px, #2d3748 10px, #2d3748 20px)', border: '#555', color: '#111' },
  neon:      { face: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)', back: 'repeating-linear-gradient(45deg, #0f172a, #0f172a 10px, #164e63 10px, #164e63 20px)', border: '#22d3ee', color: '#22d3ee' },
  vintage:   { face: 'linear-gradient(135deg, #f5e6c8 0%, #e3cb9a 100%)', back: 'repeating-linear-gradient(45deg, #4a3728, #4a3728 10px, #6b4f3a 10px, #6b4f3a 20px)', border: '#8b6f47', color: '#111' },
  esmeralda: { face: 'linear-gradient(135deg, #ecfdf5 0%, #a7f3d0 100%)', back: 'repeating-linear-gradient(45deg, #022c22, #022c22 10px, #065f46 10px, #065f46 20px)', border: '#10b981', color: '#065f46' },
  dorado:    { face: 'linear-gradient(135deg, #fffbeb 0%, #fde68a 100%)', back: 'repeating-linear-gradient(45deg, #422006, #422006 10px, #b45309 10px, #b45309 20px)', border: '#f59e0b', color: '#b45309' },
  royal:     { face: 'linear-gradient(135deg, #faf5ff 0%, #e9d5ff 100%)', back: 'repeating-linear-gradient(45deg, #2e1065, #2e1065 10px, #6d28d9 10px, #6d28d9 20px)', border: '#a855f7', color: '#6b21a8' },
};

const MiniCard = ({ styleKey }) => {
  const skin = STYLE_PREVIEWS[styleKey] || STYLE_PREVIEWS.clasico;
  return (
    <div style={{ width: '46px', height: '64px', borderRadius: '6px', background: skin.face, border: `1px solid ${skin.border}`, boxShadow: '0 4px 10px rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: skin.color, fontWeight: '900', fontSize: '1.05rem' }}>
      ♠
    </div>
  );
};

// Píldora de precio con moneda NTX (estilo MTT: fondo oscuro + moneda dorada)
const PriceTag = ({ price }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: '5px', background: '#262628', padding: '3px 10px', borderRadius: '14px' }}>
    <img src="/ntx.png" alt="NTX" style={{ width: '14px', height: '14px', borderRadius: '50%' }} onError={(e) => { e.target.style.display = 'none'; }} />
    <span style={{ color: '#e2b04a', fontWeight: 'bold', fontSize: '12.5px' }}>
      {Number(price) === 0 ? 'Gratis' : `${Number(price).toFixed(0)}`}
    </span>
  </div>
);

const CATEGORIES = [
  { key: 'all', label: 'Todos' },
  { key: 'emotes', label: '😀 Emojis' },
  { key: 'gifts', label: '🎁 Regalos' },
  { key: 'cardStyles', label: '🂡 Cartas' },
];

const Tienda = ({ user, onBack, fetchBalance, onGoWallet }) => {
  const [cat, setCat] = useState('all');
  const [items, setItems] = useState({ emotes: [], gifts: [], cardStyles: [] });
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const [toast, setToast] = useState(null);

  const showToast = (msg, type = 'ok') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  };

  const loadShop = useCallback(async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/shop/items`, { headers: { Authorization: `Bearer ${token}` } });
      if (!res.ok) throw new Error('No se pudo cargar la tienda');
      setItems(await res.json());
    } catch (e) {
      showToast(e.message, 'error');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { loadShop(); }, [loadShop]);

  const buyItem = async (item) => {
    const consumable = item.consumable || item.qty != null;
    const msg = consumable
      ? `¿Comprar 1x "${item.name}" por ${Number(item.price_ntx).toFixed(0)} NTX-20? (se consume al enviarlo en la mesa)`
      : `¿Comprar "${item.name}" por ${Number(item.price_ntx).toFixed(0)} NTX-20?`;
    if (!window.confirm(msg)) return;
    setBusyId(item.id);
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/shop/purchase`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ itemId: item.id }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Error al comprar');
      showToast(`¡Compraste ${item.name}!`);
      if (fetchBalance) fetchBalance();
      await loadShop();
    } catch (e) {
      showToast(e.message, 'error');
    } finally {
      setBusyId(null);
    }
  };

  const equipStyle = async (item) => {
    setBusyId(item.id);
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/shop/equip`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ itemId: item.id }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Error al equipar');
      showToast(`Estilo "${item.name}" equipado`);
      await loadShop();
    } catch (e) {
      showToast(e.message, 'error');
    } finally {
      setBusyId(null);
    }
  };

  const allItems = [...(items.gifts || []), ...(items.emotes || []), ...(items.cardStyles || [])];
  const list = cat === 'all' ? allItems : (items[cat] || []);
  const countFor = (key) => key === 'all' ? allItems.length : (items[key] || []).length;

  // 🔥 Tarjeta de ítem estilo Mall: ícono grande a la izquierda, nombre +
  // descripción a la derecha, precio en píldora y botón de acción abajo.
  const renderCard = (item) => {
    // 🔥 FIX "Fiesta0" (13-dic): con cat==='all' y consumable=0 numérico la
    // expresión devolvía 0 y JSX lo pintaba tras el nombre. ¡¡ lo evita !!
    const isGift = item.item_type === 'gift' || cat === 'gifts' || (cat === 'all' && !!item.consumable);
    const isCardStyle = item.item_type === 'card_style';
    const busy = busyId === item.id;
    return (
      <div key={`${item.item_type}-${item.id}`} style={{
        background: '#1c1c1e', borderRadius: '14px', padding: '14px',
        display: 'flex', gap: '12px', alignItems: 'center', minHeight: '118px',
        border: isCardStyle && item.equipped ? '2px solid #00b86b' : '1px solid #2a2a2c',
      }}>
        {/* Ícono */}
        <div style={{ width: '64px', height: '64px', flexShrink: 0, borderRadius: '12px', background: 'radial-gradient(circle at 35% 30%, #2e2e31, #171719)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: isCardStyle ? '1rem' : '2.2rem', lineHeight: 1 }}>
          {isCardStyle ? <MiniCard styleKey={item.value} /> : (item.icon || item.value)}
        </div>
        {/* Nombre + descripción + precio */}
        <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <div style={{ color: 'white', fontWeight: 'bold', fontSize: '14px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
            {item.name}
            {isGift && item.qty > 0 && (
              <span style={{ marginLeft: '8px', background: '#0f3d26', color: '#00e676', borderRadius: '10px', padding: '1px 8px', fontSize: '11px', fontWeight: 'bold' }}>x{item.qty}</span>
            )}
          </div>
          {item.description && (
            <div style={{ color: '#9a9a9e', fontSize: '12px', lineHeight: 1.35, display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
              {item.description}
            </div>
          )}
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '2px' }}>
            <PriceTag price={item.price_ntx} />
            {isGift && <span style={{ color: '#6f6f74', fontSize: '10.5px' }}>se consume al usar</span>}
          </div>
        </div>
        {/* Acción */}
        <div style={{ flexShrink: 0, display: 'flex', flexDirection: 'column', gap: '6px', alignItems: 'stretch' }}>
          {isCardStyle ? (
            Number(item.price_ntx) === 0 || item.owned ? (
              item.equipped ? (
                <div style={{ color: '#00b86b', fontSize: '12px', fontWeight: 'bold', padding: '8px 10px' }}>✓ Equipado</div>
              ) : (
                <button onClick={() => equipStyle(item)} disabled={busy}
                  style={{ padding: '9px 14px', background: 'transparent', color: '#00b86b', border: '2px solid #00b86b', borderRadius: '9px', fontWeight: 'bold', cursor: 'pointer', fontSize: '13px' }}>
                  Equipar
                </button>
              )
            ) : (
              <button onClick={() => buyItem(item)} disabled={busy}
                style={{ padding: '9px 14px', background: '#00b86b', color: 'white', border: 'none', borderRadius: '9px', fontWeight: 'bold', cursor: busy ? 'wait' : 'pointer', fontSize: '13px' }}>
                {busy ? '...' : 'Comprar'}
              </button>
            )
          ) : (
            item.owned ? (
              isGift ? (
                <button onClick={() => buyItem(item)} disabled={busy}
                  style={{ padding: '9px 14px', background: '#262628', color: '#e2b04a', border: '1px solid #3a3a3c', borderRadius: '9px', fontWeight: 'bold', cursor: busy ? 'wait' : 'pointer', fontSize: '13px' }}>
                  {busy ? '...' : '+ Más'}
                </button>
              ) : (
                <div style={{ color: '#00b86b', fontSize: '12px', fontWeight: 'bold', padding: '8px 10px' }}>✓ Listo</div>
              )
            ) : (
              <button onClick={() => buyItem(item)} disabled={busy}
                style={{ padding: '9px 14px', background: '#00b86b', color: 'white', border: 'none', borderRadius: '9px', fontWeight: 'bold', cursor: busy ? 'wait' : 'pointer', fontSize: '13px' }}>
                {busy ? '...' : 'Comprar'}
              </button>
            )
          )}
        </div>
      </div>
    );
  };

  return (
    <div style={{ backgroundColor: '#0b0b0d', minHeight: '100vh', color: 'white', paddingBottom: '40px' }}>
      {/* Cabecera estilo Mall: título + pill de saldo + botón amarillo de recarga */}
      <div style={{ display: 'flex', alignItems: 'center', padding: '15px 20px', position: 'sticky', top: 0, backgroundColor: '#0b0b0d', zIndex: 10 }}>
        <button onClick={onBack} style={{ background: 'none', border: 'none', color: 'white', fontSize: '24px', cursor: 'pointer', marginRight: '15px' }}>‹</button>
        <h2 style={{ margin: 0, fontSize: '26px', fontWeight: 800, flex: 1 }}>Tienda</h2>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: '#1c1c1e', border: '1px solid #2a2a2c', padding: '6px 6px 6px 14px', borderRadius: '24px' }}>
          <img src="/ntx.png" alt="NTX" style={{ width: '18px', height: '18px', borderRadius: '50%' }} onError={(e) => { e.target.style.display = 'none'; }} />
          <span style={{ color: '#e2b04a', fontWeight: 'bold', fontSize: '14px' }}>NTX-20</span>
          <button onClick={() => (onGoWallet ? onGoWallet() : showToast('Recarga fichas desde tu Billetera'), undefined)} style={{
            background: '#ffc107', color: '#111', border: 'none', borderRadius: '18px', padding: '7px 14px', fontWeight: 'bold', fontSize: '13px', cursor: 'pointer',
          }}>+ Añadir</button>
        </div>
      </div>

      {/* Chips de categoría (fila horizontal como MTT) */}
      <div style={{ display: 'flex', gap: '9px', padding: '8px 20px 4px', flexWrap: 'wrap' }}>
        {CATEGORIES.map(c => (
          <button key={c.key} onClick={() => setCat(c.key)} style={{
            padding: '9px 18px', borderRadius: '10px', cursor: 'pointer', fontWeight: '600', fontSize: '13.5px',
            background: cat === c.key ? '#3a3a3d' : '#1c1c1e',
            color: cat === c.key ? 'white' : '#9a9a9e',
            border: cat === c.key ? '1px solid #4a4a4d' : '1px solid #2a2a2c',
          }}>
            {c.label}
          </button>
        ))}
      </div>

      {/* Título de sección con conteo */}
      <div style={{ padding: '14px 20px 10px', color: 'white', fontWeight: 'bold', fontSize: '16px' }}>
        {cat === 'all' ? 'Destacados' : CATEGORIES.find(c => c.key === cat)?.label} ({countFor(cat)})
      </div>

      {/* Contenido: grid de tarjetas estilo Mall */}
      <div style={{ padding: '0 20px' }}>
        {loading ? (
          <div style={{ textAlign: 'center', color: '#666', padding: '40px' }}>Cargando tienda...</div>
        ) : list.length === 0 ? (
          <div style={{ textAlign: 'center', color: '#666', padding: '40px' }}>No hay artículos en esta categoría todavía.</div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '12px' }}>
            {list.map(renderCard)}
          </div>
        )}
      </div>

      {/* Toast */}
      {toast && (
        <div style={{
          position: 'fixed', bottom: '30px', left: '50%', transform: 'translateX(-50%)',
          background: toast.type === 'error' ? '#ef4444' : '#00b86b',
          color: 'white', padding: '12px 22px', borderRadius: '25px', fontWeight: 'bold', fontSize: '14px',
          zIndex: 999, boxShadow: '0 6px 20px rgba(0,0,0,0.5)',
        }}>
          {toast.msg}
        </div>
      )}
    </div>
  );
};

export default Tienda;
