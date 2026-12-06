var visibleFilename = {filename:"MTT Remote Support", includeOS:true, includePlatform:true};


var translations =
{
	'Download': 'Download',
	'All Downloads': 'All Downloads',
	'Download Full Installer': 'Download Full Installer',
	'Launch using Java': 'Launch using Java',
	'Recommended': 'Recommended',
	'All Online': 'All Online',
	'All Offline': 'All Offline',
	'Online': 'Online',
	'Offline': 'Offline',
	'Start': 'Start',
	'Loading': 'Loading',
	'All': 'All'
};


	var jwScript = {
		infoIcon: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA0AAAANCAYAAABy6+R8AAAACXBIWXMAAAsTAAALEwEAmpwYAAAA/ElEQVQokY2SwYmEQBBFXzWDIpiECQgjlYoxTBCzBw+zQZiNdxsFEzAJURCW2ou99MjK7r80Xbz6n+4qMTOCvPd34AEoUAED4IFWVcfAiZnRdd0tz/OnmTUigpnxy9nM8/yq6/rLAeR5/gSa4JRlGapKlmVEaoqi+ACQvu/vZjYAiAgASZJQliXTNLHvOwDhGSJS3YBHgIP2fcd7/1aLmIcDNP4MgDRNUVXSNH2rH5w6oDonOefO7vG9csBwTrrSwQ0O8GfHKx2cd0BrZvyVFjGtU9VRRH6GetUgIohIo6qjA1iW5ZNouOu64r1n27a4t5nn+QXHGgX9d/e+ARALfJbH3ASqAAAAAElFTkSuQmCC",
		appName: "Remote Support",
		infoSrc: "<br>Remote Support<br><br><br>powered by SimpleHelp<br><a class='jw_cleanlink jw_mediumFont' href='https://simple-help.com'>Remote Support Software</a>    "
	};
	var showArm = true;
	var showArm64 = true;
	var showMac32 = false;
	var showOnline = false;

	function jwTranslate(key) {
		if (typeof translations === 'undefined') return key;
		var result = translations[key];
		if (result == null) return key;
		return result;
	}

	function jwIsMac() {
		return navigator.platform.indexOf("Mac") != -1;
	}

	function jwIsWin() {
		return navigator.platform.indexOf("Win") != -1;
	}

	function jwIsLin() {
		return navigator.platform.indexOf("Linux") != -1 || navigator.platform.indexOf("X11") != -1;
	}

	function jwIncScriptCount() {
		var count = 0;

		if (window.jwScriptCount)
			count = window.jwScriptCount;

		count++;

		window.jwScriptCount = count;
		return count-1;
	}

	function jwGetHead() {
		var elements = document.getElementsByTagName("head");
		if (elements.length > 0)
			return elements[0];

		var headElement = document.createElement('head');
		document.body.appendChild(headElement);
		return headElement;
	}

	if (!window.getComputedStyle) {
		window.getComputedStyle = function(el, pseudo) {
			this.el = el;
			this.getPropertyValue = function(prop) {
				var re = /(\-([a-z]){1})/g;
				if (prop == 'float') prop = 'styleFloat';
				if (re.test(prop)) {
					prop = prop.replace(re, function () {
						return arguments[2].toUpperCase();
					});
				}
				return el.currentStyle[prop] ? el.currentStyle[prop] : null;
			}
			return this;
		}
	}

	function jwMakeRecommended(links, recommendedOption) {
		links.forEach((value, key) => {
			if (value) {
				value.classList.remove("jw_Link");
				value.classList.remove("jw_recommendedLink");
			}
		});
		links.forEach((value, key) => {
			if (value) {
				if (key == recommendedOption) {
					value.classList.add("jw_recommendedLink");
				} else {
					value.classList.add("jw_Link");
				}
			}
		});
	}

	function jwSwitch(switchTo, n) {
		let links = new Map();
		links.set('recommended', document.querySelector(".jw_recommended_"+n));
		links.set('offline', document.querySelector(".jw_allOffline_"+n));
		links.set('online', document.querySelector(".jw_allOnline_"+n));

		if (switchTo == "recommended") {
			jwShow("jw_recommendedDiv1", n);
			jwShow("jw_recommendedDiv2", n);
			jwHide("jw_allOfflineDiv", n);
			jwHide("jw_allOnlineDiv", n);
			jwHide("jw_infoDiv", n);

			jwMakeRecommended(links, switchTo);
		} else if (switchTo == "online") {
			jwHide("jw_recommendedDiv1", n);
			jwHide("jw_recommendedDiv2", n);
			jwHide("jw_allOfflineDiv", n);
			jwShow("jw_allOnlineDiv", n);
			jwHide("jw_infoDiv", n);

			jwMakeRecommended(links, switchTo);
		} else if (switchTo == "offline") {
			jwHide("jw_recommendedDiv1", n);
			jwHide("jw_recommendedDiv2", n);
			jwShow("jw_allOfflineDiv", n);
			jwHide("jw_allOnlineDiv", n);
			jwHide("jw_infoDiv", n);

			jwMakeRecommended(links, switchTo);
		} else if (switchTo == "info") {
			jwHide("jw_recommendedDiv1", n);
			jwHide("jw_recommendedDiv2", n);
			jwHide("jw_allOfflineDiv", n);
			jwHide("jw_allOnlineDiv", n);
			jwShow("jw_infoDiv", n);
		}
	}

	function jwConstructFilename(n, isOnline, os, postfix, is64Bit, isArm) {
		if (postfix == null)
			postfix = "";

		var script = jwScripts[n];

		var arch;
		if (os == "mac") {
			if (isArm) {
				arch = "";
			} else {
				arch = "-intel";
			}
		} else {
			if (is64Bit) {
				arch = "64";
			} else {
				arch = "32";
			}
		}

		if (script.delegateURL != null) {
			if (os == "mac") {
				os = "macos";
			}
			var url = os;
			if (script.delegateURL && script.delegateURL.length > 0) {
				url += "/"+script.delegateURL;
			}

			url = url+"?os="+os+arch+(isArm ? "arm" : "")+"&"+(isOnline ? "" : "offline&")+"postfix="+encodeURIComponent(postfix);
			let language = jwGetParameter('language');
			if (language && language.length == 2) {
				return url + "&language="+language;
			}
			return url;
		} else {
			if (os == "mac")
				return script.appName+"-macos"+arch+"-"+(isOnline ? "online" : "offline")+".dmg"+postfix;
			if (os == "windows")
				return script.appName+"-windows"+arch+"-"+(isOnline ? "online" : "offline")+".exe"+postfix;
			if (os == "linux" || os == "linuxarm")
				return script.appName+"-linux"+arch+(isArm ? "arm" : "")+"-"+(isOnline ? "online" : "offline")+".tar"+postfix;
		}
	}

	function jwGetVisibleFilename(n, isOnline, os, is64Bit, isArm) {
		var script = jwScripts[n];

		var arch;
		if (os == "mac") {
			if (is64Bit) {
				arch = "";
			} else {
				arch = "-intel";
			}
		} else {
			if (is64Bit) {
				arch = "64";
			} else {
				arch = "32";
			}
		}

		var result = script.appName;
		if (typeof visibleFilename !== 'undefined' && visibleFilename && visibleFilename.filename) {
			result = visibleFilename.filename;
		}

		if (typeof visibleFilename == 'undefined' || !visibleFilename || visibleFilename.includeOS) {
			if (os == "mac") {
				result += "-macos"+arch;
			} else if (os == "windows") {
				result += "-windows";
			} else if (os == "linux" || os == "linuxarm") {
				result += "-linux"+arch+(isArm ? "arm" : "");
			}
		}

		if (typeof visibleFilename == 'undefined' || !visibleFilename || visibleFilename.includePlatform) {
			result += "-"+(isOnline ? "online" : "offline");
		}

		if (os == "mac") {
			result += ".dmg";
		} else if (os == "windows") {
			return result += ".exe";
		} else if (os == "linux" || os == "linuxarm") {
			return result += ".tar";
		}

		return result;
	}

	function jwGetParameter(name) {
		return decodeURIComponent((new RegExp('[?|&]' + name + '=' + '([^&;]+?)(&|#|;|$)').exec(location.search) || [null, ''])[1].replace(/\+/g, '%20')) || null;
	}

	function jwGetDelegatedFilename(includePostfix) {
		return jwGetDelegatedFilename(includePostfix, false);
	}

	function jwGetDelegatedFilename(includePostfix, visibleName) {
		var osDescription = jwGetParameter("os");
		var os;
		var isArm = false;
		var is64Bit = true;
		var isOnline = true;

		if (!osDescription) {
			return "";
		}

		if (osDescription.includes("mac")) {
			os = "mac";
		} else if (osDescription.includes("windows")) {
			os = "windows";
		} else if (osDescription.includes("linux")) {
			os = "linux";
		}

		if (os == "mac") {
			isArm = false;
			is64Bit = !osDescription.includes("intel");
		} else {
			if (osDescription.includes("32")) {
				is64Bit = false;
			} else if (osDescription.includes("64")) {
				is64Bit = true;
			}
		}

		if (osDescription.includes("arm")) {
			isArm = true;
		}

		if (location.search && location.search.includes("offline")) {
			isOnline = false;
		}

		var postfix = jwGetParameter("postfix");
		if (!includePostfix) {
			postfix = "";
		}

		if (visibleName) {
			return jwGetVisibleFilename(0, isOnline, os, is64Bit, isArm);
		}
		return jwConstructFilename(0, isOnline, os, postfix, is64Bit, isArm);
	}

	function rewriteURLs(jwScript) {
		if (jwScript.rewriteURLIds) {
			var ids = jwScript.rewriteURLIds.split(",");

			var replacementURL = jwScript.updateURL + jwGetDelegatedFilename(true);
			replacementURL = replacementURL.replace(/ /g,"%20");

			var id;
			for (id in ids) {
				var element = document.getElementById(ids[id]);
				if (element) {
					if (element.tagName == 'A') {
						element.href = replacementURL;
					} else if (element.tagName == 'SPAN') {
						while( element.firstChild ) {
							element.removeChild( element.firstChild );
						}
						element.appendChild( document.createTextNode(replacementURL) );
					}
				}
			}
		}

		if (jwScript.rewriteServerIds) {
			var ids = jwScript.rewriteServerIds.split(",");
			var replacementURL = jwStringHostnameFrom(jwScripts[0].updateURL);
			var id;
			for (id in ids) {
				var element = document.getElementById(ids[id]);
				if (element) {
					if (element.tagName == 'SPAN') {
						while( element.firstChild ) {
							element.removeChild( element.firstChild );
						}
						element.appendChild( document.createTextNode(replacementURL) );
					}
				}
			}
		}

		if (jwScript.rewriteFilenameIds) {
			var ids = jwScript.rewriteFilenameIds.split(",");

			var replacementFilename = jwGetDelegatedFilename(false, true);

			var id;
			for (id in ids) {
				var element = document.getElementById(ids[id]);
				if (element) {
					if (element.tagName == 'SPAN') {
						while (element.firstChild) {
							element.removeChild( element.firstChild );
						}
						var name = replacementFilename;
						if (ids[id].includes("notar")) {
							name = name.replace(/\.tar/g, "");
						}
						if (ids[id].includes("escaped")) {
							name = name.replace(/ /g, "\\ ");
						}
						element.appendChild( document.createTextNode( name ));
					}
				}
			}
		}
	}

	function getOS() {
		if (jwIsMac()) return "mac";
		if (jwIsWin()) return "windows";
		if (jwIsLin()) return "linux";
		return null;
	}

	function jwGetDetectedFilename(n, isOnline, postfix)
	{
		// <App Name>-<OS><Arch>-<online/offline> (.exe/.dmg)
		if (jwIsMac())
			return [ {name: 'Intel', file: jwConstructFilename(n, isOnline, getOS(), postfix, jwDetect64Bit(), false)},
					 {name: 'Apple Silicon', file: jwConstructFilename(n, isOnline, getOS(), postfix, jwDetect64Bit(), true)} ];
		if (jwIsWin() || jwIsLin()) {
			return [{file: jwConstructFilename(n, isOnline, getOS(), postfix, jwDetect64Bit(), jwDetectARM())}];
		}
		return null;
	}

	function jwOpenLink(href, isRecommended)
	{
		return jwCreateElement('a', {class: 'jw_cleanlink', href: href});
	}

	function jwOpenButton(isRecommended, align, tag, buttonClass)
	{
		if (align == null) align = "left";

		var attributes = {align: align, id: tag};
		if (isRecommended)
			attributes['class'] = "jw_shadowedFont jw_roundBorder jw_buttonSelected "+buttonClass;
		else
			attributes['class'] = "jw_shadowedFont jw_roundBorder jw_button jw_grayGradient";

		return jwCreateElement('div', attributes)
	}

	function jwCreateElement(tag, attributes) {
		var result = document.createElement(tag);
		for (attribute in attributes) {
			var key = attribute;
			var value = attributes[attribute];
			if (key == 'id' && !value) {
				continue;
			}
			result.setAttribute(attribute, attributes[attribute]);
		}
		return result;
	}

	function jwEmbedLogo(innerDiv, n)
	{
		if (jwScripts[n].imageURL == null) return;

		var logoDiv = jwCreateElement('div', {align: 'center'});
		var img = jwCreateElement('img', {class: 'jw_resizeImage', src: jwScripts[n].imageURL});
		logoDiv.appendChild(img);
		innerDiv.appendChild(logoDiv);
	}

	function getPlatform(n, os) {
		var platform;
		if (os == "windows") platform = jwScripts[n].platformWindows;
    	if (os == "mac") platform = jwScripts[n].platformMac;
    	if (os == "linux") platform = jwScripts[n].platformLinux;
    	if (os == "linuxarm") platform = jwScripts[n].platformLinuxArm;
		if (platform) {
			return "<div class='jw_platformDiv'>"+platform+"</div>";
		}
		return "";
	}

	function jwHidePlatform(n, os, bitness) {
		if (jwScripts[n].hidePlatforms) {
			return jwScripts[n].hidePlatforms.includes(os+bitness);
		}
		return false;
	}

	function jwAddAllOptions(parent, n, os, type, urlPostfix)
	{
		if (jwHidePlatform(n, os, 32) && jwHidePlatform(n, os, 64)) return;

		var isArm = (os == "linuxarm");
		var isRecommended = false;
		var isOnline = (type == "online");

			var row = jwCreateElement('tr', {class:'jw_noborder'});
				var cell = jwCreateElement('td', {class: 'jw_optionLabelCell', nowrap: ''});
					if (os == "windows") cell.innerHTML = "Windows" + getPlatform(n, os);
					if (os == "mac") cell.innerHTML = "macOS" + getPlatform(n, os);
					if (os == "linux") cell.innerHTML = "Linux x86" + getPlatform(n, os);
					if (os == "linuxarm") cell.innerHTML = "Linux ARM" + getPlatform(n, os);
				row.appendChild(cell);

				cell = jwCreateElement('td', {class: 'jw_optionContentCell jw_nowrapCell'});
					if (!jwHidePlatform(n, os, 32)) {
						var version = "32bit";
						if (os == "mac") {
							version = "Intel";
							isArm = false;
						}
						var link = jwOpenLink(jwScripts[n].updateURL + jwConstructFilename(n, isOnline, os, urlPostfix, false, isArm), isRecommended);
							var button = jwOpenButton(isRecommended, "center", null, jwScripts[n].buttonClass);
							button.innerHTML = version;
							link.appendChild(button);
						cell.appendChild(link);
					}
				row.appendChild(cell);

				cell = jwCreateElement('td', {class: 'jw_optionContentCell jw_nowrapCell'});
					if (!jwHidePlatform(n, os, 64)) {
						var version = "64bit";
						if (os == "mac") {
							version = "ARM";
							isArm = true;
						}
						var link = jwOpenLink(jwScripts[n].updateURL + jwConstructFilename(n, isOnline, os, urlPostfix, true, isArm), isRecommended);
							var button = jwOpenButton(isRecommended, "center", null, jwScripts[n].buttonClass);
							button.innerHTML = version;
							link.appendChild(button);
						cell.appendChild(link);
					}
				row.appendChild(cell);
		parent.appendChild(row);
	}

	function jwAddSpecificDownloads(parent, n, type, urlPostfix)
	{
		var table = jwCreateElement('table', {class: 'jw_cleanFont jw_collapsedTable'});
			jwAddAllOptions(table, n, "windows", type, urlPostfix);
			jwAddAllOptions(table, n, "linux", type, urlPostfix);
			if (showArm) jwAddAllOptions(table, n, "linuxarm", type, urlPostfix);
			jwAddAllOptions(table, n, "mac", type, urlPostfix);
		parent.appendChild(table);
	}

	function jwGetHeight()
	{
		var standaloneDiv = document.getElementById('jwOfflineButton');
		if (standaloneDiv != null && standaloneDiv.clientHeight > 0)
			return standaloneDiv.clientHeight - 4;
		standaloneDiv = document.getElementById('jwOnlineButton');
		if (standaloneDiv != null && standaloneDiv.clientHeight > 0)
			return standaloneDiv.clientHeight - 4;
		return 21;
	}

	function jwGetWidth()
	{
		var standaloneDiv = document.getElementById('jwOfflineButton');
		if (standaloneDiv != null && standaloneDiv.clientWidth > 0)
			return standaloneDiv.clientWidth - 4;
		standaloneDiv = document.getElementById('jwOnlineButton');
		if (standaloneDiv != null && standaloneDiv.clientWidth > 0)
			return standaloneDiv.clientWidth - 4;
		return 254;
	}

	function jwStringHostnameFrom(url)
	{
		var doubleSlash = url.indexOf("://");
		if (doubleSlash != -1)
		{
			var nextSlash = url.indexOf("/", doubleSlash+3);
			return url.substring(0, nextSlash);
		}
		else
		{
			var nextSlash = url.indexOf("/");
			return url.substring(0, nextSlash);
		}
	}

	function jwAddOfflineButton(parent, n, classAddition, postfix, isRecommended) {

		let filenames = jwGetDetectedFilename(n, false, postfix);
		if (!filenames) {
			return;
		}
		filenames.forEach((element, index) => {
			let classes = {class: 'jw_topPaddedDiv'};
			if (filenames.length > 1) {
				classes.class += ' jw_splitButton'
				if (index == 0) {
					classes.class += ' jw_splitButton jw_splitLeft'
				} else {
					classes.class += ' jw_splitButton jw_splitRight'
				}
			}
			if (classAddition) {
				classes.class += ' '+classAddition;
			}
			var buttonDiv = jwCreateElement('div', classes);
				var link = jwOpenLink(jwScripts[n].updateURL+element.file, isRecommended);
					var button = jwOpenButton(isRecommended, null, "jwOfflineButton", jwScripts[n].buttonClass);
						if (typeof jwScripts[n].customOffline == 'undefined') {
							if (showOnline) {
								button.innerHTML = jwTranslate("Download Full Installer");
							} else {
								if (filenames.length > 1) {
									button.innerHTML = jwTranslate("Download")+("<div class='jw_platformDiv'>"+element.name+"</div>");
								} else {
									button.innerHTML = jwTranslate("Download")+" "+jwScripts[n].appName;
								}
							}
						}
						else {
							button.innerHTML = jwTranslate(jwScripts[n].customOffline);
						}
				link.appendChild(button);
			buttonDiv.appendChild(link);
			parent.appendChild(buttonDiv);
		});
	}

	function jwAddOnlineButton(parent, n, classAddition, postfix, isRecommended)
	{
		let filenames = jwGetDetectedFilename(n, true, postfix);
		if (!filenames) {
			return;
		}
		filenames.forEach((element, index) => {
			let classes = {class: 'jw_topPaddedDiv'};
			if (filenames.length > 1) {
				classes.class += ' jw_splitButton'
				if (index == 0) {
					classes.class += ' jw_splitButton jw_splitLeft'
				} else {
					classes.class += ' jw_splitButton jw_splitRight'
				}
			}
			if (classAddition) {
				classes.class += ' '+classAddition;
			}
			var buttonDiv = jwCreateElement('div', classes);
				var link = jwOpenLink(jwScripts[n].updateURL+element.file, isRecommended);
				var button = jwOpenButton(isRecommended, null, "jwOnlineButton", jwScripts[n].buttonClass);
				if (typeof jwScripts[n].customOnline == 'undefined') {
					if (filenames.length > 1) {
						button.innerHTML = jwTranslate("Download")+("<div class='jw_platformDiv'>"+element.name+"</div>");
					} else {
						button.innerHTML = jwTranslate("Download")+" "+jwScripts[n].appName;
					}
				}
				else {
					button.innerHTML = jwTranslate(jwScripts[n].customOnline);
				}
			link.appendChild(button);
			buttonDiv.appendChild(link);
			parent.appendChild(buttonDiv);
		});
	}

	function jwHide(className, scriptID) {
		let search = "."+className+"_"+scriptID;
		let nodes = document.querySelectorAll(search);
		[...nodes].forEach(element => {
			element.style.display='none';
		});
	}

	function jwShow(className, scriptID) {
		let search = "."+className+"_"+scriptID;
		let nodes = document.querySelectorAll(search);
		[...nodes].forEach(element => {
			element.style.display='block';
		});
	}

	function jwAddInfoDiv(parent, n)
	{
		var jwInfoSrc = jwScripts[n].infoSrc;
		if (typeof jwScripts === 'undefined' || jwInfoSrc.length == 0)
			jwInfoSrc = "Powered by<br><br>JWrapper <a href=\"http://jwrapper.com\">Java Installer</a>";
		parent.innerHTML = jwInfoSrc;
	}

	function processPostFix(n, postFix)
	{
		if (postFix.length > 0) {
			if (postFix.charAt(0) != '?') postFix = '?'+postFix;
		}
		return postFix;
	}

	function jwEmbedDeploymentOptions(n, parent)
	{
		var orders = jwScripts[n].configuration.split(",");
		var postFix = processPostFix(n, jwScripts[n].postFix);

		// This is the main div that is shown the first time
		var deploymentDiv = jwCreateElement('div', {class: 'jw_cleanFont jw_topGap jw_onlyRecommededDiv_'+n})

			for (var i=0; i<orders.length; i++)
			{
				var current = orders[i];
				var isRecommended = current.indexOf("*") != -1;
				if (!isRecommended)
					continue;
				if (current.indexOf("offline") != -1)
					jwAddOfflineButton(deploymentDiv, n, "", postFix, isRecommended);
				else if (current.indexOf("online") != -1)
					jwAddOnlineButton(deploymentDiv, n, "", postFix, isRecommended);
				else
					console.log("Warning: unknown configuration entry '"+current+"'");
			}

			if (jwScripts[n].showAllDownloads)
			{
				var allDownloadsDiv = jwCreateElement('div', {class: 'jw_cleanFont jw_allDownloads'})
					var innerSpan = jwCreateElement('span', {class: 'jw_Link jw_allDownloads_'+n})
					innerSpan.onclick = function() {
						jwHide("jw_onlyRecommededDiv",n);
						jwShow("jw_mainDiv", n);
					}
					innerSpan.innerHTML = jwTranslate("All Downloads");
					allDownloadsDiv.appendChild(innerSpan);

				deploymentDiv.appendChild(allDownloadsDiv);
			}
		parent.appendChild(deploymentDiv);

		// This is the set of 3 buttons with links shown as alternatives
		var buttonsDiv = jwCreateElement('div', {class: 'jw_mainDiv_'+n});
			if (showOnline) {
				var onlineDiv = jwCreateElement('div', {class: 'jw_topPaddedDiv jw_allOnlineDiv_'+n});
					jwAddSpecificDownloads(onlineDiv, n, "online", postFix);
				onlineDiv.style.display = 'none';
				buttonsDiv.appendChild(onlineDiv);
			}

			var offlineDiv = jwCreateElement('div', {class: 'jw_topPaddedDiv jw_allOfflineDiv_'+n});
				jwAddSpecificDownloads(offlineDiv, n, "offline", postFix);
			var infoDiv = jwCreateElement('div', {id: 'jw_infoDiv_'+n, class: 'jw_infoDiv_'+n+' jw_mediumFont jw_roundBorder jw_cleanFont'});
				jwAddInfoDiv(infoDiv, n);

			buttonsDiv.style.display = 'none';
			offlineDiv.style.display = 'none';
			infoDiv.style.display = 'none';

			buttonsDiv.appendChild(offlineDiv);
			buttonsDiv.appendChild(infoDiv);

			var lastDiv = jwCreateElement('div', {class: 'jw_cleanFont jw_topGap'});
				for (var i=0; i<orders.length; i++)
				{
					var current = orders[i];
					var isRecommended = current.indexOf("*") != -1;
					if (current.indexOf("offline") != -1)
						jwAddOfflineButton(lastDiv, n, "jw_recommendedDiv1_"+n, postFix, isRecommended);
					else if (current.indexOf("online") != -1)
						jwAddOnlineButton(lastDiv, n, "jw_recommendedDiv2_"+n, postFix, isRecommended);
					else
					console.log("Warning: unknown configuration entry '"+current+"'");
				}
			buttonsDiv.appendChild(lastDiv);

			// Include the links table in this div since we have the 'Alternative Downloads' link above
			jwEmbedSwitcherLinks(buttonsDiv, n);

		parent.appendChild(buttonsDiv);
	}

	function jwEmbedWithSettings(n) {
		if (!jwScripts[n].target || jwScripts[n].target.tagName == 'HEAD') {
			return;
		}

		var innerDiv = jwCreateElement('div', {class: "jw_topLevelMainDiv jw_cleanFont jw_mainDiv"});

			jwEmbedLogo(innerDiv, n);
			if (jwScripts[n].showAppName)
			{
				var nameDiv = jwCreateElement('div', {class: 'jw_appName'});
				nameDiv.innerHTML = jwScripts[n].appName;
				innerDiv.appendChild(nameDiv);
			}

		jwEmbedDeploymentOptions(n, innerDiv);

		jwScripts[n].target.appendChild(innerDiv);
	}

	function jwEmbedSwitcherLinks(parent, n)
	{
		var div1 = jwCreateElement('div', {align: 'center', class: 'jw_switcherLinks'});
			var table = jwCreateElement('table', {class: 'jw_collapsedTable'});
				var tr = jwCreateElement('tr', {class: 'jw_noborder'});
					var td = jwCreateElement('td', {class: 'jw_nowrapCell jw_switcherChoiceRecommended'});
						var span = jwCreateElement('span', {class: 'jw_recommendedLink jw_recommended_'+n});
							span.onclick = function () {jwSwitch("recommended",n)};
							span.innerHTML = jwTranslate("Recommended");
						td.appendChild(span);
					tr.appendChild(td);

					if (showOnline) {
						td = jwCreateElement('td', {class: 'jw_nowrapCell jw_switcherChoiceOnline'});
							span = jwCreateElement('span', {class: 'jw_Link jw_onlineLink jw_allOnline_'+n});
								span.onclick = function () {jwSwitch("online",n)};
								span.innerHTML = jwTranslate("Online");
							td.appendChild(span);
						tr.appendChild(td);
					}

					td = jwCreateElement('td', {class: 'jw_nowrapCell jw_switcherChoiceOffline'});
						span = jwCreateElement('span', {class: 'jw_Link jw_offlineLink jw_allOffline_'+n});
							span.onclick = function () {jwSwitch("offline",n)};
							if (showOnline) {
								span.innerHTML = jwTranslate("Offline");
							} else {
								span.innerHTML = jwTranslate("Other Platforms");
							}
						td.appendChild(span);
					tr.appendChild(td);

					if (jwScripts[n].legacy) {
						td = jwCreateElement('td', {class: 'jw_nowrapCell jw_switcherChoiceOffline'});
							span = jwCreateElement('span', {class: 'jw_Link jw_legacyLink jw_allOnline_'+n});
								span.onclick = function () {
									document.location.href = jwScripts[n].legacy;
								};
								span.innerHTML = jwTranslate("Legacy");
							td.appendChild(span);
						tr.appendChild(td);
					}

				table.appendChild(tr);
			div1.appendChild(table);

			if (jwScripts[n].showInfo) {
				var div = jwCreateElement('div', {class: 'jw_infoButton'});
					span = jwCreateElement('span', {id: 'jw_infoButton_'+n, class: ''});
						span.innerHTML = "&#x24d8;";
						span.onclick = function () {jwSwitch('info', n)};
					div.appendChild(span);
			}
			div1.appendChild(div);

		parent.appendChild(div1);
	}

	function jwGetJavascriptUpdateURL(scriptElement)
	{
		var jwUpdateURL = scriptElement.getAttribute('jwUpdateURL');
		if (jwUpdateURL != null)
			return jwUpdateURL;
		var url = scriptElement.getAttribute('src');
		if (url.charAt(0) == '/')
		{
			var browserURL = document.location.href;
			if (browserURL.indexOf("://") == -1)
			{
				var protocol = document.location.protocol;
				if (protocol == null || protocol.length == 0)
					protocol = "http";
				browserURL = protocol+"://"+browserURL;
			}

			url = jwStringHostnameFrom(browserURL) + url;
		}

		var parameterIndex = url.lastIndexOf('?');
		if (parameterIndex == -1)
			parameterIndex = url.length-1;

		var lastSlash = url.lastIndexOf('/', parameterIndex);
		if (lastSlash != -1)
			url = url.substring(0, lastSlash+1);

		return url;
	}

	function jwGetJavascriptTarget(scriptElement)
	{
		var parent = scriptElement.getAttribute('data-target');
		if (parent)
			return document.getElementById(parent);
		return scriptElement.parentElement;
	}

	function jwGetImageURL(scriptElement, jwUpdateURL, jwAppName)
	{
		var imageURL = scriptElement.getAttribute('imageURL');
		if (imageURL != null)
		{
			if (imageURL.charAt(0) == '/')
			{
				// Relative URL
				var jwUpdateURLHostname = jwStringHostnameFrom(jwUpdateURL);
				return jwUpdateURLHostname+imageURL;
			}
			else
			{
				// Absolte URL is OK - don't add on a host
			}
		}
		else
		{
			// If there is no custom URL use the JWrapper default
			imageURL = jwUpdateURL+"/JWrapper-"+jwAppName+"-splash.png";
		}

		if (jwToBoolean(scriptElement.getAttribute('showImage'), true))
			return imageURL;
		return null;
	}

	function jwToBoolean(value, defaultValue)
	{
		if (value != null)
		{
			if (value == 'no' || value == 'false')
				return false;
			if (value == 'yes' || value == 'true')
				return true;
		}
		return defaultValue;
	}

	function jwGetCSSLink(scriptElement)
	{
		var url = scriptElement.getAttribute('src');
		if (url.lastIndexOf('?') != -1) url = url.substring(0, url.lastIndexOf('?'));
		var jsIndex = url.lastIndexOf('.js');
		url = url.substring(0, jsIndex) + ".css";
		return url;
	}

	function jwGetJavascriptConfiguration(scriptElement)
	{
		var config = scriptElement.getAttribute('configuration');
		if (config == null)
			return "online*,offline";
		return config;
	}

	function jwLoadCSSDynamically(cssLink)
	{
		var fileref = document.createElement("link");
		fileref.setAttribute("rel", "stylesheet");
		fileref.setAttribute("type", "text/css");
		fileref.setAttribute("href", cssLink);
		jwGetHead().appendChild(fileref);
	}

	function jwDetectARM()
	{
		return navigator.platform.indexOf(" arm") != -1 || navigator.platform.indexOf("aarch") != -1;
	}

	function jwDetect64Bit()
	{
		var agent = navigator.userAgent;

		if (jwIsMac())
		{
			var regex = /Mac OS X (\d+)[\.\_](\d+)[\.\_]?(\d*)/g;
			var myArray = regex.exec(agent);
			if (!myArray) {
				return true;
			} else if (myArray.length == 3)
			{
				if (myArray[1] > 10) return true;
				if (myArray[1] == 10 && myArray[2] > 7) return true;
			} else if (myArray.length == 4)
			{
				if (myArray[1] > 10) return true;
				if (myArray[1] == 10 && myArray[2] > 7) return true;
				if (myArray[1] == 10 && myArray[2] > 7 && myArray[3] >= 3) return true;
			}
			return false;
		}

		if (agent.indexOf("WOW64") != -1 ||
			agent.indexOf("Win64") != -1 ||
			agent.indexOf("aarch64") != -1 ||
			agent.indexOf("x86_64") != -1)
		{
			return true;
		}

		if (navigator.cpuClass != null && navigator.cpuClass.indexOf("64") != -1)
			return true;

		return false;
	}

	function jwGetExistingPostFix(scriptElement) {
    	var url = scriptElement.getAttribute("src") || "";
    	var jsIndex = url.lastIndexOf(".js");
    	var postFix = jsIndex >= 0 ? url.substring(jsIndex + 3) : "";

    	if (postFix.length > 0 && postFix.charAt(0) === "?")
    		postFix = postFix.substring(1);

    	var existingParameters = document.location.search || "";
    	if (existingParameters.length > 0 && existingParameters.charAt(0) === "?")
    		existingParameters = existingParameters.substring(1);

    	function parseQueryString(queryString) {
    		var params = new Map();
    		if (!queryString)
    			return params;

    		var split = queryString.split("&");
    		for (var i = 0; i < split.length; i++) {
    			var part = split[i];
    			if (!part)
    				continue;

    			var firstIndex = part.indexOf("=");
    			var rawKey, rawValue;

    			if (firstIndex === -1) {
    				rawKey = part;
    				rawValue = "";
    			} else {
    				rawKey = part.substring(0, firstIndex);
    				rawValue = part.substring(firstIndex + 1);
    			}

    			try {
    				var key = decodeURIComponent(rawKey);
    				var value = decodeURIComponent(rawValue);
    				params.set(key, value);
    			} catch (error) {
    				console.error(error);
    			}
    		}

    		return params;
    	}

    	var merged = parseQueryString(postFix);

    	// URL search params override postfix params with the same key
    	var existing = parseQueryString(existingParameters);
    	existing.forEach(function(value, key) {
    		merged.set(key, value);
    	});

    	var encodedParams = [];
    	merged.forEach(function(value, key) {
    		if (value === "")
    			encodedParams.push(encodeURIComponent(key));
    		else
    			encodedParams.push(
    				encodeURIComponent(key) + "=" + encodeURIComponent(value)
    			);
    	});

    	return encodedParams.join("&");
    }

	function jwGetOSDependentFilename(n, isOnline)
	{
		var postFix = processPostFix(n, jwScripts[n].postFix);
		return jwScripts[n].updateURL+jwGetDetectedFilename(n, isOnline, postFix);
	}

	function jwGetFirstOSDependentFilename(isOnline)
	{
		return jwGetOSDependentFilename(0, isOnline);
	}

	function jwGetCustomButtonText(scriptElement, n) {
		var tmp = scriptElement.getAttribute('customOnline');
		if (tmp != null) jwScripts[n].customOnline = tmp;
		tmp = scriptElement.getAttribute('customOffline');
		if (tmp != null) jwScripts[n].customOffline = tmp;
		tmp = scriptElement.getAttribute('customJava');
		if (tmp != null) jwScripts[n].customJava = tmp;
	}

	function jwEmbed()
	{
		var scriptElement = document.getElementById('jwEmbed');
		var scriptElementLink = document.getElementById('jwLink');
		if (scriptElement || scriptElementLink)
		{
			var n = jwIncScriptCount();

			if (typeof jwScripts === 'undefined') jwScripts = [];
			jwScripts[n] = jwScript;

			if (scriptElement)
			{
				jwScript.updateURL = jwGetJavascriptUpdateURL(scriptElement);
				jwScript.configuration = jwGetJavascriptConfiguration(scriptElement);
				if (jwScript.configuration == null)	return false;

				jwScript.imageURL = jwGetImageURL(scriptElement, jwScript.updateURL, jwScript.appName);
				jwScript.showAppName = jwToBoolean(scriptElement.getAttribute('showAppName'), true);
				jwScript.showInfo = jwToBoolean(scriptElement.getAttribute('showInfo'), true);
				jwScript.showAllDownloads = jwToBoolean(scriptElement.getAttribute('showAllDownloads'), true);
				jwScript.delegateURL = scriptElement.getAttribute('data-delegateURL');
				jwScript.rewriteURLIds = scriptElement.getAttribute('data-url-ids');
				jwScript.rewriteFilenameIds = scriptElement.getAttribute('data-filename-ids');
				jwScript.rewriteServerIds = scriptElement.getAttribute('data-server-ids');
				jwScript.buttonClass = scriptElement.getAttribute('data-button-class');
				jwScript.legacy = scriptElement.getAttribute('data-legacy');
				jwScript.platformWindows = scriptElement.getAttribute('data-wp');
				jwScript.platformMac = scriptElement.getAttribute('data-mp');
				jwScript.platformLinux = scriptElement.getAttribute('data-lp');
				jwScript.platformLinuxArm = scriptElement.getAttribute('data-larmp');
				jwScript.hidePlatforms = scriptElement.getAttribute('data-hide-platforms');

				if (!jwScript.buttonClass) {
					jwScript.buttonClass = "jw_blueGradient";
				}

				jwScript.target = jwGetJavascriptTarget(scriptElement);

				jwScript.postFix = jwGetExistingPostFix(scriptElement);

				jwGetCustomButtonText(scriptElement, n);

				if (typeof jwScript.infoSrc === 'undefined' || jwScript.infoSrc.length == 0) jwScript.showInfo = false;

				jwEmbedWithSettings(n);

				var cssLink = jwGetCSSLink(scriptElement);
				jwLoadCSSDynamically(cssLink);

				scriptElement.parentNode.removeChild(scriptElement);

				rewriteURLs(jwScript);
			}
			else if (scriptElementLink)
			{
				jwScript.updateURL = jwGetJavascriptUpdateURL(scriptElementLink);
				jwScript.postFix = jwGetExistingPostFix(scriptElementLink);
				jwScript.delegateURL = scriptElementLink.getAttribute('data-delegateURL');
				jwScript.rewriteURLIds = scriptElement.getAttribute('data-url-ids');
				jwScript.rewriteFilenameIds = scriptElement.getAttribute('data-filename-ids');
				jwScript.rewriteServerIds = scriptElement.getAttribute('data-server-ids');

				scriptElementLink.parentNode.removeChild(scriptElementLink);

				rewriteURLs(jwScript);
			}
		} else {
			if (typeof jwScripts === 'undefined') jwScripts = [];
		}
	}

	window.onload = function() {
		jwEmbed();
	};


	if (!String.prototype.includes) {
		String.prototype.includes = function(search, start) {
			'use strict';

			if (search instanceof RegExp) {
		  		throw TypeError('first argument must not be a RegExp');
			}
			if (start === undefined) { start = 0; }
			return this.indexOf(search, start) !== -1;
	  	};
	}