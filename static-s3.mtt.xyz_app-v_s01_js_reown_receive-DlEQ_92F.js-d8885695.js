import{A as e,I as t,S as n,g as r,h as i,k as a,n as o,p as s}from"./_@reown_ApiController-DC8zQm8u.js";import{_ as c,c as l,g as u,h as d,o as f,p,s as m,u as h,x as g}from"./_@reown_wui-text-CKmloy2v.js";import{t as _}from"./_lit_if-defined-BHWYjbUG.js";import"./_@reown_wui-image-CN3GxK6C.js";import"./_@reown_wui-qr-code-ZpnlL0Vt.js";var v=p`
  button {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: ${({spacing:e})=>e[4]};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[3]};
    border: none;
    padding: ${({spacing:e})=>e[3]};
    transition: background-color ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color;
  }

  /* -- Hover & Active states ----------------------------------------------------------- */
  button:hover:enabled,
  button:active:enabled {
    background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
  }

  wui-text {
    flex: 1;
    color: ${({tokens:e})=>e.theme.textSecondary};
  }

  wui-flex {
    width: auto;
    display: flex;
    align-items: center;
    gap: ${({spacing:e})=>e[`01`]};
  }

  wui-icon {
    color: ${({tokens:e})=>e.theme.iconDefault};
  }

  .network-icon {
    position: relative;
    width: 20px;
    height: 20px;
    border-radius: ${({borderRadius:e})=>e[4]};
    overflow: hidden;
    margin-left: -8px;
  }

  .network-icon:first-child {
    margin-left: 0px;
  }

  .network-icon:after {
    position: absolute;
    inset: 0;
    content: '';
    display: block;
    height: 100%;
    width: 100%;
    border-radius: ${({borderRadius:e})=>e[4]};
    box-shadow: inset 0 0 0 1px ${({tokens:e})=>e.core.glass010};
  }
`,y=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},b=class extends c{constructor(){super(...arguments),this.networkImages=[``],this.text=``}render(){return g`
      <button>
        <wui-text variant="md-regular" color="inherit">${this.text}</wui-text>
        <wui-flex>
          ${this.networksTemplate()}
          <wui-icon name="chevronRight" size="sm" color="inherit"></wui-icon>
        </wui-flex>
      </button>
    `}networksTemplate(){let e=this.networkImages.slice(0,5);return g` <wui-flex class="networks">
      ${e==null?void 0:e.map(e=>g` <wui-flex class="network-icon"> <wui-image src=${e}></wui-image> </wui-flex>`)}
    </wui-flex>`}};b.styles=[h,l,v],y([u({type:Array})],b.prototype,`networkImages`,void 0),y([u()],b.prototype,`text`,void 0),b=y([f(`wui-compatible-network`)],b);var x=p`
  wui-compatible-network {
    margin-top: ${({spacing:e})=>e[4]};
    width: 100%;
  }

  wui-qr-code {
    width: unset !important;
    height: unset !important;
  }

  wui-icon {
    align-items: normal;
  }
`,S=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},C=class extends c{constructor(){var e,t;super(),this.unsubscribe=[],this.address=(e=o.getAccountData())==null?void 0:e.address,this.profileName=(t=o.getAccountData())==null?void 0:t.profileName,this.network=o.state.activeCaipNetwork,this.unsubscribe.push(o.subscribeChainProp(`accountState`,e=>{e?(this.address=e.address,this.profileName=e.profileName):n.showError(`Account not found`)}),o.subscribeKey(`activeCaipNetwork`,e=>{e!=null&&e.id&&(this.network=e)}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){if(!this.address)throw Error(`w3m-wallet-receive-view: No account provided`);let t=e.getNetworkImage(this.network);return g` <wui-flex
      flexDirection="column"
      .padding=${[`0`,`4`,`4`,`4`]}
      alignItems="center"
    >
      <wui-chip-button
        data-testid="receive-address-copy-button"
        @click=${this.onCopyClick.bind(this)}
        text=${m.getTruncateString({string:this.profileName||this.address||``,charsStart:this.profileName?18:4,charsEnd:this.profileName?0:4,truncate:this.profileName?`end`:`middle`})}
        icon="copy"
        size="sm"
        imageSrc=${t||``}
        variant="gray"
      ></wui-chip-button>
      <wui-flex
        flexDirection="column"
        .padding=${[`4`,`0`,`0`,`0`]}
        alignItems="center"
        gap="4"
      >
        <wui-qr-code
          size=${232}
          theme=${i.state.themeMode}
          uri=${this.address}
          ?arenaClear=${!0}
          color=${_(i.state.themeVariables[`--apkt-qr-color`]??i.state.themeVariables[`--w3m-qr-color`])}
          data-testid="wui-qr-code"
        ></wui-qr-code>
        <wui-text variant="lg-regular" color="primary" align="center">
          Copy your address or scan this QR code
        </wui-text>
        <wui-button @click=${this.onCopyClick.bind(this)} size="sm" variant="neutral-secondary">
          <wui-icon slot="iconLeft" size="sm" color="inherit" name="copy"></wui-icon>
          <wui-text variant="md-regular" color="inherit">Copy address</wui-text>
        </wui-button>
      </wui-flex>
      ${this.networkTemplate()}
    </wui-flex>`}networkTemplate(){var t;let n=o.getAllRequestedCaipNetworks(),r=o.checkIfSmartAccountEnabled(),i=o.state.activeCaipNetwork,c=n.filter(e=>(e==null?void 0:e.chainNamespace)===(i==null?void 0:i.chainNamespace));if(s(i==null?void 0:i.chainNamespace)===a.ACCOUNT_TYPES.SMART_ACCOUNT&&r)return i?g`<wui-compatible-network
        @click=${this.onReceiveClick.bind(this)}
        text="Only receive assets on this network"
        .networkImages=${[e.getNetworkImage(i)??``]}
      ></wui-compatible-network>`:null;let l=(c==null||(t=c.filter(e=>{var t;return e==null||(t=e.assets)==null?void 0:t.imageId}))==null?void 0:t.slice(0,5)).map(e.getNetworkImage).filter(Boolean);return g`<wui-compatible-network
      @click=${this.onReceiveClick.bind(this)}
      text="Only receive assets on these networks"
      .networkImages=${l}
    ></wui-compatible-network>`}onReceiveClick(){r.push(`WalletCompatibleNetworks`)}onCopyClick(){try{this.address&&(t.copyToClopboard(this.address),n.showSuccess(`Address copied`))}catch{n.showError(`Failed to copy`)}}};C.styles=x,S([d()],C.prototype,`address`,void 0),S([d()],C.prototype,`profileName`,void 0),S([d()],C.prototype,`network`,void 0),C=S([f(`w3m-wallet-receive-view`)],C);export{C as W3mWalletReceiveView};
//# sourceMappingURL=_@reown_receive-DlEQ_92F.js.map