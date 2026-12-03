$(function() {
        $('#tabs').tabs();
});

/* ✅ FIX v2.4.29: nombre con encodeURIComponent (antes un nombre con espacio
   o caracteres especiales rompia la llamada) + trim antes de enviar */
function checkrename()
{
        var newName = $.trim($('#name').val());
        if(newName == '') {
                return false;
        } else {
                $.getJSON('game.php?page=overview&mode=rename&name='+encodeURIComponent(newName), function(response){
                        alert(response.message);
                        if(!response.error) {
                                parent.location.reload();
                        }
                });
        }
}

function checkcancel()
{
        var password = $('#password').val();
        if(password == '') {
                return false;
        } else {
                $.post('game.php?page=overview', {'mode' : 'delete', 'password': password}, function(response) {
                        alert(response.message);
                        if(response.ok){
                                parent.location.reload();
                        }
                }, "json");
        }
}