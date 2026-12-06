import{g as e,y as t}from"./_@reown_ApiController-DC8zQm8u.js";import{_ as n,c as r,g as i,h as a,o,p as s,u as c,x as l}from"./_@reown_wui-text-CKmloy2v.js";import{t as u}from"./_lit_if-defined-BHWYjbUG.js";import"./_@reown_wui-icon-box-BCi5bYPB.js";import"./_@reown_wui-wallet-image-CcCNSSaR.js";import{t as d}from"./_@reown_HelpersUtil-CvSaSX_Q.js";import"./_@reown_w3m-onramp-providers-footer-Cu-w9w37.js";var f=s`
  :host {
    position: relative;
    border-radius: ${({borderRadius:e})=>e[2]};
    width: 40px;
    height: 40px;
    overflow: hidden;
    background: ${({tokens:e})=>e.theme.foregroundPrimary};
    display: flex;
    justify-content: center;
    align-items: center;
    flex-wrap: wrap;
    column-gap: ${({spacing:e})=>e[1]};
    padding: ${({spacing:e})=>e[1]};
  }

  :host > wui-wallet-image {
    width: 14px;
    height: 14px;
    border-radius: 2px;
  }
`,p=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},m=4,h=class extends n{constructor(){super(...arguments),this.walletImages=[]}render(){let e=this.walletImages.length<m;return l`${this.walletImages.slice(0,m).map(({src:e,walletName:t})=>l`
          <wui-wallet-image
            size="sm"
            imageSrc=${e}
            name=${u(t)}
          ></wui-wallet-image>
        `)}
    ${e?[...Array(m-this.walletImages.length)].map(()=>l` <wui-wallet-image size="sm" name=""></wui-wallet-image>`):null} `}};h.styles=[c,f],p([i({type:Array})],h.prototype,`walletImages`,void 0),h=p([o(`wui-all-wallets-image`)],h);var g=s`
  :host {
    width: 100%;
  }

  button {
    column-gap: ${({spacing:e})=>e[2]};
    padding: ${({spacing:e})=>e[3]};
    width: 100%;
    background-color: transparent;
    border-radius: ${({borderRadius:e})=>e[4]};
    color: ${({tokens:e})=>e.theme.textPrimary};
  }

  button > wui-wallet-image {
    background: ${({tokens:e})=>e.theme.foregroundSecondary};
  }

  button > wui-text:nth-child(2) {
    display: flex;
    flex: 1;
  }

  button:hover:enabled {
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
  }

  button[data-all-wallets='true'] {
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
  }

  button[data-all-wallets='true']:hover:enabled {
    background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
  }

  button:focus-visible:enabled {
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    box-shadow: 0 0 0 4px ${({tokens:e})=>e.core.foregroundAccent020};
  }

  button:disabled {
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    opacity: 0.5;
    cursor: not-allowed;
  }

  button:disabled > wui-tag {
    background-color: ${({tokens:e})=>e.core.glass010};
    color: ${({tokens:e})=>e.theme.foregroundTertiary};
  }

  wui-flex.namespace-icon {
    width: 16px;
    height: 16px;
    border-radius: ${({borderRadius:e})=>e.round};
    background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
    box-shadow: 0 0 0 2px ${({tokens:e})=>e.theme.backgroundPrimary};
    transition: box-shadow var(--apkt-durations-lg) var(--apkt-easings-ease-out-power-2);
  }

  button:hover:enabled wui-flex.namespace-icon {
    box-shadow: 0 0 0 2px ${({tokens:e})=>e.theme.foregroundPrimary};
  }

  wui-flex.namespace-icon > wui-icon {
    width: 10px;
    height: 10px;
  }

  wui-flex.namespace-icon:not(:first-child) {
    margin-left: -4px;
  }
`,_=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},v={eip155:`ethereum`,solana:`solana`,bip122:`bitcoin`,polkadot:void 0,cosmos:void 0,sui:void 0,stacks:void 0,ton:`ton`},y=class extends n{constructor(){super(...arguments),this.walletImages=[],this.imageSrc=``,this.name=``,this.size=`md`,this.tabIdx=void 0,this.namespaces=[],this.disabled=!1,this.showAllWallets=!1,this.loading=!1,this.loadingSpinnerColor=`accent-100`}render(){return this.dataset.size=this.size,l`
      <button
        ?disabled=${this.disabled}
        data-all-wallets=${this.showAllWallets}
        tabindex=${u(this.tabIdx)}
      >
        ${this.templateAllWallets()} ${this.templateWalletImage()}
        <wui-flex flexDirection="column" justifyContent="center" alignItems="flex-start" gap="1">
          <wui-text variant="lg-regular" color="inherit">${this.name}</wui-text>
          ${this.templateNamespaces()}
        </wui-flex>
        ${this.templateStatus()}
        <wui-icon name="chevronRight" size="lg" color="default"></wui-icon>
      </button>
    `}templateNamespaces(){var e;return(e=this.namespaces)!=null&&e.length?l`<wui-flex alignItems="center" gap="0">
        ${this.namespaces.map((e,t)=>{var n;return l`<wui-flex
              alignItems="center"
              justifyContent="center"
              zIndex=${(((n=this.namespaces)==null?void 0:n.length)??0)*2-t}
              class="namespace-icon"
            >
              <wui-icon
                name=${u(v[e])}
                size="sm"
                color="default"
              ></wui-icon>
            </wui-flex>`})}
      </wui-flex>`:null}templateAllWallets(){return this.showAllWallets&&this.imageSrc?l` <wui-all-wallets-image .imageeSrc=${this.imageSrc}> </wui-all-wallets-image> `:this.showAllWallets&&this.walletIcon?l` <wui-wallet-image .walletIcon=${this.walletIcon} size="sm"> </wui-wallet-image> `:null}templateWalletImage(){return!this.showAllWallets&&this.imageSrc?l`<wui-wallet-image
        size=${u(this.size===`sm`?`sm`:`md`)}
        imageSrc=${this.imageSrc}
        name=${this.name}
      ></wui-wallet-image>`:!this.showAllWallets&&!this.imageSrc?l`<wui-wallet-image size="sm" name=${this.name}></wui-wallet-image>`:null}templateStatus(){return this.loading?l`<wui-loading-spinner size="lg" color="accent-primary"></wui-loading-spinner>`:this.tagLabel&&this.tagVariant?l`<wui-tag size="sm" variant=${this.tagVariant}>${this.tagLabel}</wui-tag>`:null}};y.styles=[c,r,g],_([i({type:Array})],y.prototype,`walletImages`,void 0),_([i()],y.prototype,`imageSrc`,void 0),_([i()],y.prototype,`name`,void 0),_([i()],y.prototype,`size`,void 0),_([i()],y.prototype,`tagLabel`,void 0),_([i()],y.prototype,`tagVariant`,void 0),_([i()],y.prototype,`walletIcon`,void 0),_([i()],y.prototype,`tabIdx`,void 0),_([i({type:Array})],y.prototype,`namespaces`,void 0),_([i({type:Boolean})],y.prototype,`disabled`,void 0),_([i({type:Boolean})],y.prototype,`showAllWallets`,void 0),_([i({type:Boolean})],y.prototype,`loading`,void 0),_([i({type:String})],y.prototype,`loadingSpinnerColor`,void 0),y=_([o(`wui-list-wallet`)],y);var b=s`
  :host {
    display: block;
  }

  div.container {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    overflow: hidden;
    height: auto;
    display: block;
  }

  div.container[status='hide'] {
    animation: fade-out;
    animation-duration: var(--apkt-duration-dynamic);
    animation-timing-function: ${({easings:e})=>e[`ease-out-power-2`]};
    animation-fill-mode: both;
    animation-delay: 0s;
  }

  div.container[status='show'] {
    animation: fade-in;
    animation-duration: var(--apkt-duration-dynamic);
    animation-timing-function: ${({easings:e})=>e[`ease-out-power-2`]};
    animation-fill-mode: both;
    animation-delay: var(--apkt-duration-dynamic);
  }

  @keyframes fade-in {
    from {
      opacity: 0;
      filter: blur(6px);
    }
    to {
      opacity: 1;
      filter: blur(0px);
    }
  }

  @keyframes fade-out {
    from {
      opacity: 1;
      filter: blur(0px);
    }
    to {
      opacity: 0;
      filter: blur(6px);
    }
  }
`,x=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},S=class extends n{constructor(){super(...arguments),this.resizeObserver=void 0,this.unsubscribe=[],this.status=`hide`,this.view=e.state.view}firstUpdated(){this.status=d.hasFooter()?`show`:`hide`,this.unsubscribe.push(e.subscribeKey(`view`,e=>{this.view=e,this.status=d.hasFooter()?`show`:`hide`,this.status===`hide`&&document.documentElement.style.setProperty(`--apkt-footer-height`,`0px`)})),this.resizeObserver=new ResizeObserver(e=>{for(let t of e)if(t.target===this.getWrapper()){let e=`${t.contentRect.height}px`;document.documentElement.style.setProperty(`--apkt-footer-height`,e)}}),this.resizeObserver.observe(this.getWrapper())}render(){return l`
      <div class="container" status=${this.status}>${this.templatePageContainer()}</div>
    `}templatePageContainer(){return d.hasFooter()?l` ${this.templateFooter()}`:null}templateFooter(){switch(this.view){case`Networks`:return this.templateNetworksFooter();case`Connect`:case`ConnectWallets`:case`OnRampFiatSelect`:case`OnRampTokenSelect`:return l`<w3m-legal-footer></w3m-legal-footer>`;case`OnRampProviders`:return l`<w3m-onramp-providers-footer></w3m-onramp-providers-footer>`;default:return null}}templateNetworksFooter(){return l` <wui-flex
      class="footer-in"
      padding="3"
      flexDirection="column"
      gap="3"
      alignItems="center"
    >
      <wui-text variant="md-regular" color="secondary" align="center">
        Your connected wallet may not support some of the networks available for this dApp
      </wui-text>
      <wui-link @click=${this.onNetworkHelp.bind(this)}>
        <wui-icon size="sm" color="accent-primary" slot="iconLeft" name="helpCircle"></wui-icon>
        What is a network
      </wui-link>
    </wui-flex>`}onNetworkHelp(){t.sendEvent({type:`track`,event:`CLICK_NETWORK_HELP`}),e.push(`WhatIsANetwork`)}getWrapper(){var e;return(e=this.shadowRoot)==null?void 0:e.querySelector(`div.container`)}};S.styles=[b],x([a()],S.prototype,`status`,void 0),x([a()],S.prototype,`view`,void 0),S=x([o(`w3m-footer`)],S);var C=s`
  :host {
    display: block;
    width: inherit;
  }
`,w=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},T=class extends n{constructor(){super(),this.unsubscribe=[],this.viewState=e.state.view,this.history=e.state.history.join(`,`),this.unsubscribe.push(e.subscribeKey(`view`,()=>{this.history=e.state.history.join(`,`),document.documentElement.style.setProperty(`--apkt-duration-dynamic`,`var(--apkt-durations-lg)`)}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e()),document.documentElement.style.setProperty(`--apkt-duration-dynamic`,`0s`)}render(){return l`${this.templatePageContainer()}`}templatePageContainer(){return l`<w3m-router-container
      history=${this.history}
      .setView=${()=>{this.viewState=e.state.view}}
    >
      ${this.viewTemplate(this.viewState)}
    </w3m-router-container>`}viewTemplate(e){switch(e){case`AccountSettings`:return l`<w3m-account-settings-view></w3m-account-settings-view>`;case`Account`:return l`<w3m-account-view></w3m-account-view>`;case`AllWallets`:return l`<w3m-all-wallets-view></w3m-all-wallets-view>`;case`ApproveTransaction`:return l`<w3m-approve-transaction-view></w3m-approve-transaction-view>`;case`BuyInProgress`:return l`<w3m-buy-in-progress-view></w3m-buy-in-progress-view>`;case`ChooseAccountName`:return l`<w3m-choose-account-name-view></w3m-choose-account-name-view>`;case`Connect`:return l`<w3m-connect-view></w3m-connect-view>`;case`Create`:return l`<w3m-connect-view walletGuide="explore"></w3m-connect-view>`;case`ConnectingWalletConnect`:return l`<w3m-connecting-wc-view></w3m-connecting-wc-view>`;case`ConnectingWalletConnectBasic`:return l`<w3m-connecting-wc-basic-view></w3m-connecting-wc-basic-view>`;case`ConnectingExternal`:return l`<w3m-connecting-external-view></w3m-connecting-external-view>`;case`ConnectingSiwe`:return l`<w3m-connecting-siwe-view></w3m-connecting-siwe-view>`;case`ConnectWallets`:return l`<w3m-connect-wallets-view></w3m-connect-wallets-view>`;case`ConnectSocials`:return l`<w3m-connect-socials-view></w3m-connect-socials-view>`;case`ConnectingSocial`:return l`<w3m-connecting-social-view></w3m-connecting-social-view>`;case`DataCapture`:return l`<w3m-data-capture-view></w3m-data-capture-view>`;case`DataCaptureOtpConfirm`:return l`<w3m-data-capture-otp-confirm-view></w3m-data-capture-otp-confirm-view>`;case`Downloads`:return l`<w3m-downloads-view></w3m-downloads-view>`;case`EmailLogin`:return l`<w3m-email-login-view></w3m-email-login-view>`;case`EmailVerifyOtp`:return l`<w3m-email-verify-otp-view></w3m-email-verify-otp-view>`;case`EmailVerifyDevice`:return l`<w3m-email-verify-device-view></w3m-email-verify-device-view>`;case`GetWallet`:return l`<w3m-get-wallet-view></w3m-get-wallet-view>`;case`Networks`:return l`<w3m-networks-view></w3m-networks-view>`;case`SwitchNetwork`:return l`<w3m-network-switch-view></w3m-network-switch-view>`;case`ProfileWallets`:return l`<w3m-profile-wallets-view></w3m-profile-wallets-view>`;case`Transactions`:return l`<w3m-transactions-view></w3m-transactions-view>`;case`OnRampProviders`:return l`<w3m-onramp-providers-view></w3m-onramp-providers-view>`;case`OnRampTokenSelect`:return l`<w3m-onramp-token-select-view></w3m-onramp-token-select-view>`;case`OnRampFiatSelect`:return l`<w3m-onramp-fiat-select-view></w3m-onramp-fiat-select-view>`;case`UpgradeEmailWallet`:return l`<w3m-upgrade-wallet-view></w3m-upgrade-wallet-view>`;case`UpdateEmailWallet`:return l`<w3m-update-email-wallet-view></w3m-update-email-wallet-view>`;case`UpdateEmailPrimaryOtp`:return l`<w3m-update-email-primary-otp-view></w3m-update-email-primary-otp-view>`;case`UpdateEmailSecondaryOtp`:return l`<w3m-update-email-secondary-otp-view></w3m-update-email-secondary-otp-view>`;case`UnsupportedChain`:return l`<w3m-unsupported-chain-view></w3m-unsupported-chain-view>`;case`Swap`:return l`<w3m-swap-view></w3m-swap-view>`;case`SwapSelectToken`:return l`<w3m-swap-select-token-view></w3m-swap-select-token-view>`;case`SwapPreview`:return l`<w3m-swap-preview-view></w3m-swap-preview-view>`;case`WalletSend`:return l`<w3m-wallet-send-view></w3m-wallet-send-view>`;case`WalletSendSelectToken`:return l`<w3m-wallet-send-select-token-view></w3m-wallet-send-select-token-view>`;case`WalletSendPreview`:return l`<w3m-wallet-send-preview-view></w3m-wallet-send-preview-view>`;case`WalletSendConfirmed`:return l`<w3m-send-confirmed-view></w3m-send-confirmed-view>`;case`WhatIsABuy`:return l`<w3m-what-is-a-buy-view></w3m-what-is-a-buy-view>`;case`WalletReceive`:return l`<w3m-wallet-receive-view></w3m-wallet-receive-view>`;case`WalletCompatibleNetworks`:return l`<w3m-wallet-compatible-networks-view></w3m-wallet-compatible-networks-view>`;case`WhatIsAWallet`:return l`<w3m-what-is-a-wallet-view></w3m-what-is-a-wallet-view>`;case`ConnectingMultiChain`:return l`<w3m-connecting-multi-chain-view></w3m-connecting-multi-chain-view>`;case`WhatIsANetwork`:return l`<w3m-what-is-a-network-view></w3m-what-is-a-network-view>`;case`ConnectingFarcaster`:return l`<w3m-connecting-farcaster-view></w3m-connecting-farcaster-view>`;case`SwitchActiveChain`:return l`<w3m-switch-active-chain-view></w3m-switch-active-chain-view>`;case`RegisterAccountName`:return l`<w3m-register-account-name-view></w3m-register-account-name-view>`;case`RegisterAccountNameSuccess`:return l`<w3m-register-account-name-success-view></w3m-register-account-name-success-view>`;case`SmartSessionCreated`:return l`<w3m-smart-session-created-view></w3m-smart-session-created-view>`;case`SmartSessionList`:return l`<w3m-smart-session-list-view></w3m-smart-session-list-view>`;case`SIWXSignMessage`:return l`<w3m-siwx-sign-message-view></w3m-siwx-sign-message-view>`;case`Pay`:return l`<w3m-pay-view></w3m-pay-view>`;case`PayLoading`:return l`<w3m-pay-loading-view></w3m-pay-loading-view>`;case`FundWallet`:return l`<w3m-fund-wallet-view></w3m-fund-wallet-view>`;case`PayWithExchange`:return l`<w3m-deposit-from-exchange-view></w3m-deposit-from-exchange-view>`;case`PayWithExchangeSelectAsset`:return l`<w3m-deposit-from-exchange-select-asset-view></w3m-deposit-from-exchange-select-asset-view>`;case`UsageExceeded`:return l`<w3m-usage-exceeded-view></w3m-usage-exceeded-view>`;case`SmartAccountSettings`:return l`<w3m-smart-account-settings-view></w3m-smart-account-settings-view>`;default:return l`<w3m-connect-view></w3m-connect-view>`}}};T.styles=[C],w([a()],T.prototype,`viewState`,void 0),w([a()],T.prototype,`history`,void 0),T=w([o(`w3m-router`)],T);export{S as n,T as t};
//# sourceMappingURL=_@reown_wui-tag-Du1v5hki.js.map