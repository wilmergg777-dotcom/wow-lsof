import{_ as e,c as t,g as n,o as r,p as i,u as a,x as o}from"./_@reown_wui-text-CKmloy2v.js";import{t as s}from"./_lit_if-defined-BHWYjbUG.js";import"./_@reown_wui-loading-spinner-C8NXHdT5.js";var c=i`
  :host {
    width: 100%;
  }

  button {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: ${({spacing:e})=>e[3]};
    width: 100%;
    background-color: ${({tokens:e})=>e.theme.backgroundPrimary};
    border-radius: ${({borderRadius:e})=>e[4]};
    transition:
      background-color ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-2`]},
      scale ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color, scale;
  }

  wui-text {
    text-transform: capitalize;
  }

  wui-image {
    color: ${({tokens:e})=>e.theme.textPrimary};
  }

  @media (hover: hover) {
    button:hover:enabled {
      background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    }
  }

  button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`,l=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},u=class extends e{constructor(){super(...arguments),this.imageSrc=`google`,this.loading=!1,this.disabled=!1,this.rightIcon=!0,this.rounded=!1,this.fullSize=!1}render(){return this.dataset.rounded=this.rounded?`true`:`false`,o`
      <button
        ?disabled=${this.loading?!0:!!this.disabled}
        data-loading=${this.loading}
        tabindex=${s(this.tabIdx)}
      >
        <wui-flex gap="2" alignItems="center">
          ${this.templateLeftIcon()}
          <wui-flex gap="1">
            <slot></slot>
          </wui-flex>
        </wui-flex>
        ${this.templateRightIcon()}
      </button>
    `}templateLeftIcon(){return this.icon?o`<wui-image
        icon=${this.icon}
        iconColor=${s(this.iconColor)}
        ?boxed=${!0}
        ?rounded=${this.rounded}
      ></wui-image>`:o`<wui-image
      ?boxed=${!0}
      ?rounded=${this.rounded}
      ?fullSize=${this.fullSize}
      src=${this.imageSrc}
    ></wui-image>`}templateRightIcon(){return this.rightIcon?this.loading?o`<wui-loading-spinner size="md" color="accent-primary"></wui-loading-spinner>`:o`<wui-icon name="chevronRight" size="lg" color="default"></wui-icon>`:null}};u.styles=[a,t,c],l([n()],u.prototype,`imageSrc`,void 0),l([n()],u.prototype,`icon`,void 0),l([n()],u.prototype,`iconColor`,void 0),l([n({type:Boolean})],u.prototype,`loading`,void 0),l([n()],u.prototype,`tabIdx`,void 0),l([n({type:Boolean})],u.prototype,`disabled`,void 0),l([n({type:Boolean})],u.prototype,`rightIcon`,void 0),l([n({type:Boolean})],u.prototype,`rounded`,void 0),l([n({type:Boolean})],u.prototype,`fullSize`,void 0),u=l([r(`wui-list-item`)],u);
//# sourceMappingURL=_@reown_wui-list-item-MDcZnSOv.js.map