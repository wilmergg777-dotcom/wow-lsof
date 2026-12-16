var acstime = 0;
        
function updateVars()
{
        document.getElementsByName("fleet_group")[0].value = 0;
        dataFlyDistance = GetDistance();
        dataFlyTime = GetDuration();
        dataFlyConsumption = GetConsumption();
        dataFlyCargoSpace = storage();
        refreshFormData();
}

function GetDistance() {
        var thisGalaxy = data.planet.galaxy;
        var thisSystem = data.planet.system;
        var thisPlanet = data.planet.planet;
        var targetGalaxy = document.getElementsByName("galaxy")[0].value;
        var targetSystem = document.getElementsByName("system")[0].value;
        var targetPlanet = document.getElementsByName("planet")[0].value;

        if (targetGalaxy - thisGalaxy != 0) {
                return Math.abs(targetGalaxy - thisGalaxy) * 20000;
        } else if (targetSystem - thisSystem != 0) {
                return Math.abs(targetSystem - thisSystem) * 5 * 19 + 2700;
        } else if (targetPlanet - thisPlanet != 0) {
                return Math.abs(targetPlanet - thisPlanet) * 5 + 1000;
        } else {
                return 5;
        }
}

function GetDuration() {
        var sp = document.getElementsByName("speed")[0].value;
        return Math.max(Math.round((3500 / (sp * 0.1) * Math.pow(dataFlyDistance * 10 / data.maxspeed, 0.5) + 10) / data.gamespeed) * data.fleetspeedfactor, data.fleetMinDuration);
}

function GetConsumption() {
        var dataFlyConsumption = 0;
        var dataFlyConsumption2 = 0;
        var basicConsumption = 0;
        var i;
        $.each(data.ships, function(shipid, ship){
                spd = 35000 / (dataFlyTime * data.gamespeed - 10) * Math.sqrt(dataFlyDistance * 10 / ship.speed);
                basicConsumption = ship.consumption * ship.amount;
                dataFlyConsumption2 += basicConsumption * dataFlyDistance / 35000 * (spd / 10 + 1) * (spd / 10 + 1);
        });
        return Math.round(dataFlyConsumption + dataFlyConsumption2) + 1;
}

function storage() {
        return data.fleetroom - dataFlyConsumption;
}

function refreshFormData() {
        var seconds = dataFlyTime;
        var hours = Math.floor(seconds / 3600);
        seconds -= hours * 3600;
        var minutes = Math.floor(seconds / 60);
        seconds -= minutes * 60;
        $("#duration").text(hours + (":" + dezInt(minutes, 2) + ":" + dezInt(seconds,2) + " h"));
        $("#distance").text(NumberGetHumanReadable(dataFlyDistance));
        $("#maxspeed").text(NumberGetHumanReadable(data.maxspeed));
        if (dataFlyCargoSpace >= 0) {
                $("#consumption").html("<font color=\"lime\">" + NumberGetHumanReadable(dataFlyConsumption) + "</font>");
                $("#storage").html("<font color=\"lime\">" + NumberGetHumanReadable(dataFlyCargoSpace) + "</font>");
        } else {
                $("#consumption").html("<font color=\"red\">" + NumberGetHumanReadable(dataFlyConsumption) + "</font>");
                $("#storage").html("<font color=\"red\">" + NumberGetHumanReadable(dataFlyCargoSpace) + "</font>");
        }
}

function setACSTarget(galaxy, solarsystem, planet, type, tacs) {
        setTarget(galaxy, solarsystem, planet, type);
        updateVars();
        document.getElementsByName("fleet_group")[0].value = tacs;
}

function setTarget(galaxy, solarsystem, planet, type) {
        document.getElementsByName("galaxy")[0].value = galaxy;
        document.getElementsByName("system")[0].value = solarsystem;
        document.getElementsByName("planet")[0].value = planet;
        document.getElementsByName("type")[0].value = type;
}

function FleetTime(){ 
        var sekunden = serverTime.getSeconds();
        var starttime = dataFlyTime;
        var endtime     = starttime + dataFlyTime;
        $("#arrival").html(getFormatedDate(serverTime.getTime()+1000*starttime, tdformat));
        $("#return").html(getFormatedDate(serverTime.getTime()+1000*endtime, tdformat));
}

function setResource(id, val) {
        // ASTROIO v2.5.2 — antes escribia en "resource"+id (elemento que nunca
        // existe): ahora escribe en el input real.
        if (document.getElementsByName(id)[0]) {
                document.getElementsByName(id)[0].value = val;
        }
}

// ASTROIO v2.5.2 — stock real de carga: primero data.stocks (lo manda el
// servidor en fleetData, garantizado y crudo) y como respaldo el topnav
// (#current_x con data-real). Nunca NaN y nunca negativo.
function getStock(id) {
        var s = NaN;
        if (typeof data == "object" && data && data.stocks && typeof data.stocks[id] != "undefined") {
                s = parseFloat(data.stocks[id]);
        }
        if (isNaN(s) && typeof getRessource == "function") {
                s = getRessource(id);
        }
        if (isNaN(s)) s = 0;
        return Math.floor(Math.max(0, s));
}

// ASTROIO v2.5.2 — valor actual de un input de recursos, saneado:
// sin elemento, vacio, no numerico o negativo cuenta como 0.
function inputVal(name) {
        var el = document.getElementsByName(name)[0];
        if (!el) return 0;
        var v = parseInt(el.value);
        if (isNaN(v) || v < 0) v = 0;
        return v;
}

function maxResource(id) {
        // ASTROIO v2.5.2 — reescrito: nunca negativos ni NaN, usa el stock real
        // del servidor (data.stocks) y respeta el combustible (el deuterio que
        // viaja como carga no puede comerse el combustible del vuelo).
        if (!document.getElementsByName(id)[0]) return;
        if (typeof data == "undefined" || !data) return;
        var thisresource = getStock(id);
        if (id == 'deuterium') {
                thisresource = Math.max(0, getStock('deuterium') - Math.max(0, Math.ceil(parseFloat(data.consumption) || 0)));
        }
        var thisresourcechosen = inputVal(id);

        var storCap = Math.max(0, parseFloat(data.fleetroom) || 0);
        storCap = Math.max(0, storCap - Math.max(0, parseFloat(data.consumption) || 0));

        var freeCapacity = Math.max(
                storCap - inputVal('metal') - inputVal('crystal') - inputVal('deuterium')
                - inputVal('norium') - inputVal('germanium'), 0);

        var nuevo = Math.min(freeCapacity + thisresourcechosen, thisresource);
        if (isNaN(nuevo) || nuevo < 0) nuevo = 0;
        document.getElementsByName(id)[0].value = Math.floor(nuevo);
        calculateTransportCapacity();
}


function maxResources() {
        // ═══════════════════════════════════════════════════════════════════
        // AstroIO v2.4.31 — FIX TRANSPORTE DE RECURSOS NUEVOS (germanio/norio)
        //
        // Antes: se llenaba en orden metal → cristal → deuterio → norio →
        // germanio. Como los recursos viejos abundan, la bodega quedaba
        // llena SIEMPRE con los viejos y germanio/norio iban en 0 (solo
        // se podían cargar a mano).
        //
        // Ahora: se reparte la bodega PROPORCIONALMENTE entre todos los
        // recursos que tenga el planeta (viejos + nuevos), respetando el
        // stock real de cada uno. Si la bodega alcanza, se carga todo.
        // ═══════════════════════════════════════════════════════════════════
        var ids = ['metal', 'crystal', 'deuterium'];
        if (document.getElementsByName("norium")[0]) ids.push('norium');
        if (document.getElementsByName("germanium")[0]) ids.push('germanium');

        var storCap = Math.max(0, Math.max(0, parseFloat(data.fleetroom) || 0) - Math.max(0, parseFloat(data.consumption) || 0));
        var stock = {};
        var totalStock = 0;
        var inputsVivos = [];
        for (var i = 0; i < ids.length; i++) {
                if (!document.getElementsByName(ids[i])[0]) continue;
                var s = getStock(ids[i]);
                if (ids[i] == 'deuterium') s = Math.max(0, Math.floor(s - data.consumption));
                stock[ids[i]] = s;
                totalStock += s;
                inputsVivos.push(ids[i]);
        }
        if (inputsVivos.length === 0 || storCap <= 0) {
                calculateTransportCapacity();
                return;
        }
        if (totalStock <= storCap) {
                // alcanza la bodega: se carga todo de todo
                for (var i = 0; i < inputsVivos.length; i++) {
                        document.getElementsByName(inputsVivos[i])[0].value = stock[inputsVivos[i]];
                }
        } else {
                // no alcanza: reparto proporcional al stock de cada recurso
                var cargado = 0;
                for (var i = 0; i < inputsVivos.length; i++) {
                        var id2 = inputsVivos[i];
                        var v = Math.floor(stock[id2] * storCap / totalStock);
                        document.getElementsByName(id2)[0].value = v;
                        cargado += v;
                }
                // repartir el sobrante del redondeo entre los que aún tengan stock
                var resto = storCap - cargado;
                for (var i = 0; resto > 0 && i < inputsVivos.length; i++) {
                        var id3 = inputsVivos[i];
                        var actual = parseInt(document.getElementsByName(id3)[0].value);
                        if (isNaN(actual)) actual = 0;
                        var margen = stock[id3] - actual;
                        if (margen > 0) {
                                var add = Math.min(margen, resto);
                                document.getElementsByName(id3)[0].value = actual + add;
                                resto -= add;
                        }
                }
        }
        calculateTransportCapacity();
}

function calculateTransportCapacity() {
        // ASTROIO v2.5.2 — valores saneados (un input negativo escrito a mano ya
        // no infla la capacidad: cuenta como 0) y con proteccion si algun input
        // no existe en la pagina.
        var metal = inputVal("metal");
        var crystal = inputVal("crystal");
        var deuterium = inputVal("deuterium");
        var norium = 0;
        var germanium = 0;
        if (document.getElementsByName("norium")[0]) norium = inputVal("norium");
        if (document.getElementsByName("germanium")[0]) germanium = inputVal("germanium");
        transportCapacity = Math.max(0, parseFloat(data.fleetroom) || 0) - Math.max(0, parseFloat(data.consumption) || 0) - metal - crystal - deuterium - norium - germanium;
        if (transportCapacity < 0) {
                document.getElementById("remainingresources").innerHTML = "<font color=red>" + NumberGetHumanReadable(transportCapacity) + "</font>";
        } else {
                document.getElementById("remainingresources").innerHTML = "<font color=lime>" + NumberGetHumanReadable(transportCapacity) + "</font>";
        }
        return transportCapacity;
}

function maxShip(id) {
        if (document.getElementsByName(id)[0]) {
                var amount = document.getElementById(id + "_value").innerHTML;
                document.getElementsByName(id)[0].value = amount.replace(/\./g, "");
        }
}

function maxShips() {
        var id;
        $('input[name^="ship"]').each(function() {
                maxShip($(this).attr('name'));
        })
}


function noShip(id) {
        if (document.getElementsByName(id)[0]) {
                document.getElementsByName(id)[0].value = 0;
        }
}


function noShips() {
        var id;
        $('input[name^="ship"]').each(function() {
                noShip($(this).attr('name'));
        });
}

function setNumber(name, number) {
        if (typeof document.getElementsByName("ship" + name)[0] != "undefined") {
                document.getElementsByName("ship" + name)[0].value = number;
        }
}

function CheckTarget()
{
        kolo    = (typeof data.ships[208] == "object") ? 1 : 0;
                
        $.getJSON('game.php?page=fleetStep1&mode=checkTarget&galaxy='+document.getElementsByName("galaxy")[0].value+'&system='+document.getElementsByName("system")[0].value+'&planet='+document.getElementsByName("planet")[0].value+'&planet_type='+document.getElementsByName("type")[0].value+'&lang='+Lang+'&kolo='+kolo, function(data) {
                if(data == "OK") {
                        document.getElementById('form').submit();
                } else {
                        NotifyBox(data);
                }
        });
        return false;
}

function EditShortcuts(autoadd) {
        $(".shortcut-link").hide();
        $(".shortcut-edit:not(.shortcut-new)").show();
        if($('.shortcut-isset').length === 0)
                AddShortcuts();
}

function AddShortcuts() {
        var HTML        = $('.shortcut-new td:first').clone().children();
        HTML.find('input, select').attr('name', function(i, old) {
                return old.replace("shortcut[]", "shortcut["+($('.shortcut-link').length)+"-new]");
        });
        
        var nextFreeColum       = $('.shortcut-row:last td:not(.shortcut-isset):first');
        
        if(nextFreeColum.length == 0) {
                if($('.shortcut-row:last').length)
                {
                        var newRow                      = $('<tr />').addClass('shortcut-row').insertAfter('.shortcut-row:last');
                        for (var i = 1; i <= shortCutRows; i++) {
                                newRow.append('<td class="shortcut-colum" style="width:'+(100 / shortCutRows)+'%">&nbsp</td>');
                        }
                        
                        var nextFreeColum       = $('.shortcut-row:last td:first');
                } else {
                        var newRow                      = $('<tr />').addClass('shortcut-row').insertAfter('.shortcut-none');
                        for (var i = 1; i <= shortCutRows; i++) {
                                newRow.append('<td class="shortcut-colum" style="width:'+(100 / shortCutRows)+'%">&nbsp;</td>');
                        }
                        
                        var nextFreeColum       = $('.shortcut-row:last td:first');
                        $('.shortcut-none').remove();
                }
        }
        
        nextFreeColum.html(HTML).addClass("shortcut-isset");
}

function SaveShortcuts(reedit) {                
        $.getJSON('game.php?page=fleetStep1&mode=saveShortcuts&ajax=1&'+$('.shortcut-row').find("input, select").serialize(), function(res) {
                $(".shortcut-link").show();
                $(".shortcut-edit").hide();             
                
                var deadElements        = $(".shortcut-isset").filter(function() {
                        return $('input[name*=name]', this).val() == "" ||
                        $('input[name*=galaxy]', this).val() == "" || $('input[name*=galaxy]', this).val() == 0 ||
                        $('input[name*=system]', this).val() == "" || $('input[name*=system]', this).val() == 0 ||
                        $('input[name*=planet]', this).val() == "" || $('input[name*=planet]', this).val() == 0;
                });
                
                if(deadElements.length % 2 === 1) {
                        deadElements.remove();
                        $(".shortcut-colum:last").after('<td class="shortcut-colum" style="width:'+(100 / shortCutRows)+'%">&nbsp;</td>');
                }
                
                $(".shortcut-isset").unwrap();
                
                var activeElements      = Math.ceil($(".shortcut-isset").length / shortCutRows);
                
                if(activeElements === 0) {
                        $('<tr style="height:20px;" class="shortcut-none"><td colspan="'+shortCutRows+'">'+fl_no_shortcuts+'</td></tr>').insertAfter('.shortcut tr:first');
                } else {
                        for (var i = 1; i <= activeElements; i++) {
                                $('<tr />').addClass('shortcut-row').insertAfter('.shortcut tr:first');
                        }
                        
                        $(".shortcut-colum").each(function(i, val) {
                                $(this).appendTo('tr.shortcut-row:eq('+Math.floor(i / 3)+')');
                        });
                        
                        $('.shortcut-colum').filter(function() {
                                return $(this).parent().is(':not(tr)')
                        }).remove();
                        
                        $('.shortcut-row').filter(function() {
                                return !$(this).children('.shortcut-isset').length;
                        }).remove();
                        
                        $(".shortcut-isset > .shortcut-link").html(function() {
                                if($(this).nextAll().find('input[name*=name]').val() === "") {
                                        $(this).parent().html("&nbsp;");
                                        return false;
                                }
                                var Data        = $(this).nextAll();
                                return '<a href="javascript:setTarget('+Data.find('input[name*=galaxy]').val()+','+Data.find('input[name*=system]').val()+','+Data.find('input[name*=planet]').val()+','+Data.find('select[name*=type]').val()+');updateVars();">'+Data.find('input[name*=name]').val()+'('+Data.nextAll().find('select[name*=type] option:selected').text()[0]+') ['+Data.find('input[name*=galaxy]').val()+':'+Data.find('input[name*=system]').val()+':'+Data.find('input[name*=planet]').val()+']</a>';
                        });
                }
                
                $('.shortcut-row:has(td:not(.shortcut-isset) + td)').remove();
                        
                if(typeof reedit === "undefinded" || reedit !== true) {
                        NotifyBox(res);
                } else {
                        if($(".shortcut-isset").length) {
                                EditShortcuts();
                        }
                }
        });
}

$(function() {
        $('.shortcut-delete').live('click', function() {
                $(this).prev().val('');
                $(this).parent().find('input');
                SaveShortcuts(true);
        });
});