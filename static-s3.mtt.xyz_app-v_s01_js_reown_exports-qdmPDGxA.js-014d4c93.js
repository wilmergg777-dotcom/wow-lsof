import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{n as t,r as n,t as r}from"./_@reown_CaipNetworkUtil-BPUCJ1ol.js";import{t as i}from"./_@reown_SIWXUtil-Bd_BaYIl.js";import"./_@reown_w3m-activity-list-6HX-APCH.js";import{A as a,F as o,I as s,L as c,M as l,P as u,Q as d,R as f,S as p,_ as m,b as ee,c as h,et as te,g,h as ne,it as _,j as re,k as ie,m as v,n as y,p as ae,t as b,u as oe,y as x}from"./_@reown_ApiController-DC8zQm8u.js";import{t as se}from"./_@reown_NavigationUtil-CLCRNDHF.js";import{n as ce,t as le}from"./_@reown_ErrorUtil-T3Cf0J8i.js";import{S,_ as C,c as w,g as T,h as E,o as D,p as O,s as k,t as ue,u as A,x as j}from"./_@reown_wui-text-CKmloy2v.js";import{t as M}from"./_lit_if-defined-BHWYjbUG.js";import{t as de}from"./_@reown_AlertController-CA2-QP99.js";import"./_@reown_w3m-tooltip-BwYWk8xY.js";import{t as fe}from"./_@reown_w3m-legal-checkbox-Y4N5URN9.js";import{t as N}from"./_@reown_ExchangeController-0palIdL8.js";import{t as pe}from"./_@reown_w3m-tooltip-trigger-DnMjciBU.js";import"./_@reown_wui-loading-spinner-C8NXHdT5.js";import"./_@reown_wui-button-BRz5rpY3.js";import"./_@reown_wui-icon-BqpRLnzo.js";import"./_@reown_wui-icon-link-BK_Z5eEU.js";import"./_@reown_wui-image-CN3GxK6C.js";import"./_@reown_wui-list-item-MDcZnSOv.js";import"./_@reown_wui-loading-spinner-BLYywBO9.js";import{t as me}from"./_@reown_wui-wallet-image-_0flMDrL.js";import"./_@reown_wui-separator-BkIpNKSa.js";import"./_@reown_wui-icon-box-BCi5bYPB.js";import"./_@reown_wui-wallet-image-CcCNSSaR.js";import"./_@reown_wui-loading-thumbnail-BxD_q40Q.js";import{n as he,t as ge}from"./_@reown_wui-tag-Du1v5hki.js";import{t as _e}from"./_@reown_HelpersUtil-CvSaSX_Q.js";import{t as ve}from"./_@reown_ConstantsUtil-BXgst9RB.js";import{t as ye}from"./_@reown_ConstantsUtil-CbqwLNEG.js";import"./_@reown_wui-icon-box-DKc1ZPRA.js";import"./_@reown_wui-link-BsfvxObf.js";import"./_@reown_wui-qr-code-ZpnlL0Vt.js";import"./_@reown_wui-shimmer-BB6NQQjj.js";import"./_@reown_wui-shimmer-DvFlLvW_.js";import"./_@reown_w3m-onramp-providers-footer-Cu-w9w37.js";import{n as be,t as xe}from"./_lit_ref-D0hRxIZ6.js";import"./_@reown_wui-input-text-CN5Vt1HA.js";import"./_@reown_wui-email-input-6PEN3_6P.js";import"./_@reown_wui-avatar-CGvpPbN8.js";import"./_@reown_wui-list-token-B1HoWGa5.js";import{t as Se}from"./_@reown_wui-list-social-DsCW9yBG.js";import"./_@reown_wui-visual-CEwqQUdO.js";import"./_@reown_wui-input-text-BbTgPs0z.js";var Ce=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},we=class extends C{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=v.state.connectors,this.count=b.state.count,this.filteredCount=b.state.filteredWallets.length,this.isFetchingRecommendedWallets=b.state.isFetchingRecommendedWallets,this.unsubscribe.push(v.subscribeKey(`connectors`,e=>this.connectors=e),b.subscribeKey(`count`,e=>this.count=e),b.subscribeKey(`filteredWallets`,e=>this.filteredCount=e.length),b.subscribeKey(`isFetchingRecommendedWallets`,e=>this.isFetchingRecommendedWallets=e))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){let e=this.connectors.find(e=>e.id===`walletConnect`),{allWallets:t}=u.state;if(!e||t===`HIDE`||t===`ONLY_MOBILE`&&!s.isMobile())return null;let n=b.state.featured.length,r=this.count+n,i=r<10?r:Math.floor(r/10)*10,a=this.filteredCount>0?this.filteredCount:i,o=`${a}`;this.filteredCount>0?o=`${this.filteredCount}`:a<r&&(o=`${a}+`);let c=h.hasAnyConnection(_.CONNECTOR_ID.WALLET_CONNECT);return j`
      <wui-list-wallet
        name="Search Wallet"
        walletIcon="search"
        showAllWallets
        @click=${this.onAllWallets.bind(this)}
        tagLabel=${o}
        tagVariant="info"
        data-testid="all-wallets"
        tabIdx=${M(this.tabIdx)}
        .loading=${this.isFetchingRecommendedWallets}
        ?disabled=${c}
        size="sm"
      ></wui-list-wallet>
    `}onAllWallets(){var e;x.sendEvent({type:`track`,event:`CLICK_ALL_WALLETS`}),g.push(`AllWallets`,{redirectView:(e=g.state.data)==null?void 0:e.redirectView})}};Ce([T()],we.prototype,`tabIdx`,void 0),Ce([E()],we.prototype,`connectors`,void 0),Ce([E()],we.prototype,`count`,void 0),Ce([E()],we.prototype,`filteredCount`,void 0),Ce([E()],we.prototype,`isFetchingRecommendedWallets`,void 0),we=Ce([D(`w3m-all-wallets-widget`)],we);var Te=[n.ConnectorExplorerIds[_.CONNECTOR_ID.COINBASE],n.ConnectorExplorerIds[_.CONNECTOR_ID.COINBASE_SDK],n.ConnectorExplorerIds[_.CONNECTOR_ID.BASE_ACCOUNT],n.ConnectorExplorerIds[ve.SOLFLARE_CONNECTOR_NAME],n.ConnectorExplorerIds[ve.PHANTOM_CONNECTOR_NAME],n.ConnectorExplorerIds[ve.BINANCE_CONNECTOR_NAME]],P={filterOutDuplicatesByRDNS(e){let t=u.state.enableEIP6963?v.state.connectors:[],n=c.getRecentWallets(),r=t.map(e=>{var t;return(t=e.info)==null?void 0:t.rdns}).filter(Boolean),i=n.map(e=>e.rdns).filter(Boolean),a=r.concat(i);if(a.includes(`io.metamask.mobile`)&&s.isMobile()){let e=a.indexOf(`io.metamask.mobile`);a[e]=`io.metamask`}return e.filter(e=>!(e!=null&&e.rdns&&a.includes(String(e.rdns))||!(e!=null&&e.rdns)&&t.some(t=>t.name===e.name)))},filterOutDuplicatesByIds(e){let t=v.state.connectors.filter(e=>e.type===`ANNOUNCED`||e.type===`INJECTED`||e.type===`MULTI_CHAIN`),n=c.getRecentWallets(),r=t.map(e=>{var t;return e.explorerId||((t=e.explorerWallet)==null?void 0:t.id)||e.id}),i=n.map(e=>e.id),a=r.concat(i);return e.filter(e=>!a.includes(e==null?void 0:e.id))},filterOutDuplicateWallets(e){let t=this.filterOutDuplicatesByRDNS(e);return this.filterOutDuplicatesByIds(t)},markWalletsAsInstalled(e){let{connectors:t}=v.state,{featuredWalletIds:n}=u.state,r=t.filter(e=>e.type===`ANNOUNCED`).reduce((e,t)=>{var n;return(n=t.info)!=null&&n.rdns&&(e[t.info.rdns]=!0),e},{});return e.map(e=>({...e,installed:!!e.rdns&&!!r[e.rdns??``]})).sort((e,t)=>{let r=Number(t.installed)-Number(e.installed);if(r!==0)return r;if(n!=null&&n.length){let r=n.indexOf(e.id),i=n.indexOf(t.id);if(r!==-1&&i!==-1)return r-i;if(r!==-1)return-1;if(i!==-1)return 1}return 0})},getConnectOrderMethod(e,t){var n;let r=(e==null?void 0:e.connectMethodsOrder)||((n=u.state.features)==null?void 0:n.connectMethodsOrder),i=t||v.state.connectors;if(r)return r;let{injected:a,announced:o}=Ee.getConnectorsByType(i,b.state.recommended,b.state.featured),s=a.filter(Ee.showConnector),c=o.filter(Ee.showConnector);return s.length||c.length?[`wallet`,`email`,`social`]:ye.DEFAULT_CONNECT_METHOD_ORDER},isExcluded(e){let n=!!e.rdns&&b.state.excludedWallets.some(t=>t.rdns===e.rdns),r=!!e.name&&b.state.excludedWallets.some(n=>t.isLowerCaseMatch(n.name,e.name));return n||r},markWalletsWithDisplayIndex(e){return e.map((e,t)=>({...e,display_index:t}))},filterWalletsByWcSupport(e){return h.state.wcBasic?e.filter(e=>e.supports_wc):s.isMobile()?e.filter(e=>e.supports_wc||Te.includes(e.id)):e}},Ee={getConnectorsByType(e,t,n){let{customWallets:r}=u.state,i=c.getRecentWallets(),a=P.filterOutDuplicateWallets(t),o=P.filterOutDuplicateWallets(n),s=e.filter(e=>e.type===`MULTI_CHAIN`),l=e.filter(e=>e.type===`ANNOUNCED`),d=e.filter(e=>e.type===`INJECTED`);return{custom:r,recent:i,external:e.filter(e=>e.type===`EXTERNAL`),multiChain:s,announced:l,injected:d,recommended:a,featured:o}},showConnector(e){var n;let r=(n=e.info)==null?void 0:n.rdns,i=!!r&&b.state.excludedWallets.some(e=>!!e.rdns&&e.rdns===r),a=!!e.name&&b.state.excludedWallets.some(n=>t.isLowerCaseMatch(n.name,e.name));return!(e.type===`INJECTED`&&(e.name===`Browser Wallet`&&(!s.isMobile()||s.isMobile()&&!r&&!h.checkInstalled())||i||a)||(e.type===`ANNOUNCED`||e.type===`EXTERNAL`)&&(i||a))},getIsConnectedWithWC(){return Array.from(y.state.chains.values()).some(e=>v.getConnectorId(e.namespace)===_.CONNECTOR_ID.WALLET_CONNECT)},getConnectorTypeOrder({recommended:e,featured:t,custom:n,recent:r,announced:i,injected:a,multiChain:o,external:s,overriddenConnectors:c=(()=>{var e;return(e=u.state.features)==null?void 0:e.connectorTypeOrder})()??[]}){let l=[{type:`walletConnect`,isEnabled:!0},{type:`recent`,isEnabled:r.length>0},{type:`injected`,isEnabled:[...a,...i,...o].length>0},{type:`featured`,isEnabled:t.length>0},{type:`custom`,isEnabled:n&&n.length>0},{type:`external`,isEnabled:s.length>0},{type:`recommended`,isEnabled:e.length>0}].filter(e=>e.isEnabled),d=new Set(l.map(e=>e.type)),f=c.filter(e=>d.has(e)).map(e=>({type:e,isEnabled:!0})),p=l.filter(({type:e})=>!f.some(({type:t})=>t===e));return Array.from(new Set([...f,...p].map(({type:e})=>e)))},sortConnectorsByExplorerWallet(e){return[...e].sort((e,t)=>e.explorerWallet&&t.explorerWallet?(e.explorerWallet.order??0)-(t.explorerWallet.order??0):e.explorerWallet?-1:+!!t.explorerWallet)},getAuthName({email:e,socialUsername:t,socialProvider:n}){return t?n&&n===`discord`&&t.endsWith(`0`)?t.slice(0,-1):t:e.length>30?`${e.slice(0,-3)}...`:e},async fetchProviderData(e){try{var t,n;if(e.name===`Browser Wallet`&&!s.isMobile()||e.id===_.CONNECTOR_ID.AUTH)return{accounts:[],chainId:void 0};let[r,i]=await Promise.all([(t=e.provider)==null?void 0:t.request({method:`eth_accounts`}),(n=e.provider)==null?void 0:n.request({method:`eth_chainId`}).then(e=>Number(e))]);return{accounts:r,chainId:i}}catch{return{accounts:[],chainId:void 0}}},getFilteredCustomWallets(e){let t=c.getRecentWallets(),n=v.state.connectors.map(e=>{var t;return(t=e.info)==null?void 0:t.rdns}).filter(Boolean),r=t.map(e=>e.rdns).filter(Boolean),i=n.concat(r);if(i.includes(`io.metamask.mobile`)&&s.isMobile()){let e=i.indexOf(`io.metamask.mobile`);i[e]=`io.metamask`}return e.filter(e=>!i.includes(String(e==null?void 0:e.rdns)))},hasWalletConnector(e){return v.state.connectors.some(t=>t.id===e.id||t.name===e.name)},isWalletCompatibleWithCurrentChain(e){let t=y.state.activeChain;return t&&e.chains?e.chains.some(e=>{let n=e.split(`:`)[0];return t===n}):!0},getFilteredRecentWallets(){return c.getRecentWallets().filter(e=>!P.isExcluded(e)).filter(e=>!this.hasWalletConnector(e)).filter(e=>this.isWalletCompatibleWithCurrentChain(e))},getCappedRecommendedWallets(e){let{connectors:t}=v.state,{customWallets:n,featuredWalletIds:r}=u.state,i=t.find(e=>e.id===`walletConnect`),a=t.filter(e=>e.type===`INJECTED`||e.type===`ANNOUNCED`||e.type===`MULTI_CHAIN`);if(!i&&!a.length&&!(n!=null&&n.length))return[];let s=o.isEmailEnabled(),c=o.isSocialsEnabled(),l=a.filter(e=>e.name!==`Browser Wallet`&&e.name!==`WalletConnect`),d=(r==null?void 0:r.length)||0,f=(n==null?void 0:n.length)||0,p=l.length||0,m=+!!s,ee=+!!c,h=d+f+p+m+ee,te=Math.max(0,4-h);return te<=0?[]:P.filterOutDuplicateWallets(e).slice(0,te)}},De=O`
  :host {
    margin-top: ${({spacing:e})=>e[1]};
  }
  wui-separator {
    margin: ${({spacing:e})=>e[3]} calc(${({spacing:e})=>e[3]} * -1)
      ${({spacing:e})=>e[2]} calc(${({spacing:e})=>e[3]} * -1);
    width: calc(100% + ${({spacing:e})=>e[3]} * 2);
  }
`,Oe=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},ke=class extends C{constructor(){super(),this.unsubscribe=[],this.connectors=v.state.connectors,this.recommended=b.state.recommended,this.featured=b.state.featured,this.explorerWallets=b.state.explorerWallets,this.connections=h.state.connections,this.connectorImages=re.state.connectorImages,this.loadingTelegram=!1,this.unsubscribe.push(v.subscribeKey(`connectors`,e=>this.connectors=e),h.subscribeKey(`connections`,e=>this.connections=e),re.subscribeKey(`connectorImages`,e=>this.connectorImages=e),b.subscribeKey(`recommended`,e=>this.recommended=e),b.subscribeKey(`featured`,e=>this.featured=e),b.subscribeKey(`explorerFilteredWallets`,e=>{this.explorerWallets=e!=null&&e.length?e:b.state.explorerWallets}),b.subscribeKey(`explorerWallets`,e=>{var t;(t=this.explorerWallets)!=null&&t.length||(this.explorerWallets=e)})),s.isTelegram()&&s.isIos()&&(this.loadingTelegram=!h.state.wcUri,this.unsubscribe.push(h.subscribeKey(`wcUri`,e=>this.loadingTelegram=!e)))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return j`
      <wui-flex flexDirection="column" gap="2"> ${this.connectorListTemplate()} </wui-flex>
    `}processConnectorsByType(e,t=!0){let n=Ee.sortConnectorsByExplorerWallet([...e]);return t?n.filter(Ee.showConnector):n}connectorListTemplate(){let e=Ee.getConnectorsByType(this.connectors,this.recommended,this.featured),t=this.processConnectorsByType(e.announced.filter(e=>e.id!==`walletConnect`)),n=this.processConnectorsByType(e.injected),r=this.processConnectorsByType(e.multiChain.filter(e=>e.name!==`WalletConnect`),!1),i=e.custom,a=e.recent,o=this.processConnectorsByType(e.external.filter(e=>e.id!==_.CONNECTOR_ID.COINBASE_SDK&&e.id!==_.CONNECTOR_ID.BASE_ACCOUNT)),c=e.recommended,l=e.featured,u=Ee.getConnectorTypeOrder({custom:i,recent:a,announced:t,injected:n,multiChain:r,recommended:c,featured:l,external:o}),d=this.connectors.find(e=>e.id===`walletConnect`),f=s.isMobile(),p=[];for(let e of u)switch(e){case`walletConnect`:!f&&d&&p.push({kind:`connector`,subtype:`walletConnect`,connector:d});break;case`recent`:Ee.getFilteredRecentWallets().forEach(e=>p.push({kind:`wallet`,subtype:`recent`,wallet:e}));break;case`injected`:r.forEach(e=>p.push({kind:`connector`,subtype:`multiChain`,connector:e})),t.forEach(e=>p.push({kind:`connector`,subtype:`announced`,connector:e})),n.forEach(e=>p.push({kind:`connector`,subtype:`injected`,connector:e}));break;case`featured`:l.forEach(e=>p.push({kind:`wallet`,subtype:`featured`,wallet:e}));break;case`custom`:Ee.getFilteredCustomWallets(i??[]).forEach(e=>p.push({kind:`wallet`,subtype:`custom`,wallet:e}));break;case`external`:o.forEach(e=>p.push({kind:`connector`,subtype:`external`,connector:e}));break;case`recommended`:Ee.getCappedRecommendedWallets(c).forEach(e=>p.push({kind:`wallet`,subtype:`recommended`,wallet:e}));break;default:}return p.map((e,t)=>e.kind===`connector`?this.renderConnector(e,t):this.renderWallet(e,t))}getConnectorNamespaces(e){if(e.subtype===`walletConnect`)return[];if(e.subtype===`multiChain`){var t;return((t=e.connector.connectors)==null?void 0:t.map(e=>e.chain))||[]}return[e.connector.chain]}renderConnector(e,n){var r,i;let o=e.connector,s=a.getConnectorImage(o)||this.connectorImages[(o==null?void 0:o.imageId)??``],c=(this.connections.get(o.chain)??[]).some(e=>t.isLowerCaseMatch(e.connectorId,o.id)),l,u;e.subtype===`walletConnect`?(l=`qr code`,u=`accent`):e.subtype===`injected`||e.subtype===`announced`?(l=c?`connected`:`installed`,u=c?`info`:`success`):(l=void 0,u=void 0);let d=h.hasAnyConnection(_.CONNECTOR_ID.WALLET_CONNECT),f=e.subtype===`walletConnect`||e.subtype===`external`?d:!1;return j`
      <w3m-list-wallet
        displayIndex=${n}
        imageSrc=${M(s)}
        .installed=${!0}
        name=${o.name??`Unknown`}
        .tagVariant=${u}
        tagLabel=${M(l)}
        data-testid=${`wallet-selector-${o.id.toLowerCase()}`}
        size="sm"
        @click=${()=>this.onClickConnector(e)}
        tabIdx=${M(this.tabIdx)}
        ?disabled=${f}
        rdnsId=${M(((r=o.explorerWallet)==null?void 0:r.rdns)||void 0)}
        walletRank=${M((i=o.explorerWallet)==null?void 0:i.order)}
        .namespaces=${this.getConnectorNamespaces(e)}
      >
      </w3m-list-wallet>
    `}onClickConnector(e){var t;let n=(t=g.state.data)==null?void 0:t.redirectView;if(e.subtype===`walletConnect`){v.setActiveConnector(e.connector),s.isMobile()?g.push(`AllWallets`):g.push(`ConnectingWalletConnect`,{redirectView:n});return}if(e.subtype===`multiChain`){v.setActiveConnector(e.connector),g.push(`ConnectingMultiChain`,{redirectView:n});return}if(e.subtype===`injected`){v.setActiveConnector(e.connector),g.push(`ConnectingExternal`,{connector:e.connector,redirectView:n,wallet:e.connector.explorerWallet});return}if(e.subtype===`announced`){if(e.connector.id===`walletConnect`){s.isMobile()?g.push(`AllWallets`):g.push(`ConnectingWalletConnect`,{redirectView:n});return}g.push(`ConnectingExternal`,{connector:e.connector,redirectView:n,wallet:e.connector.explorerWallet});return}g.push(`ConnectingExternal`,{connector:e.connector,redirectView:n})}renderWallet(e,t){let n=e.wallet,r=a.getWalletImage(n),i=h.hasAnyConnection(_.CONNECTOR_ID.WALLET_CONNECT),o=this.loadingTelegram,s=e.subtype===`recent`?`recent`:void 0,c=e.subtype===`recent`?`info`:void 0;return j`
      <w3m-list-wallet
        displayIndex=${t}
        imageSrc=${M(r)}
        name=${n.name??`Unknown`}
        @click=${()=>this.onClickWallet(e)}
        size="sm"
        data-testid=${`wallet-selector-${n.id}`}
        tabIdx=${M(this.tabIdx)}
        ?loading=${o}
        ?disabled=${i}
        rdnsId=${M(n.rdns||void 0)}
        walletRank=${M(n.order)}
        tagLabel=${M(s)}
        .tagVariant=${c}
      >
      </w3m-list-wallet>
    `}onClickWallet(e){var t;let n=(t=g.state.data)==null?void 0:t.redirectView;if(e.subtype===`featured`){v.selectWalletConnector(e.wallet);return}if(e.subtype===`recent`){if(this.loadingTelegram)return;v.selectWalletConnector(e.wallet);return}if(e.subtype===`custom`){if(this.loadingTelegram)return;g.push(`ConnectingWalletConnect`,{wallet:e.wallet,redirectView:n});return}if(this.loadingTelegram)return;let r=v.getConnector({id:e.wallet.id,rdns:e.wallet.rdns});r?g.push(`ConnectingExternal`,{connector:r,redirectView:n}):g.push(`ConnectingWalletConnect`,{wallet:e.wallet,redirectView:n})}};ke.styles=De,Oe([T({type:Number})],ke.prototype,`tabIdx`,void 0),Oe([E()],ke.prototype,`connectors`,void 0),Oe([E()],ke.prototype,`recommended`,void 0),Oe([E()],ke.prototype,`featured`,void 0),Oe([E()],ke.prototype,`explorerWallets`,void 0),Oe([E()],ke.prototype,`connections`,void 0),Oe([E()],ke.prototype,`connectorImages`,void 0),Oe([E()],ke.prototype,`loadingTelegram`,void 0),ke=Oe([D(`w3m-connector-list`)],ke);var Ae=O`
  :host {
    flex: 1;
    height: 100%;
  }

  button {
    width: 100%;
    height: 100%;
    display: inline-flex;
    align-items: center;
    padding: ${({spacing:e})=>e[1]} ${({spacing:e})=>e[2]};
    column-gap: ${({spacing:e})=>e[1]};
    color: ${({tokens:e})=>e.theme.textSecondary};
    border-radius: ${({borderRadius:e})=>e[20]};
    background-color: transparent;
    transition: background-color ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color;
  }

  /* -- Hover & Active states ----------------------------------------------------------- */
  button[data-active='true'] {
    color: ${({tokens:e})=>e.theme.textPrimary};
    background-color: ${({tokens:e})=>e.theme.foregroundTertiary};
  }

  button:hover:enabled:not([data-active='true']),
  button:active:enabled:not([data-active='true']) {
    wui-text,
    wui-icon {
      color: ${({tokens:e})=>e.theme.textPrimary};
    }
  }
`,je=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Me={lg:`lg-regular`,md:`md-regular`,sm:`sm-regular`},Ne={lg:`md`,md:`sm`,sm:`sm`},Pe=class extends C{constructor(){super(...arguments),this.icon=`mobile`,this.size=`md`,this.label=``,this.active=!1}render(){return j`
      <button data-active=${this.active}>
        ${this.icon?j`<wui-icon size=${Ne[this.size]} name=${this.icon}></wui-icon>`:``}
        <wui-text variant=${Me[this.size]}> ${this.label} </wui-text>
      </button>
    `}};Pe.styles=[A,w,Ae],je([T()],Pe.prototype,`icon`,void 0),je([T()],Pe.prototype,`size`,void 0),je([T()],Pe.prototype,`label`,void 0),je([T({type:Boolean})],Pe.prototype,`active`,void 0),Pe=je([D(`wui-tab-item`)],Pe);var Fe=O`
  :host {
    display: inline-flex;
    align-items: center;
    background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
    border-radius: ${({borderRadius:e})=>e[32]};
    padding: ${({spacing:e})=>e[`01`]};
    box-sizing: border-box;
  }

  :host([data-size='sm']) {
    height: 26px;
  }

  :host([data-size='md']) {
    height: 36px;
  }
`,Ie=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Le=class extends C{constructor(){super(...arguments),this.tabs=[],this.onTabChange=()=>null,this.size=`md`,this.activeTab=0}render(){return this.dataset.size=this.size,this.tabs.map((e,t)=>{var n;let r=t===this.activeTab;return j`
        <wui-tab-item
          @click=${()=>this.onTabClick(t)}
          icon=${e.icon}
          size=${this.size}
          label=${e.label}
          ?active=${r}
          data-active=${r}
          data-testid="tab-${(n=e.label)==null?void 0:n.toLowerCase()}"
        ></wui-tab-item>
      `})}onTabClick(e){this.activeTab=e,this.onTabChange(e)}};Le.styles=[A,w,Fe],Ie([T({type:Array})],Le.prototype,`tabs`,void 0),Ie([T()],Le.prototype,`onTabChange`,void 0),Ie([T()],Le.prototype,`size`,void 0),Ie([E()],Le.prototype,`activeTab`,void 0),Le=Ie([D(`wui-tabs`)],Le);var Re=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},ze=class extends C{constructor(){super(...arguments),this.platformTabs=[],this.unsubscribe=[],this.platforms=[],this.onSelectPlatfrom=void 0}disconnectCallback(){this.unsubscribe.forEach(e=>e())}render(){let e=this.generateTabs();return j`
      <wui-flex justifyContent="center" .padding=${[`0`,`0`,`4`,`0`]}>
        <wui-tabs .tabs=${e} .onTabChange=${this.onTabChange.bind(this)}></wui-tabs>
      </wui-flex>
    `}generateTabs(){let e=this.platforms.map(e=>e===`browser`?{label:`Browser`,icon:`extension`,platform:`browser`}:e===`mobile`?{label:`Mobile`,icon:`mobile`,platform:`mobile`}:e===`qrcode`?{label:`Mobile`,icon:`mobile`,platform:`qrcode`}:e===`web`?{label:`Webapp`,icon:`browser`,platform:`web`}:e===`desktop`?{label:`Desktop`,icon:`desktop`,platform:`desktop`}:{label:`Browser`,icon:`extension`,platform:`unsupported`});return this.platformTabs=e.map(({platform:e})=>e),e}onTabChange(e){let t=this.platformTabs[e];if(t){var n;(n=this.onSelectPlatfrom)==null||n.call(this,t)}}};Re([T({type:Array})],ze.prototype,`platforms`,void 0),Re([T()],ze.prototype,`onSelectPlatfrom`,void 0),ze=Re([D(`w3m-connecting-header`)],ze);var Be=O`
  wui-flex {
    width: 100%;
    height: 52px;
    box-sizing: border-box;
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[5]};
    padding-left: ${({spacing:e})=>e[3]};
    padding-right: ${({spacing:e})=>e[3]};
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: ${({spacing:e})=>e[6]};
  }

  wui-text {
    color: ${({tokens:e})=>e.theme.textSecondary};
  }

  wui-icon {
    width: 12px;
    height: 12px;
  }
`,Ve=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},He=class extends C{constructor(){super(...arguments),this.disabled=!1,this.label=``,this.buttonLabel=``}render(){return j`
      <wui-flex justifyContent="space-between" alignItems="center">
        <wui-text variant="lg-regular" color="inherit">${this.label}</wui-text>
        <wui-button variant="accent-secondary" size="sm">
          ${this.buttonLabel}
          <wui-icon name="chevronRight" color="inherit" size="inherit" slot="iconRight"></wui-icon>
        </wui-button>
      </wui-flex>
    `}};He.styles=[A,w,Be],Ve([T({type:Boolean})],He.prototype,`disabled`,void 0),Ve([T()],He.prototype,`label`,void 0),Ve([T()],He.prototype,`buttonLabel`,void 0),He=Ve([D(`wui-cta-button`)],He);var Ue=O`
  :host {
    display: block;
    padding: 0 ${({spacing:e})=>e[5]} ${({spacing:e})=>e[5]};
  }
`,We=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Ge=class extends C{constructor(){super(...arguments),this.wallet=void 0}render(){if(!this.wallet)return this.style.display=`none`,null;let{name:e,app_store:t,play_store:n,chrome_store:r,homepage:i}=this.wallet,a=s.isMobile(),o=s.isIos(),c=s.isAndroid(),l=[t,n,i,r].filter(Boolean).length>1,u=k.getTruncateString({string:e,charsStart:12,charsEnd:0,truncate:`end`});return l&&!a?j`
        <wui-cta-button
          label=${`Don't have ${u}?`}
          buttonLabel="Get"
          @click=${()=>g.push(`Downloads`,{wallet:this.wallet})}
        ></wui-cta-button>
      `:!l&&i?j`
        <wui-cta-button
          label=${`Don't have ${u}?`}
          buttonLabel="Get"
          @click=${this.onHomePage.bind(this)}
        ></wui-cta-button>
      `:t&&o?j`
        <wui-cta-button
          label=${`Don't have ${u}?`}
          buttonLabel="Get"
          @click=${this.onAppStore.bind(this)}
        ></wui-cta-button>
      `:n&&c?j`
        <wui-cta-button
          label=${`Don't have ${u}?`}
          buttonLabel="Get"
          @click=${this.onPlayStore.bind(this)}
        ></wui-cta-button>
      `:(this.style.display=`none`,null)}onAppStore(){var e;(e=this.wallet)!=null&&e.app_store&&s.openHref(this.wallet.app_store,`_blank`)}onPlayStore(){var e;(e=this.wallet)!=null&&e.play_store&&s.openHref(this.wallet.play_store,`_blank`)}onHomePage(){var e;(e=this.wallet)!=null&&e.homepage&&s.openHref(this.wallet.homepage,`_blank`)}};Ge.styles=[Ue],We([T({type:Object})],Ge.prototype,`wallet`,void 0),Ge=We([D(`w3m-mobile-download-links`)],Ge);var Ke=O`
  @keyframes shake {
    0% {
      transform: translateX(0);
    }
    25% {
      transform: translateX(3px);
    }
    50% {
      transform: translateX(-3px);
    }
    75% {
      transform: translateX(3px);
    }
    100% {
      transform: translateX(0);
    }
  }

  wui-flex:first-child:not(:only-child) {
    position: relative;
  }

  wui-wallet-image {
    width: 56px;
    height: 56px;
  }

  wui-loading-thumbnail {
    position: absolute;
  }

  wui-icon-box {
    position: absolute;
    right: calc(${({spacing:e})=>e[1]} * -1);
    bottom: calc(${({spacing:e})=>e[1]} * -1);
    opacity: 0;
    transform: scale(0.5);
    transition-property: opacity, transform;
    transition-duration: ${({durations:e})=>e.lg};
    transition-timing-function: ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: opacity, transform;
  }

  wui-text[align='center'] {
    width: 100%;
    padding: 0px ${({spacing:e})=>e[4]};
  }

  [data-error='true'] wui-icon-box {
    opacity: 1;
    transform: scale(1);
  }

  [data-error='true'] > wui-flex:first-child {
    animation: shake 250ms ${({easings:e})=>e[`ease-out-power-2`]} both;
  }

  [data-retry='false'] wui-link {
    display: none;
  }

  [data-retry='true'] wui-link {
    display: block;
    opacity: 1;
  }

  w3m-mobile-download-links {
    padding: 0px;
    width: 100%;
  }
`,qe=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},F=class extends C{constructor(){var e,t,n,r;if(super(),this.wallet=(e=g.state.data)==null?void 0:e.wallet,this.connector=(t=g.state.data)==null?void 0:t.connector,this.timeout=void 0,this.secondaryBtnIcon=`refresh`,this.onConnect=void 0,this.onRender=void 0,this.onAutoConnect=void 0,this.isWalletConnect=!0,this.unsubscribe=[],this.imageSrc=a.getConnectorImage(this.connector)??a.getWalletImage(this.wallet),this.name=((n=this.wallet)==null?void 0:n.name)??((r=this.connector)==null?void 0:r.name)??`Wallet`,this.isRetrying=!1,this.uri=h.state.wcUri,this.error=h.state.wcError,this.ready=!1,this.showRetry=!1,this.label=void 0,this.secondaryBtnLabel=`Try again`,this.secondaryLabel=`Accept connection request in the wallet`,this.isLoading=!1,this.isMobile=!1,this.onRetry=void 0,this.unsubscribe.push(h.subscribeKey(`wcUri`,e=>{if(this.uri=e,this.isRetrying&&this.onRetry){var t;this.isRetrying=!1,(t=this.onConnect)==null||t.call(this)}}),h.subscribeKey(`wcError`,e=>this.error=e)),(s.isTelegram()||s.isSafari())&&s.isIos()&&h.state.wcUri){var i;(i=this.onConnect)==null||i.call(this)}}firstUpdated(){var e;(e=this.onAutoConnect)==null||e.call(this),this.showRetry=!this.onAutoConnect}disconnectedCallback(){this.unsubscribe.forEach(e=>e()),h.setWcError(!1),clearTimeout(this.timeout)}render(){var e;(e=this.onRender)==null||e.call(this),this.onShowRetry();let t=this.error?`Connection can be declined if a previous request is still active`:this.secondaryLabel,n=``;return this.label?n=this.label:(n=`Continue in ${this.name}`,this.error&&(n=`Connection declined`)),j`
      <wui-flex
        data-error=${M(this.error)}
        data-retry=${this.showRetry}
        flexDirection="column"
        alignItems="center"
        .padding=${[`10`,`5`,`5`,`5`]}
        gap="6"
      >
        <wui-flex gap="2" justifyContent="center" alignItems="center">
          <wui-wallet-image size="lg" imageSrc=${M(this.imageSrc)}></wui-wallet-image>

          ${this.error?null:this.loaderTemplate()}

          <wui-icon-box
            color="error"
            icon="close"
            size="sm"
            border
            borderColor="wui-color-bg-125"
          ></wui-icon-box>
        </wui-flex>

        <wui-flex flexDirection="column" alignItems="center" gap="6"> <wui-flex
          flexDirection="column"
          alignItems="center"
          gap="2"
          .padding=${[`2`,`0`,`0`,`0`]}
        >
          <wui-text align="center" variant="lg-medium" color=${this.error?`error`:`primary`}>
            ${n}
          </wui-text>
          <wui-text align="center" variant="lg-regular" color="secondary">${t}</wui-text>
        </wui-flex>

        ${this.secondaryBtnLabel?j`
                <wui-button
                  variant="neutral-secondary"
                  size="md"
                  ?disabled=${this.isRetrying||this.isLoading}
                  @click=${this.onTryAgain.bind(this)}
                  data-testid="w3m-connecting-widget-secondary-button"
                >
                  <wui-icon
                    color="inherit"
                    slot="iconLeft"
                    name=${this.secondaryBtnIcon}
                  ></wui-icon>
                  ${this.secondaryBtnLabel}
                </wui-button>
              `:null}
      </wui-flex>

      ${this.isWalletConnect?j`
              <wui-flex .padding=${[`0`,`5`,`5`,`5`]} justifyContent="center">
                <wui-link
                  @click=${this.onCopyUri}
                  variant="secondary"
                  icon="copy"
                  data-testid="wui-link-copy"
                >
                  Copy link
                </wui-link>
              </wui-flex>
            `:null}

      <w3m-mobile-download-links .wallet=${this.wallet}></w3m-mobile-download-links></wui-flex>
      </wui-flex>
    `}onShowRetry(){if(this.error&&!this.showRetry){var e;this.showRetry=!0;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`wui-button`);t==null||t.animate([{opacity:0},{opacity:1}],{fill:`forwards`,easing:`ease`})}}onTryAgain(){if(h.setWcError(!1),this.onRetry){var e;this.isRetrying=!0,(e=this.onRetry)==null||e.call(this)}else{var t;(t=this.onConnect)==null||t.call(this)}}loaderTemplate(){let e=ne.state.themeVariables[`--w3m-border-radius-master`],t=e?parseInt(e.replace(`px`,``),10):4;return j`<wui-loading-thumbnail radius=${t*9}></wui-loading-thumbnail>`}onCopyUri(){try{this.uri&&(s.copyToClopboard(this.uri),p.showSuccess(`Link copied`))}catch{p.showError(`Failed to copy`)}}};F.styles=Ke,qe([E()],F.prototype,`isRetrying`,void 0),qe([E()],F.prototype,`uri`,void 0),qe([E()],F.prototype,`error`,void 0),qe([E()],F.prototype,`ready`,void 0),qe([E()],F.prototype,`showRetry`,void 0),qe([E()],F.prototype,`label`,void 0),qe([E()],F.prototype,`secondaryBtnLabel`,void 0),qe([E()],F.prototype,`secondaryLabel`,void 0),qe([E()],F.prototype,`isLoading`,void 0),qe([T({type:Boolean})],F.prototype,`isMobile`,void 0),qe([T()],F.prototype,`onRetry`,void 0);var Je=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Ye=class extends F{constructor(){var e;if(super(),!this.wallet)throw Error(`w3m-connecting-wc-browser: No wallet provided`);this.onConnect=this.onConnectProxy.bind(this),this.onAutoConnect=this.onConnectProxy.bind(this),x.sendEvent({type:`track`,event:`SELECT_WALLET`,properties:{name:this.wallet.name,platform:`browser`,displayIndex:(e=this.wallet)==null?void 0:e.display_index,walletRank:this.wallet.order,view:g.state.view}})}async onConnectProxy(){try{this.error=!1;let{connectors:e}=v.state,t=e.find(e=>{var t,n,r;return e.type===`ANNOUNCED`&&((t=e.info)==null?void 0:t.rdns)===((n=this.wallet)==null?void 0:n.rdns)||e.type===`INJECTED`||e.name===((r=this.wallet)==null?void 0:r.name)});if(t)await h.connectExternal(t,t.chain);else throw Error(`w3m-connecting-wc-browser: No connector found`);m.close()}catch(e){e instanceof l&&e.originalName===d.PROVIDER_RPC_ERROR_NAME.USER_REJECTED_REQUEST?x.sendEvent({type:`track`,event:`USER_REJECTED`,properties:{message:e.message}}):x.sendEvent({type:`track`,event:`CONNECT_ERROR`,properties:{message:(e==null?void 0:e.message)??`Unknown`}}),this.error=!0}}};Ye=Je([D(`w3m-connecting-wc-browser`)],Ye);var Xe=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Ze=class extends F{constructor(){var e;if(super(),!this.wallet)throw Error(`w3m-connecting-wc-desktop: No wallet provided`);this.onConnect=this.onConnectProxy.bind(this),this.onRender=this.onRenderProxy.bind(this),x.sendEvent({type:`track`,event:`SELECT_WALLET`,properties:{name:this.wallet.name,platform:`desktop`,displayIndex:(e=this.wallet)==null?void 0:e.display_index,walletRank:this.wallet.order,view:g.state.view}})}onRenderProxy(){if(!this.ready&&this.uri){var e;this.ready=!0,(e=this.onConnect)==null||e.call(this)}}onConnectProxy(){var e;if((e=this.wallet)!=null&&e.desktop_link&&this.uri)try{this.error=!1;let{desktop_link:e,name:t}=this.wallet,{redirect:n,href:r}=s.formatNativeUrl(e,this.uri);h.setWcLinking({name:t,href:r}),h.setRecentWallet(this.wallet),s.openHref(n,`_blank`)}catch{this.error=!0}}};Ze=Xe([D(`w3m-connecting-wc-desktop`)],Ze);var Qe=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},$e=class extends F{constructor(){var e;if(super(),this.btnLabelTimeout=void 0,this.redirectDeeplink=void 0,this.redirectUniversalLink=void 0,this.target=void 0,this.preferUniversalLinks=u.state.experimental_preferUniversalLinks,this.isLoading=!0,this.onConnect=()=>{var e;if((e=this.wallet)!=null&&e.mobile_link&&this.uri)try{this.error=!1;let{mobile_link:e,link_mode:t,name:n}=this.wallet,{redirect:r,redirectUniversalLink:i,href:a}=s.formatNativeUrl(e,this.uri,t);this.redirectDeeplink=r,this.redirectUniversalLink=i,this.target=s.isIframe()?`_top`:`_self`,h.setWcLinking({name:n,href:a}),h.setRecentWallet(this.wallet),this.preferUniversalLinks&&this.redirectUniversalLink?s.openHref(this.redirectUniversalLink,this.target):s.openHref(this.redirectDeeplink,this.target)}catch(e){x.sendEvent({type:`track`,event:`CONNECT_PROXY_ERROR`,properties:{message:e instanceof Error?e.message:`Error parsing the deeplink`,uri:this.uri,mobile_link:this.wallet.mobile_link,name:this.wallet.name}}),this.error=!0}},!this.wallet)throw Error(`w3m-connecting-wc-mobile: No wallet provided`);this.secondaryBtnLabel=`Open`,this.secondaryLabel=f.CONNECT_LABELS.MOBILE,this.secondaryBtnIcon=`externalLink`,this.onHandleURI(),this.unsubscribe.push(h.subscribeKey(`wcUri`,()=>{this.onHandleURI()})),x.sendEvent({type:`track`,event:`SELECT_WALLET`,properties:{name:this.wallet.name,platform:`mobile`,displayIndex:(e=this.wallet)==null?void 0:e.display_index,walletRank:this.wallet.order,view:g.state.view}})}disconnectedCallback(){super.disconnectedCallback(),clearTimeout(this.btnLabelTimeout)}onHandleURI(){if(this.isLoading=!this.uri,!this.ready&&this.uri){var e;this.ready=!0,(e=this.onConnect)==null||e.call(this)}}onTryAgain(){var e;h.setWcError(!1),(e=this.onConnect)==null||e.call(this)}};Qe([E()],$e.prototype,`redirectDeeplink`,void 0),Qe([E()],$e.prototype,`redirectUniversalLink`,void 0),Qe([E()],$e.prototype,`target`,void 0),Qe([E()],$e.prototype,`preferUniversalLinks`,void 0),Qe([E()],$e.prototype,`isLoading`,void 0),$e=Qe([D(`w3m-connecting-wc-mobile`)],$e);var et=O`
  wui-shimmer {
    width: 100%;
    aspect-ratio: 1 / 1;
    border-radius: ${({borderRadius:e})=>e[4]};
  }

  wui-qr-code {
    opacity: 0;
    animation-duration: ${({durations:e})=>e.xl};
    animation-timing-function: ${({easings:e})=>e[`ease-out-power-2`]};
    animation-name: fade-in;
    animation-fill-mode: forwards;
  }

  @keyframes fade-in {
    from {
      opacity: 0;
    }
    to {
      opacity: 1;
    }
  }
`,tt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},nt=class extends F{constructor(){super(),this.basic=!1}firstUpdated(){if(!this.basic){var e,t,n;x.sendEvent({type:`track`,event:`SELECT_WALLET`,properties:{name:((e=this.wallet)==null?void 0:e.name)??`WalletConnect`,platform:`qrcode`,displayIndex:(t=this.wallet)==null?void 0:t.display_index,walletRank:(n=this.wallet)==null?void 0:n.order,view:g.state.view}})}}disconnectedCallback(){var e;super.disconnectedCallback(),(e=this.unsubscribe)==null||e.forEach(e=>e())}render(){return this.onRenderProxy(),j`
      <wui-flex
        flexDirection="column"
        alignItems="center"
        .padding=${[`0`,`5`,`5`,`5`]}
        gap="5"
      >
        <wui-shimmer width="100%"> ${this.qrCodeTemplate()} </wui-shimmer>
        <wui-text variant="lg-medium" color="primary"> Scan this QR Code with your phone </wui-text>
        ${this.copyTemplate()}
      </wui-flex>
      <w3m-mobile-download-links .wallet=${this.wallet}></w3m-mobile-download-links>
    `}onRenderProxy(){!this.ready&&this.uri&&(this.ready=!0)}qrCodeTemplate(){if(!this.uri||!this.ready)return null;let e=this.wallet?this.wallet.name:void 0;h.setWcLinking(void 0),h.setRecentWallet(this.wallet);let t=ne.state.themeVariables[`--apkt-qr-color`]??ne.state.themeVariables[`--w3m-qr-color`];return j` <wui-qr-code
      theme=${ne.state.themeMode}
      uri=${this.uri}
      imageSrc=${M(a.getWalletImage(this.wallet))}
      color=${M(t)}
      alt=${M(e)}
      data-testid="wui-qr-code"
    ></wui-qr-code>`}copyTemplate(){let e=!this.uri||!this.ready;return j`<wui-button
      .disabled=${e}
      @click=${this.onCopyUri}
      variant="neutral-secondary"
      size="sm"
      data-testid="copy-wc2-uri"
    >
      Copy link
      <wui-icon size="sm" color="inherit" name="copy" slot="iconRight"></wui-icon>
    </wui-button>`}};nt.styles=et,tt([T({type:Boolean})],nt.prototype,`basic`,void 0),nt=tt([D(`w3m-connecting-wc-qrcode`)],nt);var rt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},it=class extends C{constructor(){var e,t,n;if(super(),this.wallet=(e=g.state.data)==null?void 0:e.wallet,!this.wallet)throw Error(`w3m-connecting-wc-unsupported: No wallet provided`);x.sendEvent({type:`track`,event:`SELECT_WALLET`,properties:{name:this.wallet.name,platform:`browser`,displayIndex:(t=this.wallet)==null?void 0:t.display_index,walletRank:(n=this.wallet)==null?void 0:n.order,view:g.state.view}})}render(){return j`
      <wui-flex
        flexDirection="column"
        alignItems="center"
        .padding=${[`10`,`5`,`5`,`5`]}
        gap="5"
      >
        <wui-wallet-image
          size="lg"
          imageSrc=${M(a.getWalletImage(this.wallet))}
        ></wui-wallet-image>

        <wui-text variant="md-regular" color="primary">Not Detected</wui-text>
      </wui-flex>

      <w3m-mobile-download-links .wallet=${this.wallet}></w3m-mobile-download-links>
    `}};it=rt([D(`w3m-connecting-wc-unsupported`)],it);var at=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},ot=class extends F{constructor(){var e,t;if(super(),this.isLoading=!0,!this.wallet)throw Error(`w3m-connecting-wc-web: No wallet provided`);this.onConnect=this.onConnectProxy.bind(this),this.secondaryBtnLabel=`Open`,this.secondaryLabel=f.CONNECT_LABELS.MOBILE,this.secondaryBtnIcon=`externalLink`,this.updateLoadingState(),this.unsubscribe.push(h.subscribeKey(`wcUri`,()=>{this.updateLoadingState()})),x.sendEvent({type:`track`,event:`SELECT_WALLET`,properties:{name:this.wallet.name,platform:`web`,displayIndex:(e=this.wallet)==null?void 0:e.display_index,walletRank:(t=this.wallet)==null?void 0:t.order,view:g.state.view}})}updateLoadingState(){this.isLoading=!this.uri}onConnectProxy(){var e;if((e=this.wallet)!=null&&e.webapp_link&&this.uri)try{this.error=!1;let{webapp_link:e,name:t}=this.wallet,{redirect:n,href:r}=s.formatUniversalUrl(e,this.uri);h.setWcLinking({name:t,href:r}),h.setRecentWallet(this.wallet),s.openHref(n,`_blank`)}catch{this.error=!0}}};at([E()],ot.prototype,`isLoading`,void 0),ot=at([D(`w3m-connecting-wc-web`)],ot);var st=O`
  :host([data-mobile-fullscreen='true']) {
    height: 100%;
    display: flex;
    flex-direction: column;
  }

  :host([data-mobile-fullscreen='true']) wui-ux-by-reown {
    margin-top: auto;
  }
`,ct=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},lt=class extends C{constructor(){var e;super(),this.wallet=(e=g.state.data)==null?void 0:e.wallet,this.unsubscribe=[],this.platform=void 0,this.platforms=[],this.isSiwxEnabled=!!u.state.siwx,this.remoteFeatures=u.state.remoteFeatures,this.displayBranding=!0,this.basic=!1,this.determinePlatforms(),this.initializeConnection(),this.unsubscribe.push(u.subscribeKey(`remoteFeatures`,e=>this.remoteFeatures=e))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return u.state.enableMobileFullScreen&&this.setAttribute(`data-mobile-fullscreen`,`true`),j`
      ${this.headerTemplate()}
      <div class="platform-container">${this.platformTemplate()}</div>
      ${this.reownBrandingTemplate()}
    `}reownBrandingTemplate(){var e;return!((e=this.remoteFeatures)!=null&&e.reownBranding)||!this.displayBranding?null:j`<wui-ux-by-reown></wui-ux-by-reown>`}async initializeConnection(e=!1){if(!(this.platform===`browser`||u.state.manualWCControl&&!e))try{let{wcPairingExpiry:n,status:r}=h.state,{redirectView:i}=g.state.data??{};if(e||u.state.enableEmbedded||s.isPairingExpired(n)||r===`connecting`){var t;let e=h.getConnections(y.state.activeChain),n=(t=this.remoteFeatures)==null?void 0:t.multiWallet,r=e.length>0;await h.connectWalletConnect({cache:`never`}),this.isSiwxEnabled||(r&&n?(g.replace(`ProfileWallets`),p.showSuccess(`New Wallet Added`)):i?g.replace(i):m.close())}}catch(e){if(e instanceof Error&&e.message.includes(`An error occurred when attempting to switch chain`)&&!u.state.enableNetworkSwitch&&y.state.activeChain){var n;y.setActiveCaipNetwork(r.getUnsupportedNetwork(`${y.state.activeChain}:${(n=y.state.activeCaipNetwork)==null?void 0:n.id}`)),y.showUnsupportedChainUI();return}e instanceof l&&e.originalName===d.PROVIDER_RPC_ERROR_NAME.USER_REJECTED_REQUEST?x.sendEvent({type:`track`,event:`USER_REJECTED`,properties:{message:e.message}}):x.sendEvent({type:`track`,event:`CONNECT_ERROR`,properties:{message:(e==null?void 0:e.message)??`Unknown`}}),h.setWcError(!0),p.showError(e.message??`Connection error`),h.resetWcConnection(),g.goBack()}}determinePlatforms(){if(!this.wallet){this.platforms.push(`qrcode`),this.platform=`qrcode`;return}if(this.platform)return;let{mobile_link:e,desktop_link:t,webapp_link:n,injected:r,rdns:i}=this.wallet,a=r==null?void 0:r.map(({injected_id:e})=>e).filter(Boolean),o=[...i?[i]:a??[]],c=!u.state.isUniversalProvider&&o.length,l=e,d=n,f=h.checkInstalled(o),p=c&&f,m=t&&!s.isMobile();p&&!y.state.noAdapters&&this.platforms.push(`browser`),l&&this.platforms.push(s.isMobile()?`mobile`:`qrcode`),d&&this.platforms.push(`web`),m&&this.platforms.push(`desktop`),!p&&c&&!y.state.noAdapters&&this.platforms.push(`unsupported`),this.platform=this.platforms[0]}platformTemplate(){switch(this.platform){case`browser`:return j`<w3m-connecting-wc-browser></w3m-connecting-wc-browser>`;case`web`:return j`<w3m-connecting-wc-web></w3m-connecting-wc-web>`;case`desktop`:return j`
          <w3m-connecting-wc-desktop .onRetry=${()=>this.initializeConnection(!0)}>
          </w3m-connecting-wc-desktop>
        `;case`mobile`:return j`
          <w3m-connecting-wc-mobile isMobile .onRetry=${()=>this.initializeConnection(!0)}>
          </w3m-connecting-wc-mobile>
        `;case`qrcode`:return j`<w3m-connecting-wc-qrcode ?basic=${this.basic}></w3m-connecting-wc-qrcode>`;default:return j`<w3m-connecting-wc-unsupported></w3m-connecting-wc-unsupported>`}}headerTemplate(){return this.platforms.length>1?j`
      <w3m-connecting-header
        .platforms=${this.platforms}
        .onSelectPlatfrom=${this.onSelectPlatform.bind(this)}
      >
      </w3m-connecting-header>
    `:null}async onSelectPlatform(e){var t;let n=(t=this.shadowRoot)==null?void 0:t.querySelector(`div`);n&&(await n.animate([{opacity:1},{opacity:0}],{duration:200,fill:`forwards`,easing:`ease`}).finished,this.platform=e,n.animate([{opacity:0},{opacity:1}],{duration:200,fill:`forwards`,easing:`ease`}))}};lt.styles=st,ct([E()],lt.prototype,`platform`,void 0),ct([E()],lt.prototype,`platforms`,void 0),ct([E()],lt.prototype,`isSiwxEnabled`,void 0),ct([E()],lt.prototype,`remoteFeatures`,void 0),ct([T({type:Boolean})],lt.prototype,`displayBranding`,void 0),ct([T({type:Boolean})],lt.prototype,`basic`,void 0),lt=ct([D(`w3m-connecting-wc-view`)],lt);var ut=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},dt=class extends C{constructor(){super(),this.unsubscribe=[],this.isMobile=s.isMobile(),this.remoteFeatures=u.state.remoteFeatures,this.unsubscribe.push(u.subscribeKey(`remoteFeatures`,e=>this.remoteFeatures=e))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){if(this.isMobile){let{featured:e,recommended:t}=b.state,{customWallets:n}=u.state,r=c.getRecentWallets(),i=e.length||t.length||(n==null?void 0:n.length)||r.length;return j`<wui-flex flexDirection="column" gap="2" .margin=${[`1`,`3`,`3`,`3`]}>
        ${i?j`<w3m-connector-list></w3m-connector-list>`:null}
        <w3m-all-wallets-widget></w3m-all-wallets-widget>
      </wui-flex>`}return j`<wui-flex flexDirection="column" .padding=${[`0`,`0`,`4`,`0`]}>
        <w3m-connecting-wc-view ?basic=${!0} .displayBranding=${!1}></w3m-connecting-wc-view>
        <wui-flex flexDirection="column" .padding=${[`0`,`3`,`0`,`3`]}>
          <w3m-all-wallets-widget></w3m-all-wallets-widget>
        </wui-flex>
      </wui-flex>
      ${this.reownBrandingTemplate()} `}reownBrandingTemplate(){var e;return(e=this.remoteFeatures)!=null&&e.reownBranding?j` <wui-flex flexDirection="column" .padding=${[`1`,`0`,`1`,`0`]}>
      <wui-ux-by-reown></wui-ux-by-reown>
    </wui-flex>`:null}};ut([E()],dt.prototype,`isMobile`,void 0),ut([E()],dt.prototype,`remoteFeatures`,void 0),dt=ut([D(`w3m-connecting-wc-basic-view`)],dt);var ft=O`
  :host {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  label {
    position: relative;
    display: inline-block;
    user-select: none;
    transition:
      background-color ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-2`]},
      color ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      border ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      box-shadow ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-2`]},
      width ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      height ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      transform ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-2`]},
      opacity ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color, color, border, box-shadow, width, height, transform, opacity;
  }

  input {
    width: 0;
    height: 0;
    opacity: 0;
  }

  span {
    position: absolute;
    cursor: pointer;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: ${({colors:e})=>e.neutrals300};
    border-radius: ${({borderRadius:e})=>e.round};
    border: 1px solid transparent;
    will-change: border;
    transition:
      background-color ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-2`]},
      color ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      border ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      box-shadow ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-2`]},
      width ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      height ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      transform ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-2`]},
      opacity ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color, color, border, box-shadow, width, height, transform, opacity;
  }

  span:before {
    content: '';
    position: absolute;
    background-color: ${({colors:e})=>e.white};
    border-radius: 50%;
  }

  /* -- Sizes --------------------------------------------------------- */
  label[data-size='lg'] {
    width: 48px;
    height: 32px;
  }

  label[data-size='md'] {
    width: 40px;
    height: 28px;
  }

  label[data-size='sm'] {
    width: 32px;
    height: 22px;
  }

  label[data-size='lg'] > span:before {
    height: 24px;
    width: 24px;
    left: 4px;
    top: 3px;
  }

  label[data-size='md'] > span:before {
    height: 20px;
    width: 20px;
    left: 4px;
    top: 3px;
  }

  label[data-size='sm'] > span:before {
    height: 16px;
    width: 16px;
    left: 3px;
    top: 2px;
  }

  /* -- Focus states --------------------------------------------------- */
  input:focus-visible:not(:checked) + span,
  input:focus:not(:checked) + span {
    border: 1px solid ${({tokens:e})=>e.core.iconAccentPrimary};
    background-color: ${({tokens:e})=>e.theme.textTertiary};
    box-shadow: 0px 0px 0px 4px rgba(9, 136, 240, 0.2);
  }

  input:focus-visible:checked + span,
  input:focus:checked + span {
    border: 1px solid ${({tokens:e})=>e.core.iconAccentPrimary};
    box-shadow: 0px 0px 0px 4px rgba(9, 136, 240, 0.2);
  }

  /* -- Checked states --------------------------------------------------- */
  input:checked + span {
    background-color: ${({tokens:e})=>e.core.iconAccentPrimary};
  }

  label[data-size='lg'] > input:checked + span:before {
    transform: translateX(calc(100% - 9px));
  }

  label[data-size='md'] > input:checked + span:before {
    transform: translateX(calc(100% - 9px));
  }

  label[data-size='sm'] > input:checked + span:before {
    transform: translateX(calc(100% - 7px));
  }

  /* -- Hover states ------------------------------------------------------- */
  label:hover > input:not(:checked):not(:disabled) + span {
    background-color: ${({colors:e})=>e.neutrals400};
  }

  label:hover > input:checked:not(:disabled) + span {
    background-color: ${({colors:e})=>e.accent080};
  }

  /* -- Disabled state --------------------------------------------------- */
  label:has(input:disabled) {
    pointer-events: none;
    user-select: none;
  }

  input:not(:checked):disabled + span {
    background-color: ${({colors:e})=>e.neutrals700};
  }

  input:checked:disabled + span {
    background-color: ${({colors:e})=>e.neutrals700};
  }

  input:not(:checked):disabled + span::before {
    background-color: ${({colors:e})=>e.neutrals400};
  }

  input:checked:disabled + span::before {
    background-color: ${({tokens:e})=>e.theme.textTertiary};
  }
`,pt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},mt=class extends C{constructor(){super(...arguments),this.inputElementRef=xe(),this.checked=!1,this.disabled=!1,this.size=`md`}render(){return j`
      <label data-size=${this.size}>
        <input
          ${be(this.inputElementRef)}
          type="checkbox"
          ?checked=${this.checked}
          ?disabled=${this.disabled}
          @change=${this.dispatchChangeEvent.bind(this)}
        />
        <span></span>
      </label>
    `}dispatchChangeEvent(){var e;this.dispatchEvent(new CustomEvent(`switchChange`,{detail:(e=this.inputElementRef.value)==null?void 0:e.checked,bubbles:!0,composed:!0}))}};mt.styles=[A,w,ft],pt([T({type:Boolean})],mt.prototype,`checked`,void 0),pt([T({type:Boolean})],mt.prototype,`disabled`,void 0),pt([T()],mt.prototype,`size`,void 0),mt=pt([D(`wui-toggle`)],mt);var ht=O`
  :host {
    height: auto;
  }

  :host > wui-flex {
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    column-gap: ${({spacing:e})=>e[2]};
    padding: ${({spacing:e})=>e[2]} ${({spacing:e})=>e[3]};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[4]};
    box-shadow: inset 0 0 0 1px ${({tokens:e})=>e.theme.foregroundPrimary};
    transition: background-color ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color;
    cursor: pointer;
  }

  wui-switch {
    pointer-events: none;
  }
`,gt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},_t=class extends C{constructor(){super(...arguments),this.checked=!1}render(){return j`
      <wui-flex>
        <wui-icon size="xl" name="walletConnectBrown"></wui-icon>
        <wui-toggle
          ?checked=${this.checked}
          size="sm"
          @switchChange=${this.handleToggleChange.bind(this)}
        ></wui-toggle>
      </wui-flex>
    `}handleToggleChange(e){e.stopPropagation(),this.checked=e.detail,this.dispatchSwitchEvent()}dispatchSwitchEvent(){this.dispatchEvent(new CustomEvent(`certifiedSwitchChange`,{detail:this.checked,bubbles:!0,composed:!0}))}};_t.styles=[A,w,ht],gt([T({type:Boolean})],_t.prototype,`checked`,void 0),_t=gt([D(`wui-certified-switch`)],_t);var vt=O`
  :host {
    position: relative;
    display: inline-block;
    width: 100%;
  }

  wui-icon {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    right: ${({spacing:e})=>e[3]};
    color: ${({tokens:e})=>e.theme.iconDefault};
    cursor: pointer;
    padding: ${({spacing:e})=>e[2]};
    background-color: transparent;
    border-radius: ${({borderRadius:e})=>e[4]};
    transition: background-color ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
  }

  @media (hover: hover) {
    wui-icon:hover {
      background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
    }
  }
`,yt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},bt=class extends C{constructor(){super(...arguments),this.inputComponentRef=xe(),this.inputValue=``}render(){return j`
      <wui-input-text
        ${be(this.inputComponentRef)}
        placeholder="Search wallet"
        icon="search"
        type="search"
        enterKeyHint="search"
        size="sm"
        @inputChange=${this.onInputChange}
      >
        ${this.inputValue?j`<wui-icon
              @click=${this.clearValue}
              color="inherit"
              size="sm"
              name="close"
            ></wui-icon>`:null}
      </wui-input-text>
    `}onInputChange(e){this.inputValue=e.detail||``}clearValue(){let e=this.inputComponentRef.value,t=e==null?void 0:e.inputElementRef.value;t&&(t.value=``,this.inputValue=``,t.focus(),t.dispatchEvent(new Event(`input`)))}};bt.styles=[A,vt],yt([T()],bt.prototype,`inputValue`,void 0),bt=yt([D(`wui-search-bar`)],bt);var xt=O`
  :host {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    height: 104px;
    width: 104px;
    row-gap: ${({spacing:e})=>e[2]};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[5]};
    position: relative;
  }

  wui-shimmer[data-type='network'] {
    border: none;
    -webkit-clip-path: var(--apkt-path-network);
    clip-path: var(--apkt-path-network);
  }

  svg {
    position: absolute;
    width: 48px;
    height: 54px;
    z-index: 1;
  }

  svg > path {
    stroke: ${({tokens:e})=>e.theme.foregroundSecondary};
    stroke-width: 1px;
  }

  @media (max-width: 350px) {
    :host {
      width: 100%;
    }
  }
`,St=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Ct=class extends C{constructor(){super(...arguments),this.type=`wallet`}render(){return j`
      ${this.shimmerTemplate()}
      <wui-shimmer width="80px" height="20px"></wui-shimmer>
    `}shimmerTemplate(){return this.type===`network`?j` <wui-shimmer data-type=${this.type} width="48px" height="54px"></wui-shimmer>
        ${me}`:j`<wui-shimmer width="56px" height="56px"></wui-shimmer>`}};Ct.styles=[A,w,xt],St([T()],Ct.prototype,`type`,void 0),Ct=St([D(`wui-card-select-loader`)],Ct);var wt=S`
  :host {
    display: grid;
    width: inherit;
    height: inherit;
  }
`,I=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},L=class extends C{render(){return this.style.cssText=`
      grid-template-rows: ${this.gridTemplateRows};
      grid-template-columns: ${this.gridTemplateColumns};
      justify-items: ${this.justifyItems};
      align-items: ${this.alignItems};
      justify-content: ${this.justifyContent};
      align-content: ${this.alignContent};
      column-gap: ${this.columnGap&&`var(--apkt-spacing-${this.columnGap})`};
      row-gap: ${this.rowGap&&`var(--apkt-spacing-${this.rowGap})`};
      gap: ${this.gap&&`var(--apkt-spacing-${this.gap})`};
      padding-top: ${this.padding&&k.getSpacingStyles(this.padding,0)};
      padding-right: ${this.padding&&k.getSpacingStyles(this.padding,1)};
      padding-bottom: ${this.padding&&k.getSpacingStyles(this.padding,2)};
      padding-left: ${this.padding&&k.getSpacingStyles(this.padding,3)};
      margin-top: ${this.margin&&k.getSpacingStyles(this.margin,0)};
      margin-right: ${this.margin&&k.getSpacingStyles(this.margin,1)};
      margin-bottom: ${this.margin&&k.getSpacingStyles(this.margin,2)};
      margin-left: ${this.margin&&k.getSpacingStyles(this.margin,3)};
    `,j`<slot></slot>`}};L.styles=[A,wt],I([T()],L.prototype,`gridTemplateRows`,void 0),I([T()],L.prototype,`gridTemplateColumns`,void 0),I([T()],L.prototype,`justifyItems`,void 0),I([T()],L.prototype,`alignItems`,void 0),I([T()],L.prototype,`justifyContent`,void 0),I([T()],L.prototype,`alignContent`,void 0),I([T()],L.prototype,`columnGap`,void 0),I([T()],L.prototype,`rowGap`,void 0),I([T()],L.prototype,`gap`,void 0),I([T()],L.prototype,`padding`,void 0),I([T()],L.prototype,`margin`,void 0),L=I([D(`wui-grid`)],L);var Tt=O`
  button {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    cursor: pointer;
    width: 104px;
    row-gap: ${({spacing:e})=>e[2]};
    padding: ${({spacing:e})=>e[3]} ${({spacing:e})=>e[0]};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: clamp(0px, ${({borderRadius:e})=>e[4]}, 20px);
    transition:
      color ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-1`]},
      background-color ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-1`]},
      border-radius ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-1`]};
    will-change: background-color, color, border-radius;
    outline: none;
    border: none;
  }

  button > wui-flex > wui-text {
    color: ${({tokens:e})=>e.theme.textPrimary};
    max-width: 86px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    justify-content: center;
  }

  button > wui-flex > wui-text.certified {
    max-width: 66px;
  }

  @media (hover: hover) and (pointer: fine) {
    button:hover:enabled {
      background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
    }
  }

  button:disabled > wui-flex > wui-text {
    color: ${({tokens:e})=>e.core.glass010};
  }

  [data-selected='true'] {
    background-color: ${({colors:e})=>e.accent020};
  }

  @media (hover: hover) and (pointer: fine) {
    [data-selected='true']:hover:enabled {
      background-color: ${({colors:e})=>e.accent010};
    }
  }

  [data-selected='true']:active:enabled {
    background-color: ${({colors:e})=>e.accent010};
  }

  @media (max-width: 350px) {
    button {
      width: 100%;
    }
  }
`,Et=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},R=class extends C{constructor(){super(),this.observer=new IntersectionObserver(()=>void 0),this.visible=!1,this.imageSrc=void 0,this.imageLoading=!1,this.isImpressed=!1,this.explorerId=``,this.walletQuery=``,this.certified=!1,this.displayIndex=0,this.wallet=void 0,this.observer=new IntersectionObserver(e=>{e.forEach(e=>{e.isIntersecting?(this.visible=!0,this.fetchImageSrc(),this.sendImpressionEvent()):this.visible=!1})},{threshold:.01})}firstUpdated(){this.observer.observe(this)}disconnectedCallback(){this.observer.disconnect()}render(){var e,t;let n=((e=this.wallet)==null?void 0:e.badge_type)===`certified`;return j`
      <button>
        ${this.imageTemplate()}
        <wui-flex flexDirection="row" alignItems="center" justifyContent="center" gap="1">
          <wui-text
            variant="md-regular"
            color="inherit"
            class=${M(n?`certified`:void 0)}
            >${(t=this.wallet)==null?void 0:t.name}</wui-text
          >
          ${n?j`<wui-icon size="sm" name="walletConnectBrown"></wui-icon>`:null}
        </wui-flex>
      </button>
    `}imageTemplate(){var e,t;return!this.visible&&!this.imageSrc||this.imageLoading?this.shimmerTemplate():j`
      <wui-wallet-image
        size="lg"
        imageSrc=${M(this.imageSrc)}
        name=${M((e=this.wallet)==null?void 0:e.name)}
        .installed=${((t=this.wallet)==null?void 0:t.installed)??!1}
        badgeSize="sm"
      >
      </wui-wallet-image>
    `}shimmerTemplate(){return j`<wui-shimmer width="56px" height="56px"></wui-shimmer>`}async fetchImageSrc(){this.wallet&&(this.imageSrc=a.getWalletImage(this.wallet),!this.imageSrc&&(this.imageLoading=!0,this.imageSrc=await a.fetchWalletImage(this.wallet.image_id),this.imageLoading=!1))}sendImpressionEvent(){!this.wallet||this.isImpressed||(this.isImpressed=!0,x.sendWalletImpressionEvent({name:this.wallet.name,walletRank:this.wallet.order,explorerId:this.explorerId,view:g.state.view,query:this.walletQuery,certified:this.certified,displayIndex:this.displayIndex}))}};R.styles=Tt,Et([E()],R.prototype,`visible`,void 0),Et([E()],R.prototype,`imageSrc`,void 0),Et([E()],R.prototype,`imageLoading`,void 0),Et([E()],R.prototype,`isImpressed`,void 0),Et([T()],R.prototype,`explorerId`,void 0),Et([T()],R.prototype,`walletQuery`,void 0),Et([T()],R.prototype,`certified`,void 0),Et([T()],R.prototype,`displayIndex`,void 0),Et([T({type:Object})],R.prototype,`wallet`,void 0),R=Et([D(`w3m-all-wallets-list-item`)],R);var Dt=O`
  wui-grid {
    max-height: clamp(360px, 400px, 80vh);
    overflow: scroll;
    scrollbar-width: none;
    grid-auto-rows: min-content;
    grid-template-columns: repeat(auto-fill, 104px);
  }

  :host([data-mobile-fullscreen='true']) wui-grid {
    max-height: none;
  }

  @media (max-width: 350px) {
    wui-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  wui-grid[data-scroll='false'] {
    overflow: hidden;
  }

  wui-grid::-webkit-scrollbar {
    display: none;
  }

  w3m-all-wallets-list-item {
    opacity: 0;
    animation-duration: ${({durations:e})=>e.xl};
    animation-timing-function: ${({easings:e})=>e[`ease-inout-power-2`]};
    animation-name: fade-in;
    animation-fill-mode: forwards;
  }

  @keyframes fade-in {
    from {
      opacity: 0;
    }
    to {
      opacity: 1;
    }
  }

  wui-loading-spinner {
    padding-top: ${({spacing:e})=>e[4]};
    padding-bottom: ${({spacing:e})=>e[4]};
    justify-content: center;
    grid-column: 1 / span 4;
  }
`,Ot=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},kt=`local-paginator`,At=class extends C{constructor(){super(),this.unsubscribe=[],this.paginationObserver=void 0,this.loading=!b.state.wallets.length,this.wallets=b.state.wallets,this.recommended=b.state.recommended,this.featured=b.state.featured,this.filteredWallets=b.state.filteredWallets,this.mobileFullScreen=u.state.enableMobileFullScreen,this.unsubscribe.push(b.subscribeKey(`wallets`,e=>this.wallets=e),b.subscribeKey(`recommended`,e=>this.recommended=e),b.subscribeKey(`featured`,e=>this.featured=e),b.subscribeKey(`filteredWallets`,e=>this.filteredWallets=e))}firstUpdated(){this.initialFetch(),this.createPaginationObserver()}disconnectedCallback(){var e;this.unsubscribe.forEach(e=>e()),(e=this.paginationObserver)==null||e.disconnect()}render(){return this.mobileFullScreen&&this.setAttribute(`data-mobile-fullscreen`,`true`),j`
      <wui-grid
        data-scroll=${!this.loading}
        .padding=${[`0`,`3`,`3`,`3`]}
        gap="2"
        justifyContent="space-between"
      >
        ${this.loading?this.shimmerTemplate(16):this.walletsTemplate()}
        ${this.paginationLoaderTemplate()}
      </wui-grid>
    `}async initialFetch(){var e;this.loading=!0;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`wui-grid`);t&&(await b.fetchWalletsByPage({page:1}),await t.animate([{opacity:1},{opacity:0}],{duration:200,fill:`forwards`,easing:`ease`}).finished,this.loading=!1,t.animate([{opacity:0},{opacity:1}],{duration:200,fill:`forwards`,easing:`ease`}))}shimmerTemplate(e,t){return[...Array(e)].map(()=>j`
        <wui-card-select-loader type="wallet" id=${M(t)}></wui-card-select-loader>
      `)}getWallets(){var e;let t=[...this.featured,...this.recommended];((e=this.filteredWallets)==null?void 0:e.length)>0?t.push(...this.filteredWallets):t.push(...this.wallets);let n=s.uniqueBy(t,`id`),r=P.markWalletsAsInstalled(n),i=P.filterWalletsByWcSupport(r);return P.markWalletsWithDisplayIndex(i)}walletsTemplate(){return this.getWallets().map((e,t)=>j`
        <w3m-all-wallets-list-item
          data-testid="wallet-search-item-${e.id}"
          @click=${()=>this.onConnectWallet(e)}
          .wallet=${e}
          explorerId=${e.id}
          certified=${this.badge===`certified`}
          displayIndex=${t}
        ></w3m-all-wallets-list-item>
      `)}paginationLoaderTemplate(){let{wallets:e,recommended:t,featured:n,count:r,mobileFilteredOutWalletsLength:i}=b.state,a=window.innerWidth<352?3:4,o=e.length+t.length,s=Math.ceil(o/a)*a-o+a;return s-=e.length?n.length%a:0,r===0&&n.length>0?null:r===0||[...n,...e,...t].length<r-(i??0)?this.shimmerTemplate(s,kt):null}createPaginationObserver(){var e;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`#${kt}`);t&&(this.paginationObserver=new IntersectionObserver(([e])=>{if(e!=null&&e.isIntersecting&&!this.loading){let{page:e,count:t,wallets:n}=b.state;n.length<t&&b.fetchWalletsByPage({page:e+1})}}),this.paginationObserver.observe(t))}onConnectWallet(e){v.selectWalletConnector(e)}};At.styles=Dt,Ot([E()],At.prototype,`loading`,void 0),Ot([E()],At.prototype,`wallets`,void 0),Ot([E()],At.prototype,`recommended`,void 0),Ot([E()],At.prototype,`featured`,void 0),Ot([E()],At.prototype,`filteredWallets`,void 0),Ot([E()],At.prototype,`badge`,void 0),Ot([E()],At.prototype,`mobileFullScreen`,void 0),At=Ot([D(`w3m-all-wallets-list`)],At);var jt=S`
  wui-grid,
  wui-loading-spinner,
  wui-flex {
    height: 360px;
  }

  wui-grid {
    overflow: scroll;
    scrollbar-width: none;
    grid-auto-rows: min-content;
    grid-template-columns: repeat(auto-fill, 104px);
  }

  :host([data-mobile-fullscreen='true']) wui-grid {
    max-height: none;
    height: auto;
  }

  wui-grid[data-scroll='false'] {
    overflow: hidden;
  }

  wui-grid::-webkit-scrollbar {
    display: none;
  }

  wui-loading-spinner {
    justify-content: center;
    align-items: center;
  }

  @media (max-width: 350px) {
    wui-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }
`,Mt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Nt=class extends C{constructor(){super(...arguments),this.prevQuery=``,this.prevBadge=void 0,this.loading=!0,this.mobileFullScreen=u.state.enableMobileFullScreen,this.query=``}render(){return this.mobileFullScreen&&this.setAttribute(`data-mobile-fullscreen`,`true`),this.onSearch(),this.loading?j`<wui-loading-spinner color="accent-primary"></wui-loading-spinner>`:this.walletsTemplate()}async onSearch(){(this.query.trim()!==this.prevQuery.trim()||this.badge!==this.prevBadge)&&(this.prevQuery=this.query,this.prevBadge=this.badge,this.loading=!0,await b.searchWallet({search:this.query,badge:this.badge}),this.loading=!1)}walletsTemplate(){let{search:e}=b.state,t=P.markWalletsAsInstalled(e),n=P.filterWalletsByWcSupport(t);return n.length?j`
      <wui-grid
        data-testid="wallet-list"
        .padding=${[`0`,`3`,`3`,`3`]}
        rowGap="4"
        columngap="2"
        justifyContent="space-between"
      >
        ${n.map((e,t)=>j`
            <w3m-all-wallets-list-item
              @click=${()=>this.onConnectWallet(e)}
              .wallet=${e}
              data-testid="wallet-search-item-${e.id}"
              explorerId=${e.id}
              certified=${this.badge===`certified`}
              walletQuery=${this.query}
              displayIndex=${t}
            ></w3m-all-wallets-list-item>
          `)}
      </wui-grid>
    `:j`
        <wui-flex
          data-testid="no-wallet-found"
          justifyContent="center"
          alignItems="center"
          gap="3"
          flexDirection="column"
        >
          <wui-icon-box size="lg" color="default" icon="wallet"></wui-icon-box>
          <wui-text data-testid="no-wallet-found-text" color="secondary" variant="md-medium">
            No Wallet found
          </wui-text>
        </wui-flex>
      `}onConnectWallet(e){v.selectWalletConnector(e)}};Nt.styles=jt,Mt([E()],Nt.prototype,`loading`,void 0),Mt([E()],Nt.prototype,`mobileFullScreen`,void 0),Mt([T()],Nt.prototype,`query`,void 0),Mt([T()],Nt.prototype,`badge`,void 0),Nt=Mt([D(`w3m-all-wallets-search`)],Nt);var Pt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Ft=class extends C{constructor(){super(...arguments),this.search=``,this.badge=void 0,this.onDebouncedSearch=s.debounce(e=>{this.search=e})}render(){let e=this.search.length>=2;return j`
      <wui-flex .padding=${[`1`,`3`,`3`,`3`]} gap="2" alignItems="center">
        <wui-search-bar @inputChange=${this.onInputChange.bind(this)}></wui-search-bar>
        <wui-certified-switch
          ?checked=${this.badge===`certified`}
          @certifiedSwitchChange=${this.onCertifiedSwitchChange.bind(this)}
          data-testid="wui-certified-switch"
        ></wui-certified-switch>
        ${this.qrButtonTemplate()}
      </wui-flex>
      ${e||this.badge?j`<w3m-all-wallets-search
            query=${this.search}
            .badge=${this.badge}
          ></w3m-all-wallets-search>`:j`<w3m-all-wallets-list .badge=${this.badge}></w3m-all-wallets-list>`}
    `}onInputChange(e){this.onDebouncedSearch(e.detail)}onCertifiedSwitchChange(e){e.detail?(this.badge=`certified`,p.showSvg(`Only WalletConnect certified`,{icon:`walletConnectBrown`,iconColor:`accent-100`})):this.badge=void 0}qrButtonTemplate(){return s.isMobile()?j`
        <wui-icon-box
          size="xl"
          iconSize="xl"
          color="accent-primary"
          icon="qrCode"
          border
          borderColor="wui-accent-glass-010"
          @click=${this.onWalletConnectQr.bind(this)}
        ></wui-icon-box>
      `:null}onWalletConnectQr(){g.push(`ConnectingWalletConnect`)}};Pt([E()],Ft.prototype,`search`,void 0),Pt([E()],Ft.prototype,`badge`,void 0),Ft=Pt([D(`w3m-all-wallets-view`)],Ft);var It=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Lt=class extends C{constructor(){var e;super(...arguments),this.wallet=(e=g.state.data)==null?void 0:e.wallet}render(){if(!this.wallet)throw Error(`w3m-downloads-view`);return j`
      <wui-flex gap="2" flexDirection="column" .padding=${[`3`,`3`,`4`,`3`]}>
        ${this.chromeTemplate()} ${this.iosTemplate()} ${this.androidTemplate()}
        ${this.homepageTemplate()}
      </wui-flex>
    `}chromeTemplate(){var e;return(e=this.wallet)!=null&&e.chrome_store?j`<wui-list-item
      variant="icon"
      icon="chromeStore"
      iconVariant="square"
      @click=${this.onChromeStore.bind(this)}
      chevron
    >
      <wui-text variant="md-medium" color="primary">Chrome Extension</wui-text>
    </wui-list-item>`:null}iosTemplate(){var e;return(e=this.wallet)!=null&&e.app_store?j`<wui-list-item
      variant="icon"
      icon="appStore"
      iconVariant="square"
      @click=${this.onAppStore.bind(this)}
      chevron
    >
      <wui-text variant="md-medium" color="primary">iOS App</wui-text>
    </wui-list-item>`:null}androidTemplate(){var e;return(e=this.wallet)!=null&&e.play_store?j`<wui-list-item
      variant="icon"
      icon="playStore"
      iconVariant="square"
      @click=${this.onPlayStore.bind(this)}
      chevron
    >
      <wui-text variant="md-medium" color="primary">Android App</wui-text>
    </wui-list-item>`:null}homepageTemplate(){var e;return(e=this.wallet)!=null&&e.homepage?j`
      <wui-list-item
        variant="icon"
        icon="browser"
        iconVariant="square-blue"
        @click=${this.onHomePage.bind(this)}
        chevron
      >
        <wui-text variant="md-medium" color="primary">Website</wui-text>
      </wui-list-item>
    `:null}openStore(e){e.href&&this.wallet&&(x.sendEvent({type:`track`,event:`GET_WALLET`,properties:{name:this.wallet.name,walletRank:this.wallet.order,explorerId:this.wallet.id,type:e.type}}),s.openHref(e.href,`_blank`))}onChromeStore(){var e;(e=this.wallet)!=null&&e.chrome_store&&this.openStore({href:this.wallet.chrome_store,type:`chrome_store`})}onAppStore(){var e;(e=this.wallet)!=null&&e.app_store&&this.openStore({href:this.wallet.app_store,type:`app_store`})}onPlayStore(){var e;(e=this.wallet)!=null&&e.play_store&&this.openStore({href:this.wallet.play_store,type:`play_store`})}onHomePage(){var e;(e=this.wallet)!=null&&e.homepage&&this.openStore({href:this.wallet.homepage,type:`homepage`})}};Lt=It([D(`w3m-downloads-view`)],Lt);var Rt=O`
  :host {
    display: block;
  }

  button {
    border-radius: ${({borderRadius:e})=>e[20]};
    background: ${({tokens:e})=>e.theme.foregroundPrimary};
    display: flex;
    gap: ${({spacing:e})=>e[1]};
    padding: ${({spacing:e})=>e[1]};
    color: ${({tokens:e})=>e.theme.textSecondary};
    border-radius: ${({borderRadius:e})=>e[16]};
    height: 32px;
    transition: box-shadow ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: box-shadow;
  }

  button wui-flex.avatar-container {
    width: 28px;
    height: 24px;
    position: relative;

    wui-flex.network-image-container {
      position: absolute;
      bottom: 0px;
      right: 0px;
      width: 12px;
      height: 12px;
    }

    wui-flex.network-image-container wui-icon {
      background: ${({tokens:e})=>e.theme.foregroundPrimary};
    }

    wui-avatar {
      width: 24px;
      min-width: 24px;
      height: 24px;
    }

    wui-icon {
      width: 12px;
      height: 12px;
    }
  }

  wui-image,
  wui-icon {
    border-radius: ${({borderRadius:e})=>e[16]};
  }

  wui-text {
    white-space: nowrap;
  }

  button wui-flex.balance-container {
    height: 100%;
    border-radius: ${({borderRadius:e})=>e[16]};
    padding-left: ${({spacing:e})=>e[1]};
    padding-right: ${({spacing:e})=>e[1]};
    background: ${({tokens:e})=>e.theme.foregroundSecondary};
    color: ${({tokens:e})=>e.theme.textPrimary};
    transition: background-color ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color;
  }

  /* -- Hover & Active states ----------------------------------------------------------- */
  button:hover:enabled,
  button:focus-visible:enabled,
  button:active:enabled {
    box-shadow: 0px 0px 8px 0px rgba(0, 0, 0, 0.2);

    wui-flex.balance-container {
      background: ${({tokens:e})=>e.theme.foregroundTertiary};
    }
  }

  /* -- Disabled states --------------------------------------------------- */
  button:disabled wui-text,
  button:disabled wui-flex.avatar-container {
    opacity: 0.3;
  }
`,zt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},z=class extends C{constructor(){super(...arguments),this.networkSrc=void 0,this.avatarSrc=void 0,this.balance=void 0,this.isUnsupportedChain=void 0,this.disabled=!1,this.loading=!1,this.address=``,this.profileName=``,this.charsStart=4,this.charsEnd=6}render(){return j`
      <button
        ?disabled=${this.disabled}
        class=${M(this.balance?void 0:`local-no-balance`)}
        data-error=${M(this.isUnsupportedChain)}
      >
        ${this.imageTemplate()} ${this.addressTemplate()} ${this.balanceTemplate()}
      </button>
    `}imageTemplate(){let e=this.networkSrc?j`<wui-image src=${this.networkSrc}></wui-image>`:j` <wui-icon size="inherit" color="inherit" name="networkPlaceholder"></wui-icon> `;return j`<wui-flex class="avatar-container">
      <wui-avatar
        .imageSrc=${this.avatarSrc}
        alt=${this.address}
        address=${this.address}
      ></wui-avatar>

      <wui-flex class="network-image-container">${e}</wui-flex>
    </wui-flex>`}addressTemplate(){return j`<wui-text variant="md-regular" color="inherit">
      ${this.address?k.getTruncateString({string:this.profileName||this.address,charsStart:this.profileName?18:this.charsStart,charsEnd:this.profileName?0:this.charsEnd,truncate:this.profileName?`end`:`middle`}):null}
    </wui-text>`}balanceTemplate(){if(this.balance){let e=this.loading?j`<wui-loading-spinner size="md" color="inherit"></wui-loading-spinner>`:j`<wui-text variant="md-regular" color="inherit"> ${this.balance}</wui-text>`;return j`<wui-flex alignItems="center" justifyContent="center" class="balance-container"
        >${e}</wui-flex
      >`}return null}};z.styles=[A,w,Rt],zt([T()],z.prototype,`networkSrc`,void 0),zt([T()],z.prototype,`avatarSrc`,void 0),zt([T()],z.prototype,`balance`,void 0),zt([T({type:Boolean})],z.prototype,`isUnsupportedChain`,void 0),zt([T({type:Boolean})],z.prototype,`disabled`,void 0),zt([T({type:Boolean})],z.prototype,`loading`,void 0),zt([T()],z.prototype,`address`,void 0),zt([T()],z.prototype,`profileName`,void 0),zt([T()],z.prototype,`charsStart`,void 0),zt([T()],z.prototype,`charsEnd`,void 0),z=zt([D(`wui-account-button`)],z);var B=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},V=class extends C{constructor(){super(...arguments),this.unsubscribe=[],this.disabled=!1,this.balance=`show`,this.charsStart=4,this.charsEnd=6,this.namespace=void 0,this.isSupported=u.state.allowUnsupportedChain?!0:!y.state.activeChain||y.checkIfSupportedNetwork(y.state.activeChain)}connectedCallback(){super.connectedCallback(),this.setAccountData(y.getAccountData(this.namespace)),this.setNetworkData(y.getNetworkData(this.namespace))}firstUpdated(){let e=this.namespace;e?this.unsubscribe.push(y.subscribeChainProp(`accountState`,e=>{this.setAccountData(e)},e),y.subscribeChainProp(`networkState`,t=>{var n;this.setNetworkData(t),this.isSupported=y.checkIfSupportedNetwork(e,t==null||(n=t.caipNetwork)==null?void 0:n.caipNetworkId)},e)):this.unsubscribe.push(re.subscribeNetworkImages(()=>{this.networkImage=a.getNetworkImage(this.network)}),y.subscribeKey(`activeCaipAddress`,e=>{this.caipAddress=e}),y.subscribeChainProp(`accountState`,e=>{this.setAccountData(e)}),y.subscribeKey(`activeCaipNetwork`,e=>{this.network=e,this.networkImage=a.getNetworkImage(e),this.isSupported=e!=null&&e.chainNamespace?y.checkIfSupportedNetwork(e==null?void 0:e.chainNamespace):!0,this.fetchNetworkImage(e)}))}updated(){this.fetchNetworkImage(this.network)}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){if(!y.state.activeChain)return null;let e=this.balance===`show`,t=typeof this.balanceVal!=`string`,{formattedText:n}=s.parseBalance(this.balanceVal,this.balanceSymbol);return j`
      <wui-account-button
        .disabled=${!!this.disabled}
        .isUnsupportedChain=${!u.state.allowUnsupportedChain&&!this.isSupported}
        address=${M(s.getPlainAddress(this.caipAddress))}
        profileName=${M(this.profileName)}
        networkSrc=${M(this.networkImage)}
        avatarSrc=${M(this.profileImage)}
        balance=${e?n:``}
        @click=${this.onClick.bind(this)}
        data-testid=${`account-button${this.namespace?`-${this.namespace}`:``}`}
        .charsStart=${this.charsStart}
        .charsEnd=${this.charsEnd}
        ?loading=${t}
      >
      </wui-account-button>
    `}onClick(){this.isSupported||u.state.allowUnsupportedChain?m.open({namespace:this.namespace}):m.open({view:`UnsupportedChain`})}async fetchNetworkImage(e){var t;if(e!=null&&(t=e.assets)!=null&&t.imageId){var n;this.networkImage=await a.fetchNetworkImage(e==null||(n=e.assets)==null?void 0:n.imageId)}}setAccountData(e){e&&(this.caipAddress=e.caipAddress,this.balanceVal=e.balance,this.balanceSymbol=e.balanceSymbol,this.profileName=e.profileName,this.profileImage=e.profileImage)}setNetworkData(e){e&&(this.network=e.caipNetwork,this.networkImage=a.getNetworkImage(e.caipNetwork))}};B([T({type:Boolean})],V.prototype,`disabled`,void 0),B([T()],V.prototype,`balance`,void 0),B([T()],V.prototype,`charsStart`,void 0),B([T()],V.prototype,`charsEnd`,void 0),B([T()],V.prototype,`namespace`,void 0),B([E()],V.prototype,`caipAddress`,void 0),B([E()],V.prototype,`balanceVal`,void 0),B([E()],V.prototype,`balanceSymbol`,void 0),B([E()],V.prototype,`profileName`,void 0),B([E()],V.prototype,`profileImage`,void 0),B([E()],V.prototype,`network`,void 0),B([E()],V.prototype,`networkImage`,void 0),B([E()],V.prototype,`isSupported`,void 0);var Bt=class extends V{};Bt=B([D(`w3m-account-button`)],Bt);var Vt=class extends V{};Vt=B([D(`appkit-account-button`)],Vt);var Ht=S`
  :host {
    display: block;
    width: max-content;
  }
`,Ut=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},H=class extends C{constructor(){super(...arguments),this.unsubscribe=[],this.disabled=!1,this.balance=void 0,this.size=void 0,this.label=void 0,this.loadingLabel=void 0,this.charsStart=4,this.charsEnd=6,this.namespace=void 0}firstUpdated(){var e;this.caipAddress=this.namespace?(e=y.getAccountData(this.namespace))==null?void 0:e.caipAddress:y.state.activeCaipAddress,this.namespace?this.unsubscribe.push(y.subscribeChainProp(`accountState`,e=>{this.caipAddress=e==null?void 0:e.caipAddress},this.namespace)):this.unsubscribe.push(y.subscribeKey(`activeCaipAddress`,e=>this.caipAddress=e))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return this.caipAddress?j`
          <appkit-account-button
            .disabled=${!!this.disabled}
            balance=${M(this.balance)}
            .charsStart=${M(this.charsStart)}
            .charsEnd=${M(this.charsEnd)}
            namespace=${M(this.namespace)}
          >
          </appkit-account-button>
        `:j`
          <appkit-connect-button
            size=${M(this.size)}
            label=${M(this.label)}
            loadingLabel=${M(this.loadingLabel)}
            namespace=${M(this.namespace)}
          ></appkit-connect-button>
        `}};H.styles=Ht,Ut([T({type:Boolean})],H.prototype,`disabled`,void 0),Ut([T()],H.prototype,`balance`,void 0),Ut([T()],H.prototype,`size`,void 0),Ut([T()],H.prototype,`label`,void 0),Ut([T()],H.prototype,`loadingLabel`,void 0),Ut([T()],H.prototype,`charsStart`,void 0),Ut([T()],H.prototype,`charsEnd`,void 0),Ut([T()],H.prototype,`namespace`,void 0),Ut([E()],H.prototype,`caipAddress`,void 0);var Wt=class extends H{};Wt=Ut([D(`w3m-button`)],Wt);var Gt=class extends H{};Gt=Ut([D(`appkit-button`)],Gt);var Kt=O`
  :host {
    position: relative;
    display: block;
  }

  button {
    border-radius: ${({borderRadius:e})=>e[2]};
  }

  button[data-size='sm'] {
    padding: ${({spacing:e})=>e[2]};
  }

  button[data-size='md'] {
    padding: ${({spacing:e})=>e[3]};
  }

  button[data-size='lg'] {
    padding: ${({spacing:e})=>e[4]};
  }

  button[data-variant='primary'] {
    background: ${({tokens:e})=>e.core.backgroundAccentPrimary};
  }

  button[data-variant='secondary'] {
    background: ${({tokens:e})=>e.core.foregroundAccent010};
  }

  button:hover:enabled {
    border-radius: ${({borderRadius:e})=>e[3]};
  }

  button:disabled {
    cursor: not-allowed;
  }

  button[data-loading='true'] {
    cursor: not-allowed;
  }

  button[data-loading='true'][data-size='sm'] {
    border-radius: ${({borderRadius:e})=>e[32]};
    padding: ${({spacing:e})=>e[2]} ${({spacing:e})=>e[3]};
  }

  button[data-loading='true'][data-size='md'] {
    border-radius: ${({borderRadius:e})=>e[20]};
    padding: ${({spacing:e})=>e[3]} ${({spacing:e})=>e[4]};
  }

  button[data-loading='true'][data-size='lg'] {
    border-radius: ${({borderRadius:e})=>e[16]};
    padding: ${({spacing:e})=>e[4]} ${({spacing:e})=>e[5]};
  }
`,qt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Jt=class extends C{constructor(){super(...arguments),this.size=`md`,this.variant=`primary`,this.loading=!1,this.text=`Connect Wallet`}render(){return j`
      <button
        data-loading=${this.loading}
        data-variant=${this.variant}
        data-size=${this.size}
        ?disabled=${this.loading}
      >
        ${this.contentTemplate()}
      </button>
    `}contentTemplate(){let e={lg:`lg-regular`,md:`md-regular`,sm:`sm-regular`},t={primary:`invert`,secondary:`accent-primary`};return this.loading?j`<wui-loading-spinner
      color=${t[this.variant]}
      size=${this.size}
    ></wui-loading-spinner>`:j` <wui-text variant=${e[this.size]} color=${t[this.variant]}>
        ${this.text}
      </wui-text>`}};Jt.styles=[A,w,Kt],qt([T()],Jt.prototype,`size`,void 0),qt([T()],Jt.prototype,`variant`,void 0),qt([T({type:Boolean})],Jt.prototype,`loading`,void 0),qt([T()],Jt.prototype,`text`,void 0),Jt=qt([D(`wui-connect-button`)],Jt);var Yt=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Xt=class extends C{constructor(){super(),this.unsubscribe=[],this.size=`md`,this.label=`Connect Wallet`,this.loadingLabel=`Connecting...`,this.open=m.state.open,this.loading=this.namespace?m.state.loadingNamespaceMap.get(this.namespace):m.state.loading,this.unsubscribe.push(m.subscribe(e=>{this.open=e.open,this.loading=this.namespace?e.loadingNamespaceMap.get(this.namespace):e.loading}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return j`
      <wui-connect-button
        size=${M(this.size)}
        .loading=${this.loading}
        @click=${this.onClick.bind(this)}
        data-testid=${`connect-button${this.namespace?`-${this.namespace}`:``}`}
      >
        ${this.loading?this.loadingLabel:this.label}
      </wui-connect-button>
    `}onClick(){this.open?m.close():this.loading||m.open({view:`Connect`,namespace:this.namespace})}};Yt([T()],Xt.prototype,`size`,void 0),Yt([T()],Xt.prototype,`label`,void 0),Yt([T()],Xt.prototype,`loadingLabel`,void 0),Yt([T()],Xt.prototype,`namespace`,void 0),Yt([E()],Xt.prototype,`open`,void 0),Yt([E()],Xt.prototype,`loading`,void 0);var Zt=class extends Xt{};Zt=Yt([D(`w3m-connect-button`)],Zt);var Qt=class extends Xt{};Qt=Yt([D(`appkit-connect-button`)],Qt);var $t=O`
  :host {
    display: block;
  }

  button {
    border-radius: ${({borderRadius:e})=>e[32]};
    display: flex;
    gap: ${({spacing:e})=>e[1]};
    padding: ${({spacing:e})=>e[1]} ${({spacing:e})=>e[2]}
      ${({spacing:e})=>e[1]} ${({spacing:e})=>e[1]};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
  }

  button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  @media (hover: hover) {
    button:hover:enabled {
      background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
    }
  }

  button[data-size='sm'] > wui-icon-box,
  button[data-size='sm'] > wui-image {
    width: 16px;
    height: 16px;
  }

  button[data-size='md'] > wui-icon-box,
  button[data-size='md'] > wui-image {
    width: 20px;
    height: 20px;
  }

  button[data-size='lg'] > wui-icon-box,
  button[data-size='lg'] > wui-image {
    width: 24px;
    height: 24px;
  }

  wui-image,
  wui-icon-box {
    border-radius: ${({borderRadius:e})=>e[32]};
  }
`,en=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},tn=class extends C{constructor(){super(...arguments),this.imageSrc=void 0,this.isUnsupportedChain=void 0,this.disabled=!1,this.size=`lg`}render(){return j`
      <button data-size=${this.size} data-testid="wui-network-button" ?disabled=${this.disabled}>
        ${this.visualTemplate()}
        <wui-text variant=${{sm:`sm-regular`,md:`md-regular`,lg:`lg-regular`}[this.size]} color="primary">
          <slot></slot>
        </wui-text>
      </button>
    `}visualTemplate(){return this.isUnsupportedChain?j` <wui-icon-box color="error" icon="warningCircle"></wui-icon-box> `:this.imageSrc?j`<wui-image src=${this.imageSrc}></wui-image>`:j` <wui-icon size="xl" color="default" name="networkPlaceholder"></wui-icon> `}};tn.styles=[A,w,$t],en([T()],tn.prototype,`imageSrc`,void 0),en([T({type:Boolean})],tn.prototype,`isUnsupportedChain`,void 0),en([T({type:Boolean})],tn.prototype,`disabled`,void 0),en([T()],tn.prototype,`size`,void 0),tn=en([D(`wui-network-button`)],tn);var nn=S`
  :host {
    display: block;
    width: max-content;
  }
`,rn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},an=class extends C{constructor(){super(),this.unsubscribe=[],this.disabled=!1,this.network=y.state.activeCaipNetwork,this.networkImage=a.getNetworkImage(this.network),this.caipAddress=y.state.activeCaipAddress,this.loading=m.state.loading,this.isSupported=u.state.allowUnsupportedChain?!0:!y.state.activeChain||y.checkIfSupportedNetwork(y.state.activeChain),this.unsubscribe.push(re.subscribeNetworkImages(()=>{this.networkImage=a.getNetworkImage(this.network)}),y.subscribeKey(`activeCaipAddress`,e=>{this.caipAddress=e}),y.subscribeKey(`activeCaipNetwork`,e=>{var t;this.network=e,this.networkImage=a.getNetworkImage(e),this.isSupported=e!=null&&e.chainNamespace?y.checkIfSupportedNetwork(e.chainNamespace):!0,a.fetchNetworkImage(e==null||(t=e.assets)==null?void 0:t.imageId)}),m.subscribeKey(`loading`,e=>this.loading=e))}firstUpdated(){var e;a.fetchNetworkImage((e=this.network)==null||(e=e.assets)==null?void 0:e.imageId)}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){let e=!this.network||y.checkIfSupportedNetwork(this.network.chainNamespace);return j`
      <wui-network-button
        .disabled=${!!(this.disabled||this.loading)}
        .isUnsupportedChain=${!u.state.allowUnsupportedChain&&!e}
        imageSrc=${M(this.networkImage)}
        @click=${this.onClick.bind(this)}
        data-testid="w3m-network-button"
      >
        ${this.getLabel()}
        <slot></slot>
      </wui-network-button>
    `}getLabel(){return this.network?!this.isSupported&&!u.state.allowUnsupportedChain?`Switch Network`:this.network.name:this.label?this.label:this.caipAddress?`Unknown Network`:`Select Network`}onClick(){this.loading||(x.sendEvent({type:`track`,event:`CLICK_NETWORKS`}),m.open({view:`Networks`}))}};an.styles=nn,rn([T({type:Boolean})],an.prototype,`disabled`,void 0),rn([T({type:String})],an.prototype,`label`,void 0),rn([E()],an.prototype,`network`,void 0),rn([E()],an.prototype,`networkImage`,void 0),rn([E()],an.prototype,`caipAddress`,void 0),rn([E()],an.prototype,`loading`,void 0),rn([E()],an.prototype,`isSupported`,void 0);var on=class extends an{};on=rn([D(`w3m-network-button`)],on);var sn=class extends an{};sn=rn([D(`appkit-network-button`)],sn);var cn=O`
  :host {
    display: block;
  }

  button {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: ${({spacing:e})=>e[4]};
    padding: ${({spacing:e})=>e[3]};
    border-radius: ${({borderRadius:e})=>e[4]};
    background-color: ${({tokens:e})=>e.core.foregroundAccent010};
  }

  wui-flex > wui-icon {
    padding: ${({spacing:e})=>e[2]};
    color: ${({tokens:e})=>e.theme.textInvert};
    background-color: ${({tokens:e})=>e.core.backgroundAccentPrimary};
    border-radius: ${({borderRadius:e})=>e[2]};
    align-items: normal;
  }

  @media (hover: hover) {
    button:hover:enabled {
      background-color: ${({tokens:e})=>e.core.foregroundAccent020};
    }
  }
`,ln=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},un=class extends C{constructor(){super(...arguments),this.label=``,this.description=``,this.icon=`wallet`}render(){return j`
      <button>
        <wui-flex gap="2" alignItems="center">
          <wui-icon weight="fill" size="md" name=${this.icon} color="inherit"></wui-icon>
          <wui-flex flexDirection="column" gap="1">
            <wui-text variant="md-medium" color="primary">${this.label}</wui-text>
            <wui-text variant="md-regular" color="tertiary">${this.description}</wui-text>
          </wui-flex>
        </wui-flex>
        <wui-icon size="lg" color="accent-primary" name="chevronRight"></wui-icon>
      </button>
    `}};un.styles=[A,w,cn],ln([T()],un.prototype,`label`,void 0),ln([T()],un.prototype,`description`,void 0),ln([T()],un.prototype,`icon`,void 0),un=ln([D(`wui-notice-card`)],un);var dn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},fn=class extends C{constructor(){super(),this.unsubscribe=[],this.socialProvider=c.getConnectedSocialProvider(),this.socialUsername=c.getConnectedSocialUsername(),this.namespace=y.state.activeChain,this.unsubscribe.push(y.subscribeKey(`activeChain`,e=>{this.namespace=e}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){let e=v.getConnectorId(this.namespace),t=v.getAuthConnector();if(!t||e!==_.CONNECTOR_ID.AUTH)return this.style.cssText=`display: none`,null;let n=t.provider.getEmail()??``;return!n&&!this.socialUsername?(this.style.cssText=`display: none`,null):j`
      <wui-list-item
        ?rounded=${!0}
        icon=${this.socialProvider??`mail`}
        data-testid="w3m-account-email-update"
        ?chevron=${!this.socialProvider}
        @click=${()=>{this.onGoToUpdateEmail(n,this.socialProvider)}}
      >
        <wui-text variant="lg-regular" color="primary">${this.getAuthName(n)}</wui-text>
      </wui-list-item>
    `}onGoToUpdateEmail(e,t){t||g.push(`UpdateEmailWallet`,{email:e,redirectView:`Account`})}getAuthName(e){return this.socialUsername?this.socialProvider===`discord`&&this.socialUsername.endsWith(`0`)?this.socialUsername.slice(0,-1):this.socialUsername:e.length>30?`${e.slice(0,-3)}...`:e}};dn([E()],fn.prototype,`namespace`,void 0),fn=dn([D(`w3m-account-auth-button`)],fn);var pn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},mn=class extends C{constructor(){var e,t,n;super(),this.usubscribe=[],this.networkImages=re.state.networkImages,this.address=(e=y.getAccountData())==null?void 0:e.address,this.profileImage=(t=y.getAccountData())==null?void 0:t.profileImage,this.profileName=(n=y.getAccountData())==null?void 0:n.profileName,this.network=y.state.activeCaipNetwork,this.disconnecting=!1,this.remoteFeatures=u.state.remoteFeatures,this.usubscribe.push(y.subscribeChainProp(`accountState`,e=>{e&&(this.address=e.address,this.profileImage=e.profileImage,this.profileName=e.profileName)}),y.subscribeKey(`activeCaipNetwork`,e=>{e!=null&&e.id&&(this.network=e)}),u.subscribeKey(`remoteFeatures`,e=>{this.remoteFeatures=e}))}disconnectedCallback(){this.usubscribe.forEach(e=>e())}render(){var e,t;if(!this.address)throw Error(`w3m-account-settings-view: No account provided`);let n=this.networkImages[((e=this.network)==null||(e=e.assets)==null?void 0:e.imageId)??``];return j`
      <wui-flex
        flexDirection="column"
        alignItems="center"
        gap="4"
        .padding=${[`0`,`5`,`3`,`5`]}
      >
        <wui-avatar
          alt=${this.address}
          address=${this.address}
          imageSrc=${M(this.profileImage)}
          size="lg"
        ></wui-avatar>
        <wui-flex flexDirection="column" alignItems="center">
          <wui-flex gap="1" alignItems="center" justifyContent="center">
            <wui-text variant="h5-medium" color="primary" data-testid="account-settings-address">
              ${k.getTruncateString({string:this.address,charsStart:4,charsEnd:6,truncate:`middle`})}
            </wui-text>
            <wui-icon-link
              size="md"
              icon="copy"
              iconColor="default"
              @click=${this.onCopyAddress}
            ></wui-icon-link>
          </wui-flex>
        </wui-flex>
      </wui-flex>
      <wui-flex flexDirection="column" gap="4">
        <wui-flex flexDirection="column" gap="2" .padding=${[`6`,`4`,`3`,`4`]}>
          ${this.authCardTemplate()}
          <w3m-account-auth-button></w3m-account-auth-button>
          <wui-list-item
            imageSrc=${M(n)}
            ?chevron=${this.isAllowedNetworkSwitch()}
            ?fullSize=${!0}
            ?rounded=${!0}
            @click=${this.onNetworks.bind(this)}
            data-testid="account-switch-network-button"
          >
            <wui-text variant="lg-regular" color="primary">
              ${((t=this.network)==null?void 0:t.name)??`Unknown`}
            </wui-text>
          </wui-list-item>
          ${this.smartAccountSettingsTemplate()} ${this.chooseNameButtonTemplate()}
          <wui-list-item
            ?rounded=${!0}
            icon="power"
            iconColor="error"
            ?chevron=${!1}
            .loading=${this.disconnecting}
            @click=${this.onDisconnect.bind(this)}
            data-testid="disconnect-button"
          >
            <wui-text variant="lg-regular" color="primary">Disconnect</wui-text>
          </wui-list-item>
        </wui-flex>
      </wui-flex>
    `}chooseNameButtonTemplate(){var e;let t=(e=this.network)==null?void 0:e.chainNamespace,n=v.getConnectorId(t),r=v.getAuthConnector();return!y.checkIfNamesSupported()||!r||n!==_.CONNECTOR_ID.AUTH||this.profileName?null:j`
      <wui-list-item
        icon="id"
        ?rounded=${!0}
        ?chevron=${!0}
        @click=${this.onChooseName.bind(this)}
        data-testid="account-choose-name-button"
      >
        <wui-text variant="lg-regular" color="primary">Choose account name </wui-text>
      </wui-list-item>
    `}authCardTemplate(){var e;let t=v.getConnectorId((e=this.network)==null?void 0:e.chainNamespace),n=v.getAuthConnector(),{origin:r}=location;return!n||t!==_.CONNECTOR_ID.AUTH||r.includes(f.SECURE_SITE)?null:j`
      <wui-notice-card
        @click=${this.onGoToUpgradeView.bind(this)}
        label="Upgrade your wallet"
        description="Transition to a self-custodial wallet"
        icon="wallet"
        data-testid="w3m-wallet-upgrade-card"
      ></wui-notice-card>
    `}isAllowedNetworkSwitch(){let e=y.getAllRequestedCaipNetworks(),t=e?e.length>1:!1,n=e==null?void 0:e.find(({id:e})=>{var t;return e===((t=this.network)==null?void 0:t.id)});return t||!n}onCopyAddress(){try{this.address&&(s.copyToClopboard(this.address),p.showSuccess(`Address copied`))}catch{p.showError(`Failed to copy`)}}smartAccountSettingsTemplate(){var e;let t=(e=this.network)==null?void 0:e.chainNamespace,n=y.checkIfSmartAccountEnabled(),r=v.getConnectorId(t);return!v.getAuthConnector()||r!==_.CONNECTOR_ID.AUTH||!n?null:j`
      <wui-list-item
        icon="user"
        ?rounded=${!0}
        ?chevron=${!0}
        @click=${this.onSmartAccountSettings.bind(this)}
        data-testid="account-smart-account-settings-button"
      >
        <wui-text variant="lg-regular" color="primary">Smart Account Settings</wui-text>
      </wui-list-item>
    `}onChooseName(){g.push(`ChooseAccountName`)}onNetworks(){this.isAllowedNetworkSwitch()&&g.push(`Networks`)}async onDisconnect(){try{var e,t;this.disconnecting=!0;let n=(e=this.network)==null?void 0:e.chainNamespace,r=h.getConnections(n).length>0,i=n&&v.state.activeConnectorIds[n],a=(t=this.remoteFeatures)==null?void 0:t.multiWallet;await h.disconnect(a?{id:i,namespace:n}:{}),r&&a&&(g.push(`ProfileWallets`),p.showSuccess(`Wallet deleted`))}catch{x.sendEvent({type:`track`,event:`DISCONNECT_ERROR`,properties:{message:`Failed to disconnect`}}),p.showError(`Failed to disconnect`)}finally{this.disconnecting=!1}}onGoToUpgradeView(){x.sendEvent({type:`track`,event:`EMAIL_UPGRADE_FROM_MODAL`}),g.push(`UpgradeEmailWallet`)}onSmartAccountSettings(){g.push(`SmartAccountSettings`)}};pn([E()],mn.prototype,`address`,void 0),pn([E()],mn.prototype,`profileImage`,void 0),pn([E()],mn.prototype,`profileName`,void 0),pn([E()],mn.prototype,`network`,void 0),pn([E()],mn.prototype,`disconnecting`,void 0),pn([E()],mn.prototype,`remoteFeatures`,void 0),mn=pn([D(`w3m-account-settings-view`)],mn);var hn=O`
  button {
    display: flex;
    align-items: center;
    height: 40px;
    padding: ${({spacing:e})=>e[2]};
    border-radius: ${({borderRadius:e})=>e[4]};
    column-gap: ${({spacing:e})=>e[1]};
    background-color: transparent;
    transition: background-color ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: background-color;
  }

  wui-image,
  .icon-box {
    width: ${({spacing:e})=>e[6]};
    height: ${({spacing:e})=>e[6]};
    border-radius: ${({borderRadius:e})=>e[4]};
  }

  wui-text {
    flex: 1;
  }

  .icon-box {
    position: relative;
  }

  .icon-box[data-active='true'] {
    background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
  }

  .circle {
    position: absolute;
    left: 16px;
    top: 15px;
    width: 8px;
    height: 8px;
    background-color: ${({tokens:e})=>e.core.textSuccess};
    box-shadow: 0 0 0 2px ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: 50%;
  }

  /* -- Hover & Active states ----------------------------------------------------------- */
  @media (hover: hover) {
    button:hover:enabled,
    button:active:enabled {
      background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    }
  }
`,gn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},U=class extends C{constructor(){super(...arguments),this.address=``,this.profileName=``,this.alt=``,this.imageSrc=``,this.icon=void 0,this.iconSize=`md`,this.loading=!1,this.charsStart=4,this.charsEnd=6}render(){return j`
      <button>
        ${this.leftImageTemplate()} ${this.textTemplate()} ${this.rightImageTemplate()}
      </button>
    `}leftImageTemplate(){let e=this.icon?j`<wui-icon
          size=${M(this.iconSize)}
          color="default"
          name=${this.icon}
          class="icon"
        ></wui-icon>`:j`<wui-image src=${this.imageSrc} alt=${this.alt}></wui-image>`;return j`
      <wui-flex
        alignItems="center"
        justifyContent="center"
        class="icon-box"
        data-active=${!!this.icon}
      >
        ${e}
        <wui-flex class="circle"></wui-flex>
      </wui-flex>
    `}textTemplate(){return j`
      <wui-text variant="lg-regular" color="primary">
        ${k.getTruncateString({string:this.profileName||this.address,charsStart:this.profileName?16:this.charsStart,charsEnd:this.profileName?0:this.charsEnd,truncate:this.profileName?`end`:`middle`})}
      </wui-text>
    `}rightImageTemplate(){return j`<wui-icon name="chevronBottom" size="sm" color="default"></wui-icon>`}};U.styles=[A,w,hn],gn([T()],U.prototype,`address`,void 0),gn([T()],U.prototype,`profileName`,void 0),gn([T()],U.prototype,`alt`,void 0),gn([T()],U.prototype,`imageSrc`,void 0),gn([T()],U.prototype,`icon`,void 0),gn([T()],U.prototype,`iconSize`,void 0),gn([T({type:Boolean})],U.prototype,`loading`,void 0),gn([T({type:Number})],U.prototype,`charsStart`,void 0),gn([T({type:Number})],U.prototype,`charsEnd`,void 0),U=gn([D(`wui-wallet-switch`)],U);var _n=O`
  wui-icon-link {
    margin-right: calc(${({spacing:e})=>e[8]} * -1);
  }

  wui-notice-card {
    margin-bottom: ${({spacing:e})=>e[1]};
  }

  wui-list-item > wui-text {
    flex: 1;
  }

  w3m-transactions-view {
    max-height: 200px;
  }

  .balance-container {
    display: inline;
  }

  .tab-content-container {
    height: 300px;
    overflow-y: auto;
    overflow-x: hidden;
    scrollbar-width: none;
  }

  .symbol {
    transform: translateY(-2px);
  }

  .tab-content-container::-webkit-scrollbar {
    display: none;
  }

  .account-button {
    width: auto;
    border: none;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: ${({spacing:e})=>e[3]};
    height: 48px;
    padding: ${({spacing:e})=>e[2]};
    padding-right: ${({spacing:e})=>e[3]};
    box-shadow: inset 0 0 0 1px ${({tokens:e})=>e.theme.foregroundPrimary};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[6]};
    transition: background-color ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
  }

  .account-button:hover {
    background-color: ${({tokens:e})=>e.core.glass010};
  }

  .avatar-container {
    position: relative;
  }

  wui-avatar.avatar {
    width: 32px;
    height: 32px;
    box-shadow: 0 0 0 2px ${({tokens:e})=>e.core.glass010};
  }

  wui-wallet-switch {
    margin-top: ${({spacing:e})=>e[2]};
  }

  wui-avatar.network-avatar {
    width: 16px;
    height: 16px;
    position: absolute;
    left: 100%;
    top: 100%;
    transform: translate(-75%, -75%);
    box-shadow: 0 0 0 2px ${({tokens:e})=>e.core.glass010};
  }

  .account-links {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .account-links wui-flex {
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    flex: 1;
    background: red;
    align-items: center;
    justify-content: center;
    height: 48px;
    padding: 10px;
    flex: 1 0 0;
    border-radius: var(--XS, 16px);
    border: 1px solid var(--dark-accent-glass-010, rgba(71, 161, 255, 0.1));
    background: var(--dark-accent-glass-010, rgba(71, 161, 255, 0.1));
    transition:
      background-color ${({durations:e})=>e.md}
        ${({easings:e})=>e[`ease-out-power-1`]},
      opacity ${({durations:e})=>e.md} ${({easings:e})=>e[`ease-out-power-1`]};
    will-change: background-color, opacity;
  }

  .account-links wui-flex:hover {
    background: var(--dark-accent-glass-015, rgba(71, 161, 255, 0.15));
  }

  .account-links wui-flex wui-icon {
    width: var(--S, 20px);
    height: var(--S, 20px);
  }

  .account-links wui-flex wui-icon svg path {
    stroke: #667dff;
  }
`,W=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},G=class extends C{constructor(){var e,t,n,r,i,a;super(),this.unsubscribe=[],this.caipAddress=(e=y.getAccountData())==null?void 0:e.caipAddress,this.address=s.getPlainAddress((t=y.getAccountData())==null?void 0:t.caipAddress),this.profileImage=(n=y.getAccountData())==null?void 0:n.profileImage,this.profileName=(r=y.getAccountData())==null?void 0:r.profileName,this.disconnecting=!1,this.balance=(i=y.getAccountData())==null?void 0:i.balance,this.balanceSymbol=(a=y.getAccountData())==null?void 0:a.balanceSymbol,this.features=u.state.features,this.remoteFeatures=u.state.remoteFeatures,this.namespace=y.state.activeChain,this.activeConnectorIds=v.state.activeConnectorIds,this.unsubscribe.push(y.subscribeChainProp(`accountState`,e=>{this.address=s.getPlainAddress(e==null?void 0:e.caipAddress),this.caipAddress=e==null?void 0:e.caipAddress,this.balance=e==null?void 0:e.balance,this.balanceSymbol=e==null?void 0:e.balanceSymbol,this.profileName=e==null?void 0:e.profileName,this.profileImage=e==null?void 0:e.profileImage}),u.subscribeKey(`features`,e=>this.features=e),u.subscribeKey(`remoteFeatures`,e=>this.remoteFeatures=e),v.subscribeKey(`activeConnectorIds`,e=>{this.activeConnectorIds=e}),y.subscribeKey(`activeChain`,e=>this.namespace=e),y.subscribeKey(`activeCaipNetwork`,e=>{e!=null&&e.chainNamespace&&(this.namespace=e==null?void 0:e.chainNamespace)}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){if(!this.caipAddress||!this.namespace)return null;let e=this.activeConnectorIds[this.namespace],t=e?v.getConnectorById(e):void 0,n=a.getConnectorImage(t),{value:r,decimals:i,symbol:o}=s.parseBalance(this.balance,this.balanceSymbol);return j`<wui-flex
        flexDirection="column"
        .padding=${[`0`,`5`,`4`,`5`]}
        alignItems="center"
        gap="3"
      >
        <wui-avatar
          alt=${M(this.caipAddress)}
          address=${M(s.getPlainAddress(this.caipAddress))}
          imageSrc=${M(this.profileImage===null?void 0:this.profileImage)}
          data-testid="single-account-avatar"
        ></wui-avatar>
        <wui-wallet-switch
          profileName=${this.profileName}
          address=${this.address}
          imageSrc=${n}
          alt=${t==null?void 0:t.name}
          @click=${this.onGoToProfileWalletsView.bind(this)}
          data-testid="wui-wallet-switch"
        ></wui-wallet-switch>
        <div class="balance-container">
          <wui-text variant="h3-regular" color="primary">${r}</wui-text>
          <wui-text variant="h3-regular" color="secondary">.${i}</wui-text>
          <wui-text variant="h6-medium" color="primary" class="symbol">${o}</wui-text>
        </div>
        ${this.explorerBtnTemplate()}
      </wui-flex>

      <wui-flex flexDirection="column" gap="2" .padding=${[`0`,`3`,`3`,`3`]}>
        ${this.authCardTemplate()} <w3m-account-auth-button></w3m-account-auth-button>
        ${this.orderedFeaturesTemplate()} ${this.activityTemplate()}
        <wui-list-item
          .rounded=${!0}
          icon="power"
          iconColor="error"
          ?chevron=${!1}
          .loading=${this.disconnecting}
          .rightIcon=${!1}
          @click=${this.onDisconnect.bind(this)}
          data-testid="disconnect-button"
        >
          <wui-text variant="lg-regular" color="primary">Disconnect</wui-text>
        </wui-list-item>
      </wui-flex>`}fundWalletTemplate(){var e,t;if(!this.namespace)return null;let n=f.ONRAMP_SUPPORTED_CHAIN_NAMESPACES.includes(this.namespace),r=!!((e=this.features)!=null&&e.receive),i=((t=this.remoteFeatures)==null?void 0:t.onramp)&&n,a=N.isPayWithExchangeEnabled();return!i&&!r&&!a?null:j`
      <wui-list-item
        .rounded=${!0}
        data-testid="w3m-account-default-fund-wallet-button"
        iconVariant="blue"
        icon="dollar"
        ?chevron=${!0}
        @click=${this.handleClickFundWallet.bind(this)}
      >
        <wui-text variant="lg-regular" color="primary">Fund wallet</wui-text>
      </wui-list-item>
    `}orderedFeaturesTemplate(){var e;return(((e=this.features)==null?void 0:e.walletFeaturesOrder)||f.DEFAULT_FEATURES.walletFeaturesOrder).map(e=>{switch(e){case`onramp`:return this.fundWalletTemplate();case`swaps`:return this.swapsTemplate();case`send`:return this.sendTemplate();default:return null}})}activityTemplate(){var e;return this.namespace&&(e=this.remoteFeatures)!=null&&e.activity&&f.ACTIVITY_ENABLED_CHAIN_NAMESPACES.includes(this.namespace)?j` <wui-list-item
          .rounded=${!0}
          icon="clock"
          ?chevron=${!0}
          @click=${this.onTransactions.bind(this)}
          data-testid="w3m-account-default-activity-button"
        >
          <wui-text variant="lg-regular" color="primary">Activity</wui-text>
        </wui-list-item>`:null}swapsTemplate(){var e;let t=(e=this.remoteFeatures)==null?void 0:e.swaps,n=y.state.activeChain===_.CHAIN.EVM;return!t||!n?null:j`
      <wui-list-item
        .rounded=${!0}
        icon="recycleHorizontal"
        ?chevron=${!0}
        @click=${this.handleClickSwap.bind(this)}
        data-testid="w3m-account-default-swaps-button"
      >
        <wui-text variant="lg-regular" color="primary">Swap</wui-text>
      </wui-list-item>
    `}sendTemplate(){var e;let t=(e=this.features)==null?void 0:e.send,n=y.state.activeChain;if(!n)throw Error(`SendController:sendTemplate - namespace is required`);let r=f.SEND_SUPPORTED_NAMESPACES.includes(n);return!t||!r?null:j`
      <wui-list-item
        .rounded=${!0}
        icon="send"
        ?chevron=${!0}
        @click=${this.handleClickSend.bind(this)}
        data-testid="w3m-account-default-send-button"
      >
        <wui-text variant="lg-regular" color="primary">Send</wui-text>
      </wui-list-item>
    `}authCardTemplate(){let e=y.state.activeChain;if(!e)throw Error(`AuthCardTemplate:authCardTemplate - namespace is required`);let t=v.getConnectorId(e),n=v.getAuthConnector(),{origin:r}=location;return!n||t!==_.CONNECTOR_ID.AUTH||r.includes(f.SECURE_SITE)?null:j`
      <wui-notice-card
        @click=${this.onGoToUpgradeView.bind(this)}
        label="Upgrade your wallet"
        description="Transition to a self-custodial wallet"
        icon="wallet"
        data-testid="w3m-wallet-upgrade-card"
      ></wui-notice-card>
    `}handleClickFundWallet(){g.push(`FundWallet`)}handleClickSwap(){g.push(`Swap`)}handleClickSend(){g.push(`WalletSend`)}explorerBtnTemplate(){var e;return(e=y.getAccountData())!=null&&e.addressExplorerUrl?j`
      <wui-button size="md" variant="accent-primary" @click=${this.onExplorer.bind(this)}>
        <wui-icon size="sm" color="inherit" slot="iconLeft" name="compass"></wui-icon>
        Block Explorer
        <wui-icon size="sm" color="inherit" slot="iconRight" name="externalLink"></wui-icon>
      </wui-button>
    `:null}onTransactions(){x.sendEvent({type:`track`,event:`CLICK_TRANSACTIONS`,properties:{isSmartAccount:ae(y.state.activeChain)===ie.ACCOUNT_TYPES.SMART_ACCOUNT}}),g.push(`Transactions`)}async onDisconnect(){try{var e;this.disconnecting=!0;let t=h.getConnections(this.namespace).length>0,n=this.namespace&&v.state.activeConnectorIds[this.namespace],r=(e=this.remoteFeatures)==null?void 0:e.multiWallet;await h.disconnect(r?{id:n,namespace:this.namespace}:{}),t&&r&&(g.push(`ProfileWallets`),p.showSuccess(`Wallet deleted`))}catch{x.sendEvent({type:`track`,event:`DISCONNECT_ERROR`,properties:{message:`Failed to disconnect`}}),p.showError(`Failed to disconnect`)}finally{this.disconnecting=!1}}onExplorer(){var e;let t=(e=y.getAccountData())==null?void 0:e.addressExplorerUrl;t&&s.openHref(t,`_blank`)}onGoToUpgradeView(){x.sendEvent({type:`track`,event:`EMAIL_UPGRADE_FROM_MODAL`}),g.push(`UpgradeEmailWallet`)}onGoToProfileWalletsView(){g.push(`ProfileWallets`)}};G.styles=_n,W([E()],G.prototype,`caipAddress`,void 0),W([E()],G.prototype,`address`,void 0),W([E()],G.prototype,`profileImage`,void 0),W([E()],G.prototype,`profileName`,void 0),W([E()],G.prototype,`disconnecting`,void 0),W([E()],G.prototype,`balance`,void 0),W([E()],G.prototype,`balanceSymbol`,void 0),W([E()],G.prototype,`features`,void 0),W([E()],G.prototype,`remoteFeatures`,void 0),W([E()],G.prototype,`namespace`,void 0),W([E()],G.prototype,`activeConnectorIds`,void 0),G=W([D(`w3m-account-default-widget`)],G);var vn=O`
  span {
    font-weight: 500;
    font-size: 38px;
    color: ${({tokens:e})=>e.theme.textPrimary};
    line-height: 38px;
    letter-spacing: -2%;
    text-align: center;
    font-family: var(--apkt-fontFamily-regular);
  }

  .pennies {
    color: ${({tokens:e})=>e.theme.textSecondary};
  }
`,yn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},bn=class extends C{constructor(){super(...arguments),this.dollars=`0`,this.pennies=`00`}render(){return j`<span>$${this.dollars}<span class="pennies">.${this.pennies}</span></span>`}};bn.styles=[A,vn],yn([T()],bn.prototype,`dollars`,void 0),yn([T()],bn.prototype,`pennies`,void 0),bn=yn([D(`wui-balance`)],bn);var xn=O`
  :host {
    display: inline-flex;
    justify-content: center;
    align-items: center;
    position: relative;
  }

  wui-icon {
    position: absolute;
    width: 12px !important;
    height: 4px !important;
  }

  /* -- Variants --------------------------------------------------------- */
  :host([data-variant='fill']) {
    background-color: ${({colors:e})=>e.neutrals100};
  }

  :host([data-variant='shade']) {
    background-color: ${({colors:e})=>e.neutrals900};
  }

  :host([data-variant='fill']) > wui-text {
    color: ${({colors:e})=>e.black};
  }

  :host([data-variant='shade']) > wui-text {
    color: ${({colors:e})=>e.white};
  }

  :host([data-variant='fill']) > wui-icon {
    color: ${({colors:e})=>e.neutrals100};
  }

  :host([data-variant='shade']) > wui-icon {
    color: ${({colors:e})=>e.neutrals900};
  }

  /* -- Sizes --------------------------------------------------------- */
  :host([data-size='sm']) {
    padding: ${({spacing:e})=>e[1]} ${({spacing:e})=>e[2]};
    border-radius: ${({borderRadius:e})=>e[2]};
  }

  :host([data-size='md']) {
    padding: ${({spacing:e})=>e[2]} ${({spacing:e})=>e[3]};
    border-radius: ${({borderRadius:e})=>e[3]};
  }

  /* -- Placements --------------------------------------------------------- */
  wui-icon[data-placement='top'] {
    bottom: 0px;
    left: 50%;
    transform: translate(-50%, 95%);
  }

  wui-icon[data-placement='bottom'] {
    top: 0;
    left: 50%;
    transform: translate(-50%, -95%) rotate(180deg);
  }

  wui-icon[data-placement='right'] {
    top: 50%;
    left: 0;
    transform: translate(-65%, -50%) rotate(90deg);
  }

  wui-icon[data-placement='left'] {
    top: 50%;
    right: 0%;
    transform: translate(65%, -50%) rotate(270deg);
  }
`,Sn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Cn={sm:`sm-regular`,md:`md-regular`},wn=class extends C{constructor(){super(...arguments),this.placement=`top`,this.variant=`fill`,this.size=`md`,this.message=``}render(){return this.dataset.variant=this.variant,this.dataset.size=this.size,j`<wui-icon data-placement=${this.placement} size="inherit" name="cursor"></wui-icon>
      <wui-text variant=${Cn[this.size]}>${this.message}</wui-text>`}};wn.styles=[A,w,xn],Sn([T()],wn.prototype,`placement`,void 0),Sn([T()],wn.prototype,`variant`,void 0),Sn([T()],wn.prototype,`size`,void 0),Sn([T()],wn.prototype,`message`,void 0),wn=Sn([D(`wui-tooltip`)],wn);var Tn=S`
  :host {
    width: 100%;
    max-height: 280px;
    overflow: scroll;
    scrollbar-width: none;
  }

  :host::-webkit-scrollbar {
    display: none;
  }
`,En=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Dn=class extends C{render(){return j`<w3m-activity-list page="account"></w3m-activity-list>`}};Dn.styles=Tn,Dn=En([D(`w3m-account-activity-widget`)],Dn);var On=O`
  :host {
    width: 100%;
  }

  button {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: ${({spacing:e})=>e[4]};
    padding: ${({spacing:e})=>e[4]};
    background-color: transparent;
    border-radius: ${({borderRadius:e})=>e[4]};
  }

  wui-text {
    max-width: 174px;
  }

  .tag-container {
    width: fit-content;
  }

  @media (hover: hover) {
    button:hover:enabled {
      background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    }
  }
`,kn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},An=class extends C{constructor(){super(...arguments),this.icon=`card`,this.text=``,this.description=``,this.tag=void 0,this.disabled=!1}render(){return j`
      <button ?disabled=${this.disabled}>
        <wui-flex alignItems="center" gap="3">
          <wui-icon-box padding="2" color="secondary" icon=${this.icon} size="lg"></wui-icon-box>
          <wui-flex flexDirection="column" gap="1">
            <wui-text variant="md-medium" color="primary">${this.text}</wui-text>
            ${this.description?j`<wui-text variant="md-regular" color="secondary">
                  ${this.description}</wui-text
                >`:null}
          </wui-flex>
        </wui-flex>

        <wui-flex class="tag-container" alignItems="center" gap="1" justifyContent="flex-end">
          ${this.tag?j`<wui-tag tagType="main" size="sm">${this.tag}</wui-tag>`:null}
          <wui-icon size="md" name="chevronRight" color="default"></wui-icon>
        </wui-flex>
      </button>
    `}};An.styles=[A,w,On],kn([T()],An.prototype,`icon`,void 0),kn([T()],An.prototype,`text`,void 0),kn([T()],An.prototype,`description`,void 0),kn([T()],An.prototype,`tag`,void 0),kn([T({type:Boolean})],An.prototype,`disabled`,void 0),An=kn([D(`wui-list-description`)],An);var jn=S`
  :host {
    width: 100%;
  }

  wui-flex {
    width: 100%;
  }

  .contentContainer {
    max-height: 280px;
    overflow: scroll;
    scrollbar-width: none;
  }

  .contentContainer::-webkit-scrollbar {
    display: none;
  }
`,Mn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Nn=class extends C{constructor(){var e;super(),this.unsubscribe=[],this.tokenBalance=(e=y.getAccountData())==null?void 0:e.tokenBalance,this.remoteFeatures=u.state.remoteFeatures,this.unsubscribe.push(y.subscribeChainProp(`accountState`,e=>{this.tokenBalance=e==null?void 0:e.tokenBalance}),u.subscribeKey(`remoteFeatures`,e=>{this.remoteFeatures=e}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return j`${this.tokenTemplate()}`}tokenTemplate(){var e;return this.tokenBalance&&((e=this.tokenBalance)==null?void 0:e.length)>0?j`<wui-flex class="contentContainer" flexDirection="column" gap="2">
        ${this.tokenItemTemplate()}
      </wui-flex>`:j` <wui-flex flexDirection="column">
      ${this.onRampTemplate()}
      <wui-list-description
        @click=${this.onReceiveClick.bind(this)}
        text="Receive funds"
        description="Scan the QR code and receive funds"
        icon="qrCode"
        iconColor="fg-200"
        iconBackgroundColor="fg-200"
        data-testid="w3m-account-receive-button"
      ></wui-list-description
    ></wui-flex>`}onRampTemplate(){var e;return(e=this.remoteFeatures)!=null&&e.onramp?j`<wui-list-description
        @click=${this.onBuyClick.bind(this)}
        text="Buy Crypto"
        description="Easy with card or bank account"
        icon="card"
        iconColor="success-100"
        iconBackgroundColor="success-100"
        tag="popular"
        data-testid="w3m-account-onramp-button"
      ></wui-list-description>`:j``}tokenItemTemplate(){var e;return(e=this.tokenBalance)==null?void 0:e.map(e=>j`<wui-list-token
          tokenName=${e.name}
          tokenImageUrl=${e.iconUrl}
          tokenAmount=${e.quantity.numeric}
          tokenValue=${e.value}
          tokenCurrency=${e.symbol}
        ></wui-list-token>`)}onReceiveClick(){g.push(`WalletReceive`)}onBuyClick(){x.sendEvent({type:`track`,event:`SELECT_BUY_CRYPTO`,properties:{isSmartAccount:ae(y.state.activeChain)===ie.ACCOUNT_TYPES.SMART_ACCOUNT}}),g.push(`OnRampProviders`)}};Nn.styles=jn,Mn([E()],Nn.prototype,`tokenBalance`,void 0),Mn([E()],Nn.prototype,`remoteFeatures`,void 0),Nn=Mn([D(`w3m-account-tokens-widget`)],Nn);var Pn=O`
  wui-flex {
    width: 100%;
  }

  wui-promo {
    position: absolute;
    top: -32px;
  }

  wui-profile-button {
    margin-top: calc(-1 * ${({spacing:e})=>e[4]});
  }

  wui-promo + wui-profile-button {
    margin-top: ${({spacing:e})=>e[4]};
  }

  wui-tabs {
    width: 100%;
  }

  .contentContainer {
    height: 280px;
  }

  .contentContainer > wui-icon-box {
    width: 40px;
    height: 40px;
    border-radius: ${({borderRadius:e})=>e[3]};
  }

  .contentContainer > .textContent {
    width: 65%;
  }
`,Fn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},K=class extends C{constructor(){var e,t,n,r;super(...arguments),this.unsubscribe=[],this.network=y.state.activeCaipNetwork,this.profileName=(e=y.getAccountData())==null?void 0:e.profileName,this.address=(t=y.getAccountData())==null?void 0:t.address,this.currentTab=(n=y.getAccountData())==null?void 0:n.currentTab,this.tokenBalance=(r=y.getAccountData())==null?void 0:r.tokenBalance,this.features=u.state.features,this.namespace=y.state.activeChain,this.activeConnectorIds=v.state.activeConnectorIds,this.remoteFeatures=u.state.remoteFeatures}firstUpdated(){y.fetchTokenBalance(),this.unsubscribe.push(y.subscribeChainProp(`accountState`,e=>{e!=null&&e.address?(this.address=e.address,this.profileName=e.profileName,this.currentTab=e.currentTab,this.tokenBalance=e.tokenBalance):m.close()}),v.subscribeKey(`activeConnectorIds`,e=>{this.activeConnectorIds=e}),y.subscribeKey(`activeChain`,e=>this.namespace=e),y.subscribeKey(`activeCaipNetwork`,e=>this.network=e),u.subscribeKey(`features`,e=>this.features=e),u.subscribeKey(`remoteFeatures`,e=>this.remoteFeatures=e)),this.watchSwapValues()}disconnectedCallback(){this.unsubscribe.forEach(e=>e()),clearInterval(this.watchTokenBalance)}render(){if(!this.address)throw Error(`w3m-account-features-widget: No account provided`);if(!this.namespace)return null;let e=this.activeConnectorIds[this.namespace],t=e?v.getConnectorById(e):void 0,{icon:n,iconSize:r}=this.getAuthData();return j`<wui-flex
      flexDirection="column"
      .padding=${[`0`,`3`,`4`,`3`]}
      alignItems="center"
      gap="4"
      data-testid="w3m-account-wallet-features-widget"
    >
      <wui-flex flexDirection="column" justifyContent="center" alignItems="center" gap="2">
        <wui-wallet-switch
          profileName=${this.profileName}
          address=${this.address}
          icon=${n}
          iconSize=${r}
          alt=${t==null?void 0:t.name}
          @click=${this.onGoToProfileWalletsView.bind(this)}
          data-testid="wui-wallet-switch"
        ></wui-wallet-switch>

        ${this.tokenBalanceTemplate()}
      </wui-flex>
      ${this.orderedWalletFeatures()} ${this.tabsTemplate()} ${this.listContentTemplate()}
    </wui-flex>`}orderedWalletFeatures(){var e;let t=((e=this.features)==null?void 0:e.walletFeaturesOrder)||f.DEFAULT_FEATURES.walletFeaturesOrder;if(t.every(e=>{if(e===`send`||e===`receive`){var t;return!((t=this.features)!=null&&t[e])}if(e===`swaps`||e===`onramp`){var n;return!((n=this.remoteFeatures)!=null&&n[e])}return!0}))return null;let n=t.map(e=>e===`receive`||e===`onramp`?`fund`:e),r=[...new Set(n)];return j`<wui-flex gap="2">
      ${r.map(e=>{switch(e){case`fund`:return this.fundWalletTemplate();case`swaps`:return this.swapsTemplate();case`send`:return this.sendTemplate();default:return null}})}
    </wui-flex>`}fundWalletTemplate(){var e,t;if(!this.namespace)return null;let n=f.ONRAMP_SUPPORTED_CHAIN_NAMESPACES.includes(this.namespace),r=(e=this.features)==null?void 0:e.receive,i=((t=this.remoteFeatures)==null?void 0:t.onramp)&&n,a=N.isPayWithExchangeEnabled();return!i&&!r&&!a?null:j`
      <w3m-tooltip-trigger text="Fund wallet">
        <wui-button
          data-testid="wallet-features-fund-wallet-button"
          @click=${this.onFundWalletClick.bind(this)}
          variant="accent-secondary"
          size="lg"
          fullWidth
        >
          <wui-icon name="dollar"></wui-icon>
        </wui-button>
      </w3m-tooltip-trigger>
    `}swapsTemplate(){var e;let t=(e=this.remoteFeatures)==null?void 0:e.swaps,n=y.state.activeChain===_.CHAIN.EVM;return!t||!n?null:j`
      <w3m-tooltip-trigger text="Swap">
        <wui-button
          fullWidth
          data-testid="wallet-features-swaps-button"
          @click=${this.onSwapClick.bind(this)}
          variant="accent-secondary"
          size="lg"
        >
          <wui-icon name="recycleHorizontal"></wui-icon>
        </wui-button>
      </w3m-tooltip-trigger>
    `}sendTemplate(){var e;let t=(e=this.features)==null?void 0:e.send,n=y.state.activeChain,r=f.SEND_SUPPORTED_NAMESPACES.includes(n);return!t||!r?null:j`
      <w3m-tooltip-trigger text="Send">
        <wui-button
          fullWidth
          data-testid="wallet-features-send-button"
          @click=${this.onSendClick.bind(this)}
          variant="accent-secondary"
          size="lg"
        >
          <wui-icon name="send"></wui-icon>
        </wui-button>
      </w3m-tooltip-trigger>
    `}watchSwapValues(){this.watchTokenBalance=setInterval(()=>y.fetchTokenBalance(e=>this.onTokenBalanceError(e)),1e4)}onTokenBalanceError(e){e instanceof Error&&e.cause instanceof Response&&e.cause.status===_.HTTP_STATUS_CODES.SERVICE_UNAVAILABLE&&clearInterval(this.watchTokenBalance)}listContentTemplate(){return this.currentTab===0?j`<w3m-account-tokens-widget></w3m-account-tokens-widget>`:this.currentTab===1?j`<w3m-account-activity-widget></w3m-account-activity-widget>`:j`<w3m-account-tokens-widget></w3m-account-tokens-widget>`}tokenBalanceTemplate(){var e;if(this.tokenBalance&&((e=this.tokenBalance)==null?void 0:e.length)>=0){let e=s.calculateBalance(this.tokenBalance),{dollars:t=`0`,pennies:n=`00`}=s.formatTokenBalance(e);return j`<wui-balance dollars=${t} pennies=${n}></wui-balance>`}return j`<wui-balance dollars="0" pennies="00"></wui-balance>`}tabsTemplate(){let e=_e.getTabsByNamespace(y.state.activeChain);return e.length===0?null:j`<wui-tabs
      .onTabChange=${this.onTabChange.bind(this)}
      .activeTab=${this.currentTab}
      .tabs=${e}
    ></wui-tabs>`}onTabChange(e){y.setAccountProp(`currentTab`,e,this.namespace)}onFundWalletClick(){g.push(`FundWallet`)}onSwapClick(){var e,t;if((e=this.network)!=null&&e.caipNetworkId&&!f.SWAP_SUPPORTED_NETWORKS.includes((t=this.network)==null?void 0:t.caipNetworkId))g.push(`UnsupportedChain`,{swapUnsupportedChain:!0});else{var n;x.sendEvent({type:`track`,event:`OPEN_SWAP`,properties:{network:((n=this.network)==null?void 0:n.caipNetworkId)||``,isSmartAccount:ae(y.state.activeChain)===ie.ACCOUNT_TYPES.SMART_ACCOUNT}}),g.push(`Swap`)}}getAuthData(){let e=c.getConnectedSocialProvider(),t=c.getConnectedSocialUsername(),n=v.getAuthConnector(),r=(n==null?void 0:n.provider.getEmail())??``;return{name:Ee.getAuthName({email:r,socialUsername:t,socialProvider:e}),icon:e??`mail`,iconSize:e?`xl`:`md`}}onGoToProfileWalletsView(){g.push(`ProfileWallets`)}onSendClick(){var e;x.sendEvent({type:`track`,event:`OPEN_SEND`,properties:{network:((e=this.network)==null?void 0:e.caipNetworkId)||``,isSmartAccount:ae(y.state.activeChain)===ie.ACCOUNT_TYPES.SMART_ACCOUNT}}),g.push(`WalletSend`)}};K.styles=Pn,Fn([E()],K.prototype,`watchTokenBalance`,void 0),Fn([E()],K.prototype,`network`,void 0),Fn([E()],K.prototype,`profileName`,void 0),Fn([E()],K.prototype,`address`,void 0),Fn([E()],K.prototype,`currentTab`,void 0),Fn([E()],K.prototype,`tokenBalance`,void 0),Fn([E()],K.prototype,`features`,void 0),Fn([E()],K.prototype,`namespace`,void 0),Fn([E()],K.prototype,`activeConnectorIds`,void 0),Fn([E()],K.prototype,`remoteFeatures`,void 0),K=Fn([D(`w3m-account-wallet-features-widget`)],K);var In=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Ln=class extends C{constructor(){super(),this.unsubscribe=[],this.namespace=y.state.activeChain,this.unsubscribe.push(y.subscribeKey(`activeChain`,e=>{this.namespace=e}))}render(){if(!this.namespace)return null;let e=v.getConnectorId(this.namespace),t=v.getAuthConnector();return j`
      ${t&&e===_.CONNECTOR_ID.AUTH?this.walletFeaturesTemplate():this.defaultTemplate()}
    `}walletFeaturesTemplate(){return j`<w3m-account-wallet-features-widget></w3m-account-wallet-features-widget>`}defaultTemplate(){return j`<w3m-account-default-widget></w3m-account-default-widget>`}};In([E()],Ln.prototype,`namespace`,void 0),Ln=In([D(`w3m-account-view`)],Ln);var Rn=O`
  wui-image {
    width: 24px;
    height: 24px;
    border-radius: ${({borderRadius:e})=>e[2]};
  }

  wui-image,
  .icon-box {
    width: 32px;
    height: 32px;
    border-radius: ${({borderRadius:e})=>e[2]};
  }

  wui-icon:not(.custom-icon, .icon-badge) {
    cursor: pointer;
  }

  .icon-box {
    position: relative;
    border-radius: ${({borderRadius:e})=>e[2]};
    background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
  }

  .icon-badge {
    position: absolute;
    top: 18px;
    left: 23px;
    z-index: 3;
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border: 2px solid ${({tokens:e})=>e.theme.backgroundPrimary};
    border-radius: 50%;
    padding: ${({spacing:e})=>e[`01`]};
  }

  .icon-badge {
    width: 8px;
    height: 8px;
  }
`,q=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},J=class extends C{constructor(){super(...arguments),this.address=``,this.profileName=``,this.content=[],this.alt=``,this.imageSrc=``,this.icon=void 0,this.iconSize=`md`,this.iconBadge=void 0,this.iconBadgeSize=`md`,this.buttonVariant=`neutral-primary`,this.enableMoreButton=!1,this.charsStart=4,this.charsEnd=6}render(){return j`
      <wui-flex flexDirection="column" rowgap="2">
        ${this.topTemplate()} ${this.bottomTemplate()}
      </wui-flex>
    `}topTemplate(){return j`
      <wui-flex alignItems="flex-start" justifyContent="space-between">
        ${this.imageOrIconTemplate()}
        <wui-icon-link
          variant="secondary"
          size="md"
          icon="copy"
          @click=${this.dispatchCopyEvent}
        ></wui-icon-link>
        <wui-icon-link
          variant="secondary"
          size="md"
          icon="externalLink"
          @click=${this.dispatchExternalLinkEvent}
        ></wui-icon-link>
        ${this.enableMoreButton?j`<wui-icon-link
              variant="secondary"
              size="md"
              icon="threeDots"
              @click=${this.dispatchMoreButtonEvent}
              data-testid="wui-active-profile-wallet-item-more-button"
            ></wui-icon-link>`:null}
      </wui-flex>
    `}bottomTemplate(){return j` <wui-flex flexDirection="column">${this.contentTemplate()}</wui-flex> `}imageOrIconTemplate(){return this.icon?j`
        <wui-flex flexGrow="1" alignItems="center">
          <wui-flex alignItems="center" justifyContent="center" class="icon-box">
            <wui-icon size="lg" color="default" name=${this.icon} class="custom-icon"></wui-icon>

            ${this.iconBadge?j`<wui-icon
                  color="accent-primary"
                  size="inherit"
                  name=${this.iconBadge}
                  class="icon-badge"
                ></wui-icon>`:null}
          </wui-flex>
        </wui-flex>
      `:j`
      <wui-flex flexGrow="1" alignItems="center">
        <wui-image objectFit="contain" src=${this.imageSrc} alt=${this.alt}></wui-image>
      </wui-flex>
    `}contentTemplate(){return this.content.length===0?null:j`
      <wui-flex flexDirection="column" rowgap="3">
        ${this.content.map(e=>this.labelAndTagTemplate(e))}
      </wui-flex>
    `}labelAndTagTemplate({address:e,profileName:t,label:n,description:r,enableButton:i,buttonType:a,buttonLabel:o,buttonVariant:s,tagVariant:c,tagLabel:l,alignItems:u=`flex-end`}){return j`
      <wui-flex justifyContent="space-between" alignItems=${u} columngap="1">
        <wui-flex flexDirection="column" rowgap="01">
          ${n?j`<wui-text variant="sm-medium" color="secondary">${n}</wui-text>`:null}

          <wui-flex alignItems="center" columngap="1">
            <wui-text variant="md-regular" color="primary">
              ${k.getTruncateString({string:t||e,charsStart:t?16:this.charsStart,charsEnd:t?0:this.charsEnd,truncate:t?`end`:`middle`})}
            </wui-text>

            ${c&&l?j`<wui-tag variant=${c} size="sm">${l}</wui-tag>`:null}
          </wui-flex>

          ${r?j`<wui-text variant="sm-regular" color="secondary">${r}</wui-text>`:null}
        </wui-flex>

        ${i?this.buttonTemplate({buttonType:a,buttonLabel:o,buttonVariant:s}):null}
      </wui-flex>
    `}buttonTemplate({buttonType:e,buttonLabel:t,buttonVariant:n}){return j`
      <wui-button
        size="sm"
        variant=${n}
        @click=${e===`disconnect`?this.dispatchDisconnectEvent.bind(this):this.dispatchSwitchEvent.bind(this)}
        data-testid=${e===`disconnect`?`wui-active-profile-wallet-item-disconnect-button`:`wui-active-profile-wallet-item-switch-button`}
      >
        ${t}
      </wui-button>
    `}dispatchDisconnectEvent(){this.dispatchEvent(new CustomEvent(`disconnect`,{bubbles:!0,composed:!0}))}dispatchSwitchEvent(){this.dispatchEvent(new CustomEvent(`switch`,{bubbles:!0,composed:!0}))}dispatchExternalLinkEvent(){this.dispatchEvent(new CustomEvent(`externalLink`,{bubbles:!0,composed:!0}))}dispatchMoreButtonEvent(){this.dispatchEvent(new CustomEvent(`more`,{bubbles:!0,composed:!0}))}dispatchCopyEvent(){this.dispatchEvent(new CustomEvent(`copy`,{bubbles:!0,composed:!0}))}};J.styles=[A,w,Rn],q([T()],J.prototype,`address`,void 0),q([T()],J.prototype,`profileName`,void 0),q([T({type:Array})],J.prototype,`content`,void 0),q([T()],J.prototype,`alt`,void 0),q([T()],J.prototype,`imageSrc`,void 0),q([T()],J.prototype,`icon`,void 0),q([T()],J.prototype,`iconSize`,void 0),q([T()],J.prototype,`iconBadge`,void 0),q([T()],J.prototype,`iconBadgeSize`,void 0),q([T()],J.prototype,`buttonVariant`,void 0),q([T({type:Boolean})],J.prototype,`enableMoreButton`,void 0),q([T({type:Number})],J.prototype,`charsStart`,void 0),q([T({type:Number})],J.prototype,`charsEnd`,void 0),J=q([D(`wui-active-profile-wallet-item`)],J);var zn=O`
  wui-image,
  .icon-box {
    width: 32px;
    height: 32px;
    border-radius: ${({borderRadius:e})=>e[2]};
  }

  .right-icon {
    cursor: pointer;
  }

  .icon-box {
    position: relative;
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
  }

  .icon-badge {
    position: absolute;
    top: 18px;
    left: 23px;
    z-index: 3;
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border: 2px solid ${({tokens:e})=>e.theme.backgroundPrimary};
    border-radius: 50%;
    padding: ${({spacing:e})=>e[`01`]};
  }

  .icon-badge {
    width: 8px;
    height: 8px;
  }
`,Y=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},X=class extends C{constructor(){super(...arguments),this.address=``,this.profileName=``,this.alt=``,this.buttonLabel=``,this.buttonVariant=`accent-primary`,this.imageSrc=``,this.icon=void 0,this.iconSize=`md`,this.iconBadgeSize=`md`,this.rightIcon=`signOut`,this.rightIconSize=`md`,this.loading=!1,this.charsStart=4,this.charsEnd=6}render(){return j`
      <wui-flex alignItems="center" columngap="2">
        ${this.imageOrIconTemplate()} ${this.labelAndDescriptionTemplate()}
        ${this.buttonActionTemplate()}
      </wui-flex>
    `}imageOrIconTemplate(){return this.icon?j`
        <wui-flex alignItems="center" justifyContent="center" class="icon-box">
          <wui-flex alignItems="center" justifyContent="center" class="icon-box">
            <wui-icon size="lg" color="default" name=${this.icon} class="custom-icon"></wui-icon>

            ${this.iconBadge?j`<wui-icon
                  color="default"
                  size="inherit"
                  name=${this.iconBadge}
                  class="icon-badge"
                ></wui-icon>`:null}
          </wui-flex>
        </wui-flex>
      `:j`<wui-image objectFit="contain" src=${this.imageSrc} alt=${this.alt}></wui-image>`}labelAndDescriptionTemplate(){return j`
      <wui-flex
        flexDirection="column"
        flexGrow="1"
        justifyContent="flex-start"
        alignItems="flex-start"
      >
        <wui-text variant="lg-regular" color="primary">
          ${k.getTruncateString({string:this.profileName||this.address,charsStart:this.profileName?16:this.charsStart,charsEnd:this.profileName?0:this.charsEnd,truncate:this.profileName?`end`:`middle`})}
        </wui-text>
      </wui-flex>
    `}buttonActionTemplate(){return j`
      <wui-flex columngap="1" alignItems="center" justifyContent="center">
        <wui-button
          size="sm"
          variant=${this.buttonVariant}
          .loading=${this.loading}
          @click=${this.handleButtonClick}
          data-testid="wui-inactive-profile-wallet-item-button"
        >
          ${this.buttonLabel}
        </wui-button>

        <wui-icon-link
          variant="secondary"
          size="md"
          icon=${M(this.rightIcon)}
          class="right-icon"
          @click=${this.handleIconClick}
        ></wui-icon-link>
      </wui-flex>
    `}handleButtonClick(){this.dispatchEvent(new CustomEvent(`buttonClick`,{bubbles:!0,composed:!0}))}handleIconClick(){this.dispatchEvent(new CustomEvent(`iconClick`,{bubbles:!0,composed:!0}))}};X.styles=[A,w,zn],Y([T()],X.prototype,`address`,void 0),Y([T()],X.prototype,`profileName`,void 0),Y([T()],X.prototype,`alt`,void 0),Y([T()],X.prototype,`buttonLabel`,void 0),Y([T()],X.prototype,`buttonVariant`,void 0),Y([T()],X.prototype,`imageSrc`,void 0),Y([T()],X.prototype,`icon`,void 0),Y([T()],X.prototype,`iconSize`,void 0),Y([T()],X.prototype,`iconBadge`,void 0),Y([T()],X.prototype,`iconBadgeSize`,void 0),Y([T()],X.prototype,`rightIcon`,void 0),Y([T()],X.prototype,`rightIconSize`,void 0),Y([T({type:Boolean})],X.prototype,`loading`,void 0),Y([T({type:Number})],X.prototype,`charsStart`,void 0),Y([T({type:Number})],X.prototype,`charsEnd`,void 0),X=Y([D(`wui-inactive-profile-wallet-item`)],X);var Bn={getAuthData(e){var t,n;let r=e.connectorId===_.CONNECTOR_ID.AUTH;if(!r)return{isAuth:!1,icon:void 0,iconSize:void 0,name:void 0};let i=(e==null||(t=e.auth)==null?void 0:t.name)??c.getConnectedSocialProvider(),a=(e==null||(n=e.auth)==null?void 0:n.username)??c.getConnectedSocialUsername(),o=v.getAuthConnector(),s=(o==null?void 0:o.provider.getEmail())??``;return{isAuth:!0,icon:i??`mail`,iconSize:i?`xl`:`md`,name:r?Ee.getAuthName({email:s,socialUsername:a,socialProvider:i}):void 0}}},Vn=O`
  :host {
    --connect-scroll--top-opacity: 0;
    --connect-scroll--bottom-opacity: 0;
  }

  .balance-amount {
    flex: 1;
  }

  .wallet-list {
    scrollbar-width: none;
    overflow-y: scroll;
    overflow-x: hidden;
    transition: opacity ${({easings:e})=>e[`ease-out-power-1`]}
      ${({durations:e})=>e.md};
    will-change: opacity;
    mask-image: linear-gradient(
      to bottom,
      rgba(0, 0, 0, calc(1 - var(--connect-scroll--top-opacity))) 0px,
      rgba(200, 200, 200, calc(1 - var(--connect-scroll--top-opacity))) 1px,
      black 40px,
      black calc(100% - 40px),
      rgba(155, 155, 155, calc(1 - var(--connect-scroll--bottom-opacity))) calc(100% - 1px),
      rgba(0, 0, 0, calc(1 - var(--connect-scroll--bottom-opacity))) 100%
    );
  }

  .active-wallets {
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[4]};
  }

  .active-wallets-box {
    height: 330px;
  }

  .empty-wallet-list-box {
    height: 400px;
  }

  .empty-box {
    width: 100%;
    padding: ${({spacing:e})=>e[4]};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[4]};
  }

  wui-separator {
    margin: ${({spacing:e})=>e[2]} 0 ${({spacing:e})=>e[2]} 0;
  }

  .active-connection {
    padding: ${({spacing:e})=>e[2]};
  }

  .recent-connection {
    padding: ${({spacing:e})=>e[2]} 0 ${({spacing:e})=>e[2]} 0;
  }

  @media (max-width: 430px) {
    .active-wallets-box,
    .empty-wallet-list-box {
      height: auto;
      max-height: clamp(360px, 470px, 80vh);
    }
  }
`,Z=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Hn={ADDRESS_DISPLAY:{START:4,END:6},BADGE:{SIZE:`md`,ICON:`lightbulb`},SCROLL_THRESHOLD:50,OPACITY_RANGE:[0,1]},Un={eip155:`ethereum`,solana:`solana`,bip122:`bitcoin`,ton:`ton`},Wn=[{namespace:`eip155`,icon:Un.eip155,label:`EVM`},{namespace:`solana`,icon:Un.solana,label:`Solana`},{namespace:`bip122`,icon:Un.bip122,label:`Bitcoin`},{namespace:`ton`,icon:Un.ton,label:`Ton`}],Gn={eip155:{title:`Add EVM Wallet`,description:`Add your first EVM wallet`},solana:{title:`Add Solana Wallet`,description:`Add your first Solana wallet`},bip122:{title:`Add Bitcoin Wallet`,description:`Add your first Bitcoin wallet`},ton:{title:`Add TON Wallet`,description:`Add your first TON wallet`}},Q=class extends C{constructor(){var e,t,n;super(),this.unsubscribers=[],this.currentTab=0,this.namespace=y.state.activeChain,this.namespaces=Array.from(y.state.chains.keys()),this.caipAddress=void 0,this.profileName=void 0,this.activeConnectorIds=v.state.activeConnectorIds,this.lastSelectedAddress=``,this.lastSelectedConnectorId=``,this.isSwitching=!1,this.caipNetwork=y.state.activeCaipNetwork,this.user=(e=y.getAccountData())==null?void 0:e.user,this.remoteFeatures=u.state.remoteFeatures,this.currentTab=this.namespace?this.namespaces.indexOf(this.namespace):0,this.caipAddress=(t=y.getAccountData(this.namespace))==null?void 0:t.caipAddress,this.profileName=(n=y.getAccountData(this.namespace))==null?void 0:n.profileName,this.unsubscribers.push(h.subscribeKey(`connections`,()=>this.onConnectionsChange()),h.subscribeKey(`recentConnections`,()=>this.requestUpdate()),v.subscribeKey(`activeConnectorIds`,e=>{this.activeConnectorIds=e}),y.subscribeKey(`activeCaipNetwork`,e=>this.caipNetwork=e),y.subscribeChainProp(`accountState`,e=>{this.user=e==null?void 0:e.user}),u.subscribeKey(`remoteFeatures`,e=>this.remoteFeatures=e)),this.chainListener=y.subscribeChainProp(`accountState`,e=>{this.caipAddress=e==null?void 0:e.caipAddress,this.profileName=e==null?void 0:e.profileName},this.namespace)}disconnectedCallback(){var e,t;this.unsubscribers.forEach(e=>e()),(e=this.resizeObserver)==null||e.disconnect(),this.removeScrollListener(),(t=this.chainListener)==null||t.call(this)}firstUpdated(){var e;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`.wallet-list`);if(!t)return;let n=()=>this.updateScrollOpacity(t);requestAnimationFrame(n),t.addEventListener(`scroll`,n),this.resizeObserver=new ResizeObserver(n),this.resizeObserver.observe(t),n()}render(){let e=this.namespace;if(!e)throw Error(`Namespace is not set`);return j`
      <wui-flex flexDirection="column" .padding=${[`0`,`4`,`4`,`4`]} gap="4">
        ${this.renderTabs()} ${this.renderHeader(e)} ${this.renderConnections(e)}
        ${this.renderAddConnectionButton(e)}
      </wui-flex>
    `}renderTabs(){let e=Wn.filter(e=>this.namespaces.includes(e.namespace));return e.length>1?j`
        <wui-tabs
          .onTabChange=${e=>this.handleTabChange(e)}
          .activeTab=${this.currentTab}
          .tabs=${e}
        ></wui-tabs>
      `:null}renderHeader(e){let t=this.getActiveConnections(e).flatMap(({accounts:e})=>e).length+ +!!this.caipAddress;return j`
      <wui-flex alignItems="center" columngap="1">
        <wui-icon
          size="sm"
          name=${Un[e]??Un.eip155}
        ></wui-icon>
        <wui-text color="secondary" variant="lg-regular"
          >${t>1?`Wallets`:`Wallet`}</wui-text
        >
        <wui-text
          color="primary"
          variant="lg-regular"
          class="balance-amount"
          data-testid="balance-amount"
        >
          ${t}
        </wui-text>
        <wui-link
          color="secondary"
          variant="secondary"
          @click=${()=>h.disconnect({namespace:e})}
          ?disabled=${!this.hasAnyConnections(e)}
          data-testid="disconnect-all-button"
        >
          Disconnect All
        </wui-link>
      </wui-flex>
    `}renderConnections(e){let t=this.hasAnyConnections(e);return j`
      <wui-flex flexDirection="column" class=${ue({"wallet-list":!0,"active-wallets-box":t,"empty-wallet-list-box":!t})} rowgap="3">
        ${t?this.renderActiveConnections(e):this.renderEmptyState(e)}
      </wui-flex>
    `}renderActiveConnections(e){let t=this.getActiveConnections(e),n=this.activeConnectorIds[e],r=this.getPlainAddress();return j`
      ${r||n||t.length>0?j`<wui-flex
            flexDirection="column"
            .padding=${[`4`,`0`,`4`,`0`]}
            class="active-wallets"
          >
            ${this.renderActiveProfile(e)} ${this.renderActiveConnectionsList(e)}
          </wui-flex>`:null}
      ${this.renderRecentConnections(e)}
    `}renderActiveProfile(e){let n=this.activeConnectorIds[e];if(!n)return null;let{connections:r}=oe.getConnectionsData(e),i=v.getConnectorById(n),o=a.getConnectorImage(i),s=this.getPlainAddress();if(!s)return null;let c=e===_.CHAIN.BITCOIN,l=Bn.getAuthData({connectorId:n,accounts:[]}),u=this.getActiveConnections(e).flatMap(e=>e.accounts).length>0,d=r.find(e=>e.connectorId===n),f=d==null?void 0:d.accounts.filter(e=>!t.isLowerCaseMatch(e.address,s));return j`
      <wui-flex flexDirection="column" .padding=${[`0`,`4`,`0`,`4`]}>
        <wui-active-profile-wallet-item
          address=${s}
          alt=${i==null?void 0:i.name}
          .content=${this.getProfileContent({address:s,connections:r,connectorId:n,namespace:e})}
          .charsStart=${Hn.ADDRESS_DISPLAY.START}
          .charsEnd=${Hn.ADDRESS_DISPLAY.END}
          .icon=${l.icon}
          .iconSize=${l.iconSize}
          .iconBadge=${this.isSmartAccount(s)?Hn.BADGE.ICON:void 0}
          .iconBadgeSize=${this.isSmartAccount(s)?Hn.BADGE.SIZE:void 0}
          imageSrc=${o}
          ?enableMoreButton=${l.isAuth}
          @copy=${()=>this.handleCopyAddress(s)}
          @disconnect=${()=>this.handleDisconnect(e,n)}
          @switch=${()=>{c&&d&&f!=null&&f[0]&&this.handleSwitchWallet(d,f[0].address,e)}}
          @externalLink=${()=>this.handleExternalLink(s)}
          @more=${()=>this.handleMore()}
          data-testid="wui-active-profile-wallet-item"
        ></wui-active-profile-wallet-item>
        ${u?j`<wui-separator></wui-separator>`:null}
      </wui-flex>
    `}renderActiveConnectionsList(e){let t=this.getActiveConnections(e);return t.length===0?null:j`
      <wui-flex flexDirection="column" .padding=${[`0`,`2`,`0`,`2`]}>
        ${this.renderConnectionList(t,!1,e)}
      </wui-flex>
    `}renderRecentConnections(e){let{recentConnections:t}=oe.getConnectionsData(e);return t.flatMap(e=>e.accounts).length===0?null:j`
      <wui-flex flexDirection="column" .padding=${[`0`,`2`,`0`,`2`]} rowGap="2">
        <wui-text color="secondary" variant="sm-medium" data-testid="recently-connected-text"
          >RECENTLY CONNECTED</wui-text
        >
        <wui-flex flexDirection="column" .padding=${[`0`,`2`,`0`,`2`]}>
          ${this.renderConnectionList(t,!0,e)}
        </wui-flex>
      </wui-flex>
    `}renderConnectionList(e,t,n){return e.filter(e=>e.accounts.length>0).map((e,r)=>{let i=v.getConnectorById(e.connectorId),o=a.getConnectorImage(i)??``,s=Bn.getAuthData(e);return e.accounts.map((i,a)=>{let c=r!==0||a!==0,l=this.isAccountLoading(e.connectorId,i.address);return j`
            <wui-flex flexDirection="column">
              ${c?j`<wui-separator></wui-separator>`:null}
              <wui-inactive-profile-wallet-item
                address=${i.address}
                alt=${e.connectorId}
                buttonLabel=${t?`Connect`:`Switch`}
                buttonVariant=${t?`neutral-secondary`:`accent-secondary`}
                rightIcon=${t?`bin`:`power`}
                rightIconSize="sm"
                class=${t?`recent-connection`:`active-connection`}
                data-testid=${t?`recent-connection`:`active-connection`}
                imageSrc=${o}
                .iconBadge=${this.isSmartAccount(i.address)?Hn.BADGE.ICON:void 0}
                .iconBadgeSize=${this.isSmartAccount(i.address)?Hn.BADGE.SIZE:void 0}
                .icon=${s.icon}
                .iconSize=${s.iconSize}
                .loading=${l}
                .showBalance=${!1}
                .charsStart=${Hn.ADDRESS_DISPLAY.START}
                .charsEnd=${Hn.ADDRESS_DISPLAY.END}
                @buttonClick=${()=>this.handleSwitchWallet(e,i.address,n)}
                @iconClick=${()=>this.handleWalletAction({connection:e,address:i.address,isRecentConnection:t,namespace:n})}
              ></wui-inactive-profile-wallet-item>
            </wui-flex>
          `})})}renderAddConnectionButton(e){if(!this.isMultiWalletEnabled()&&this.caipAddress||!this.hasAnyConnections(e))return null;let{title:t}=this.getChainLabelInfo(e);return j`
      <wui-list-item
        variant="icon"
        iconVariant="overlay"
        icon="plus"
        iconSize="sm"
        ?chevron=${!0}
        @click=${()=>this.handleAddConnection(e)}
        data-testid="add-connection-button"
      >
        <wui-text variant="md-medium" color="secondary">${t}</wui-text>
      </wui-list-item>
    `}renderEmptyState(e){let{title:t,description:n}=this.getChainLabelInfo(e);return j`
      <wui-flex alignItems="flex-start" class="empty-template" data-testid="empty-template">
        <wui-flex
          flexDirection="column"
          alignItems="center"
          justifyContent="center"
          rowgap="3"
          class="empty-box"
        >
          <wui-icon-box size="xl" icon="wallet" color="secondary"></wui-icon-box>

          <wui-flex flexDirection="column" alignItems="center" justifyContent="center" gap="1">
            <wui-text color="primary" variant="lg-regular" data-testid="empty-state-text"
              >No wallet connected</wui-text
            >
            <wui-text color="secondary" variant="md-regular" data-testid="empty-state-description"
              >${n}</wui-text
            >
          </wui-flex>

          <wui-link
            @click=${()=>this.handleAddConnection(e)}
            data-testid="empty-state-button"
            icon="plus"
          >
            ${t}
          </wui-link>
        </wui-flex>
      </wui-flex>
    `}handleTabChange(e){let t=this.namespaces[e];if(t){var n,r,i;(n=this.chainListener)==null||n.call(this),this.currentTab=this.namespaces.indexOf(t),this.namespace=t,this.caipAddress=(r=y.getAccountData(t))==null?void 0:r.caipAddress,this.profileName=(i=y.getAccountData(t))==null?void 0:i.profileName,this.chainListener=y.subscribeChainProp(`accountState`,e=>{this.caipAddress=e==null?void 0:e.caipAddress},t)}}async handleSwitchWallet(e,t,n){try{var r;this.isSwitching=!0,this.lastSelectedConnectorId=e.connectorId,this.lastSelectedAddress=t,((r=this.caipNetwork)==null?void 0:r.chainNamespace)!==n&&e!=null&&e.caipNetwork&&(v.setFilterByNamespace(n),await y.switchActiveNetwork(e==null?void 0:e.caipNetwork)),await h.switchConnection({connection:e,address:t,namespace:n,closeModalOnConnect:!1,onChange({hasSwitchedAccount:e,hasSwitchedWallet:t}){t?p.showSuccess(`Wallet switched`):e&&p.showSuccess(`Account switched`)}})}catch{p.showError(`Failed to switch wallet`)}finally{this.isSwitching=!1}}handleWalletAction(e){let{connection:t,address:n,isRecentConnection:r,namespace:i}=e;r?(c.deleteAddressFromConnection({connectorId:t.connectorId,address:n,namespace:i}),h.syncStorageConnections(),p.showSuccess(`Wallet deleted`)):this.handleDisconnect(i,t.connectorId)}async handleDisconnect(e,t){try{await h.disconnect({id:t,namespace:e}),p.showSuccess(`Wallet disconnected`)}catch{p.showError(`Failed to disconnect wallet`)}}handleCopyAddress(e){s.copyToClopboard(e),p.showSuccess(`Address copied`)}handleMore(){g.push(`AccountSettings`)}handleExternalLink(e){var t;let n=(t=this.caipNetwork)==null||(t=t.blockExplorers)==null?void 0:t.default.url;n&&s.openHref(`${n}/address/${e}`,`_blank`)}handleAddConnection(e){v.setFilterByNamespace(e),g.push(`Connect`,{addWalletForNamespace:e})}getChainLabelInfo(e){return Gn[e]??{title:`Add Wallet`,description:`Add your first wallet`}}isSmartAccount(e){var n;if(!this.namespace)return!1;let r=(n=this.user)==null||(n=n.accounts)==null?void 0:n.find(e=>e.type===`smartAccount`);return r&&e?t.isLowerCaseMatch(r.address,e):!1}getPlainAddress(){return this.caipAddress?s.getPlainAddress(this.caipAddress):void 0}getActiveConnections(e){let n=this.activeConnectorIds[e],{connections:r}=oe.getConnectionsData(e),[i]=r.filter(e=>t.isLowerCaseMatch(e.connectorId,n));if(!n)return r;let a=e===_.CHAIN.BITCOIN,{address:o}=this.caipAddress?te.parseCaipAddress(this.caipAddress):{},s=[...o?[o]:[]];return a&&i&&(s=i.accounts.map(e=>e.address)||[]),oe.excludeConnectorAddressFromConnections({connectorId:n,addresses:s,connections:r})}hasAnyConnections(e){let t=this.getActiveConnections(e),{recentConnections:n}=oe.getConnectionsData(e);return!!this.caipAddress||t.length>0||n.length>0}isAccountLoading(e,n){return t.isLowerCaseMatch(this.lastSelectedConnectorId,e)&&t.isLowerCaseMatch(this.lastSelectedAddress,n)&&this.isSwitching}getProfileContent(e){let{address:n,connections:r,connectorId:i,namespace:a}=e,[o]=r.filter(e=>t.isLowerCaseMatch(e.connectorId,i));if(a===_.CHAIN.BITCOIN&&o!=null&&o.accounts.every(e=>typeof e.type==`string`))return this.getBitcoinProfileContent(o.accounts,n);let s=Bn.getAuthData({connectorId:i,accounts:[]});return[{address:n,tagLabel:`Active`,tagVariant:`success`,enableButton:!0,profileName:this.profileName,buttonType:`disconnect`,buttonLabel:`Disconnect`,buttonVariant:`neutral-secondary`,...s.isAuth?{description:this.isSmartAccount(n)?`Smart Account`:`EOA Account`}:{}}]}getBitcoinProfileContent(e,n){let r=e.length>1,i=this.getPlainAddress();return e.map(e=>{let a=t.isLowerCaseMatch(e.address,i),o=`PAYMENT`;return e.type===`ordinal`&&(o=`ORDINALS`),{address:e.address,tagLabel:t.isLowerCaseMatch(e.address,n)?`Active`:void 0,tagVariant:t.isLowerCaseMatch(e.address,n)?`success`:void 0,enableButton:!0,...r?{label:o,alignItems:`flex-end`,buttonType:a?`disconnect`:`switch`,buttonLabel:a?`Disconnect`:`Switch`,buttonVariant:a?`neutral-secondary`:`accent-secondary`}:{alignItems:`center`,buttonType:`disconnect`,buttonLabel:`Disconnect`,buttonVariant:`neutral-secondary`}}})}removeScrollListener(){var e;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`.wallet-list`);t&&t.removeEventListener(`scroll`,()=>this.handleConnectListScroll())}handleConnectListScroll(){var e;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`.wallet-list`);t&&this.updateScrollOpacity(t)}isMultiWalletEnabled(){var e;return!!((e=this.remoteFeatures)!=null&&e.multiWallet)}updateScrollOpacity(e){e.style.setProperty(`--connect-scroll--top-opacity`,pe.interpolate([0,Hn.SCROLL_THRESHOLD],Hn.OPACITY_RANGE,e.scrollTop).toString()),e.style.setProperty(`--connect-scroll--bottom-opacity`,pe.interpolate([0,Hn.SCROLL_THRESHOLD],Hn.OPACITY_RANGE,e.scrollHeight-e.scrollTop-e.offsetHeight).toString())}onConnectionsChange(){if(this.isMultiWalletEnabled()&&this.namespace){let{connections:e}=oe.getConnectionsData(this.namespace);e.length===0&&g.reset(`ProfileWallets`)}this.requestUpdate()}};Q.styles=Vn,Z([E()],Q.prototype,`currentTab`,void 0),Z([E()],Q.prototype,`namespace`,void 0),Z([E()],Q.prototype,`namespaces`,void 0),Z([E()],Q.prototype,`caipAddress`,void 0),Z([E()],Q.prototype,`profileName`,void 0),Z([E()],Q.prototype,`activeConnectorIds`,void 0),Z([E()],Q.prototype,`lastSelectedAddress`,void 0),Z([E()],Q.prototype,`lastSelectedConnectorId`,void 0),Z([E()],Q.prototype,`isSwitching`,void 0),Z([E()],Q.prototype,`caipNetwork`,void 0),Z([E()],Q.prototype,`user`,void 0),Z([E()],Q.prototype,`remoteFeatures`,void 0),Q=Z([D(`w3m-profile-wallets-view`)],Q);var Kn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},qn=class extends C{constructor(){super(),this.unsubscribe=[],this.activeCaipNetwork=y.state.activeCaipNetwork,this.features=u.state.features,this.remoteFeatures=u.state.remoteFeatures,this.exchangesLoading=N.state.isLoading,this.exchanges=N.state.exchanges,this.unsubscribe.push(u.subscribeKey(`features`,e=>this.features=e),u.subscribeKey(`remoteFeatures`,e=>this.remoteFeatures=e),y.subscribeKey(`activeCaipNetwork`,e=>{this.activeCaipNetwork=e,this.setDefaultPaymentAsset()}),N.subscribeKey(`isLoading`,e=>this.exchangesLoading=e),N.subscribeKey(`exchanges`,e=>this.exchanges=e))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}async firstUpdated(){N.isPayWithExchangeSupported()&&(await this.setDefaultPaymentAsset(),await N.fetchExchanges())}render(){return j`
      <wui-flex flexDirection="column" .padding=${[`1`,`3`,`3`,`3`]} gap="2">
        ${this.onrampTemplate()} ${this.receiveTemplate()} ${this.depositFromExchangeTemplate()}
      </wui-flex>
    `}async setDefaultPaymentAsset(){if(!this.activeCaipNetwork)return;let e=await N.getAssetsForNetwork(this.activeCaipNetwork.caipNetworkId),t=e.find(e=>e.metadata.symbol===`USDC`)||e[0];t&&N.setPaymentAsset(t)}onrampTemplate(){var e;if(!this.activeCaipNetwork)return null;let t=(e=this.remoteFeatures)==null?void 0:e.onramp,n=f.ONRAMP_SUPPORTED_CHAIN_NAMESPACES.includes(this.activeCaipNetwork.chainNamespace);return!t||!n?null:j`
      <wui-list-item
        @click=${this.onBuyCrypto.bind(this)}
        icon="card"
        data-testid="wallet-features-onramp-button"
      >
        <wui-text variant="lg-regular" color="primary">Buy crypto</wui-text>
      </wui-list-item>
    `}depositFromExchangeTemplate(){return!this.activeCaipNetwork||!N.isPayWithExchangeSupported()?null:j`
      <wui-list-item
        @click=${this.onDepositFromExchange.bind(this)}
        icon="arrowBottomCircle"
        data-testid="wallet-features-deposit-from-exchange-button"
        ?loading=${this.exchangesLoading}
        ?disabled=${this.exchangesLoading||!this.exchanges.length}
      >
        <wui-text variant="lg-regular" color="primary">Deposit from exchange</wui-text>
      </wui-list-item>
    `}receiveTemplate(){var e;return(e=this.features)!=null&&e.receive?j`
      <wui-list-item
        @click=${this.onReceive.bind(this)}
        icon="qrCode"
        data-testid="wallet-features-receive-button"
      >
        <wui-text variant="lg-regular" color="primary">Receive funds</wui-text>
      </wui-list-item>
    `:null}onBuyCrypto(){g.push(`OnRampProviders`)}onReceive(){g.push(`WalletReceive`)}onDepositFromExchange(){var e;N.reset(),g.push(`PayWithExchange`,{redirectView:(e=g.state.data)==null?void 0:e.redirectView})}};Kn([E()],qn.prototype,`activeCaipNetwork`,void 0),Kn([E()],qn.prototype,`features`,void 0),Kn([E()],qn.prototype,`remoteFeatures`,void 0),Kn([E()],qn.prototype,`exchangesLoading`,void 0),Kn([E()],qn.prototype,`exchanges`,void 0),qn=Kn([D(`w3m-fund-wallet-view`)],qn);var Jn=O`
  button {
    display: flex;
    gap: ${({spacing:e})=>e[1]};
    padding: ${({spacing:e})=>e[4]};
    width: 100%;
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[4]};
    justify-content: center;
    align-items: center;
  }

  :host([data-size='sm']) button {
    padding: ${({spacing:e})=>e[2]};
    border-radius: ${({borderRadius:e})=>e[2]};
  }

  :host([data-size='md']) button {
    padding: ${({spacing:e})=>e[3]};
    border-radius: ${({borderRadius:e})=>e[3]};
  }

  button:hover {
    background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
  }

  button:disabled {
    opacity: 0.5;
  }
`,Yn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Xn=class extends C{constructor(){super(...arguments),this.text=``,this.disabled=!1,this.size=`lg`,this.icon=`copy`,this.tabIdx=void 0}render(){this.dataset.size=this.size;let e=`${this.size}-regular`;return j`
      <button ?disabled=${this.disabled} tabindex=${M(this.tabIdx)}>
        <wui-icon name=${this.icon} size=${this.size} color="default"></wui-icon>
        <wui-text align="center" variant=${e} color="primary">${this.text}</wui-text>
      </button>
    `}};Xn.styles=[A,w,Jn],Yn([T()],Xn.prototype,`text`,void 0),Yn([T({type:Boolean})],Xn.prototype,`disabled`,void 0),Yn([T()],Xn.prototype,`size`,void 0),Yn([T()],Xn.prototype,`icon`,void 0),Yn([T()],Xn.prototype,`tabIdx`,void 0),Xn=Yn([D(`wui-list-button`)],Xn);var Zn=O`
  wui-separator {
    margin: ${({spacing:e})=>e[3]} calc(${({spacing:e})=>e[3]} * -1);
    width: calc(100% + ${({spacing:e})=>e[3]} * 2);
  }

  wui-email-input {
    width: 100%;
  }

  form {
    width: 100%;
    display: block;
    position: relative;
  }

  wui-icon-link,
  wui-loading-spinner {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
  }

  wui-icon-link {
    right: ${({spacing:e})=>e[2]};
  }

  wui-loading-spinner {
    right: ${({spacing:e})=>e[3]};
  }

  wui-text {
    margin: ${({spacing:e})=>e[2]} ${({spacing:e})=>e[3]}
      ${({spacing:e})=>e[0]} ${({spacing:e})=>e[3]};
  }
`,Qn=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},$n=class extends C{constructor(){super(),this.unsubscribe=[],this.formRef=xe(),this.email=``,this.loading=!1,this.error=``,this.remoteFeatures=u.state.remoteFeatures,this.hasExceededUsageLimit=b.state.plan.hasExceededUsageLimit,this.unsubscribe.push(u.subscribeKey(`remoteFeatures`,e=>{this.remoteFeatures=e}),b.subscribeKey(`plan`,e=>this.hasExceededUsageLimit=e.hasExceededUsageLimit))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}firstUpdated(){var e;(e=this.formRef.value)==null||e.addEventListener(`keydown`,e=>{e.key===`Enter`&&this.onSubmitEmail(e)})}render(){let e=h.hasAnyConnection(_.CONNECTOR_ID.AUTH);return j`
      <form ${be(this.formRef)} @submit=${this.onSubmitEmail.bind(this)}>
        <wui-email-input
          @focus=${this.onFocusEvent.bind(this)}
          .disabled=${this.loading}
          @inputChange=${this.onEmailInputChange.bind(this)}
          tabIdx=${M(this.tabIdx)}
          ?disabled=${e||this.hasExceededUsageLimit}
        >
        </wui-email-input>

        ${this.submitButtonTemplate()}${this.loadingTemplate()}
        <input type="submit" hidden />
      </form>
      ${this.templateError()}
    `}submitButtonTemplate(){return!this.loading&&this.email.length>3?j`
          <wui-icon-link
            size="sm"
            icon="chevronRight"
            iconcolor="accent-100"
            @click=${this.onSubmitEmail.bind(this)}
          >
          </wui-icon-link>
        `:null}loadingTemplate(){return this.loading?j`<wui-loading-spinner size="md" color="accent-primary"></wui-loading-spinner>`:null}templateError(){return this.error?j`<wui-text variant="sm-medium" color="error">${this.error}</wui-text>`:null}onEmailInputChange(e){this.email=e.detail.trim(),this.error=``}async onSubmitEmail(e){if(!_e.isValidEmail(this.email)){de.open({displayMessage:le.ALERT_WARNINGS.INVALID_EMAIL.displayMessage},`warning`);return}if(!_.AUTH_CONNECTOR_SUPPORTED_CHAINS.find(e=>e===y.state.activeChain)){let e=y.getFirstCaipNetworkSupportsAuthConnector();if(e){g.push(`SwitchNetwork`,{network:e});return}}try{if(this.loading)return;this.loading=!0,e.preventDefault();let n=v.getAuthConnector();if(!n)throw Error(`w3m-email-login-widget: Auth connector not found`);let{action:r}=await n.provider.connectEmail({email:this.email});if(x.sendEvent({type:`track`,event:`EMAIL_SUBMITTED`}),r===`VERIFY_OTP`)x.sendEvent({type:`track`,event:`EMAIL_VERIFICATION_CODE_SENT`}),g.push(`EmailVerifyOtp`,{email:this.email});else if(r===`VERIFY_DEVICE`)g.push(`EmailVerifyDevice`,{email:this.email});else if(r===`CONNECT`){var t;let e=(t=this.remoteFeatures)==null?void 0:t.multiWallet;await h.connectExternal(n,y.state.activeChain),e?(g.replace(`ProfileWallets`),p.showSuccess(`New Wallet Added`)):g.replace(`Account`)}}catch(e){let t=s.parseError(e);t!=null&&t.includes(`Invalid email`)?this.error=`Invalid email. Try again.`:p.showError(e)}finally{this.loading=!1}}onFocusEvent(){x.sendEvent({type:`track`,event:`EMAIL_LOGIN_SELECTED`})}};$n.styles=Zn,Qn([T()],$n.prototype,`tabIdx`,void 0),Qn([E()],$n.prototype,`email`,void 0),Qn([E()],$n.prototype,`loading`,void 0),Qn([E()],$n.prototype,`error`,void 0),Qn([E()],$n.prototype,`remoteFeatures`,void 0),Qn([E()],$n.prototype,`hasExceededUsageLimit`,void 0),$n=Qn([D(`w3m-email-login-widget`)],$n);var er=O`
  :host {
    display: block;
    width: 100%;
  }

  button {
    width: 100%;
    height: 52px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[4]};
  }

  @media (hover: hover) {
    button:hover:enabled {
      background: ${({tokens:e})=>e.theme.foregroundSecondary};
    }
  }

  button:disabled {
    cursor: not-allowed;
    opacity: 0.5;
  }
`,tr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},nr=class extends C{constructor(){super(...arguments),this.logo=`google`,this.disabled=!1,this.tabIdx=void 0}render(){return j`
      <button ?disabled=${this.disabled} tabindex=${M(this.tabIdx)}>
        <wui-icon size="xxl" name=${this.logo}></wui-icon>
      </button>
    `}};nr.styles=[A,w,er],tr([T()],nr.prototype,`logo`,void 0),tr([T({type:Boolean})],nr.prototype,`disabled`,void 0),tr([T()],nr.prototype,`tabIdx`,void 0),nr=tr([D(`wui-logo-select`)],nr);var rr=O`
  wui-separator {
    margin: ${({spacing:e})=>e[3]} calc(${({spacing:e})=>e[3]} * -1)
      ${({spacing:e})=>e[3]} calc(${({spacing:e})=>e[3]} * -1);
    width: calc(100% + ${({spacing:e})=>e[3]} * 2);
  }
`,ir=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},ar=2,or=6,sr=class extends C{constructor(){super(),this.unsubscribe=[],this.walletGuide=`get-started`,this.tabIdx=void 0,this.connectors=v.state.connectors,this.remoteFeatures=u.state.remoteFeatures,this.authConnector=this.connectors.find(e=>e.type===`AUTH`),this.isPwaLoading=!1,this.hasExceededUsageLimit=b.state.plan.hasExceededUsageLimit,this.unsubscribe.push(v.subscribeKey(`connectors`,e=>{this.connectors=e,this.authConnector=this.connectors.find(e=>e.type===`AUTH`)}),u.subscribeKey(`remoteFeatures`,e=>this.remoteFeatures=e),b.subscribeKey(`plan`,e=>this.hasExceededUsageLimit=e.hasExceededUsageLimit))}connectedCallback(){super.connectedCallback(),this.handlePwaFrameLoad()}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return j`
      <wui-flex
        class="container"
        flexDirection="column"
        gap="2"
        data-testid="w3m-social-login-widget"
      >
        ${this.topViewTemplate()}${this.bottomViewTemplate()}
      </wui-flex>
    `}topViewTemplate(){var e;let t=this.walletGuide===`explore`,n=(e=this.remoteFeatures)==null?void 0:e.socials;return!n&&t?(n=f.DEFAULT_SOCIALS,this.renderTopViewContent(n)):n?this.renderTopViewContent(n):null}renderTopViewContent(e){return e.length===2?j` <wui-flex gap="2">
        ${e.slice(0,ar).map(e=>j`<wui-logo-select
              data-testid=${`social-selector-${e}`}
              @click=${()=>{this.onSocialClick(e)}}
              logo=${e}
              tabIdx=${M(this.tabIdx)}
              ?disabled=${this.isPwaLoading||this.hasConnection()}
            ></wui-logo-select>`)}
      </wui-flex>`:j` <wui-list-button
      data-testid=${`social-selector-${e[0]}`}
      @click=${()=>{this.onSocialClick(e[0])}}
      size="lg"
      icon=${M(e[0])}
      text=${`Continue with ${k.capitalize(e[0])}`}
      tabIdx=${M(this.tabIdx)}
      ?disabled=${this.isPwaLoading||this.hasConnection()}
    ></wui-list-button>`}bottomViewTemplate(){var e;let t=(e=this.remoteFeatures)==null?void 0:e.socials,n=this.walletGuide===`explore`;return(!this.authConnector||!t||t.length===0)&&n&&(t=f.DEFAULT_SOCIALS),!t||t.length<=ar?null:t&&t.length>or?j`<wui-flex gap="2">
        ${t.slice(1,5).map(e=>j`<wui-logo-select
              data-testid=${`social-selector-${e}`}
              @click=${()=>{this.onSocialClick(e)}}
              logo=${e}
              tabIdx=${M(this.tabIdx)}
              ?focusable=${this.tabIdx!==void 0&&this.tabIdx>=0}
              ?disabled=${this.isPwaLoading||this.hasConnection()}
            ></wui-logo-select>`)}
        <wui-logo-select
          logo="more"
          tabIdx=${M(this.tabIdx)}
          @click=${this.onMoreSocialsClick.bind(this)}
          ?disabled=${this.isPwaLoading||this.hasConnection()}
          data-testid="social-selector-more"
        ></wui-logo-select>
      </wui-flex>`:t?j`<wui-flex gap="2">
      ${t.slice(1,t.length).map(e=>j`<wui-logo-select
            data-testid=${`social-selector-${e}`}
            @click=${()=>{this.onSocialClick(e)}}
            logo=${e}
            tabIdx=${M(this.tabIdx)}
            ?focusable=${this.tabIdx!==void 0&&this.tabIdx>=0}
            ?disabled=${this.isPwaLoading||this.hasConnection()}
          ></wui-logo-select>`)}
    </wui-flex>`:null}onMoreSocialsClick(){g.push(`ConnectSocials`)}async onSocialClick(e){if(this.hasExceededUsageLimit){g.push(`UsageExceeded`);return}if(!_.AUTH_CONNECTOR_SUPPORTED_CHAINS.find(e=>e===y.state.activeChain)){let e=y.getFirstCaipNetworkSupportsAuthConnector();if(e){g.push(`SwitchNetwork`,{network:e});return}}e&&await Se(e)}async handlePwaFrameLoad(){if(s.isPWA()){this.isPwaLoading=!0;try{var e;((e=this.authConnector)==null?void 0:e.provider)instanceof ce&&await this.authConnector.provider.init()}catch(e){de.open({displayMessage:`Error loading embedded wallet in PWA`,debugMessage:e.message},`error`)}finally{this.isPwaLoading=!1}}}hasConnection(){return h.hasAnyConnection(_.CONNECTOR_ID.AUTH)}};sr.styles=rr,ir([T()],sr.prototype,`walletGuide`,void 0),ir([T()],sr.prototype,`tabIdx`,void 0),ir([E()],sr.prototype,`connectors`,void 0),ir([E()],sr.prototype,`remoteFeatures`,void 0),ir([E()],sr.prototype,`authConnector`,void 0),ir([E()],sr.prototype,`isPwaLoading`,void 0),ir([E()],sr.prototype,`hasExceededUsageLimit`,void 0),sr=ir([D(`w3m-social-login-widget`)],sr);var cr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},lr=class extends C{constructor(){super(...arguments),this.tabIdx=void 0}render(){return j`
      <wui-flex flexDirection="column" gap="2">
        <w3m-connector-list tabIdx=${M(this.tabIdx)}></w3m-connector-list>
        <w3m-all-wallets-widget tabIdx=${M(this.tabIdx)}></w3m-all-wallets-widget>
      </wui-flex>
    `}};cr([T()],lr.prototype,`tabIdx`,void 0),lr=cr([D(`w3m-wallet-login-list`)],lr);var ur=O`
  :host {
    --connect-scroll--top-opacity: 0;
    --connect-scroll--bottom-opacity: 0;
    --connect-mask-image: none;
  }

  .connect {
    max-height: clamp(360px, 470px, 80vh);
    scrollbar-width: none;
    overflow-y: scroll;
    overflow-x: hidden;
    transition: opacity ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: opacity;
    mask-image: var(--connect-mask-image);
  }

  .guide {
    transition: opacity ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: opacity;
  }

  .connect::-webkit-scrollbar {
    display: none;
  }

  .all-wallets {
    flex-flow: column;
  }

  .connect.disabled,
  .guide.disabled {
    opacity: 0.3;
    pointer-events: none;
    user-select: none;
  }

  wui-separator {
    margin: ${({spacing:e})=>e[3]} calc(${({spacing:e})=>e[3]} * -1);
    width: calc(100% + ${({spacing:e})=>e[3]} * 2);
  }
`,dr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},fr=470,$=class extends C{constructor(){var e,t;super(),this.unsubscribe=[],this.connectors=v.state.connectors,this.authConnector=this.connectors.find(e=>e.type===`AUTH`),this.features=u.state.features,this.remoteFeatures=u.state.remoteFeatures,this.enableWallets=u.state.enableWallets,this.noAdapters=y.state.noAdapters,this.walletGuide=`get-started`,this.checked=fe.state.isLegalCheckboxChecked,this.isEmailEnabled=((e=this.remoteFeatures)==null?void 0:e.email)&&!y.state.noAdapters,this.isSocialEnabled=((t=this.remoteFeatures)==null?void 0:t.socials)&&this.remoteFeatures.socials.length>0&&!y.state.noAdapters,this.isAuthEnabled=this.checkIfAuthEnabled(this.connectors),this.unsubscribe.push(v.subscribeKey(`connectors`,e=>{this.connectors=e,this.authConnector=this.connectors.find(e=>e.type===`AUTH`),this.isAuthEnabled=this.checkIfAuthEnabled(this.connectors)}),u.subscribeKey(`features`,e=>{this.features=e}),u.subscribeKey(`remoteFeatures`,e=>{this.remoteFeatures=e,this.setEmailAndSocialEnableCheck(this.noAdapters,this.remoteFeatures)}),u.subscribeKey(`enableWallets`,e=>this.enableWallets=e),y.subscribeKey(`noAdapters`,e=>this.setEmailAndSocialEnableCheck(e,this.remoteFeatures)),fe.subscribeKey(`isLegalCheckboxChecked`,e=>this.checked=e))}disconnectedCallback(){var e,t;this.unsubscribe.forEach(e=>e()),(e=this.resizeObserver)==null||e.disconnect();let n=(t=this.shadowRoot)==null?void 0:t.querySelector(`.connect`);n==null||n.removeEventListener(`scroll`,this.handleConnectListScroll.bind(this))}firstUpdated(){var e;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`.connect`);if(t){var n;requestAnimationFrame(this.handleConnectListScroll.bind(this)),t==null||t.addEventListener(`scroll`,this.handleConnectListScroll.bind(this)),this.resizeObserver=new ResizeObserver(()=>{this.handleConnectListScroll()}),(n=this.resizeObserver)==null||n.observe(t),this.handleConnectListScroll()}}render(){var e;let{termsConditionsUrl:t,privacyPolicyUrl:n}=u.state,r=(e=u.state.features)==null?void 0:e.legalCheckbox,i=!!(t||n)&&!!r&&this.walletGuide===`get-started`&&!this.checked,a={connect:!0,disabled:i},o=u.state.enableWalletGuide,s=this.enableWallets,c=this.isSocialEnabled||this.authConnector,l=i?-1:void 0;return j`
      <wui-flex flexDirection="column">
        ${this.legalCheckboxTemplate()}
        <wui-flex
          data-testid="w3m-connect-scroll-view"
          flexDirection="column"
          .padding=${[`0`,`0`,`4`,`0`]}
          class=${ue(a)}
        >
          <wui-flex
            class="connect-methods"
            flexDirection="column"
            gap="2"
            .padding=${c&&s&&o&&this.walletGuide===`get-started`?[`0`,`3`,`0`,`3`]:[`0`,`3`,`3`,`3`]}
          >
            ${this.renderConnectMethod(l)}
          </wui-flex>
        </wui-flex>
        ${this.reownBrandingTemplate()}
      </wui-flex>
    `}reownBrandingTemplate(){var e;return _e.hasFooter()||!((e=this.remoteFeatures)!=null&&e.reownBranding)?null:j`<wui-ux-by-reown></wui-ux-by-reown>`}setEmailAndSocialEnableCheck(e,t){this.isEmailEnabled=(t==null?void 0:t.email)&&!e,this.isSocialEnabled=(t==null?void 0:t.socials)&&t.socials.length>0&&!e,this.remoteFeatures=t,this.noAdapters=e}checkIfAuthEnabled(e){let t=e.filter(e=>e.type===ve.CONNECTOR_TYPE_AUTH).map(e=>e.chain);return _.AUTH_CONNECTOR_SUPPORTED_CHAINS.some(e=>t.includes(e))}renderConnectMethod(e){let t=P.getConnectOrderMethod(this.features,this.connectors);return j`${t.map((t,n)=>{switch(t){case`email`:return j`${this.emailTemplate(e)} ${this.separatorTemplate(n,`email`)}`;case`social`:return j`${this.socialListTemplate(e)}
          ${this.separatorTemplate(n,`social`)}`;case`wallet`:return j`${this.walletListTemplate(e)}
          ${this.separatorTemplate(n,`wallet`)}`;default:return null}})}`}checkMethodEnabled(e){switch(e){case`wallet`:return this.enableWallets;case`social`:return this.isSocialEnabled&&this.isAuthEnabled;case`email`:return this.isEmailEnabled&&this.isAuthEnabled;default:return null}}checkIsThereNextMethod(e){let t=P.getConnectOrderMethod(this.features,this.connectors)[e+1];if(t)return this.checkMethodEnabled(t)?t:this.checkIsThereNextMethod(e+1)}separatorTemplate(e,t){let n=this.checkIsThereNextMethod(e),r=this.walletGuide===`explore`;switch(t){case`wallet`:return this.enableWallets&&n&&!r?j`<wui-separator data-testid="wui-separator" text="or"></wui-separator>`:null;case`email`:{let e=n===`social`;return this.isAuthEnabled&&this.isEmailEnabled&&!e&&n?j`<wui-separator
              data-testid="w3m-email-login-or-separator"
              text="or"
            ></wui-separator>`:null}case`social`:{let e=n===`email`;return this.isAuthEnabled&&this.isSocialEnabled&&!e&&n?j`<wui-separator data-testid="wui-separator" text="or"></wui-separator>`:null}default:return null}}emailTemplate(e){return!this.isEmailEnabled||!this.isAuthEnabled?null:j`<w3m-email-login-widget tabIdx=${M(e)}></w3m-email-login-widget>`}socialListTemplate(e){return!this.isSocialEnabled||!this.isAuthEnabled?null:j`<w3m-social-login-widget
      walletGuide=${this.walletGuide}
      tabIdx=${M(e)}
    ></w3m-social-login-widget>`}walletListTemplate(e){var t,n;let r=this.enableWallets,i=((t=this.features)==null?void 0:t.emailShowWallets)===!1,a=(n=this.features)==null?void 0:n.collapseWallets,o=i||a;return!r||(s.isTelegram()&&(s.isSafari()||s.isIos())&&h.connectWalletConnect().catch(e=>({})),this.walletGuide===`explore`)?null:this.isAuthEnabled&&(this.isEmailEnabled||this.isSocialEnabled)&&o?j`<wui-list-button
        data-testid="w3m-collapse-wallets-button"
        tabIdx=${M(e)}
        @click=${this.onContinueWalletClick.bind(this)}
        text="Continue with a wallet"
      ></wui-list-button>`:j`<w3m-wallet-login-list tabIdx=${M(e)}></w3m-wallet-login-list>`}legalCheckboxTemplate(){return this.walletGuide===`explore`?null:j`<w3m-legal-checkbox data-testid="w3m-legal-checkbox"></w3m-legal-checkbox>`}handleConnectListScroll(){var e;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`.connect`);t&&(t.scrollHeight>fr?(t.style.setProperty(`--connect-mask-image`,`linear-gradient(
          to bottom,
          rgba(0, 0, 0, calc(1 - var(--connect-scroll--top-opacity))) 0px,
          rgba(200, 200, 200, calc(1 - var(--connect-scroll--top-opacity))) 1px,
          black 100px,
          black calc(100% - 100px),
          rgba(155, 155, 155, calc(1 - var(--connect-scroll--bottom-opacity))) calc(100% - 1px),
          rgba(0, 0, 0, calc(1 - var(--connect-scroll--bottom-opacity))) 100%
        )`),t.style.setProperty(`--connect-scroll--top-opacity`,pe.interpolate([0,50],[0,1],t.scrollTop).toString()),t.style.setProperty(`--connect-scroll--bottom-opacity`,pe.interpolate([0,50],[0,1],t.scrollHeight-t.scrollTop-t.offsetHeight).toString())):(t.style.setProperty(`--connect-mask-image`,`none`),t.style.setProperty(`--connect-scroll--top-opacity`,`0`),t.style.setProperty(`--connect-scroll--bottom-opacity`,`0`)))}onContinueWalletClick(){g.push(`ConnectWallets`)}};$.styles=ur,dr([E()],$.prototype,`connectors`,void 0),dr([E()],$.prototype,`authConnector`,void 0),dr([E()],$.prototype,`features`,void 0),dr([E()],$.prototype,`remoteFeatures`,void 0),dr([E()],$.prototype,`enableWallets`,void 0),dr([E()],$.prototype,`noAdapters`,void 0),dr([T()],$.prototype,`walletGuide`,void 0),dr([E()],$.prototype,`checked`,void 0),dr([E()],$.prototype,`isEmailEnabled`,void 0),dr([E()],$.prototype,`isSocialEnabled`,void 0),dr([E()],$.prototype,`isAuthEnabled`,void 0),$=dr([D(`w3m-connect-view`)],$);var pr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},mr=class extends F{constructor(){var e,t,n,r,i;if(super(),this.externalViewUnsubscribe=[],this.connectionsByNamespace=h.getConnections((e=this.connector)==null?void 0:e.chain),this.hasMultipleConnections=this.connectionsByNamespace.length>0,this.remoteFeatures=u.state.remoteFeatures,this.currentActiveConnectorId=v.state.activeConnectorIds[(t=this.connector)==null?void 0:t.chain],!this.connector)throw Error(`w3m-connecting-view: No connector provided`);let a=(n=this.connector)==null?void 0:n.chain;this.isAlreadyConnected(this.connector)&&(this.secondaryBtnLabel=void 0,this.label=`This account is already linked, change your account in ${this.connector.name}`,this.secondaryLabel=`To link a new account, open ${this.connector.name} and switch to the account you want to link`),x.sendEvent({type:`track`,event:`SELECT_WALLET`,properties:{name:this.connector.name??`Unknown`,platform:`browser`,displayIndex:(r=this.wallet)==null?void 0:r.display_index,walletRank:(i=this.wallet)==null?void 0:i.order,view:g.state.view}}),this.onConnect=this.onConnectProxy.bind(this),this.onAutoConnect=this.onConnectProxy.bind(this),this.isWalletConnect=!1,this.externalViewUnsubscribe.push(v.subscribeKey(`activeConnectorIds`,e=>{var t;let n=e[a],r=(t=this.remoteFeatures)==null?void 0:t.multiWallet,{redirectView:i}=g.state.data??{};n!==this.currentActiveConnectorId&&(this.hasMultipleConnections&&r?(g.replace(`ProfileWallets`),p.showSuccess(`New Wallet Added`)):i?g.replace(i):m.close())}),h.subscribeKey(`connections`,this.onConnectionsChange.bind(this)))}disconnectedCallback(){this.externalViewUnsubscribe.forEach(e=>e())}async onConnectProxy(){try{if(this.error=!1,this.connector){if(this.isAlreadyConnected(this.connector))return;(this.connector.id!==_.CONNECTOR_ID.COINBASE_SDK||!this.error)&&await h.connectExternal(this.connector,this.connector.chain)}}catch(e){e instanceof l&&e.originalName===d.PROVIDER_RPC_ERROR_NAME.USER_REJECTED_REQUEST?x.sendEvent({type:`track`,event:`USER_REJECTED`,properties:{message:e.message}}):x.sendEvent({type:`track`,event:`CONNECT_ERROR`,properties:{message:(e==null?void 0:e.message)??`Unknown`}}),this.error=!0}}onConnectionsChange(e){var n;if((n=this.connector)!=null&&n.chain&&e.get(this.connector.chain)&&this.isAlreadyConnected(this.connector)){var r;let n=e.get(this.connector.chain)??[],i=(r=this.remoteFeatures)==null?void 0:r.multiWallet;if(n.length===0)g.replace(`Connect`);else{let e=oe.getConnectionsByConnectorId(this.connectionsByNamespace,this.connector.id).flatMap(e=>e.accounts),r=oe.getConnectionsByConnectorId(n,this.connector.id).flatMap(e=>e.accounts);r.length===0?this.hasMultipleConnections&&i?(g.replace(`ProfileWallets`),p.showSuccess(`Wallet deleted`)):m.close():!e.every(e=>r.some(n=>t.isLowerCaseMatch(e.address,n.address)))&&i&&g.replace(`ProfileWallets`)}}}isAlreadyConnected(e){return!!e&&this.connectionsByNamespace.some(n=>t.isLowerCaseMatch(n.connectorId,e.id))}};mr=pr([D(`w3m-connecting-external-view`)],mr);var hr=S`
  wui-flex,
  wui-list-wallet {
    width: 100%;
  }
`,gr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},_r=class extends C{constructor(){super(),this.unsubscribe=[],this.activeConnector=v.state.activeConnector,this.unsubscribe.push(v.subscribeKey(`activeConnector`,e=>this.activeConnector=e))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){var e;return j`
      <wui-flex
        flexDirection="column"
        alignItems="center"
        .padding=${[`3`,`5`,`5`,`5`]}
        gap="5"
      >
        <wui-flex justifyContent="center" alignItems="center">
          <wui-wallet-image
            size="lg"
            imageSrc=${M(a.getConnectorImage(this.activeConnector))}
          ></wui-wallet-image>
        </wui-flex>
        <wui-flex
          flexDirection="column"
          alignItems="center"
          gap="2"
          .padding=${[`0`,`3`,`0`,`3`]}
        >
          <wui-text variant="lg-medium" color="primary">
            Select Chain for ${(e=this.activeConnector)==null?void 0:e.name}
          </wui-text>
          <wui-text align="center" variant="lg-regular" color="secondary"
            >Select which chain to connect to your multi chain wallet</wui-text
          >
        </wui-flex>
        <wui-flex
          flexGrow="1"
          flexDirection="column"
          alignItems="center"
          gap="2"
          .padding=${[`2`,`0`,`2`,`0`]}
        >
          ${this.networksTemplate()}
        </wui-flex>
      </wui-flex>
    `}networksTemplate(){var e;return(e=this.activeConnector)==null||(e=e.connectors)==null?void 0:e.map((e,t)=>{var n;return e.name?j`
            <w3m-list-wallet
              displayIndex=${t}
              imageSrc=${M(a.getChainImage(e.chain))}
              name=${_.CHAIN_NAME_MAP[e.chain]}
              @click=${()=>this.onConnector(e)}
              size="sm"
              data-testid="wui-list-chain-${e.chain}"
              rdnsId=${(n=e.explorerWallet)==null?void 0:n.rdns}
            ></w3m-list-wallet>
          `:null})}onConnector(e){var t,n;let r=(t=this.activeConnector)==null||(t=t.connectors)==null?void 0:t.find(t=>t.chain===e.chain),i=(n=g.state.data)==null?void 0:n.redirectView;if(!r){p.showError(`Failed to find connector`);return}if(r.id===`walletConnect`)s.isMobile()?g.push(`AllWallets`):g.push(`ConnectingWalletConnect`,{redirectView:i});else{var a;g.push(`ConnectingExternal`,{connector:r,redirectView:i,wallet:(a=this.activeConnector)==null?void 0:a.explorerWallet})}}};_r.styles=hr,gr([E()],_r.prototype,`activeConnector`,void 0),_r=gr([D(`w3m-connecting-multi-chain-view`)],_r);var vr=S`
  .continue-button-container {
    width: 100%;
  }
`,yr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},br=class extends C{constructor(){super(...arguments),this.loading=!1}render(){return j`
      <wui-flex
        flexDirection="column"
        alignItems="center"
        gap="6"
        .padding=${[`0`,`0`,`4`,`0`]}
      >
        ${this.onboardingTemplate()} ${this.buttonsTemplate()}
        <wui-link
          @click=${()=>{s.openHref(se.URLS.FAQ,`_blank`)}}
        >
          Learn more about names
          <wui-icon color="inherit" slot="iconRight" name="externalLink"></wui-icon>
        </wui-link>
      </wui-flex>
    `}onboardingTemplate(){return j` <wui-flex
      flexDirection="column"
      gap="6"
      alignItems="center"
      .padding=${[`0`,`6`,`0`,`6`]}
    >
      <wui-flex gap="3" alignItems="center" justifyContent="center">
        <wui-icon-box icon="id" size="xl" iconSize="xxl" color="default"></wui-icon-box>
      </wui-flex>
      <wui-flex flexDirection="column" alignItems="center" gap="3">
        <wui-text align="center" variant="lg-medium" color="primary">
          Choose your account name
        </wui-text>
        <wui-text align="center" variant="md-regular" color="primary">
          Finally say goodbye to 0x addresses, name your account to make it easier to exchange
          assets
        </wui-text>
      </wui-flex>
    </wui-flex>`}buttonsTemplate(){return j`<wui-flex
      .padding=${[`0`,`8`,`0`,`8`]}
      gap="3"
      class="continue-button-container"
    >
      <wui-button
        fullWidth
        .loading=${this.loading}
        size="lg"
        borderRadius="xs"
        @click=${this.handleContinue.bind(this)}
        >Choose name
      </wui-button>
    </wui-flex>`}handleContinue(){g.push(`RegisterAccountName`),x.sendEvent({type:`track`,event:`OPEN_ENS_FLOW`,properties:{isSmartAccount:ae(y.state.activeChain)===ie.ACCOUNT_TYPES.SMART_ACCOUNT}})}};br.styles=vr,yr([E()],br.prototype,`loading`,void 0),br=yr([D(`w3m-choose-account-name-view`)],br);var xr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Sr=`https://walletconnect.com/explorer`,Cr=class extends C{render(){return j`
      <wui-flex flexDirection="column" .padding=${[`0`,`3`,`3`,`3`]} gap="2">
        ${this.recommendedWalletsTemplate()}
        <w3m-list-wallet
          name="Explore all"
          showAllWallets
          walletIcon="allWallets"
          icon="externalLink"
          size="sm"
          @click=${()=>{s.openHref(`https://walletconnect.com/explorer?type=wallet`,`_blank`)}}
        ></w3m-list-wallet>
      </wui-flex>
    `}recommendedWalletsTemplate(){let{recommended:e,featured:t}=b.state,{customWallets:n}=u.state;return[...t,...n??[],...e].slice(0,4).map((e,t)=>j`
        <w3m-list-wallet
          displayIndex=${t}
          name=${e.name??`Unknown`}
          tagVariant="accent"
          size="sm"
          imageSrc=${M(a.getWalletImage(e))}
          @click=${()=>{this.onWalletClick(e)}}
        ></w3m-list-wallet>
      `)}onWalletClick(e){x.sendEvent({type:`track`,event:`GET_WALLET`,properties:{name:e.name,walletRank:void 0,explorerId:e.id,type:`homepage`}}),s.openHref(e.homepage??Sr,`_blank`)}};Cr=xr([D(`w3m-get-wallet-view`)],Cr);var wr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Tr=class extends C{constructor(){super(...arguments),this.data=[]}render(){return j`
      <wui-flex flexDirection="column" alignItems="center" gap="4">
        ${this.data.map(e=>j`
            <wui-flex flexDirection="column" alignItems="center" gap="5">
              <wui-flex flexDirection="row" justifyContent="center" gap="1">
                ${e.images.map(e=>j`<wui-visual size="sm" name=${e}></wui-visual>`)}
              </wui-flex>
            </wui-flex>
            <wui-flex flexDirection="column" alignItems="center" gap="1">
              <wui-text variant="md-regular" color="primary" align="center">${e.title}</wui-text>
              <wui-text variant="sm-regular" color="secondary" align="center"
                >${e.text}</wui-text
              >
            </wui-flex>
          `)}
      </wui-flex>
    `}};wr([T({type:Array})],Tr.prototype,`data`,void 0),Tr=wr([D(`w3m-help-widget`)],Tr);var Er=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Dr=[{images:[`login`,`profile`,`lock`],title:`One login for all of web3`,text:`Log in to any app by connecting your wallet. Say goodbye to countless passwords!`},{images:[`defi`,`nft`,`eth`],title:`A home for your digital assets`,text:`A wallet lets you store, send and receive digital assets like cryptocurrencies and NFTs.`},{images:[`browser`,`noun`,`dao`],title:`Your gateway to a new web`,text:`With your wallet, you can explore and interact with DeFi, NFTs, DAOs, and much more.`}],Or=class extends C{render(){return j`
      <wui-flex
        flexDirection="column"
        .padding=${[`6`,`5`,`5`,`5`]}
        alignItems="center"
        gap="5"
      >
        <w3m-help-widget .data=${Dr}></w3m-help-widget>
        <wui-button variant="accent-primary" size="md" @click=${this.onGetWallet.bind(this)}>
          <wui-icon color="inherit" slot="iconLeft" name="wallet"></wui-icon>
          Get a wallet
        </wui-button>
      </wui-flex>
    `}onGetWallet(){x.sendEvent({type:`track`,event:`CLICK_GET_WALLET_HELP`}),g.push(`GetWallet`)}};Or=Er([D(`w3m-what-is-a-wallet-view`)],Or);var kr=O`
  wui-flex {
    max-height: clamp(360px, 540px, 80vh);
    overflow: scroll;
    scrollbar-width: none;
    transition: opacity ${({durations:e})=>e.lg}
      ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: opacity;
  }
  wui-flex::-webkit-scrollbar {
    display: none;
  }
  wui-flex.disabled {
    opacity: 0.3;
    pointer-events: none;
    user-select: none;
  }
`,Ar=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},jr=class extends C{constructor(){super(),this.unsubscribe=[],this.checked=fe.state.isLegalCheckboxChecked,this.unsubscribe.push(fe.subscribeKey(`isLegalCheckboxChecked`,e=>{this.checked=e}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){var e;let{termsConditionsUrl:t,privacyPolicyUrl:n}=u.state,r=(e=u.state.features)==null?void 0:e.legalCheckbox,i=!!(t||n)&&!!r,a=i&&!this.checked,o=a?-1:void 0;return j`
      <w3m-legal-checkbox></w3m-legal-checkbox>
      <wui-flex
        flexDirection="column"
        .padding=${i?[`0`,`3`,`3`,`3`]:`3`}
        gap="2"
        class=${M(a?`disabled`:void 0)}
      >
        <w3m-wallet-login-list tabIdx=${M(o)}></w3m-wallet-login-list>
      </wui-flex>
    `}};jr.styles=kr,Ar([E()],jr.prototype,`checked`,void 0),jr=Ar([D(`w3m-connect-wallets-view`)],jr);var Mr=O`
  :host {
    display: block;
    width: 120px;
    height: 120px;
  }

  svg {
    width: 120px;
    height: 120px;
    fill: none;
    stroke: transparent;
    stroke-linecap: round;
  }

  use {
    stroke: ${e=>e.colors.accent100};
    stroke-width: 2px;
    stroke-dasharray: 54, 118;
    stroke-dashoffset: 172;
    animation: dash 1s linear infinite;
  }

  @keyframes dash {
    to {
      stroke-dashoffset: 0px;
    }
  }
`,Nr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Pr=class extends C{render(){return j`
      <svg viewBox="0 0 54 59">
        <path
          id="wui-loader-path"
          d="M17.22 5.295c3.877-2.277 5.737-3.363 7.72-3.726a11.44 11.44 0 0 1 4.12 0c1.983.363 3.844 1.45 7.72 3.726l6.065 3.562c3.876 2.276 5.731 3.372 7.032 4.938a11.896 11.896 0 0 1 2.06 3.63c.683 1.928.688 4.11.688 8.663v7.124c0 4.553-.005 6.735-.688 8.664a11.896 11.896 0 0 1-2.06 3.63c-1.3 1.565-3.156 2.66-7.032 4.937l-6.065 3.563c-3.877 2.276-5.737 3.362-7.72 3.725a11.46 11.46 0 0 1-4.12 0c-1.983-.363-3.844-1.449-7.72-3.726l-6.065-3.562c-3.876-2.276-5.731-3.372-7.032-4.938a11.885 11.885 0 0 1-2.06-3.63c-.682-1.928-.688-4.11-.688-8.663v-7.124c0-4.553.006-6.735.688-8.664a11.885 11.885 0 0 1 2.06-3.63c1.3-1.565 3.156-2.66 7.032-4.937l6.065-3.562Z"
        />
        <use xlink:href="#wui-loader-path"></use>
      </svg>
    `}};Pr.styles=[A,Mr],Pr=Nr([D(`wui-loading-hexagon`)],Pr);var Fr=S`
  @keyframes shake {
    0% {
      transform: translateX(0);
    }
    25% {
      transform: translateX(3px);
    }
    50% {
      transform: translateX(-3px);
    }
    75% {
      transform: translateX(3px);
    }
    100% {
      transform: translateX(0);
    }
  }

  wui-flex:first-child:not(:only-child) {
    position: relative;
  }

  wui-loading-hexagon {
    position: absolute;
  }

  wui-icon-box {
    position: absolute;
    right: 4px;
    bottom: 0;
    opacity: 0;
    transform: scale(0.5);
    z-index: 1;
  }

  wui-button {
    display: none;
  }

  [data-error='true'] wui-icon-box {
    opacity: 1;
    transform: scale(1);
  }

  [data-error='true'] > wui-flex:first-child {
    animation: shake 250ms cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
  }

  wui-button[data-retry='true'] {
    display: block;
    opacity: 1;
  }
`,Ir=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Lr=class extends C{constructor(){var e;super(),this.network=(e=g.state.data)==null?void 0:e.network,this.unsubscribe=[],this.showRetry=!1,this.error=!1}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}firstUpdated(){this.onSwitchNetwork()}render(){if(!this.network)throw Error(`w3m-network-switch-view: No network provided`);this.onShowRetry();let e=this.getLabel(),t=this.getSubLabel();return j`
      <wui-flex
        data-error=${this.error}
        flexDirection="column"
        alignItems="center"
        .padding=${[`10`,`5`,`10`,`5`]}
        gap="7"
      >
        <wui-flex justifyContent="center" alignItems="center">
          <wui-network-image
            size="lg"
            imageSrc=${M(a.getNetworkImage(this.network))}
          ></wui-network-image>

          ${this.error?null:j`<wui-loading-hexagon></wui-loading-hexagon>`}

          <wui-icon-box color="error" icon="close" size="sm"></wui-icon-box>
        </wui-flex>

        <wui-flex flexDirection="column" alignItems="center" gap="2">
          <wui-text align="center" variant="h6-regular" color="primary">${e}</wui-text>
          <wui-text align="center" variant="md-regular" color="secondary">${t}</wui-text>
        </wui-flex>

        <wui-button
          data-retry=${this.showRetry}
          variant="accent-primary"
          size="md"
          .disabled=${!this.error}
          @click=${this.onSwitchNetwork.bind(this)}
        >
          <wui-icon color="inherit" slot="iconLeft" name="refresh"></wui-icon>
          Try again
        </wui-button>
      </wui-flex>
    `}getSubLabel(){let e=v.getConnectorId(y.state.activeChain);return v.getAuthConnector()&&e===_.CONNECTOR_ID.AUTH?``:this.error?`Switch can be declined if chain is not supported by a wallet or previous request is still active`:`Accept connection request in your wallet`}getLabel(){let e=v.getConnectorId(y.state.activeChain);if(v.getAuthConnector()&&e===_.CONNECTOR_ID.AUTH){var t;return`Switching to ${((t=this.network)==null?void 0:t.name)??`Unknown`} network...`}return this.error?`Switch declined`:`Approve in wallet`}onShowRetry(){if(this.error&&!this.showRetry){var e;this.showRetry=!0;let t=(e=this.shadowRoot)==null?void 0:e.querySelector(`wui-button`);t==null||t.animate([{opacity:0},{opacity:1}],{fill:`forwards`,easing:`ease`})}}async onSwitchNetwork(){try{var e;this.error=!1,y.state.activeChain!==((e=this.network)==null?void 0:e.chainNamespace)&&y.setIsSwitchingNamespace(!0),this.network&&(await y.switchActiveNetwork(this.network),await i.isAuthenticated()&&g.goBack())}catch{this.error=!0}}};Lr.styles=Fr,Ir([E()],Lr.prototype,`showRetry`,void 0),Ir([E()],Lr.prototype,`error`,void 0),Lr=Ir([D(`w3m-network-switch-view`)],Lr);var Rr=O`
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
`,zr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Br=class extends C{constructor(){super(...arguments),this.imageSrc=void 0,this.name=`Ethereum`,this.disabled=!1}render(){return j`
      <button ?disabled=${this.disabled} tabindex=${M(this.tabIdx)}>
        <wui-flex gap="2" alignItems="center">
          ${this.imageTemplate()}
          <wui-text variant="lg-regular" color="primary">${this.name}</wui-text>
        </wui-flex>
        <wui-icon name="chevronRight" size="lg" color="default"></wui-icon>
      </button>
    `}imageTemplate(){return this.imageSrc?j`<wui-image ?boxed=${!0} src=${this.imageSrc}></wui-image>`:j`<wui-image
      ?boxed=${!0}
      icon="networkPlaceholder"
      size="lg"
      iconColor="default"
    ></wui-image>`}};Br.styles=[A,w,Rr],zr([T()],Br.prototype,`imageSrc`,void 0),zr([T()],Br.prototype,`name`,void 0),zr([T()],Br.prototype,`tabIdx`,void 0),zr([T({type:Boolean})],Br.prototype,`disabled`,void 0),Br=zr([D(`wui-list-network`)],Br);var Vr=S`
  .container {
    max-height: 360px;
    overflow: auto;
  }

  .container::-webkit-scrollbar {
    display: none;
  }
`,Hr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Ur=class extends C{constructor(){super(),this.unsubscribe=[],this.network=y.state.activeCaipNetwork,this.requestedCaipNetworks=y.getCaipNetworks(),this.search=``,this.onDebouncedSearch=s.debounce(e=>{this.search=e},100),this.unsubscribe.push(re.subscribeNetworkImages(()=>this.requestUpdate()),y.subscribeKey(`activeCaipNetwork`,e=>this.network=e),y.subscribe(()=>{this.requestedCaipNetworks=y.getAllRequestedCaipNetworks()}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return j`
      ${this.templateSearchInput()}
      <wui-flex
        class="container"
        .padding=${[`0`,`3`,`3`,`3`]}
        flexDirection="column"
        gap="2"
      >
        ${this.networksTemplate()}
      </wui-flex>
    `}templateSearchInput(){return j`
      <wui-flex gap="2" .padding=${[`0`,`3`,`3`,`3`]}>
        <wui-input-text
          @inputChange=${this.onInputChange.bind(this)}
          class="network-search-input"
          size="md"
          placeholder="Search network"
          icon="search"
        ></wui-input-text>
      </wui-flex>
    `}onInputChange(e){this.onDebouncedSearch(e.detail)}networksTemplate(){var e;let t=y.getAllApprovedCaipNetworkIds(),n=s.sortRequestedNetworks(t,this.requestedCaipNetworks);return this.filteredNetworks=this.search?n==null?void 0:n.filter(e=>{var t;return e==null||(t=e.name)==null?void 0:t.toLowerCase().includes(this.search.toLowerCase())}):n,(e=this.filteredNetworks)==null?void 0:e.map(e=>{var t;return j`
        <wui-list-network
          .selected=${((t=this.network)==null?void 0:t.id)===e.id}
          imageSrc=${M(a.getNetworkImage(e))}
          type="network"
          name=${e.name??e.id}
          @click=${()=>this.onSwitchNetwork(e)}
          .disabled=${y.isCaipNetworkDisabled(e)}
          data-testid=${`w3m-network-switch-${e.name??e.id}`}
        ></wui-list-network>
      `})}onSwitchNetwork(e){ee.onSwitchNetwork({network:e})}};Ur.styles=Vr,Hr([E()],Ur.prototype,`network`,void 0),Hr([E()],Ur.prototype,`requestedCaipNetworks`,void 0),Hr([E()],Ur.prototype,`filteredNetworks`,void 0),Hr([E()],Ur.prototype,`search`,void 0),Ur=Hr([D(`w3m-networks-view`)],Ur);var Wr=O`
  @keyframes shake {
    0% {
      transform: translateX(0);
    }
    25% {
      transform: translateX(3px);
    }
    50% {
      transform: translateX(-3px);
    }
    75% {
      transform: translateX(3px);
    }
    100% {
      transform: translateX(0);
    }
  }

  wui-flex:first-child:not(:only-child) {
    position: relative;
  }

  wui-loading-thumbnail {
    position: absolute;
  }

  wui-visual {
    border-radius: calc(
      ${({borderRadius:e})=>e[1]} * 9 - ${({borderRadius:e})=>e[3]}
    );
    position: relative;
    overflow: hidden;
  }

  wui-visual::after {
    content: '';
    display: block;
    width: 100%;
    height: 100%;
    position: absolute;
    inset: 0;
    border-radius: calc(
      ${({borderRadius:e})=>e[1]} * 9 - ${({borderRadius:e})=>e[3]}
    );
    box-shadow: inset 0 0 0 1px ${({tokens:e})=>e.core.glass010};
  }

  wui-icon-box {
    position: absolute;
    right: calc(${({spacing:e})=>e[1]} * -1);
    bottom: calc(${({spacing:e})=>e[1]} * -1);
    opacity: 0;
    transform: scale(0.5);
    transition:
      opacity ${({durations:e})=>e.lg} ${({easings:e})=>e[`ease-out-power-2`]},
      transform ${({durations:e})=>e.lg}
        ${({easings:e})=>e[`ease-out-power-2`]};
    will-change: opacity, transform;
  }

  wui-text[align='center'] {
    width: 100%;
    padding: 0px ${({spacing:e})=>e[4]};
  }

  [data-error='true'] wui-icon-box {
    opacity: 1;
    transform: scale(1);
  }

  [data-error='true'] > wui-flex:first-child {
    animation: shake 250ms ${({easings:e})=>e[`ease-out-power-2`]} both;
  }

  [data-retry='false'] wui-link {
    display: none;
  }

  [data-retry='true'] wui-link {
    display: block;
    opacity: 1;
  }

  wui-link {
    padding: ${({spacing:e})=>e[`01`]} ${({spacing:e})=>e[2]};
  }

  .capitalize {
    text-transform: capitalize;
  }
`,Gr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Kr={eip155:`eth`,solana:`solana`,bip122:`bitcoin`,polkadot:void 0},qr=class extends C{constructor(){var e,t;super(...arguments),this.unsubscribe=[],this.switchToChain=(e=g.state.data)==null?void 0:e.switchToChain,this.caipNetwork=(t=g.state.data)==null?void 0:t.network,this.activeChain=y.state.activeChain}firstUpdated(){this.unsubscribe.push(y.subscribeKey(`activeChain`,e=>this.activeChain=e))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){let e=this.switchToChain?_.CHAIN_NAME_MAP[this.switchToChain]:`supported`;if(!this.switchToChain)return null;let t=_.CHAIN_NAME_MAP[this.switchToChain];return j`
      <wui-flex
        flexDirection="column"
        alignItems="center"
        .padding=${[`4`,`2`,`2`,`2`]}
        gap="4"
      >
        <wui-flex justifyContent="center" flexDirection="column" alignItems="center" gap="2">
          <wui-visual
            size="md"
            name=${M(Kr[this.switchToChain])}
          ></wui-visual>
          <wui-flex gap="2" flexDirection="column" alignItems="center">
            <wui-text
              data-testid=${`w3m-switch-active-chain-to-${t}`}
              variant="lg-regular"
              color="primary"
              align="center"
              >Switch to <span class="capitalize">${t}</span></wui-text
            >
            <wui-text variant="md-regular" color="secondary" align="center">
              Connected wallet doesn't support connecting to ${e} chain. You
              need to connect with a different wallet.
            </wui-text>
          </wui-flex>
          <wui-button
            data-testid="w3m-switch-active-chain-button"
            size="md"
            @click=${this.switchActiveChain.bind(this)}
            >Switch</wui-button
          >
        </wui-flex>
      </wui-flex>
    `}async switchActiveChain(){this.switchToChain&&(y.setIsSwitchingNamespace(!0),v.setFilterByNamespace(this.switchToChain),this.caipNetwork?await y.switchActiveNetwork(this.caipNetwork):y.setActiveNamespace(this.switchToChain),g.reset(`Connect`))}};qr.styles=Wr,Gr([T()],qr.prototype,`activeChain`,void 0),qr=Gr([D(`w3m-switch-active-chain-view`)],qr);var Jr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},Yr=[{images:[`network`,`layers`,`system`],title:`The system’s nuts and bolts`,text:`A network is what brings the blockchain to life, as this technical infrastructure allows apps to access the ledger and smart contract services.`},{images:[`noun`,`defiAlt`,`dao`],title:`Designed for different uses`,text:`Each network is designed differently, and may therefore suit certain apps and experiences.`}],Xr=class extends C{render(){return j`
      <wui-flex
        flexDirection="column"
        .padding=${[`6`,`5`,`5`,`5`]}
        alignItems="center"
        gap="5"
      >
        <w3m-help-widget .data=${Yr}></w3m-help-widget>
        <wui-button
          variant="accent-primary"
          size="md"
          @click=${()=>{s.openHref(`https://ethereum.org/en/developers/docs/networks/`,`_blank`)}}
        >
          Learn more
          <wui-icon color="inherit" slot="iconRight" name="externalLink"></wui-icon>
        </wui-button>
      </wui-flex>
    `}};Xr=Jr([D(`w3m-what-is-a-network-view`)],Xr);var Zr=S`
  :host > wui-flex {
    max-height: clamp(360px, 540px, 80vh);
    overflow: scroll;
    scrollbar-width: none;
  }

  :host > wui-flex::-webkit-scrollbar {
    display: none;
  }
`,Qr=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},$r=class extends C{constructor(){var e;super(),this.swapUnsupportedChain=(e=g.state.data)==null?void 0:e.swapUnsupportedChain,this.unsubscribe=[],this.disconnecting=!1,this.remoteFeatures=u.state.remoteFeatures,this.unsubscribe.push(re.subscribeNetworkImages(()=>this.requestUpdate()),u.subscribeKey(`remoteFeatures`,e=>{this.remoteFeatures=e}))}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return j`
      <wui-flex class="container" flexDirection="column" gap="0">
        <wui-flex
          class="container"
          flexDirection="column"
          .padding=${[`3`,`5`,`2`,`5`]}
          alignItems="center"
          gap="5"
        >
          ${this.descriptionTemplate()}
        </wui-flex>

        <wui-flex flexDirection="column" padding="3" gap="2"> ${this.networksTemplate()} </wui-flex>

        <wui-separator text="or"></wui-separator>
        <wui-flex flexDirection="column" padding="3" gap="2">
          <wui-list-item
            variant="icon"
            iconVariant="overlay"
            icon="signOut"
            ?chevron=${!1}
            .loading=${this.disconnecting}
            @click=${this.onDisconnect.bind(this)}
            data-testid="disconnect-button"
          >
            <wui-text variant="md-medium" color="secondary">Disconnect</wui-text>
          </wui-list-item>
        </wui-flex>
      </wui-flex>
    `}descriptionTemplate(){return this.swapUnsupportedChain?j`
        <wui-text variant="sm-regular" color="secondary" align="center">
          The swap feature doesn’t support your current network. Switch to an available option to
          continue.
        </wui-text>
      `:j`
      <wui-text variant="sm-regular" color="secondary" align="center">
        This app doesn’t support your current network. Switch to an available option to continue.
      </wui-text>
    `}networksTemplate(){let e=y.getAllRequestedCaipNetworks(),t=y.getAllApprovedCaipNetworkIds(),n=s.sortRequestedNetworks(t,e);return(this.swapUnsupportedChain?n.filter(e=>f.SWAP_SUPPORTED_NETWORKS.includes(e.caipNetworkId)):n).map(e=>j`
        <wui-list-network
          imageSrc=${M(a.getNetworkImage(e))}
          name=${e.name??`Unknown`}
          @click=${()=>this.onSwitchNetwork(e)}
        >
        </wui-list-network>
      `)}async onDisconnect(){try{var e;this.disconnecting=!0;let t=y.state.activeChain,n=h.getConnections(t).length>0,r=t&&v.state.activeConnectorIds[t],i=(e=this.remoteFeatures)==null?void 0:e.multiWallet;await h.disconnect(i?{id:r,namespace:t}:{}),n&&i&&(g.push(`ProfileWallets`),p.showSuccess(`Wallet deleted`))}catch{x.sendEvent({type:`track`,event:`DISCONNECT_ERROR`,properties:{message:`Failed to disconnect`}}),p.showError(`Failed to disconnect`)}finally{this.disconnecting=!1}}async onSwitchNetwork(e){let t=y.getActiveCaipAddress(),n=y.getAllApprovedCaipNetworkIds();y.getNetworkProp(`supportsAllNetworks`,e.chainNamespace);let r=g.state.data;t?n!=null&&n.includes(e.caipNetworkId)?await y.switchActiveNetwork(e):g.push(`SwitchNetwork`,{...r,network:e}):t||(y.setActiveCaipNetwork(e),g.push(`Connect`))}};$r.styles=Zr,Qr([E()],$r.prototype,`disconnecting`,void 0),Qr([E()],$r.prototype,`remoteFeatures`,void 0),$r=Qr([D(`w3m-unsupported-chain-view`)],$r);var ei=O`
  wui-flex {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: ${({spacing:e})=>e[2]};
    border-radius: ${({borderRadius:e})=>e[4]};
    padding: ${({spacing:e})=>e[3]};
  }

  /* -- Types --------------------------------------------------------- */
  wui-flex[data-type='info'] {
    color: ${({tokens:e})=>e.theme.textSecondary};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
  }

  wui-flex[data-type='success'] {
    color: ${({tokens:e})=>e.core.textSuccess};
    background-color: ${({tokens:e})=>e.core.backgroundSuccess};
  }

  wui-flex[data-type='error'] {
    color: ${({tokens:e})=>e.core.textError};
    background-color: ${({tokens:e})=>e.core.backgroundError};
  }

  wui-flex[data-type='warning'] {
    color: ${({tokens:e})=>e.core.textWarning};
    background-color: ${({tokens:e})=>e.core.backgroundWarning};
  }

  wui-flex[data-type='info'] wui-icon-box {
    background-color: ${({tokens:e})=>e.theme.foregroundSecondary};
  }

  wui-flex[data-type='success'] wui-icon-box {
    background-color: ${({tokens:e})=>e.core.backgroundSuccess};
  }

  wui-flex[data-type='error'] wui-icon-box {
    background-color: ${({tokens:e})=>e.core.backgroundError};
  }

  wui-flex[data-type='warning'] wui-icon-box {
    background-color: ${({tokens:e})=>e.core.backgroundWarning};
  }

  wui-text {
    flex: 1;
  }
`,ti=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},ni=class extends C{constructor(){super(...arguments),this.icon=`externalLink`,this.text=``,this.type=`info`}render(){return j`
      <wui-flex alignItems="center" data-type=${this.type}>
        <wui-icon-box size="sm" color="inherit" icon=${this.icon}></wui-icon-box>
        <wui-text variant="md-regular" color="inherit">${this.text}</wui-text>
      </wui-flex>
    `}};ni.styles=[A,w,ei],ti([T()],ni.prototype,`icon`,void 0),ti([T()],ni.prototype,`text`,void 0),ti([T()],ni.prototype,`type`,void 0),ni=ti([D(`wui-banner`)],ni);var ri=S`
  :host > wui-flex {
    max-height: clamp(360px, 540px, 80vh);
    overflow: scroll;
    scrollbar-width: none;
  }

  :host > wui-flex::-webkit-scrollbar {
    display: none;
  }
`,ii=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},ai=class extends C{constructor(){super(),this.unsubscribe=[]}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return j` <wui-flex flexDirection="column" .padding=${[`2`,`3`,`3`,`3`]} gap="2">
      <wui-banner
        icon="warningCircle"
        text="You can only receive assets on these networks"
      ></wui-banner>
      ${this.networkTemplate()}
    </wui-flex>`}networkTemplate(){let e=y.getAllRequestedCaipNetworks(),t=y.getAllApprovedCaipNetworkIds(),n=y.state.activeCaipNetwork,r=y.checkIfSmartAccountEnabled(),i=s.sortRequestedNetworks(t,e);if(r&&ae(n==null?void 0:n.chainNamespace)===ie.ACCOUNT_TYPES.SMART_ACCOUNT){if(!n)return null;i=[n]}return i.filter(e=>e.chainNamespace===(n==null?void 0:n.chainNamespace)).map(e=>j`
        <wui-list-network
          imageSrc=${M(a.getNetworkImage(e))}
          name=${e.name??`Unknown`}
          ?transparent=${!0}
        >
        </wui-list-network>
      `)}};ai.styles=ri,ai=ii([D(`w3m-wallet-compatible-networks-view`)],ai);var oi=O`
  :host {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 56px;
    height: 56px;
    box-shadow: 0 0 0 8px ${({tokens:e})=>e.theme.borderPrimary};
    border-radius: ${({borderRadius:e})=>e[4]};
    overflow: hidden;
  }

  :host([data-border-radius-full='true']) {
    border-radius: 50px;
  }

  wui-icon {
    width: 32px;
    height: 32px;
  }
`,si=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},ci=class extends C{render(){return this.dataset.borderRadiusFull=this.borderRadiusFull?`true`:`false`,j`${this.templateVisual()}`}templateVisual(){return this.imageSrc?j`<wui-image src=${this.imageSrc} alt=${this.alt??``}></wui-image>`:j`<wui-icon
      data-parent-size="md"
      size="inherit"
      color="inherit"
      name="wallet"
    ></wui-icon>`}};ci.styles=[A,oi],si([T()],ci.prototype,`imageSrc`,void 0),si([T()],ci.prototype,`alt`,void 0),si([T({type:Boolean})],ci.prototype,`borderRadiusFull`,void 0),ci=si([D(`wui-visual-thumbnail`)],ci);var li=O`
  :host {
    display: flex;
    justify-content: center;
    gap: ${({spacing:e})=>e[4]};
  }

  wui-visual-thumbnail:nth-child(1) {
    z-index: 1;
  }
`,ui=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},di=class extends C{constructor(){var e,t;super(...arguments),this.dappImageUrl=(e=u.state.metadata)==null?void 0:e.icons,this.walletImageUrl=(t=y.getAccountData())==null||(t=t.connectedWalletInfo)==null?void 0:t.icon}firstUpdated(){var e;let t=(e=this.shadowRoot)==null?void 0:e.querySelectorAll(`wui-visual-thumbnail`);t!=null&&t[0]&&this.createAnimation(t[0],`translate(18px)`),t!=null&&t[1]&&this.createAnimation(t[1],`translate(-18px)`)}render(){var e;return j`
      <wui-visual-thumbnail
        ?borderRadiusFull=${!0}
        .imageSrc=${(e=this.dappImageUrl)==null?void 0:e[0]}
      ></wui-visual-thumbnail>
      <wui-visual-thumbnail .imageSrc=${this.walletImageUrl}></wui-visual-thumbnail>
    `}createAnimation(e,t){e.animate([{transform:`translateX(0px)`},{transform:t}],{duration:1600,easing:`cubic-bezier(0.56, 0, 0.48, 1)`,direction:`alternate`,iterations:1/0})}};di.styles=li,di=ui([D(`w3m-siwx-sign-message-thumbnails`)],di);var fi=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},pi=class extends C{constructor(){var e;super(...arguments),this.dappName=(e=u.state.metadata)==null?void 0:e.name,this.isCancelling=!1,this.isSigning=!1}render(){return j`
      <wui-flex justifyContent="center" .padding=${[`8`,`0`,`6`,`0`]}>
        <w3m-siwx-sign-message-thumbnails></w3m-siwx-sign-message-thumbnails>
      </wui-flex>
      <wui-flex .padding=${[`0`,`20`,`5`,`20`]} gap="3" justifyContent="space-between">
        <wui-text variant="lg-medium" align="center" color="primary"
          >${this.dappName??`Dapp`} needs to connect to your wallet</wui-text
        >
      </wui-flex>
      <wui-flex .padding=${[`0`,`10`,`4`,`10`]} gap="3" justifyContent="space-between">
        <wui-text variant="md-regular" align="center" color="secondary"
          >Sign this message to prove you own this wallet and proceed. Canceling will disconnect
          you.</wui-text
        >
      </wui-flex>
      <wui-flex .padding=${[`4`,`5`,`5`,`5`]} gap="3" justifyContent="space-between">
        <wui-button
          size="lg"
          borderRadius="xs"
          fullWidth
          variant="neutral-secondary"
          ?loading=${this.isCancelling}
          @click=${this.onCancel.bind(this)}
          data-testid="w3m-connecting-siwe-cancel"
        >
          ${this.isCancelling?`Cancelling...`:`Cancel`}
        </wui-button>
        <wui-button
          size="lg"
          borderRadius="xs"
          fullWidth
          variant="neutral-primary"
          @click=${this.onSign.bind(this)}
          ?loading=${this.isSigning}
          data-testid="w3m-connecting-siwe-sign"
        >
          ${this.isSigning?`Signing...`:`Sign`}
        </wui-button>
      </wui-flex>
    `}async onSign(){this.isSigning=!0;try{await i.requestSignMessage()}catch(e){if(e instanceof Error&&e.message.includes(`OTP is required`)){p.showError({message:`Something went wrong. We need to verify your account again.`}),g.replace(`DataCapture`);return}throw e}finally{this.isSigning=!1}}async onCancel(){this.isCancelling=!0,await i.cancelSignMessage().finally(()=>this.isCancelling=!1)}};fi([E()],pi.prototype,`isCancelling`,void 0),fi([E()],pi.prototype,`isSigning`,void 0),pi=fi([D(`w3m-siwx-sign-message-view`)],pi);var mi=e({AppKitAccountButton:()=>Vt,AppKitButton:()=>Gt,AppKitConnectButton:()=>Qt,AppKitNetworkButton:()=>sn,W3mAccountButton:()=>Bt,W3mAccountSettingsView:()=>mn,W3mAccountView:()=>Ln,W3mAllWalletsView:()=>Ft,W3mButton:()=>Wt,W3mChooseAccountNameView:()=>br,W3mConnectButton:()=>Zt,W3mConnectView:()=>$,W3mConnectWalletsView:()=>jr,W3mConnectingExternalView:()=>mr,W3mConnectingMultiChainView:()=>_r,W3mConnectingWcBasicView:()=>dt,W3mConnectingWcView:()=>lt,W3mDownloadsView:()=>Lt,W3mFooter:()=>he,W3mFundWalletView:()=>qn,W3mGetWalletView:()=>Cr,W3mNetworkButton:()=>on,W3mNetworkSwitchView:()=>Lr,W3mNetworksView:()=>Ur,W3mProfileWalletsView:()=>Q,W3mRouter:()=>ge,W3mSIWXSignMessageView:()=>pi,W3mSwitchActiveChainView:()=>qr,W3mUnsupportedChainView:()=>$r,W3mWalletCompatibleNetworksView:()=>ai,W3mWhatIsANetworkView:()=>Xr,W3mWhatIsAWalletView:()=>Or});export{Vt as a,Gt as i,sn as n,P as o,Qt as r,mi as t};
//# sourceMappingURL=_@reown_exports-qdmPDGxA.js.map