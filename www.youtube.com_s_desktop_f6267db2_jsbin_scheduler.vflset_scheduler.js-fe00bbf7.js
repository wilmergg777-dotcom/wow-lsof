(function(){'use strict';var f,aa=typeof Object.create=="function"?Object.create:function(a){function b(){}
b.prototype=a;return new b},h=typeof Object.defineProperties=="function"?Object.defineProperty:function(a,b,c){if(a==Array.prototype||a==Object.prototype)return a;
a[b]=c.value;return a};
function ba(a){a=["object"==typeof globalThis&&globalThis,a,"object"==typeof window&&window,"object"==typeof self&&self,"object"==typeof global&&global];for(var b=0;b<a.length;++b){var c=a[b];if(c&&c.Math==Math)return c}throw Error("Cannot find global object");}
var ca=ba(this);function k(a,b){if(b)a:{var c=ca;a=a.split(".");for(var d=0;d<a.length-1;d++){var e=a[d];if(!(e in c))break a;c=c[e]}a=a[a.length-1];d=c[a];b=b(d);b!=d&&b!=null&&h(c,a,{configurable:!0,writable:!0,value:b})}}
var l;if(typeof Object.setPrototypeOf=="function")l=Object.setPrototypeOf;else{var n;a:{var ea={a:!0},p={};try{p.__proto__=ea;n=p.a;break a}catch(a){}n=!1}l=n?function(a,b){a.__proto__=b;if(a.__proto__!==b)throw new TypeError(a+" is not extensible");return a}:null}var q=l;
function fa(a){var b=0;return function(){return b<a.length?{done:!1,value:a[b++]}:{done:!0}}}
function r(a){var b=typeof Symbol!="undefined"&&Symbol.iterator&&a[Symbol.iterator];if(b)return b.call(a);if(typeof a.length=="number")return{next:fa(a)};throw Error(String(a)+" is not an iterable or ArrayLike");}
function ha(a){if(!(a instanceof Array)){a=r(a);for(var b,c=[];!(b=a.next()).done;)c.push(b.value);a=c}return a}
function t(a,b){var c;b&&!b.done&&(c=a["return"])&&c.call(a)}
k("Symbol",function(a){function b(g){if(this instanceof b)throw new TypeError("Symbol is not a constructor");return new c(d+(g||"")+"_"+e++,g)}
function c(g,m){this.h=g;h(this,"description",{configurable:!0,writable:!0,value:m})}
if(a)return a;c.prototype.toString=function(){return this.h};
var d="jscomp_symbol_"+(Math.random()*1E9>>>0)+"_",e=0;return b});
k("Symbol.dispose",function(a){return a?a:Symbol("Symbol.dispose")});/*

 Copyright The Closure Library Authors.
 SPDX-License-Identifier: Apache-2.0
*/
var u=this||self;function v(a){a=a.split(".");for(var b=u,c=0;c<a.length;c++)if(b=b[a[c]],b==null)return null;return b}
function x(a,b){a=a.split(".");for(var c=u,d;a.length&&(d=a.shift());)a.length||b===void 0?c[d]&&c[d]!==Object.prototype[d]?c=c[d]:c=c[d]={}:c[d]=b}
;function y(){this.D=this.D;this.G=this.G}
y.prototype.D=!1;y.prototype.dispose=function(){this.D||(this.D=!0,this.I())};
y.prototype[Symbol.dispose]=function(){this.dispose()};
y.prototype.I=function(){if(this.G)for(;this.G.length;)this.G.shift()()};var z=u.window,A,B,C=(z==null?void 0:(A=z.yt)==null?void 0:A.config_)||(z==null?void 0:(B=z.ytcfg)==null?void 0:B.data_)||{};x("yt.config_",C);function D(a){a=E(a);return typeof a==="string"&&a==="false"?!1:!!a}
function E(a,b){var c={};a=("EXPERIMENT_FLAGS"in C?C.EXPERIMENT_FLAGS:c)[a];return a!==void 0?a:b}
;function ia(a,b,c){function d(m){if(m===void 0){e=!1;var w;(w=a.onFramesUnavailable)==null||w.call(a)}else a.onFrame(m),e&&(g=b(d))}
var e=!0,g=b(d);return function(){e=!1;c(g)}}
;var F=1E3/60,ja=Number(E("web_emulated_idle_callback_delay",300)||0),G=F-3,H=[8,5,4,3,2,1,0];
function I(a){a=a===void 0?{}:a;y.call(this);var b=this;this.j=[];this.i={};this.J=this.h=0;this.H=this.u=!1;this.C=[];this.l=[];this.v=0;this.F=this.K=!1;var c=r(H),d=c.next();try{for(;!d.done;d=c.next())this.j[d.value]=[]}finally{t(c,d)}this.o=0;this.X=a.timeout||1;this.A=G;this.B=0;this.L=this.aa.bind(this);this.W=this.ba.bind(this);this.R=this.P.bind(this);this.T=this.Z.bind(this);this.U=this.M.bind(this);this.V=function(){b.M(performance.now())};
this.S=this.Y.bind(this);this.N=!!window.requestIdleCallback&&!!window.cancelIdleCallback&&!D("disable_scheduler_requestIdleCallback");((this.m=a.useRaf!==!1&&!!window.requestAnimationFrame)||D("enable_scheduler_simulate_raf"))&&document.addEventListener("visibilitychange",this.L)}
I.prototype=aa(y.prototype);I.prototype.constructor=I;if(q)q(I,y);else for(var J in y)if(J!="prototype")if(Object.defineProperties){var K=Object.getOwnPropertyDescriptor(y,J);K&&Object.defineProperty(I,J,K)}else I[J]=y[J];function L(a,b){var c=Date.now();M(b);b=Date.now()-c;a.u||(a.A-=b)}
function N(a,b,c,d){++a.J;if(c===10)return L(a,b),a.J;var e=a.J;a.i[e]=b;a.u&&!d?a.C.push({id:e,priority:c}):(a.j[c].push(e),a.H||a.u||(a.h!==0&&O(a)!==a.B&&P(a),a.start()));return e}
function Q(a){a.C.length=0;for(var b=5;b>=0;b--)a.j[b].length=0;a.j[8].length=0;a.i={};P(a)}
function ka(a,b){if(!D("web_scheduler_frame_observer_lane")||document.hidden||!a.m)return ia(b,function(d){return N(a,d,5)},function(d){delete a.i[d]});
var c={O:b,active:!0};a.l=[].concat(ha(a.l),[c]);R(a);return function(){la(a,c)}}
function la(a,b){b.active&&(b.active=!1,a.l=a.l.filter(function(c){return c!==b}),a.l.length||S(a))}
function R(a){a.v===0&&a.l.length&&(a.v=window.requestAnimationFrame(a.S))}
function S(a){a.v!==0&&(window.cancelAnimationFrame(a.v),a.v=0)}
f=I.prototype;f.Y=function(a){this.v=0;var b=r(this.l),c=b.next();try{for(;!c.done;c=b.next()){var d=c.value;if(d.active)try{d.O.onFrame(a)}catch(e){T(e)}}}finally{t(b,c)}R(this)};
function U(a){S(a);var b=a.l;a.l=[];a=r(b);b=a.next();try{for(;!b.done;b=a.next()){var c=b.value;if(c.active){c.active=!1;try{var d=void 0,e=void 0;(e=(d=c.O).onFramesUnavailable)==null||e.call(d)}catch(g){T(g)}}}}finally{t(a,b)}}
function O(a){var b=D("enable_scheduler_simulate_raf");if(a.j[8].length){if(a.F)return 4;if(b){if(!document.hidden)return a.m?3:5}else if(!document.hidden&&a.m)return 3}for(var c=5;c>=a.o;c--)if(a.j[c].length>0)return c>0?b?document.hidden?2:a.m?3:5:!document.hidden&&a.m?3:2:1;return 0}
function T(a){var b=v("yt.logging.errors.log");b&&b(a)}
function M(a){try{a()}catch(b){T(b)}}
function ma(a){var b=r(H),c=b.next();try{for(;!c.done;c=b.next())if(a.j[c.value].length)return!0}finally{t(b,c)}return!1}
f.Z=function(a){var b=void 0;a&&(b=a.timeRemaining());this.K=!0;V(this,b);this.K=!1};
f.ba=function(){V(this)};
f.P=function(){na(this)};
f.M=function(a){this.F=!0;var b=O(this);b===4&&b!==this.B&&(P(this),this.start());V(this,void 0,a);this.F=!1};
f.aa=function(){document.hidden?U(this):na(this);this.h&&(P(this),this.start())};
function na(a){P(a);a.u=!0;for(var b=Date.now(),c=a.j[8];c.length;){var d=c.shift(),e=a.i[d];delete a.i[d];e&&M(e)}oa(a);a.u=!1;ma(a)&&a.start();a.A-=Date.now()-b}
function oa(a){for(var b=0,c=a.C.length;b<c;b++){var d=a.C[b];a.j[d.priority].push(d.id)}a.C.length=0}
function V(a,b,c){a.F&&a.B===4&&a.h||P(a);a.u=!0;b=Date.now()+(b||a.A);for(var d=a.j[5];d.length;){var e=d.shift(),g=a.i[e];delete a.i[e];if(g)try{g(c)}catch(ua){T(ua)}}for(d=a.j[4];d.length;)c=d.shift(),e=a.i[c],delete a.i[c],e&&M(e);d=a.K?0:1;d=a.o>d?a.o:d;if(!(Date.now()>=b)){do{a:{e=a;g=d;for(var m=3;m>=g;m--)for(c=e.j[m];c.length;){var w=c.shift(),da=e.i[w];delete e.i[w];if(da){c=da;break a}}c=null}c&&M(c)}while(c&&Date.now()<b)}a.u=!1;oa(a);a.A=G;ma(a)&&a.start()}
f.start=function(){this.H=!1;if(this.h===0)switch(this.B=O(this),this.B){case 1:var a=this.T;this.h=this.N?window.requestIdleCallback(a,{timeout:3E3}):window.setTimeout(a,ja);break;case 2:this.h=window.setTimeout(this.W,this.X);break;case 3:this.h=window.requestAnimationFrame(this.U);break;case 4:this.h=window.setTimeout(this.R,0);break;case 5:this.h=window.setTimeout(this.V,F)}};
function P(a){if(a.h){switch(a.B){case 1:var b=a.h;a.N?window.cancelIdleCallback(b):window.clearTimeout(b);break;case 5:case 2:case 4:window.clearTimeout(a.h);break;case 3:window.cancelAnimationFrame(a.h)}a.h=0}}
f.I=function(){Q(this);P(this);U(this);(this.m||D("enable_scheduler_simulate_raf"))&&document.removeEventListener("visibilitychange",this.L);y.prototype.I.call(this)};var W=v("yt.scheduler.instance.timerIdMap_")||{},pa=Number(E("kevlar_tuner_scheduler_soft_state_timer_ms",800)||0),X=0,Y=0;function Z(){var a=v("ytglobal.schedulerInstanceInstance_");if(!a||a.D)a=new I(("scheduler"in C?C.scheduler:void 0)||{}),x("ytglobal.schedulerInstanceInstance_",a);return a}
function qa(){ra();var a=v("ytglobal.schedulerInstanceInstance_");a&&(a&&typeof a.dispose=="function"&&a.dispose(),x("ytglobal.schedulerInstanceInstance_",null))}
function ra(){Q(Z());for(var a in W)W.hasOwnProperty(a)&&delete W[Number(a)]}
function sa(a,b,c){if(!c)return c=c===void 0,-N(Z(),a,b,c);var d=window.setTimeout(function(){var e=N(Z(),a,b);W[d]=e},c);
return d}
function ta(a){var b=Z();L(b,a)}
function va(a){var b=Z();if(a<0)delete b.i[-a];else{var c=W[a];c?(delete b.i[c],delete W[a]):window.clearTimeout(a)}}
function wa(a){return ka(Z(),a)}
function xa(){ya()}
function ya(){window.clearTimeout(X);Z().start()}
function za(){var a=Z();P(a);a.H=!0;window.clearTimeout(X);X=window.setTimeout(xa,pa)}
function Aa(){window.clearTimeout(Y);Y=window.setTimeout(function(){Ba(0)},pa)}
function Ba(a){Aa();var b=Z();b.o=a;b.start()}
function Ca(a){Aa();var b=Z();b.o>a&&(b.o=a,b.start())}
function Da(){window.clearTimeout(Y);var a=Z();a.o=0;a.start()}
;v("yt.scheduler.initialized")||(x("yt.scheduler.instance.dispose",qa),x("yt.scheduler.instance.addJob",sa),x("yt.scheduler.instance.addImmediateJob",ta),x("yt.scheduler.instance.cancelJob",va),x("yt.scheduler.instance.cancelAllJobs",ra),x("yt.scheduler.instance.addFrameObserver",wa),x("yt.scheduler.instance.start",ya),x("yt.scheduler.instance.pause",za),x("yt.scheduler.instance.setPriorityThreshold",Ba),x("yt.scheduler.instance.enablePriorityThreshold",Ca),x("yt.scheduler.instance.clearPriorityThreshold",
Da),x("yt.scheduler.initialized",!0));}).call(this);
