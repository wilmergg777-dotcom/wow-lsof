/**
 *  2Moons
 *   by Jan-Otto Kröpke 2009-2016
 *
 * For the full copyright and license information, please view the LICENSE
 *
 * @package 2Moons
 * @author Jan-Otto Kröpke <slaver7@gmail.com>
 * @copyright 2009 Lucky
 * @copyright 2016 Jan-Otto Kröpke <slaver7@gmail.com>
 * @licence MIT
 * @version 1.8.0
 * @link https://github.com/jkroepke/2Moons
 */

$(document).ready(function () {
        $(document).on({
                mouseenter : function (e) {
                        var tip = $('#tooltip');
                        tip.html($(this).attr('data-tooltip-content'));
                        tip.show();
                },
                mouseleave : function () {
                        var tip = $('#tooltip');
                        tip.hide();
                },
                mousemove : function (e) {
                        var tip = $('#tooltip');
                        var mousex = e.pageX + 20;
                        var mousey = e.pageY + 20;
                        var tipWidth = tip.width();
                        var tipHeight = tip.height();
                        var tipVisX = $(window).width() - (mousex + tipWidth);
                        var tipVisY = $(window).height() - (mousey + tipHeight);
                        if (tipVisX < 20) {
                                mousex = e.pageX - tipWidth - 20;
                        };
                        if (tipVisY < 20) {
                                mousey = e.pageY - tipHeight - 20;
                        };
                        tip.css({
                                top : mousey,
                                left : mousex
                        });
                }
        }, '.tooltip');

        // 🆕 v2.4.31 — FIX "Rescatar/reciclar escombros automático" en la vista
        // CLÁSICA: el tooltip sticky se centraba bajo el cursor y cubría el
        // icono de escombros (18px) con z-index 1000, por lo que el CLICK caía
        // en el div #tooltip y el onclick="doit(8,...)" del icono NUNCA se
        // disparaba. Ahora usa el MISMO desplazamiento (+20/+20 con giro en
        // los bordes) que el tooltip normal: nunca tapa el icono ni el cursor,
        // y los enlaces interiores del tooltip siguen siendo clicables.
        $(document).on('mouseenter', '.tooltip_sticky', function (e) {
                var tip = $('#tooltip');
                tip.html($(this).attr('data-tooltip-content'));
                tip.addClass('tooltip_sticky_div');
                var mousex = e.pageX + 20;
                var mousey = e.pageY + 20;
                var tipWidth = tip.outerWidth();
                var tipHeight = tip.outerHeight();
                var tipVisX = $(window).width() - (mousex + tipWidth);
                var tipVisY = $(window).height() - (mousey + tipHeight);
                if (tipVisX < 20) {
                        mousex = e.pageX - tipWidth - 20;
                };
                if (tipVisY < 20) {
                        mousey = e.pageY - tipHeight - 20;
                };
                tip.css({
                        top : mousey,
                        left : mousex
                });
                tip.show();
        });

        $(document).on('mouseleave', '.tooltip_sticky_div', function () {
                var tip = $('#tooltip');
                tip.removeClass('tooltip_sticky_div');
                tip.hide();
        });
});