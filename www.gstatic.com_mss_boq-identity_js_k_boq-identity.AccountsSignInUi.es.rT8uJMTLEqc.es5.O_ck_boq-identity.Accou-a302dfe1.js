"use strict";this.default_AccountsSignInUi=this.default_AccountsSignInUi||{};(function(_){var window=this;
try{
_.m("ZwDk9d");
var X4a=function(){_.co.call(this)};_.K(X4a,_.Ft);X4a.Ea=_.Ft.Ea;X4a.prototype.fba=function(a){return _.Rf(this,{pb:{Xba:_.csa}}).then(function(b){var c=window._wjdd,d=window._wjdc;return!c&&d?new _.uh(function(e){window._wjdc=function(f){d(f);e(Y4a(f,b,a))}}):Y4a(c,b,a)})};var Y4a=function(a,b,c){return(a=a&&a[c])?a:b.pb.Xba.fba(c)};
X4a.prototype.aa=function(a,b){var c=_.WCa(b).En;if(c.startsWith("$")){var d=_.Tta.get(a);_.Mp[b]&&(d||(d={},_.Tta.set(a,d)),d[c]=_.Mp[b],delete _.Mp[b],_.VCa--);if(d)if(a=d[c])b=_.Yf(a);else throw Error("Gc`"+b);else b=null}else b=null;return b};_.Ps(_.fBa,X4a);
_.n();
_.m("SNUn3");
_.W4a=new _.rn(_.hBa);
_.n();
_.m("RMhBfe");
var Z4a=function(a){var b=_.SCa(a);return b?new _.uh(function(c,d){var e=function(){b=_.SCa(a);var f=_.nma(a,b);f?c(f.getAttribute("jsdata")):window.document.readyState=="complete"?(f=["Unable to find deferred jsdata with id: "+b],a.hasAttribute("jscontroller")&&f.push("jscontroller: "+a.getAttribute("jscontroller")),a.hasAttribute("jsmodel")&&f.push("jsmodel: "+a.getAttribute("jsmodel")),d(Error(f.join("\n")))):_.Pm(e,50)};_.Pm(e,50)}):_.Yf(a.getAttribute("jsdata"))},$4a=function(a){var b=_.SCa(a);
return b?!_.nma(a,b):!1},a5a=function(a,b){a=_.TKa(a,b);return a.length==0?null:a[0].Ua},b5a=function(){return Object.values(_.Qr).reduce(function(a,b){return a+Object.keys(b).length},0)},c5a=function(){return Object.entries(_.Qr).reduce(function(a,b){var c=_.t(b);b=c.next().value;c=c.next().value;for(var d in c)a+="$$XID:"+b+"$$ -> $$XID:"+(d+"$$\n");return a},"")};_.kg(_.hBa);var d5a=function(a){_.co.call(this);this.aa=a.service.Xba;this.Hf=null},Px,g5a,h5a,f5a;_.K(d5a,_.Ft);d5a.Ea=function(){return{service:{Xba:_.W4a}}};d5a.prototype.resolve=function(a,b,c,d,e){d=d===void 0?!1:d;a=Px(this,a,b,0,void 0,void 0,void 0,e);return c!==void 0?a.then(function(f){return _.e5a?_.vd(f):_.od(f)}):a.then(function(f){return d?_.vd(f):f.clone()})};
Px=function(a,b,c,d,e,f,g,h){for(var l=b,p={};b&&b.getAttribute;p={X$:void 0}){if($4a(b))return Z4a(b).then(function(){return Px(a,b,c,d,e,f,g,h)});var r=_.SLa(b);p.X$=_.th(c);if(g){var u=_.ua(r,g);u!=-1&&(r=r.slice(0,u))}u=r.pop();if(d==0)for(;u;){f=u;e=_.RLa(u);if(p.X$==e.qb)break;u=r.pop();if(!u)return r=_.SLa(b).map(function(v){return _.RLa(v).qb}).join(", "),_.Hg(Error("Ie`"+p.X$+"`"+r+"`"+f5a(h,l)))}if(p=a.aa.aa(b,f))return p;p=b;b=b.parentElement||null;if(u&&(r=g5a(a,u,r,p,b,c,d,e,f,h)))return r}return _.Hg(Error("Je`"+
f+"`"+(e&&e.qb)+"`"+f5a(h,l)+"`"+b5a()+"`"+c5a()))};
g5a=function(a,b,c,d,e,f,g,h,l,p){if(g++==0){if(h.En)return a.aa.fba(h.En).then(function(u){return u?_.ZKa(u,f):c.length>0?g5a(a,c.pop(),c,d,e,f,g,h,l,p):Px(a,e,f,g,h,l,void 0,p)})}else if(b=_.RLa(b),b.En&&h.En!=b.En){var r=a5a(b.qb,h.qb);r||h.qb!=b.qb||h.id!=b.id||(r=f);if(r)return h5a(a,d,l,h,r,p).then(function(u){return u?u:c.length>0?g5a(this,c.pop(),c,d,e,f,g,h,l,p):Px(this,e,f,g,h,l,void 0,p)},null,a)}return c.length>0?g5a(a,c.pop(),c,d,e,f,g,h,l,p):Px(a,e,f,g,h,l,void 0,p)};
h5a=function(a,b,c,d,e,f){return Px(a,b,e,0,void 0,void 0,c,f).then(function(g){return _.VKa(g,d.ida,d.qb)})};f5a=function(a,b){return(b&&b.getAttribute?b.getAttribute("jscontroller"):void 0)||_.Ef(a)};_.e5a=!1;_.Ps(_.Ela,d5a);

_.n();
}catch(e){_._DumpException(e)}
}).call(this,this.default_AccountsSignInUi);
// Google Inc.
