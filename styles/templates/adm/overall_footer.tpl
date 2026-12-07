{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/adm/overall_footer.tpl === *}
{literal}
<style>
/* === ASTROIO v4.0 — tema SB Admin 2 (claro) === */
h1, h2, h3, h4 { color:#5a5c69; letter-spacing:.3px; text-shadow:none }
a { color:#4e73df; text-decoration:none; transition:.2s ease }
a:hover { color:#2e59d9; text-shadow:none }
table { background:#ffffff; border:1px solid #e3e6f0; border-radius:.35rem; border-collapse:collapse; overflow:hidden; box-shadow:0 0.15rem 1.75rem 0 rgba(58,59,69,.12) }
table th { background:#f8f9fc; border-bottom:1px solid #e3e6f0; color:#5a5c69; padding:8px 10px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px; text-shadow:none }
table td { padding:8px 10px; border-bottom:1px solid #e3e6f0; color:#3d4350 }
table tr:hover td { background:#f8f9fc }
input[type=text], input[type=password], input[type=email], input[type=number], input[type=date], select, textarea { background:#ffffff; color:#6e707e; border:1px solid #d1d3e2; border-radius:.35rem; padding:6px 10px; font-size:13px; font-family:inherit; box-sizing:border-box; max-width:100%; transition:.2s ease }
input[type=text]:focus, input[type=password]:focus, input[type=email]:focus, input[type=number]:focus, input[type=date]:focus, select:focus, textarea:focus { outline:none; border-color:#bac8f3; box-shadow:0 0 0 0.2rem rgba(78,115,223,.25); background:#ffffff }
textarea { width:100%; resize:vertical; font-family:inherit }
button, input[type=submit], input[type=button] { background:#4e73df; color:#fff; border:1px solid #4e73df; border-radius:.35rem; padding:.375rem .75rem; font-size:.875rem; line-height:1.5; font-weight:400; font-family:inherit; cursor:pointer; transition:color .15s ease-in-out,background-color .15s ease-in-out,border-color .15s ease-in-out,box-shadow .15s ease-in-out; text-transform:none; letter-spacing:0; text-shadow:none }
button:hover, input[type=submit]:hover, input[type=button]:hover { background:#2e59d9; border-color:#2653d4; color:#fff; transform:none; box-shadow:none }
button:focus, input[type=submit]:focus, input[type=button]:focus { box-shadow:0 0 0 0.2rem rgba(105,136,228,.5) }
button:active, input[type=submit]:active, input[type=button]:active { transform:none }
input[type=reset] { background:#858796; border-color:#858796 }
select option { background:#ffffff; color:#6e707e }
.globalWarning { background:rgba(231,74,59,.08); border:1px solid rgba(231,74,59,.4); color:#b52e22; border-radius:.35rem; padding:8px 14px; text-align:center }
@media (max-width:760px) { div { padding:6px; overflow-x:auto } table { font-size:11px } table th, table td { padding:5px 7px } }
</style>
{/literal}

{* ══════════════════════════════════════════════════════════════
   ASTROIO ADMIN FOOTER v3.0
   - Sin cambios visuales (el cierre lo maneja overall_header)
   - Preserva 100% la lógica de reload (top/left/right frames)
   ══════════════════════════════════════════════════════════════ *}
{if isset($smarty.get.reload)}
{if $smarty.get.reload == 't'}
<script type="text/javascript">
parent.topFrame.document.location.reload();
</script>
{elseif $smarty.get.reload == 'l'}
<script type="text/javascript">
parent.rightFrame.document.location.reload();
</script>
{elseif $smarty.get.reload == 'r'}
<script type="text/javascript">
top.document.location.reload();
</script>
{/if}
{/if}
</body>
</html>