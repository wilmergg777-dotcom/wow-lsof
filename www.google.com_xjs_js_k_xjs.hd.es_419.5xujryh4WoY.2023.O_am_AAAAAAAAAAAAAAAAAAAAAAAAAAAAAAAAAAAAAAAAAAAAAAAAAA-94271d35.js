this._hd=this._hd||{};(function(_){var window=this;
try{
_.u("lOO0Vd");
_.yub=new _.ep(_.xTa);
_.v();
}catch(e){_._DumpException(e)}
try{
_.u("P6sQOc");
var Bub=function(a){if(a.fJb){let b=Date.now()-a.mPc;return a.fJb(a.TXa+1,b)}return Math.random()*Math.min(a.Fyc*Math.pow(a.Iib,a.TXa),a.gDc)},Cub=class{constructor(a,b,c,d,e,f){this.KHa=a;this.Fyc=b;this.Iib=c;this.gDc=d;this.MKc=e;this.fJb=f||null;this.mPc=Date.now();this.TXa=0;this.gJb=Bub(this)}wpb(){return this.TXa}eHa(a){return this.TXa>=this.KHa?!1:a!=null?!!this.MKc[a]:!0}},Dub=function(a){var b={};_.Mg(a.oa(),e=>{b[e]=!0});var c=a.ta(),d=a.va();return new Cub(a.na(),_.kf(c.getSeconds())*
1E3,a.la(),_.kf(d.getSeconds())*1E3,b)},Eub=new _.Qr("retryConfigOverrides"),Fub=function(a,b,c,d){return c.then(e=>e,e=>{if(e instanceof _.sj){if(!e.status||!d.eHa(e.status.la()))throw e;}else if("function"==typeof _.Qqb&&e instanceof _.Qqb)switch(e.ka){case 103:case 7:case 10:case 101:case 105:case 408:case 425:case 429:case 502:case 503:case 504:break;default:throw e;}if(d&&!d.eHa())return _.Li(e);var f=d.gJb;return(new _.Kh(g=>{setTimeout(g,f)})).then(()=>{if(!d.eHa())throw Error("sf`"+d.KHa);
++d.TXa;d.gJb=Bub(d);var g=d.wpb();b=_.Sr(b,_.SYa,g);return Fub(a,b,a.fetch(b),d)})})};
_.Kg(class{constructor(){this.ka=_.tg(_.xub);this.la=_.tg(_.yub);this.Gc=null;var a=_.tg(_.vpb);this.fetch=a.fetch.bind(a)}nwa(a,b){if(this.la.getType(a.zm())!==1)return new _.et(a,null,0);var c=this.ka.fRa(),d=_.Tr(a,Eub),e=null;if(_.kDa&&d?.maxAttempts!=null&&d.maxAttempts<=1)return new _.et(a,null,0);if(d){e={};if(d.LKc)for(var f of d.LKc)e[f]=!0;else if(c)for(var g of c.oa())e[g]=!0;f=1;g=0;let h=Infinity,k=2;if(c){f=c.na()||f;let m=c.Da()?.getSeconds();g=_.kf(c.Fa().getSeconds())*1E3;h=m!=null?
_.kf(m)*1E3:h;k=c.la()||k}e=new Cub(d.maxAttempts??f,d.VCd??g,d.Uxd??k,d.vEd??h,e,d.Txd)}else c&&(e=Dub(c));if(!e||!e.eHa())return new _.et(a,null,0);b=Fub(this,a,b,e);return new _.et(a,b,2)}},_.zub);
_.v();
}catch(e){_._DumpException(e)}
})(this._hd);
// Google Inc.
