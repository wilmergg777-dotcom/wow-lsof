$(function() {
	$('.flags').on('click', function(e) {
		e.preventDefault();
		var langKey = $(this).attr('class').replace(/flags(.*)/, "$1").trim();
		Login.setLanguage(langKey);
		return false;
	});
	
	$('.fancybox').fancybox({
		'type' : 'iframe',
		'padding' : 1,
	});
	
	if(LoginConfig.isMultiUniverse)
	{
		$('.changeAction')
		.each(function() {
			updateUrls($(this));
		})
		.on('change', function() {
			updateUrls($(this));
		});
		
		// $('.changeUni').on('change', function() {
		// 	document.location.href = LoginConfig.basePath+'uni'+$(this).val()+'/index.php'+document.location.search;
		// });
	}
	else
	{
		$('.fb_login').attr('href', function(i, old) {
			return LoginConfig.basePath+$(this).data('href');
		});
	}
});

var updateUrls = function(that, universe) {
	var universe = that.val();
	if (LoginConfig.unisWildcast) {
		var basePathWithSubdomain = LoginConfig.basePath.replace('://', '://uni' + universe + '.');
		that.parents('form').attr('action', function(i, old) {
			return basePathWithSubdomain+$(this).data('action');
		});
		$('.fb_login').attr('href', function(i, old) {
			return basePathWithSubdomain+$(this).data('href');
		});
	} else {
		that.parents('form').attr('action', function(i, old) {
			return LoginConfig.basePath+'uni'+universe+'/'+$(this).data('action');
		});
		$('.fb_login').attr('href', function(i, old) {
			return LoginConfig.basePath+'uni'+universe+'/'+$(this).data('href');
		});
	}
}

var Login = {
	setLanguage : function (LNG, Query) {
		$.cookie('lang', LNG);
		if(typeof Query === "undefined")
			document.location.href = document.location.href
		else
			document.location.href = document.location.href+Query;
	}
};

/* ═══ v2.4.29 — Captcha de imagen: en pantallas angostas el botón
   "Refrescar" debe quedar DEBAJO de la imagen y no cortado a la derecha.
   La fila flex que envuelve imagen+botón se crea con estilos inline en la
   plantilla del servidor (sin flex-wrap), así que se completa por aquí.
   Solo se activa si imagen + gap + botón NO caben en la fila (el teléfono
   del usuario infla los textos y el botón se pasa de ancho); si caben,
   no se toca nada y en PC sigue viéndose igual que siempre. El bloque es
   compartido por login, registro y recuperación de contraseña. */
(function () {
	function astroCaptchaFila() {
		var img = document.getElementById('astroCaptchaImg');
		if (!img || !img.parentNode || img.parentNode.tagName !== 'DIV') return;
		var fila = img.parentNode;
		var btn = fila.querySelector('button');
		var anchoBtn = btn ? btn.offsetWidth : 0;
		/* 10px = gap entre imagen y botón definido inline en la plantilla.
		   Tolerancia de 2px a favor de la fila única: en PC imagen+botón
		   ocupan justo lo que hay (318px) y deben seguir en la misma fila
		   como siempre; en el móvil el botón inflado no cabe y baja. */
		var noCabe = (img.offsetWidth + anchoBtn + 10) > (fila.clientWidth + 2);
		fila.style.flexWrap = noCabe ? 'wrap' : '';
	}
	if (document.readyState === 'loading') {
		document.addEventListener('DOMContentLoaded', astroCaptchaFila);
		window.addEventListener('resize', astroCaptchaFila);
	} else {
		astroCaptchaFila();
	}
})();