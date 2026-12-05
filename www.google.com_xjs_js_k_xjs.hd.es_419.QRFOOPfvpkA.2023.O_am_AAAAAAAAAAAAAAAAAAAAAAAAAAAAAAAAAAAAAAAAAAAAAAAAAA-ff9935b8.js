this._hd=this._hd||{};(function(_){var window=this;
try{
var Bgc,ygc,zgc,Agc;
_.uz=function(a,b){var c=b||{};b=c.document||document;var d=_.Xc(a).toString(),e=(new _.pJa(b)).createElement("SCRIPT"),f={c6b:e,JV:void 0},g=new _.Xf(ygc,f),h=null,k=c.timeout!=null?c.timeout:5E3;k>0&&(h=window.setTimeout(function(){zgc(e,!0);g.IW(new Agc(1,"Timeout reached for loading script "+d))},k),f.JV=h);e.onload=e.onreadystatechange=function(){e.readyState&&e.readyState!="loaded"&&e.readyState!="complete"||(zgc(e,c.Lmc||!1,h),g.callback(null))};e.onerror=function(){zgc(e,!0,h);g.IW(new Agc(0,
"Error while loading script "+d))};f=c.attributes||{};_.sja(f,{type:"text/javascript",charset:"UTF-8"});_.vJa(e,f);_.Id(e,a);Bgc(b).appendChild(e);return g};Bgc=function(a){var b=_.Dn("HEAD",a);return b&&b.length!==0?b[0]:a.documentElement};ygc=function(){if(this&&this.c6b){let a=this.c6b;a&&a.tagName=="SCRIPT"&&zgc(a,!0,this.JV)}};zgc=function(a,b,c){c!=null&&_.ca.clearTimeout(c);a.onload=()=>{};a.onerror=()=>{};a.onreadystatechange=()=>{};b&&window.setTimeout(function(){_.Tn(a)},0)};
Agc=function(a,b){var c="Jsloader error (code #"+a+")";b&&(c+=": "+b);_.ba.call(this,c);this.code=a};_.dk(Agc,_.ba);
}catch(e){_._DumpException(e)}
try{
_.u("oQfbDd");
var vY=function(a){google.log("srpbgd",String(a))},PVk=function(){vY(11)},QVk=function(){vY(3)},SVk=function(a){RVk&&(a?a.length>1875?vY(10):vY(a):vY(9))},TVk=function(a){try{a.invoke(SVk)}catch(b){vY(8)}},VVk=function(a,b,c){var d=a.getAttribute(b);if(!d||!d.includes("aclk?"))return!1;c=c.invoke();c=typeof c!=="string"||c.length>(UVk?1500:500)?void 0:c;if(!c)return!0;d=_.ed(d+`&bg=${c}`);a.setAttribute(b,_.bd(d));return!0},WVk=function(a,b){if(b=_.Zn(b.target,"A")){var c=!1;if(b.hasAttribute("data-al"))c=
!0;else{let d=b;for(;d;){if(d.id==="tads"||d.id==="tadsb"){c=!0;break}d=_.Eh(d)}}c&&(VVk(b,"href",a)||VVk(b,"data-rw",a))}},aWk=function(){var a=null;try{a=new window.botguard.bg(XVk)}catch(b){vY(6);return}a.invoke?YVk&&(ZVk&&_.Ue(window,"click",_.ck(WVk,a),!0),$Vk&&_.Ue(window,"unload",()=>TVk(a)),ZVk||$Vk||TVk(a)):vY(7)},dWk=function(){bWk&&(window.botguard?window.botguard.bg?cWk?(0,_.vp)(aWk,cWk):aWk():vY(5):vY(4))},fWk=function(){_.ig(_.uz(_.bua(eWk),{Lmc:!0}),dWk,QVk)},lWk=function(){gWk?window.document.readyState===
hWk?fWk():iWk?_.uo(window,"load",fWk):_.uo(window.document,jWk,fWk):kWk?(0,_.vp)(fWk,kWk):fWk()},pWk=function(a){var b=new mWk(a);a?_.t(b,1)?_.t(b,2)?(a=_.t(b,1),b=_.t(b,2),nWk=!0,eWk=a,XVk=b,oWk&&lWk()):vY(14):vY(13):vY(12)},mWk=class extends _.l{constructor(a){super(a)}},nWk=!1,XVk="",eWk="",oWk=!1,kWk=0,gWk=!1,bWk=!1,cWk=0,YVk=!1,$Vk=!1,ZVk=!1,RVk=!1,iWk=!1,hWk="complete",jWk="load",UVk=!1;
_.Lt(_.OVk,class extends _.Jt{constructor(){super();var a=_.ca.google.pmc.bgd;if(a&&!nWk)if(a)if("et"in a&&(cWk=a.et),"ed"in a&&(kWk=a.ed),a.ea&&(gWk=!0),a.ei&&(YVk=!0),a.lr&&(UVk=!0),a.eu&&($Vk=!0),a.ac&&(ZVk=!0),a.ep&&(RVk=!0),a.er&&(bWk=!0),a.el&&(oWk=!0),a.as)_.YA("bgasy",{}).then(pWk,PVk);else if(a.i)if(a.p){a.wl&&(iWk=!0);a.li&&(hWk="interactive",jWk="DOMContentLoaded");var b=String(a.i);a=String(a.p);nWk=!0;eWk=b;XVk=a;oWk&&lWk()}else vY(2);else vY(1);else vY(0)}});
_.v();
}catch(e){_._DumpException(e)}
})(this._hd);
// Google Inc.
