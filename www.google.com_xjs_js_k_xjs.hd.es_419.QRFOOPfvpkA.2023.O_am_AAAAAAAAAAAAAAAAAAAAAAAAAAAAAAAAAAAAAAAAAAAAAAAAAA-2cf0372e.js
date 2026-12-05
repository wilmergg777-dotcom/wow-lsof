this._hd=this._hd||{};(function(_){var window=this;
try{
_.u("lOO0Vd");
_.tub=new _.cp(_.oTa);
_.v();
}catch(e){_._DumpException(e)}
try{
_.u("P6sQOc");
var wub=function(a){if(a.HJb){let b=Date.now()-a.bQc;return a.HJb(a.fYa+1,b)}return Math.random()*Math.min(a.vzc*Math.pow(a.Uib,a.fYa),a.QDc)},xub=class{constructor(a,b,c,d,e,f){this.SHa=a;this.vzc=b;this.Uib=c;this.QDc=d;this.ALc=e;this.HJb=f||null;this.bQc=Date.now();this.fYa=0;this.IJb=wub(this)}Lpb(){return this.fYa}mHa(a){return this.fYa>=this.SHa?!1:a!=null?!!this.ALc[a]:!0}},yub=function(a){var b={};_.Og(a.oa(),e=>{b[e]=!0});var c=a.ta(),d=a.va();return new xub(a.na(),_.hf(c.getSeconds())*
1E3,a.la(),_.hf(d.getSeconds())*1E3,b)},zub=new _.Nr("retryConfigOverrides"),Aub=function(a,b,c,d){return c.then(e=>e,e=>{if(e instanceof _.rj){if(!e.status||!d.mHa(e.status.la()))throw e;}else if("function"==typeof _.Lqb&&e instanceof _.Lqb)switch(e.ka){case 103:case 7:case 10:case 101:case 105:case 408:case 425:case 429:case 502:case 503:case 504:break;default:throw e;}if(d&&!d.mHa())return _.Ki(e);var f=d.IJb;return(new _.Kh(g=>{setTimeout(g,f)})).then(()=>{if(!d.mHa())throw Error("rf`"+d.SHa);
++d.fYa;d.IJb=wub(d);var g=d.Lpb();b=_.Pr(b,_.HYa,g);return Aub(a,b,a.fetch(b),d)})})};
_.Mg(class{constructor(){this.ka=_.qg(_.sub);this.la=_.qg(_.tub);this.Gc=null;var a=_.qg(_.qpb);this.fetch=a.fetch.bind(a)}vwa(a,b){if(this.la.getType(a.ym())!==1)return new _.Zs(a,null,0);var c=this.ka.qRa(),d=_.Qr(a,zub),e=null;if(_.gDa&&d?.maxAttempts!=null&&d.maxAttempts<=1)return new _.Zs(a,null,0);if(d){e={};if(d.zLc)for(var f of d.zLc)e[f]=!0;else if(c)for(var g of c.oa())e[g]=!0;f=1;g=0;let h=Infinity,k=2;if(c){f=c.na()||f;let m=c.Da()?.getSeconds();g=_.hf(c.Fa().getSeconds())*1E3;h=m!=null?
_.hf(m)*1E3:h;k=c.la()||k}e=new xub(d.maxAttempts??f,d.SDd??g,d.Syd??k,d.qFd??h,e,d.Ryd)}else c&&(e=yub(c));if(!e||!e.mHa())return new _.Zs(a,null,0);b=Aub(this,a,b,e);return new _.Zs(a,b,2)}},_.uub);
_.v();
}catch(e){_._DumpException(e)}
})(this._hd);
// Google Inc.
