import{_ as e,g as t,o as n,p as r,u as i,x as a}from"./_@reown_wui-text-CKmloy2v.js";var o=r`
  :host {
    position: relative;
    display: flex;
    width: 100%;
    height: 1px;
    background-color: ${({tokens:e})=>e.theme.borderPrimary};
    justify-content: center;
    align-items: center;
  }

  :host > wui-text {
    position: absolute;
    padding: 0px 8px;
    background-color: ${({tokens:e})=>e.theme.backgroundPrimary};
    transition: background-color ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color;
  }
`,s=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},c=class extends e{constructor(){super(...arguments),this.text=``}render(){return a`${this.template()}`}template(){return this.text?a`<wui-text variant="md-regular" color="secondary">${this.text}</wui-text>`:null}};c.styles=[i,o],s([t()],c.prototype,`text`,void 0),c=s([n(`wui-separator`)],c);
//# sourceMappingURL=_@reown_wui-separator-BkIpNKSa.js.map