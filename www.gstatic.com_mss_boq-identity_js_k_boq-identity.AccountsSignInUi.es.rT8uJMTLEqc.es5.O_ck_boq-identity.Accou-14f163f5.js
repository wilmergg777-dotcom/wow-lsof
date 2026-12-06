"use strict";this.default_AccountsSignInUi=this.default_AccountsSignInUi||{};(function(_){var window=this;
try{
_.m("P6sQOc");
var Dpb=function(a,b,c,d,e,f){this.koa=a;this.Aya=b;this.iua=c;this.rAa=d;this.TCa=e;this.Tja=f||null;this.x7=Date.now();this.m0=0;this.Uja=Cpb(this)},Cpb=function(a){if(a.Tja){var b=Date.now()-a.x7;return a.Tja(a.m0+1,b)}return Math.random()*Math.min(a.Aya*Math.pow(a.iua,a.m0),a.rAa)},Epb,Gpb;Dpb.prototype.tba=function(){return this.m0};Dpb.prototype.jU=function(a){return this.m0>=this.koa?!1:a!=null?!!this.TCa[a]:!0};
Epb=function(a){var b={};_.og(a.ea(),function(e){b[e]=!0});var c=a.ja(),d=a.Ba();return new Dpb(a.aa(),_.Oh(c.getSeconds())*1E3,a.da(),_.Oh(d.getSeconds())*1E3,b)};_.Fpb=new _.wn("retryConfigOverrides");Gpb=function(){this.aa=_.Jf(_.Apb);this.da=_.Jf(_.Bpb);this.Da=null;var a=_.Jf(_.xpb);this.fetch=a.fetch.bind(a)};
Gpb.prototype.Iz=function(a,b){if(this.da.getType(a.Nf())!==1)return _.Ln(a);var c=this.aa.TY(),d=_.Dn(a,_.Fpb),e=null;if(_.Ooa&&(d==null?void 0:d.bda)!=null&&d.bda<=1)return _.Ln(a);if(d){e={};if(d.SCa){var f=_.t(d.SCa),g=f.next();try{for(;!g.done;g=f.next())e[g.value]=!0}finally{_.x(f,g)}}else if(c){f=_.t(c.ea());g=f.next();try{for(;!g.done;g=f.next())e[g.value]=!0}finally{_.x(f,g)}}var h=1,l=0;f=Infinity;g=2;if(c){h=c.aa()||h;var p,r=(p=c.Ca())==null?void 0:p.getSeconds();l=_.Oh(c.Da().getSeconds())*
1E3;f=r!=null?_.Oh(r)*1E3:f;g=c.da()||g}var u,v,w,y;c=(u=d.bda)!=null?u:h;u=(v=d.xPa)!=null?v:l;v=(w=d.EMa)!=null?w:g;w=(y=d.iQa)!=null?y:f;e=new Dpb(c,u,v,w,e,d.DMa)}else c&&(e=Epb(c));return e&&e.jU()?_.TNa(a,Hpb(this,a,b,e)):_.Ln(a)};
var Hpb=function(a,b,c,d){return c.then(function(e){return e},function(e){if("function"==typeof _.ig&&e instanceof _.ig){if(!e.status||!d.jU(e.status.Ed()))throw e;}else if("function"==typeof _.qr&&e instanceof _.qr)switch(e.da){case 103:case 7:case 10:case 101:case 105:case 408:case 425:case 429:case 502:case 503:case 504:break;default:throw e;}if(d&&!d.jU())return _.Hg(e);var f=d.Uja;return(new _.uh(function(g){setTimeout(g,f)})).then(function(){if(!d.jU())throw Error("Ge`"+d.koa);++d.m0;d.Uja=
Cpb(d);var g=d.tba();b=_.Cn(b,_.ava,g);return Hpb(a,b,a.fetch(b),d)})})};_.Qs(Gpb,_.$ib);
_.n();
}catch(e){_._DumpException(e)}
}).call(this,this.default_AccountsSignInUi);
// Google Inc.
