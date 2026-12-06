import{_ as e,g as t}from"./_@reown_ApiController-DC8zQm8u.js";import{S as n,_ as r,g as i,h as a,o,x as s}from"./_@reown_wui-text-CKmloy2v.js";import{t as c}from"./_@reown_w3m-tooltip-BwYWk8xY.js";var l={interpolate(e,t,n){if(e.length!==2||t.length!==2)throw Error(`inputRange and outputRange must be an array of length 2`);let r=e[0]||0,i=e[1]||0,a=t[0]||0,o=t[1]||0;return n<r?a:n>i?o:(o-a)/(i-r)*(n-r)+a}},u=n`
  :host {
    width: 100%;
    display: block;
  }
`,d=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},f=class extends r{constructor(){super(),this.unsubscribe=[],this.text=``,this.open=c.state.open,this.unsubscribe.push(t.subscribeKey(`view`,()=>{c.hide()}),e.subscribeKey(`open`,e=>{e||c.hide()}),c.subscribeKey(`open`,e=>{this.open=e}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e()),c.hide()}render(){return s`
      <div
        @pointermove=${this.onMouseEnter.bind(this)}
        @pointerleave=${this.onMouseLeave.bind(this)}
      >
        ${this.renderChildren()}
      </div>
    `}renderChildren(){return s`<slot></slot> `}onMouseEnter(){let e=this.getBoundingClientRect();if(!this.open){let t=document.querySelector(`w3m-modal`),n={width:e.width,height:e.height,left:e.left,top:e.top};if(t){let r=t.getBoundingClientRect();n.left=e.left-(window.innerWidth-r.width)/2,n.top=e.top-(window.innerHeight-r.height)/2}c.showTooltip({message:this.text,triggerRect:n,variant:`shade`})}}onMouseLeave(e){this.contains(e.relatedTarget)||c.hide()}};f.styles=[u],d([i()],f.prototype,`text`,void 0),d([a()],f.prototype,`open`,void 0),f=d([o(`w3m-tooltip-trigger`)],f);export{l as t};
//# sourceMappingURL=_@reown_w3m-tooltip-trigger-DnMjciBU.js.map