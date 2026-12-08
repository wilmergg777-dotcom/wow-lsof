/**
 * MENSAJES v7.9 (AstroIO)
 * - Lector estable: abrir / reabrir / cerrar no recarga la lista ni
 *   rompe el cuadro (el texto se pinta con white-space normal porque
 *   los mensajes guardan <br> + \n desde makebr).
 * - Borrar UN mensaje es AJAX (mode=deleteOne): la fila desaparece
 *   sin recargar la pagina.
 * - Modal Bloqueados conectado a la tabla msg_blocked (se crea sola
 *   en el servidor la primera vez).
 * - v7.9 (peticion del propietario): el deep-link de la campana
 *   (&mid=ID) SIEMPRE abre ESE mensaje. Si no esta en la bandeja
 *   cargada (pagina 2, etc.) el lector lo pide al servidor con
 *   mode=getOne y lo pinta igual, marcandolo leido si hacia falta.
 * - CERO EMOJIS: todos los iconos son SVG dibujados por codigo.
 */
Message = {
        MessID : 100,

        /* v2.4.32: id del mensaje que hay que abrir al cargar la bandeja
           (deep-link de la campanita: game.php?page=messages&mid=ID) */
        pendingOpen : 0,

        /* ═══════════ Etiquetas de chip por tipo de mensaje ═══════════ */
        typeLabels: {
                0  : 'Espionaje',
                1  : 'Jugador',
                2  : 'Alianza',
                3  : 'Batalla',
                4  : 'Sistema',
                5  : 'Transporte',
                15 : 'Expedición',
                50 : 'Público',
                99 : 'Construcción',
                999: 'Enviado'
        },

        SVG: {
                trash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="width:14px;height:14px;"><path d="M3 6h18"/><path d="M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2"/><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6h14z"/></svg>',
                close: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" style="width:14px;height:14px;"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>',
                xmini: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" style="width:12px;height:12px;"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>',
                envelo: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" style="width:46px;height:46px;opacity:0.4;"><path d="M3 7l9 6 9-6M3 7v10a2 2 0 002 2h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2z"/></svg>'
        },

        /* ═══════════ Fecha relativa ("hace 14 horas") ═══════════
           v7.9: singular correcto cuando la cifra es 1 */
        relTime: function (ts) {
                var now = Math.floor(Date.now() / 1000);
                var d = now - parseInt(ts, 10);
                if (isNaN(d)) return '';
                if (d < 60)     return 'hace un momento';
                if (d < 3600) {
                        var m = Math.floor(d / 60);
                        return 'hace ' + m + (m === 1 ? ' minuto' : ' minutos');
                }
                if (d < 86400) {
                        var h = Math.floor(d / 3600);
                        return 'hace ' + h + (h === 1 ? ' hora' : ' horas');
                }
                if (d < 604800) {
                        var dd = Math.floor(d / 86400);
                        return 'hace ' + dd + (dd === 1 ? ' día' : ' días');
                }
                var dt = new Date(parseInt(ts, 10) * 1000);
                var pad = function (n) { return (n < 10 ? '0' : '') + n; };
                return pad(dt.getDate()) + '.' + pad(dt.getMonth() + 1) + '.' + dt.getFullYear();
        },

        aplicarFechasRelativas: function (root) {
                var items = (root || document).querySelectorAll('.msg-item-date[data-time]');
                for (var i = 0; i < items.length; i++) {
                        items[i].textContent = Message.relTime(items[i].getAttribute('data-time'));
                }
        },

        /* ═══════════ Tabs activos ═══════════ */
        setActive: function (el) {
                var parent = el.parentElement;
                if (!parent) return;
                var btns = parent.querySelectorAll('button, a');
                for (var i = 0; i < btns.length; i++) btns[i].classList.remove('active');
                el.classList.add('active');
        },

        marcarTabActivo: function (cat) {
                var main = document.getElementById('msg_tab_' + cat);
                if (main) { Message.setActive(main); return; }
                var sub = document.getElementById('tab_cat_' + cat);
                if (sub) {
                        Message.setActive(sub);
                        /* también resalta la pestaña Recibidos como grupo padre */
                        var rec = document.getElementById('msg_tab_100');
                        if (rec && cat !== 999 && cat !== 50) rec.classList.add('active');
                }
        },

        /* ═══════════ Contadores de no leídos de los tabs ═══════════ */
        pintarBotonesNoLeidos: function () {
                var tabs = document.querySelectorAll('.msg-subtab[data-unread]');
                for (var i = 0; i < tabs.length; i++) {
                        var btn = tabs[i];
                        var n = parseInt(btn.getAttribute('data-unread'), 10) || 0;
                        if (n > 0) btn.classList.add('has-unread');
                        else btn.classList.remove('has-unread');
                }
        },

        decrementarTabUnread: function (catId) {
                var btn = document.getElementById('tab_cat_' + catId);
                if (!btn) return;
                var n = parseInt(btn.getAttribute('data-unread'), 10) || 0;
                if (n <= 0) return;
                n = n - 1;
                btn.setAttribute('data-unread', n);
                if (n > 0) btn.classList.add('has-unread');
                else btn.classList.remove('has-unread');
        },

        /* ═══════════ Campana de la cabecera (badge en vivo) ═══════════ */
        refreshBell: function () {
                $.ajax({
                        url: 'game.php?page=messages&mode=getUnreadCounts',
                        dataType: 'json',
                        cache: false,
                        success: function (counts) {
                                if (!counts || typeof counts !== 'object') return;
                                var total = parseInt(counts[100], 10) || 0;
                                var bell = document.querySelector('.astroio_bell');
                                if (!bell) return;
                                var badge = bell.querySelector('.bell_badge');
                                if (total > 0) {
                                        if (!badge) {
                                                badge = document.createElement('span');
                                                badge.className = 'bell_badge';
                                                bell.appendChild(badge);
                                        }
                                        badge.textContent = (total > 99 ? '99+' : total);
                                } else if (badge) {
                                        badge.remove();
                                }
                                /* si el panel de notificaciones de la campana existe, repintarlo */
                                if (window.AstroBell && typeof window.AstroBell.render === 'function') {
                                        window.AstroBell.render(counts);
                                }
                        }
                });
        },

        /* Compatibilidad con llamadas antiguas */
        MessageCount: function () { },

        refrescarTabsUnread: function () {
                $.ajax({
                        url: 'game.php?page=messages&mode=getUnreadCounts',
                        dataType: 'json',
                        cache: false,
                        success: function (counts) {
                                if (!counts || typeof counts !== 'object') return;
                                Object.keys(counts).forEach(function (cat) {
                                        var btn = document.getElementById('tab_cat_' + cat);
                                        if (!btn) return;
                                        var n = parseInt(counts[cat], 10) || 0;
                                        btn.setAttribute('data-unread', n);
                                        if (n > 0) btn.classList.add('has-unread');
                                        else btn.classList.remove('has-unread');
                                });
                        }
                });
        },

        /* ═══════════ Cargar bandeja (AJAX) ═══════════ */
        getMessages: function (MessID, page) {
                if (typeof page === 'undefined') page = 1;
                Message.MessID = MessID;

                if ($('#loading').length) $('#loading').show();

                $.get('game.php?page=messages&mode=view&messcat=' + MessID + '&site=' + page + '&ajax=1', function (data) {
                        if ($('#loading').length) $('#loading').hide();
                        var $container = $('#message_list');
                        if ($container.length) {
                                $container.html(data);
                        } else {
                                $('#messagestable').remove();
                                $('#content table:eq(0)').after(data);
                        }
                        Message.aplicarFechasRelativas($container[0]);
                        /* v2.4.32: si venimos de la campanita (&mid=ID) abrir ese mensaje;
                           si no, dejar el lector vacio como siempre */
                        if (!Message.abrirPendiente()) Message.closeMessage();
                }).fail(function () {
                        if ($('#loading').length) $('#loading').hide();
                        var $container = $('#message_list');
                        if ($container.length) {
                                $container.html('<div class="msg-empty" style="height:100%;">' + Message.SVG.envelo + '<p>No se pudo cargar la bandeja. Recarga la página (F5).</p></div>');
                        }
                });
        },

        /* ═══════════ v7.9: abrir el mensaje pedido por la campanita ═══════════
           Llega desde game.php?page=messages&mid=ID (panel de notificaciones).
           1) Si el mensaje esta en la bandeja ya cargada, se abre directo
              (resaltado + centrado en pantalla).
           2) Si NO esta (la bandeja pagina de 10 en 10), se pide al servidor
              con mode=getOne y se pinta igual: el deep-link funciona SIEMPRE,
              sin importar en que pagina caiga el mensaje.
           Devuelve true cuando atiende un deep-link pendiente. */
        abrirPendiente: function () {
                if (!Message.pendingOpen) return false;
                var id = Message.pendingOpen;
                Message.pendingOpen = 0;   /* v7.9: limpiar SIEMPRE, no reabrir al cambiar de pestaña */
                var $c = $('#msg-content-' + id);
                if ($c.length) {
                        var $item = $c.closest('.msg-item');
                        if ($item.length) {
                                Message.openMessage(
                                        id,
                                        $item.find('.msg-item-subject').text(),
                                        $item.find('.msg-item-sender').text(),
                                        $item.find('.msg-item-date').text()
                                );
                                try { $item[0].scrollIntoView({ block: 'center' }); } catch (e) {}
                                Message.enfocarLector();
                                return true;
                        }
                }
                /* el mensaje no esta en la bandeja cargada: pedirlo al servidor */
                $('#message_content').html('<div class="msg-empty">' + Message.SVG.envelo + '<p>Abriendo mensaje...</p></div>');
                $.getJSON('game.php?page=messages&mode=getOne&id=' + parseInt(id, 10), function (d) {
                        if (!d || !d.id) {
                                Message.closeMessage();
                                return;
                        }
                        Message.openMessageData(d);
                }).fail(function () {
                        Message.closeMessage();
                });
                return true;
        },

        /* ═══════════ v7.9: pintar el lector con los datos de mode=getOne ═══════════ */
        openMessageData: function (d) {
                var label     = Message.typeLabels[d.type] || 'Mensaje';
                var chipClass = 'chip-' + d.type;
                var html =
                        '<div class="msg-reader-header">' +
                                '<div class="msg-reader-top">' +
                                        '<h3>' + Message.escHtml(d.subject) + '</h3>' +
                                        '<button class="msg-reader-close" onclick="Message.closeMessage()" title="Cerrar">&#10005;</button>' +
                                '</div>' +
                                '<div class="msg-reader-meta">' +
                                        '<span class="msg-chip ' + chipClass + '">' + label + '</span>' +
                                        '<span>De: ' + Message.escHtml(d.from) + '</span>' +
                                        '<span>&middot;</span>' +
                                        '<span>' + Message.relTime(d.time) + '</span>' +
                                '</div>' +
                        '</div>' +
                        '<div class="msg-reader-body">' + d.text + '</div>' +
                        '<div class="msg-reader-actions">' +
                                '<button class="msg-btn msg-btn-danger" onclick="Message.deleteMessage(' + parseInt(d.id, 10) + ')">' +
                                        Message.SVG.trash + ' Eliminar mensaje' +
                                '</button>' +
                        '</div>';

                $('#message_content').html(html);

                if (d.unread) {
                        $.get('game.php?page=messages&mode=markread&id=' + parseInt(d.id, 10));
                        Message.refrescarTabsUnread();
                        Message.refreshBell();
                }
                Message.enfocarLector();
        },

        /* ═══════════ v7.9: en pantallas angostas llevar el lector a la vista ═══════════ */
        enfocarLector: function () {
                var reader = document.getElementById('message_content');
                if (reader && window.innerWidth < 980) {
                        try { reader.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) {}
                }
        },

        /* ═══════════ v7.9: escapar HTML (asunto/remitente que llegan por JSON) ═══════════ */
        escHtml: function (s) {
                var d = document.createElement('i');
                d.textContent = (s === null || typeof s === 'undefined') ? '' : String(s);
                return d.innerHTML;
        },

        /* ═══════════ Lector: abrir mensaje (estable, sin recargar) ═══════════ */
        openMessage: function (id, subject, from, time) {
                var content = $('#msg-content-' + id).text();
                if (!content) content = '';

                var $item = $('#msg-content-' + id).closest('.msg-item');
                var type = parseInt($item.attr('data-type'), 10);
                if (isNaN(type)) type = Message.MessID;

                var wasUnread = $item.hasClass('unread');

                $('.msg-item').removeClass('active');
                $item.addClass('active');

                if (wasUnread) {
                        $item.removeClass('unread');
                        $.get('game.php?page=messages&mode=markread&id=' + id);

                        Message.decrementarTabUnread(Message.MessID);
                        if (Message.MessID != 100 && Message.MessID != 101) {
                                Message.decrementarTabUnread(100);
                                Message.decrementarTabUnread(101);
                        }
                        Message.refreshBell();
                }

                var label = Message.typeLabels[type] || 'Mensaje';
                var chipClass = 'chip-' + type;
                if (Message.MessID == 999) { label = 'Enviado'; chipClass = 'chip-999'; }

                var html =
                        '<div class="msg-reader-header">' +
                                '<div class="msg-reader-top">' +
                                        '<h3>' + subject + '</h3>' +
                                        '<button class="msg-reader-close" onclick="Message.closeMessage()" title="Cerrar">&#10005;</button>' +
                                '</div>' +
                                '<div class="msg-reader-meta">' +
                                        '<span class="msg-chip ' + chipClass + '">' + label + '</span>' +
                                        '<span>De: ' + from + '</span>' +
                                        '<span>&middot;</span>' +
                                        '<span>' + time + '</span>' +
                                '</div>' +
                        '</div>' +
                        '<div class="msg-reader-body">' + content + '</div>' +
                        '<div class="msg-reader-actions">' +
                                '<button class="msg-btn msg-btn-danger" onclick="Message.deleteMessage(' + id + ')">' +
                                        Message.SVG.trash + ' Eliminar mensaje' +
                                '</button>' +
                        '</div>';

                $('#message_content').html(html);
        },

        closeMessage: function () {
                $('.msg-item').removeClass('active');
                $('#message_content').html(
                        '<div class="msg-empty">' + Message.SVG.envelo +
                        '<p>Selecciona un mensaje para leerlo</p></div>'
                );
        },

        /* ═══════════ Borrar un mensaje (AJAX, sin recargar) ═══════════ */
        deleteMessage: function (id) {
                if (!confirm('¿Borrar este mensaje?')) return;
                $.post('game.php?page=messages&mode=deleteOne', { id: id }, function (resp) {
                        if (resp !== 'ok') { alert('No se pudo borrar el mensaje.'); return; }
                        $('#msg-content-' + id).closest('.msg-item').remove();
                        Message.closeMessage();
                        Message.refrescarTabsUnread();
                        Message.refreshBell();
                }, 'text').fail(function () {
                        alert('Error de conexión al borrar el mensaje.');
                });
        },

        /* ═══════════ Borrar todos (POST clásico con redirección) ═══════════ */
        deleteAll: function () {
                var f = $('<form>').attr({ method: 'POST', action: 'game.php?page=messages' });
                f.append('<input type="hidden" name="mode" value="action">');
                f.append('<input type="hidden" name="messcat" value="' + Message.MessID + '">');
                f.append('<input type="hidden" name="actionBottom" value="deleteall">');
                f.append('<input type="hidden" name="submitBottom" value="1">');
                f.appendTo('body').submit();
        },

        /* ═══════════ Marcar todo como leído ═══════════ */
        markAllRead: function () {
                if (!confirm('¿Marcar TODOS los mensajes como leídos?')) return;

                if ($('#loading').length) $('#loading').show();

                $.get('game.php?page=messages&mode=markallread', function () {
                        if ($('#loading').length) $('#loading').hide();

                        $('.msg-item').removeClass('unread');
                        Message.refrescarTabsUnread();
                        Message.refreshBell();

                        if (Message.MessID == 101) {
                                Message.getMessages(100, 1);
                                $('#tab_cat_100').addClass('active');
                                $('#tab_cat_101').removeClass('active');
                        }

                        Message.closeMessage();
                }).fail(function () {
                        if ($('#loading').length) $('#loading').hide();
                        alert('Hubo un error al marcar los mensajes como leídos.');
                });
        },

        /* ═══════════ Nuevo mensaje ═══════════ */
        openNewMessage: function () {
                $('#newMsgModal').addClass('open');
                var to = $('#new_msg_to');
                if (to.length) setTimeout(function () { to.trigger('focus'); }, 50);
        },

        closeNewMessage: function () {
                $('#newMsgModal').removeClass('open');
        },

        sendMessage: function () {
                var to = $('#new_msg_to').val();
                var subject = $('#new_msg_subject').val();
                var body = $('#new_msg_body').val();

                if (!to || !subject || !body) {
                        alert('Rellena todos los campos');
                        return;
                }

                $.post('game.php?page=messages&mode=send', {
                        to: to,
                        subject: subject,
                        text: body
                }, function (response) {
                        alert(response);
                        Message.closeNewMessage();
                        $('#new_msg_to').val('');
                        $('#new_msg_subject').val('');
                        $('#new_msg_body').val('');
                        Message.getMessages(Message.MessID, 1);
                }, 'text').fail(function () {
                        alert('Error de conexión al enviar el mensaje.');
                });
        },

        /* ═══════════ Modal Bloqueados ═══════════ */
        openBlockModal: function () {
                $('#blkModal').addClass('open');
                $('#blk_name').val('');
                Message.loadBlockedList();
        },

        closeBlockModal: function () {
                $('#blkModal').removeClass('open');
        },

        loadBlockedList: function () {
                var $list = $('#blk_list');
                $.get('game.php?page=messages&mode=getBlocked', function (data) {
                        if (!Array.isArray(data)) { $list.html('<p class="blk-empty">No hay remitentes bloqueados.</p>'); return; }
                        if (data.length === 0) { $list.html('<p class="blk-empty">No hay remitentes bloqueados.</p>'); return; }
                        var html = '';
                        for (var i = 0; i < data.length; i++) {
                                html += '<div class="blk-row">' +
                                                '<div class="blk-row-left"><b>' + $('<i>').text(data[i].name).html() + '</b>' +
                                                '<small>bloqueado ' + data[i].time + '</small></div>' +
                                                '<button class="blk-del" title="Desbloquear" onclick="Message.unblockSender(\'' + $('<i>').text(data[i].name).html().replace(/'/g, '&#39;') + '\')">' + Message.SVG.xmini + '</button>' +
                                        '</div>';
                        }
                        $list.html(html);
                }, 'json').fail(function () {
                        $list.html('<p class="blk-empty">No se pudo cargar la lista de bloqueados.</p>');
                });
        },

        blockSender: function () {
                var name = $('#blk_name').val();
                if (!name || name.trim() === '') { alert('Escribe el nombre exacto del jugador.'); return; }
                $.post('game.php?page=messages&mode=blockSender', { name: name.trim() }, function (resp) {
                        if (resp !== 'ok') { alert(resp); return; }
                        $('#blk_name').val('');
                        Message.loadBlockedList();
                }, 'text').fail(function () {
                        alert('Error de conexión al bloquear el remitente.');
                });
        },

        unblockSender: function (nameHtml) {
                /* el nombre llega como HTML seguro desde la lista; lo volvemos texto */
                var name = $('<i>').html(nameHtml).text();
                if (!name) return;
                $.post('game.php?page=messages&mode=unblockSender', { name: name }, function (resp) {
                        if (resp !== 'ok') { alert(resp); return; }
                        Message.loadBlockedList();
                }, 'text').fail(function () {
                        alert('Error de conexión al desbloquear el remitente.');
                });
        },

        /* ═══════════ Utilidades antiguas (compatibilidad) ═══════════ */
        stripHTML: function (string) {
                return string.replace(/<(.|\n)*?>/g, '');
        },

        CreateAnswer: function (Answer) {
                var Answer = Message.stripHTML(Answer);
                if (Answer.substr(0, 3) == "Re:") {
                        return 'Re[2]:' + Answer.substr(3);
                } else if (Answer.substr(0, 3) == "Re[") {
                        var re = Answer.replace(/Re\[(\d+)\]:.*/, '$1');
                        return 'Re[' + (parseInt(re) + 1) + ']:' + Answer.substr(5 + parseInt(re.length))
                } else {
                        return 'Re:' + Answer
                }
        },

        getMessagesIDs: function (Infos) {
                var IDs = [];
                $.each(Infos, function (index, mess) {
                        if (mess.value == 'on')
                                IDs.push(mess.name.replace(/delmes\[(\d+)\]/g, '$1'));
                });
                return IDs;
        }
};

/* ═══════════════════════════════════════════════════════════
   v7.9 (petición del propietario): la campanita manda a
   game.php?page=messages&mid=ID — al entrar al sistema de
   mensajes, ese mensaje se abre SOLO en el lector (y si no
   está en la primera página de la bandeja, message.js lo
   pide con mode=getOne y lo abre igual). Si la URL no trae
   mid, la bandeja arranca normal.
   ═══════════════════════════════════════════════════════════ */
(function () {
        try {
                var mid = parseInt(new URLSearchParams(window.location.search).get('mid'), 10);
                if (mid > 0) Message.pendingOpen = mid;
        } catch (e) {}
})();