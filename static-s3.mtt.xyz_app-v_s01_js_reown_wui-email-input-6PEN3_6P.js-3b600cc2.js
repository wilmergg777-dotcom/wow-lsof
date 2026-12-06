import{S as e,_ as t,g as n,o as r,u as i,x as a}from"./_@reown_wui-text-CKmloy2v.js";import{t as o}from"./_lit_if-defined-BHWYjbUG.js";import"./_@reown_wui-input-text-CN5Vt1HA.js";var s=e`
  :host {
    position: relative;
    display: inline-block;
    width: 100%;
  }
`,c=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},l=class extends t{constructor(){super(...arguments),this.disabled=!1}render(){return a`
      <wui-input-text
        type="email"
        placeholder="Email"
        icon="mail"
        size="lg"
        .disabled=${this.disabled}
        .value=${this.value}
        data-testid="wui-email-input"
        tabIdx=${o(this.tabIdx)}
      ></wui-input-text>
      ${this.templateError()}
    `}templateError(){return this.errorMessage?a`<wui-text variant="sm-regular" color="error">${this.errorMessage}</wui-text>`:null}};l.styles=[i,s],c([n()],l.prototype,`errorMessage`,void 0),c([n({type:Boolean})],l.prototype,`disabled`,void 0),c([n()],l.prototype,`value`,void 0),c([n()],l.prototype,`tabIdx`,void 0),l=c([r(`wui-email-input`)],l);
//# sourceMappingURL=_@reown_wui-email-input-6PEN3_6P.js.map