import{I as e,L as t,S as n,U as r,g as i,it as a,m as o,n as s,y as c}from"./_@reown_ApiController-DC8zQm8u.js";import{_ as l,c as u,g as d,o as f,p,u as m,x as h}from"./_@reown_wui-text-CKmloy2v.js";import{t as g}from"./_lit_if-defined-BHWYjbUG.js";function _(){try{return e.returnOpenHref(`${a.SECURE_SITE_SDK_ORIGIN}/loading`,`popupWindow`,`width=600,height=800,scrollbars=yes`)}catch{throw Error(`Could not open social popup`)}}async function v(){i.push(`ConnectingFarcaster`);let e=o.getAuthConnector();if(e){let t=s.getAccountData();if(!(t!=null&&t.farcasterUrl))try{let{url:t}=await e.provider.getFarcasterUri();s.setAccountProp(`farcasterUrl`,t,s.state.activeChain)}catch(e){i.goBack(),n.showError(e)}}}async function y(a){i.push(`ConnectingSocial`);let l=o.getAuthConnector(),u=null;try{let n=setTimeout(()=>{throw Error(`Social login timed out. Please try again.`)},45e3);if(l&&a){if(e.isTelegram()||(u=_()),u)s.setAccountProp(`socialWindow`,r(u),s.state.activeChain);else if(!e.isTelegram())throw Error(`Could not create social popup`);let{uri:i}=await l.provider.getSocialRedirectUri({provider:a});if(!i)throw u==null||u.close(),Error(`Could not fetch the social redirect uri`);if(u&&(u.location.href=i),e.isTelegram()){t.setTelegramSocialProvider(a);let n=e.formatTelegramSocialLoginUrl(i);e.openHref(n,`_top`)}clearTimeout(n)}}catch(t){u==null||u.close();let r=e.parseError(t);n.showError(r),c.sendEvent({type:`track`,event:`SOCIAL_LOGIN_ERROR`,properties:{provider:a,message:r}})}}async function b(e){s.setAccountProp(`socialProvider`,e,s.state.activeChain),c.sendEvent({type:`track`,event:`SOCIAL_LOGIN_STARTED`,properties:{provider:e}}),e===`farcaster`?await v():await y(e)}var x=p`
  :host {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 40px;
    height: 40px;
    border-radius: ${({borderRadius:e})=>e[20]};
    overflow: hidden;
  }

  wui-icon {
    width: 100%;
    height: 100%;
  }
`,S=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},C=class extends l{constructor(){super(...arguments),this.logo=`google`}render(){return h`<wui-icon color="inherit" size="inherit" name=${this.logo}></wui-icon> `}};C.styles=[m,x],S([d()],C.prototype,`logo`,void 0),C=S([f(`wui-logo`)],C);var w=p`
  :host {
    width: 100%;
  }

  button {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: ${({spacing:e})=>e[3]};
    width: 100%;
    background-color: transparent;
    border-radius: ${({borderRadius:e})=>e[4]};
  }

  wui-text {
    text-transform: capitalize;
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
`,T=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},E=class extends l{constructor(){super(...arguments),this.logo=`google`,this.name=`Continue with google`,this.disabled=!1}render(){return h`
      <button ?disabled=${this.disabled} tabindex=${g(this.tabIdx)}>
        <wui-flex gap="2" alignItems="center">
          <wui-image ?boxed=${!0} logo=${this.logo}></wui-image>
          <wui-text variant="lg-regular" color="primary">${this.name}</wui-text>
        </wui-flex>
        <wui-icon name="chevronRight" size="lg" color="default"></wui-icon>
      </button>
    `}};E.styles=[m,u,w],T([d()],E.prototype,`logo`,void 0),T([d()],E.prototype,`name`,void 0),T([d()],E.prototype,`tabIdx`,void 0),T([d({type:Boolean})],E.prototype,`disabled`,void 0),E=T([f(`wui-list-social`)],E);export{b as t};
//# sourceMappingURL=_@reown_wui-list-social-DsCW9yBG.js.map