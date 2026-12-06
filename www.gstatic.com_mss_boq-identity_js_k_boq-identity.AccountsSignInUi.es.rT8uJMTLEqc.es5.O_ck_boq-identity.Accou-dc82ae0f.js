"use strict";this.default_AccountsSignInUi=this.default_AccountsSignInUi||{};(function(_){var window=this;
try{
_.m("lOO0Vd");
_.Bpb=new _.sn(_.yva);
_.n();
_.m("ZDZcre");
var Yqb=function(){this.Ej=_.Jf(_.FA);this.Ppa=_.Jf(_.Bpb);this.aa=_.Jf(_.EA)};Yqb.prototype.execute=function(a){var b=this;a=this.aa.create(a);return _.we(a,function(c){var d=b.Ppa.getType(c.Nf())===2?b.Ej.Mb(c):b.Ej.fetch(c);return _.Dn(c,_.Rpb)?d.then(function(e){return _.vd(e)}):d},this)};_.Qs(Yqb,_.Ava);
_.n();
_.m("w9hDv");
_.kg(_.Zua);_.Ox=function(a){_.co.call(this);this.aa=a.pb.cache};_.K(_.Ox,_.Ft);_.Ox.Ea=function(){return{pb:{cache:_.Zr}}};_.Ox.prototype.execute=function(a){_.we(a,function(b){var c;_.Xf(b)&&(c=b.Bb.qc(b.Db));c&&this.aa.t_(c)},this);return{}};_.Ps(_.xva,_.Ox);
_.n();
_.m("K5nYTd");
_.Pqb=new _.sn(_.Gn);
_.n();
_.m("A7fCU");
var Qqb=function(a){_.co.call(this);this.aa=a.service.pua};_.K(Qqb,_.Ft);Qqb.Ea=function(){return{service:{pua:_.Pqb,metadata:_.Bpb},preload:{t_:_.Ox}}};Qqb.prototype.execute=function(a){a=Rqb(this,a);return this.aa.execute(a)};
var Rqb=function(a,b){var c={};_.we(b,function(d,e){c[e]=d.Bb.qc(d.Db);if(d.metadata){if(d.metadata.sideChannel){var f=_.t(d.metadata.sideChannel),g=f.next();try{for(;!g.done;g=f.next()){var h=g.value;c[e]=_.RNa(c[e],h.extension,h.message)}}finally{_.x(f,g)}}if(d.metadata.Fb){d=_.t(d.metadata.Fb);f=d.next();try{for(;!f.done;f=d.next()){var l=f.value;c[e]=_.Cn(c[e],l.key,l.value)}}finally{_.x(d,f)}}}},a);return c};_.Ps(_.zva,Qqb);
_.n();
}catch(e){_._DumpException(e)}
}).call(this,this.default_AccountsSignInUi);
// Google Inc.
