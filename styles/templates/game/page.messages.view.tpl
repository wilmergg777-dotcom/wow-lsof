{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* ============================================================
   MENSAJES v7.1 — lista AJAX (se inyecta en #message_list)
   - Icono SVG por tipo de mensaje (cero emojis)
   - data-time para fecha relativa ("hace 14 horas")
   - Punto de no leído vía CSS (.unread)
   ============================================================ *}

{foreach $MessageList as $Message}
<div class="msg-item{if $MessID != 999 && $Message.unread == 1} unread{/if}"
     data-type="{$Message.type}"
     onclick="Message.openMessage(
        '{$Message.id}',
        $(this).find('.msg-item-subject').text(),
        $(this).find('.msg-item-sender').text(),
        $(this).find('.msg-item-date').text()
     );">
    <div class="msg-avatar">
        {if $Message.type == 50}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4 20-7z"/></svg>
        {elseif $Message.type == 999}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4 20-7z"/></svg>
        {elseif $Message.type == 1}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
        {elseif $Message.type == 2}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        {elseif $Message.type == 3}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
        {elseif $Message.type == 0}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
        {elseif $Message.type == 15}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88" fill="currentColor" stroke="none"/></svg>
        {elseif $Message.type == 5}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16z"/><path d="M3.27 6.96L12 12.01l8.73-5.05"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>
        {else}
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 11-2.83 2.83l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 11-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 11-2.83-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 110-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 112.83-2.83l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 114 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 112.83 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 110 4h-.09a1.65 1.65 0 00-1.51 1z"/></svg>
        {/if}
    </div>
    <div class="msg-item-body">
        <div class="msg-item-sender">{$Message.from}</div>
        <div class="msg-item-subject">{$Message.subject|strip_tags}</div>
    </div>
    <div class="msg-item-date" data-time="{$Message.timestamp}">{$Message.time}</div>

    {* El contenido viaja escapado; openMessage lo des-escapa con .text() *}
    <div id="msg-content-{$Message.id}" style="display:none;">{$Message.text|escape:'html'}</div>
</div>
{foreachelse}
<div class="msg-empty" style="height:100%;">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 7l9 6 9-6M3 7v10a2 2 0 002 2h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2z"/></svg>
    <p>Sin mensajes en esta bandeja</p>
</div>
{/foreach}

{if $maxPage > 1}
<div style="padding:10px;text-align:center;font-size:11px;color:#94a3b8;border-top:1px solid rgba(0,212,255,0.1);">
    <span>Página:</span>
    {if $page != 1}<a href="#" onclick="Message.getMessages({$MessID}, {$page - 1});return false;" style="color:#00e0ff;text-decoration:none;padding:0 4px;">&laquo;</a>{/if}
    {for $site=1 to $maxPage}<a href="#" onclick="Message.getMessages({$MessID}, {$site});return false;" style="color:{if $site == $page}#fff{else}#00e0ff{/if};text-decoration:none;padding:0 4px;">{if $site == $page}<b>[{$site}]</b>{else}[{$site}]{/if}</a>{/for}
    {if $page != $maxPage}<a href="#" onclick="Message.getMessages({$MessID}, {$maxPage});return false;" style="color:#00e0ff;text-decoration:none;padding:0 4px;">&raquo;</a>{/if}
</div>
{/if}
</div>

{/block}