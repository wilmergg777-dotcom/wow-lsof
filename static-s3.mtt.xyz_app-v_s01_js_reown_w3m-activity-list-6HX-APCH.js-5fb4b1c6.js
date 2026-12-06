import{s as e}from"./_rolldown-runtime-BcKkbAw3.js";import{_r as t,c as n,l as r,s as i}from"./precache__fs-vendor-DCeMHgtA.js";import{I as a,P as o,g as s,k as c,l,n as u,p as d,y as f}from"./_@reown_ApiController-DC8zQm8u.js";import{_ as p,g as m,h,o as g,p as _,s as v,u as y,x as b}from"./_@reown_wui-text-CKmloy2v.js";import{t as x}from"./_lit_if-defined-BHWYjbUG.js";import"./_@reown_wui-image-CN3GxK6C.js";import"./_@reown_wui-icon-box-BCi5bYPB.js";import"./_@reown_wui-icon-box-DKc1ZPRA.js";import"./_@reown_wui-link-BsfvxObf.js";import"./_@reown_wui-shimmer-BB6NQQjj.js";var S=e(t()),C=e(r()),w=e(n()),T=e(i());S.default.extend(w.default),S.default.extend(T.default);var E={...C.default,name:`en-web3-modal`,relativeTime:{future:`in %s`,past:`%s ago`,s:`%d sec`,m:`1 min`,mm:`%d min`,h:`1 hr`,hh:`%d hrs`,d:`1 d`,dd:`%d d`,M:`1 mo`,MM:`%d mo`,y:`1 yr`,yy:`%d yr`}},D=[`January`,`February`,`March`,`April`,`May`,`June`,`July`,`August`,`September`,`October`,`November`,`December`];S.default.locale(`en-web3-modal`,E);var O={getMonthNameByIndex(e){return D[e]},getYear(e=new Date().toISOString()){return(0,S.default)(e).year()},getRelativeDateFromNow(e){return(0,S.default)(e).locale(`en-web3-modal`).fromNow(!0)},formatDate(e,t=`DD MMM`){return(0,S.default)(e).format(t)}},k=3,A=.1,j=[`receive`,`deposit`,`borrow`,`claim`],M=[`withdraw`,`repay`,`burn`],N={getTransactionGroupTitle(e,t){let n=O.getYear(),r=O.getMonthNameByIndex(t);return e===n?r:`${r} ${e}`},getTransactionImages(e){let[t]=e;return(e==null?void 0:e.length)>1?e.map(e=>this.getTransactionImage(e)):[this.getTransactionImage(t)]},getTransactionImage(e){return{type:N.getTransactionTransferTokenType(e),url:N.getTransactionImageURL(e)}},getTransactionImageURL(e){let t,n=!!(e!=null&&e.nft_info),r=!!(e!=null&&e.fungible_info);if(e&&n){var i;t=e==null||(i=e.nft_info)==null||(i=i.content)==null||(i=i.preview)==null?void 0:i.url}else if(e&&r){var a;t=e==null||(a=e.fungible_info)==null||(a=a.icon)==null?void 0:a.url}return t},getTransactionTransferTokenType(e){if(e!=null&&e.fungible_info)return`FUNGIBLE`;if(e!=null&&e.nft_info)return`NFT`},getTransactionDescriptions(e,t){var n;let r=e==null||(n=e.metadata)==null?void 0:n.operationType,i=t||(e==null?void 0:e.transfers),a=(i==null?void 0:i.length)>0,o=(i==null?void 0:i.length)>1,s=a&&(i==null?void 0:i.every(e=>!!(e!=null&&e.fungible_info))),[c,l]=i,u=this.getTransferDescription(c),d=this.getTransferDescription(l);if(!a)return(r===`send`||r===`receive`)&&s?(u=v.getTruncateString({string:e==null?void 0:e.metadata.sentFrom,charsStart:4,charsEnd:6,truncate:`middle`}),d=v.getTruncateString({string:e==null?void 0:e.metadata.sentTo,charsStart:4,charsEnd:6,truncate:`middle`}),[u,d]):[e.metadata.status];if(o)return i.map(e=>this.getTransferDescription(e));let f=``;return j.includes(r)?f=`+`:M.includes(r)&&(f=`-`),u=f.concat(u),[u]},getTransferDescription(e){let t=``;if(!e)return t;if(e!=null&&e.nft_info){var n;t=(e==null||(n=e.nft_info)==null?void 0:n.name)||`-`}else e!=null&&e.fungible_info&&(t=this.getFungibleTransferDescription(e)||`-`);return t},getFungibleTransferDescription(e){var t;return e?[this.getQuantityFixedValue(e==null?void 0:e.quantity.numeric),e==null||(t=e.fungible_info)==null?void 0:t.symbol].join(` `).trim():null},mergeTransfers(e){if((e==null?void 0:e.length)<=1)return e;let t=this.filterGasFeeTransfers(e).reduce((e,t)=>{var n;let r=t==null||(n=t.fungible_info)==null?void 0:n.name,i=e.find(({fungible_info:e,direction:n})=>r&&r===(e==null?void 0:e.name)&&n===t.direction);if(i){let e=Number(i.quantity.numeric)+Number(t.quantity.numeric);i.quantity.numeric=e.toString(),i.value=(i.value||0)+(t.value||0)}else e.push(t);return e},[]),n=t;return t.length>2&&(n=t.sort((e,t)=>(t.value||0)-(e.value||0)).slice(0,2)),n=n.sort((e,t)=>e.direction===`out`&&t.direction===`in`?-1:+(e.direction===`in`&&t.direction===`out`)),n},filterGasFeeTransfers(e){let t=e.reduce((e,t)=>{var n;let r=t==null||(n=t.fungible_info)==null?void 0:n.name;return r&&(e[r]||(e[r]=[]),e[r].push(t)),e},{}),n=[];return Object.values(t).forEach(e=>{if(e.length===1){let t=e[0];t&&n.push(t)}else{let t=e.filter(e=>e.direction===`in`),r=e.filter(e=>e.direction===`out`);if(t.length===1&&r.length===1){let i=t[0],a=r[0],o=!1;if(i&&a){let e=Number(i.quantity.numeric),t=Number(a.quantity.numeric);t<e*A?(n.push(i),o=!0):e<t*A&&(n.push(a),o=!0)}o||n.push(...e)}else{let t=this.filterGasFeesFromTokenGroup(e);n.push(...t)}}}),e.forEach(e=>{var t;e!=null&&(t=e.fungible_info)!=null&&t.name||n.push(e)}),n},filterGasFeesFromTokenGroup(e){if(e.length<=1)return e;let t=e.map(e=>Number(e.quantity.numeric)),n=Math.max(...t),r=Math.min(...t),i=.01;if(r<n*i)return e.filter(e=>Number(e.quantity.numeric)>=n*i);let a=e.filter(e=>e.direction===`in`),o=e.filter(e=>e.direction===`out`);if(a.length===1&&o.length===1){let e=a[0],t=o[0];if(e&&t){let n=Number(e.quantity.numeric),r=Number(t.quantity.numeric);if(r<n*A)return[e];if(n<r*A)return[t]}}return e},getQuantityFixedValue(e){return e?parseFloat(e).toFixed(k):null}},P;(function(e){e.approve=`approved`,e.bought=`bought`,e.borrow=`borrowed`,e.burn=`burnt`,e.cancel=`canceled`,e.claim=`claimed`,e.deploy=`deployed`,e.deposit=`deposited`,e.execute=`executed`,e.mint=`minted`,e.receive=`received`,e.repay=`repaid`,e.send=`sent`,e.sell=`sold`,e.stake=`staked`,e.trade=`swapped`,e.unstake=`unstaked`,e.withdraw=`withdrawn`})(P||={});var F=_`
  :host > wui-flex {
    display: flex;
    justify-content: center;
    align-items: center;
    position: relative;
    width: 40px;
    height: 40px;
    box-shadow: inset 0 0 0 1px ${({tokens:e})=>e.core.glass010};
    background-color: ${({tokens:e})=>e.core.glass010};
  }

  :host([data-no-images='true']) > wui-flex {
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
    border-radius: ${({borderRadius:e})=>e[3]} !important;
  }

  :host > wui-flex wui-image {
    display: block;
  }

  :host > wui-flex,
  :host > wui-flex wui-image,
  .swap-images-container,
  .swap-images-container.nft,
  wui-image.nft {
    border-top-left-radius: var(--local-left-border-radius);
    border-top-right-radius: var(--local-right-border-radius);
    border-bottom-left-radius: var(--local-left-border-radius);
    border-bottom-right-radius: var(--local-right-border-radius);
  }

  wui-icon {
    width: 20px;
    height: 20px;
  }

  .swap-images-container {
    position: relative;
    width: 40px;
    height: 40px;
    overflow: hidden;
  }

  .swap-images-container wui-image:first-child {
    position: absolute;
    width: 40px;
    height: 40px;
    top: 0;
    left: 0%;
    clip-path: inset(0px calc(50% + 2px) 0px 0%);
  }

  .swap-images-container wui-image:last-child {
    clip-path: inset(0px 0px 0px calc(50% + 2px));
  }

  wui-flex.status-box {
    position: absolute;
    right: 0;
    bottom: 0;
    transform: translate(20%, 20%);
    border-radius: ${({borderRadius:e})=>e[4]};
    background-color: ${({tokens:e})=>e.theme.backgroundPrimary};
    box-shadow: 0 0 0 2px ${({tokens:e})=>e.theme.backgroundPrimary};
    overflow: hidden;
    width: 16px;
    height: 16px;
  }
`,I=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},L=class extends p{constructor(){super(...arguments),this.images=[],this.secondImage={type:void 0,url:``}}render(){let[e,t]=this.images;this.images.length||(this.dataset.noImages=`true`);let n=(e==null?void 0:e.type)===`NFT`,r=t!=null&&t.url?t.type===`NFT`:n,i=n?`var(--apkt-borderRadius-3)`:`var(--apkt-borderRadius-5)`,a=r?`var(--apkt-borderRadius-3)`:`var(--apkt-borderRadius-5)`;return this.style.cssText=`
    --local-left-border-radius: ${i};
    --local-right-border-radius: ${a};
    `,b`<wui-flex> ${this.templateVisual()} ${this.templateIcon()} </wui-flex>`}templateVisual(){let[e,t]=this.images,n=e==null?void 0:e.type;return this.images.length===2&&(e!=null&&e.url||t!=null&&t.url)?b`<div class="swap-images-container">
        ${e!=null&&e.url?b`<wui-image src=${e.url} alt="Transaction image"></wui-image>`:null}
        ${t!=null&&t.url?b`<wui-image src=${t.url} alt="Transaction image"></wui-image>`:null}
      </div>`:e!=null&&e.url?b`<wui-image src=${e.url} alt="Transaction image"></wui-image>`:n===`NFT`?b`<wui-icon size="inherit" color="default" name="nftPlaceholder"></wui-icon>`:b`<wui-icon size="inherit" color="default" name="coinPlaceholder"></wui-icon>`}templateIcon(){let e=`accent-primary`,t;return t=this.getIcon(),this.status&&(e=this.getStatusColor()),t?b`
      <wui-flex alignItems="center" justifyContent="center" class="status-box">
        <wui-icon-box size="sm" color=${e} icon=${t}></wui-icon-box>
      </wui-flex>
    `:null}getDirectionIcon(){switch(this.direction){case`in`:return`arrowBottom`;case`out`:return`arrowTop`;default:return}}getIcon(){return this.onlyDirectionIcon?this.getDirectionIcon():this.type===`trade`?`swapHorizontal`:this.type===`approve`?`checkmark`:this.type===`cancel`?`close`:this.getDirectionIcon()}getStatusColor(){switch(this.status){case`confirmed`:return`success`;case`failed`:return`error`;case`pending`:return`inverse`;default:return`accent-primary`}}};L.styles=[F],I([m()],L.prototype,`type`,void 0),I([m()],L.prototype,`status`,void 0),I([m()],L.prototype,`direction`,void 0),I([m({type:Boolean})],L.prototype,`onlyDirectionIcon`,void 0),I([m({type:Array})],L.prototype,`images`,void 0),I([m({type:Object})],L.prototype,`secondImage`,void 0),L=I([g(`wui-transaction-visual`)],L);var R=_`
  :host {
    width: 100%;
  }

  :host > wui-flex:first-child {
    align-items: center;
    column-gap: ${({spacing:e})=>e[2]};
    padding: ${({spacing:e})=>e[1]} ${({spacing:e})=>e[2]};
    width: 100%;
  }

  :host > wui-flex:first-child wui-text:nth-child(1) {
    text-transform: capitalize;
  }

  wui-transaction-visual {
    width: 40px;
    height: 40px;
  }

  wui-flex {
    flex: 1;
  }

  :host wui-flex wui-flex {
    overflow: hidden;
  }

  :host .description-container wui-text span {
    word-break: break-all;
  }

  :host .description-container wui-text {
    overflow: hidden;
  }

  :host .description-separator-icon {
    margin: 0px 6px;
  }

  :host wui-text > span {
    overflow: hidden;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 1;
  }
`,z=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},B=class extends p{constructor(){super(...arguments),this.type=`approve`,this.onlyDirectionIcon=!1,this.images=[]}render(){return b`
      <wui-flex>
        <wui-transaction-visual
          .status=${this.status}
          direction=${x(this.direction)}
          type=${this.type}
          .onlyDirectionIcon=${this.onlyDirectionIcon}
          .images=${this.images}
        ></wui-transaction-visual>
        <wui-flex flexDirection="column" gap="1">
          <wui-text variant="lg-medium" color="primary">
            ${P[this.type]||this.type}
          </wui-text>
          <wui-flex class="description-container">
            ${this.templateDescription()} ${this.templateSecondDescription()}
          </wui-flex>
        </wui-flex>
        <wui-text variant="sm-medium" color="secondary"><span>${this.date}</span></wui-text>
      </wui-flex>
    `}templateDescription(){var e;let t=(e=this.descriptions)==null?void 0:e[0];return t?b`
          <wui-text variant="md-regular" color="secondary">
            <span>${t}</span>
          </wui-text>
        `:null}templateSecondDescription(){var e;let t=(e=this.descriptions)==null?void 0:e[1];return t?b`
          <wui-icon class="description-separator-icon" size="sm" name="arrowRight"></wui-icon>
          <wui-text variant="md-regular" color="secondary">
            <span>${t}</span>
          </wui-text>
        `:null}};B.styles=[y,R],z([m()],B.prototype,`type`,void 0),z([m({type:Array})],B.prototype,`descriptions`,void 0),z([m()],B.prototype,`date`,void 0),z([m({type:Boolean})],B.prototype,`onlyDirectionIcon`,void 0),z([m()],B.prototype,`status`,void 0),z([m()],B.prototype,`direction`,void 0),z([m({type:Array})],B.prototype,`images`,void 0),B=z([g(`wui-transaction-list-item`)],B);var V=_`
  wui-flex {
    position: relative;
    display: inline-flex;
    justify-content: center;
    align-items: center;
  }

  wui-image {
    border-radius: ${({borderRadius:e})=>e[128]};
  }

  .fallback-icon {
    color: ${({tokens:e})=>e.theme.iconInverse};
    border-radius: ${({borderRadius:e})=>e[3]};
    background-color: ${({tokens:e})=>e.theme.foregroundPrimary};
  }

  .direction-icon,
  .status-image {
    position: absolute;
    right: 0;
    bottom: 0;
    border-radius: ${({borderRadius:e})=>e[128]};
    border: 2px solid ${({tokens:e})=>e.theme.backgroundPrimary};
  }

  .direction-icon {
    padding: ${({spacing:e})=>e[`01`]};
    color: ${({tokens:e})=>e.core.iconSuccess};

    background-color: color-mix(
      in srgb,
      ${({tokens:e})=>e.core.textSuccess} 30%,
      ${({tokens:e})=>e.theme.backgroundPrimary} 70%
    );
  }

  /* -- Sizes --------------------------------------------------- */
  :host([data-size='sm']) > wui-image:not(.status-image),
  :host([data-size='sm']) > wui-flex {
    width: 24px;
    height: 24px;
  }

  :host([data-size='lg']) > wui-image:not(.status-image),
  :host([data-size='lg']) > wui-flex {
    width: 40px;
    height: 40px;
  }

  :host([data-size='sm']) .fallback-icon {
    height: 16px;
    width: 16px;
    padding: ${({spacing:e})=>e[1]};
  }

  :host([data-size='lg']) .fallback-icon {
    height: 32px;
    width: 32px;
    padding: ${({spacing:e})=>e[1]};
  }

  :host([data-size='sm']) .direction-icon,
  :host([data-size='sm']) .status-image {
    transform: translate(40%, 30%);
  }

  :host([data-size='lg']) .direction-icon,
  :host([data-size='lg']) .status-image {
    transform: translate(40%, 10%);
  }

  :host([data-size='sm']) .status-image {
    height: 14px;
    width: 14px;
  }

  :host([data-size='lg']) .status-image {
    height: 20px;
    width: 20px;
  }

  /* -- Crop effects --------------------------------------------------- */
  .swap-crop-left-image,
  .swap-crop-right-image {
    position: absolute;
    top: 0;
    bottom: 0;
  }

  .swap-crop-left-image {
    left: 0;
    clip-path: inset(0px calc(50% + 1.5px) 0px 0%);
  }

  .swap-crop-right-image {
    right: 0;
    clip-path: inset(0px 0px 0px calc(50% + 1.5px));
  }
`,H=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},U={sm:`xxs`,lg:`md`},W=class extends p{constructor(){super(...arguments),this.type=`approve`,this.size=`lg`,this.statusImageUrl=``,this.images=[]}render(){return b`<wui-flex>${this.templateVisual()} ${this.templateIcon()}</wui-flex>`}templateVisual(){switch(this.dataset.size=this.size,this.type){case`trade`:return this.swapTemplate();case`fiat`:return this.fiatTemplate();case`unknown`:return this.unknownTemplate();default:return this.tokenTemplate()}}swapTemplate(){let[e,t]=this.images;return this.images.length===2&&(e||t)?b`
        <wui-image class="swap-crop-left-image" src=${e} alt="Swap image"></wui-image>
        <wui-image class="swap-crop-right-image" src=${t} alt="Swap image"></wui-image>
      `:e?b`<wui-image src=${e} alt="Swap image"></wui-image>`:null}fiatTemplate(){return b`<wui-icon
      class="fallback-icon"
      size=${U[this.size]}
      name="dollar"
    ></wui-icon>`}unknownTemplate(){return b`<wui-icon
      class="fallback-icon"
      size=${U[this.size]}
      name="questionMark"
    ></wui-icon>`}tokenTemplate(){let[e]=this.images;return e?b`<wui-image src=${e} alt="Token image"></wui-image> `:b`<wui-icon
      class="fallback-icon"
      name=${this.type===`nft`?`image`:`coinPlaceholder`}
    ></wui-icon>`}templateIcon(){return this.statusImageUrl?b`<wui-image
        class="status-image"
        src=${this.statusImageUrl}
        alt="Status image"
      ></wui-image>`:b`<wui-icon
      class="direction-icon"
      size=${U[this.size]}
      name=${this.getTemplateIcon()}
    ></wui-icon>`}getTemplateIcon(){return this.type===`trade`?`arrowClockWise`:`arrowBottom`}};W.styles=[V],H([m()],W.prototype,`type`,void 0),H([m()],W.prototype,`size`,void 0),H([m()],W.prototype,`statusImageUrl`,void 0),H([m({type:Array})],W.prototype,`images`,void 0),W=H([g(`wui-transaction-thumbnail`)],W);var G=_`
  :host > wui-flex:first-child {
    gap: ${({spacing:e})=>e[2]};
    padding: ${({spacing:e})=>e[3]};
    width: 100%;
  }

  wui-flex {
    display: flex;
    flex: 1;
  }
`,K=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},q=class extends p{render(){return b`
      <wui-flex alignItems="center">
        <wui-shimmer width="40px" height="40px" rounded></wui-shimmer>
        <wui-flex flexDirection="column" gap="1">
          <wui-shimmer width="124px" height="16px" rounded></wui-shimmer>
          <wui-shimmer width="60px" height="14px" rounded></wui-shimmer>
        </wui-flex>
        <wui-shimmer width="24px" height="12px" rounded></wui-shimmer>
      </wui-flex>
    `}};q.styles=[y,G],q=K([g(`wui-transaction-list-item-loader`)],q);var J=_`
  :host {
    min-height: 100%;
  }

  .group-container[last-group='true'] {
    padding-bottom: ${({spacing:e})=>e[3]};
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

  .emptyContainer {
    height: 100%;
  }
`,Y=function(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a},X=`last-transaction`,Z=7,Q=class extends p{constructor(){super(),this.unsubscribe=[],this.paginationObserver=void 0,this.page=`activity`,this.caipAddress=u.state.activeCaipAddress,this.transactionsByYear=l.state.transactionsByYear,this.loading=l.state.loading,this.empty=l.state.empty,this.next=l.state.next,l.clearCursor(),this.unsubscribe.push(u.subscribeKey(`activeCaipAddress`,e=>{e&&this.caipAddress!==e&&(l.resetTransactions(),l.fetchTransactions(e)),this.caipAddress=e}),u.subscribeKey(`activeCaipNetwork`,()=>{this.updateTransactionView()}),l.subscribe(e=>{this.transactionsByYear=e.transactionsByYear,this.loading=e.loading,this.empty=e.empty,this.next=e.next}))}firstUpdated(){this.updateTransactionView(),this.createPaginationObserver()}updated(){this.setPaginationObserver()}disconnectedCallback(){this.unsubscribe.forEach(e=>e())}render(){return b` ${this.empty?null:this.templateTransactionsByYear()}
    ${this.loading?this.templateLoading():null}
    ${!this.loading&&this.empty?this.templateEmpty():null}`}updateTransactionView(){l.resetTransactions(),this.caipAddress&&l.fetchTransactions(a.getPlainAddress(this.caipAddress))}templateTransactionsByYear(){return Object.keys(this.transactionsByYear).sort().reverse().map(e=>{let t=parseInt(e,10),n=Array(12).fill(null).map((e,n)=>{var r;return{groupTitle:N.getTransactionGroupTitle(t,n),transactions:(r=this.transactionsByYear[t])==null?void 0:r[n]}}).filter(({transactions:e})=>e).reverse();return n.map(({groupTitle:e,transactions:t},r)=>{let i=r===n.length-1;return t?b`
          <wui-flex
            flexDirection="column"
            class="group-container"
            last-group="${i?`true`:`false`}"
            data-testid="month-indexes"
          >
            <wui-flex
              alignItems="center"
              flexDirection="row"
              .padding=${[`2`,`3`,`3`,`3`]}
            >
              <wui-text variant="md-medium" color="secondary" data-testid="group-title">
                ${e}
              </wui-text>
            </wui-flex>
            <wui-flex flexDirection="column" gap="2">
              ${this.templateTransactions(t,i)}
            </wui-flex>
          </wui-flex>
        `:null})})}templateRenderTransaction(e,t){let{date:n,descriptions:r,direction:i,images:a,status:o,type:s,transfers:c,isAllNFT:l}=this.getTransactionListItemProps(e);return b`
      <wui-transaction-list-item
        date=${n}
        .direction=${i}
        id=${t&&this.next?X:``}
        status=${o}
        type=${s}
        .images=${a}
        .onlyDirectionIcon=${l||c.length===1}
        .descriptions=${r}
      ></wui-transaction-list-item>
    `}templateTransactions(e,t){return e.map((n,r)=>{let i=t&&r===e.length-1;return b`${this.templateRenderTransaction(n,i)}`})}emptyStateActivity(){return b`<wui-flex
      class="emptyContainer"
      flexGrow="1"
      flexDirection="column"
      justifyContent="center"
      alignItems="center"
      .padding=${[`10`,`5`,`10`,`5`]}
      gap="5"
      data-testid="empty-activity-state"
    >
      <wui-icon-box color="default" icon="wallet" size="xl"></wui-icon-box>
      <wui-flex flexDirection="column" alignItems="center" gap="2">
        <wui-text align="center" variant="lg-medium" color="primary">No Transactions yet</wui-text>
        <wui-text align="center" variant="lg-regular" color="secondary"
          >Start trading on dApps <br />
          to grow your wallet!</wui-text
        >
      </wui-flex>
    </wui-flex>`}emptyStateAccount(){return b`<wui-flex
      class="contentContainer"
      alignItems="center"
      justifyContent="center"
      flexDirection="column"
      gap="4"
      data-testid="empty-account-state"
    >
      <wui-icon-box icon="swapHorizontal" size="lg" color="default"></wui-icon-box>
      <wui-flex
        class="textContent"
        gap="2"
        flexDirection="column"
        justifyContent="center"
        flexDirection="column"
      >
        <wui-text variant="md-regular" align="center" color="primary">No activity yet</wui-text>
        <wui-text variant="sm-regular" align="center" color="secondary"
          >Your next transactions will appear here</wui-text
        >
      </wui-flex>
      <wui-link @click=${this.onReceiveClick.bind(this)}>Trade</wui-link>
    </wui-flex>`}templateEmpty(){return this.page===`account`?b`${this.emptyStateAccount()}`:b`${this.emptyStateActivity()}`}templateLoading(){return this.page===`activity`?Array(Z).fill(b` <wui-transaction-list-item-loader></wui-transaction-list-item-loader> `).map(e=>e):null}onReceiveClick(){s.push(`WalletReceive`)}createPaginationObserver(){let{projectId:e}=o.state;this.paginationObserver=new IntersectionObserver(([t])=>{t!=null&&t.isIntersecting&&!this.loading&&(l.fetchTransactions(a.getPlainAddress(this.caipAddress)),f.sendEvent({type:`track`,event:`LOAD_MORE_TRANSACTIONS`,properties:{address:a.getPlainAddress(this.caipAddress),projectId:e,cursor:this.next,isSmartAccount:d(u.state.activeChain)===c.ACCOUNT_TYPES.SMART_ACCOUNT}}))},{}),this.setPaginationObserver()}setPaginationObserver(){var e,t;(e=this.paginationObserver)==null||e.disconnect();let n=(t=this.shadowRoot)==null?void 0:t.querySelector(`#${X}`);if(n){var r;(r=this.paginationObserver)==null||r.observe(n)}}getTransactionListItemProps(e){var t,n,r;let i=O.formatDate(e==null||(t=e.metadata)==null?void 0:t.minedAt),a=N.mergeTransfers(e==null?void 0:e.transfers),o=N.getTransactionDescriptions(e,a),s=a==null?void 0:a[0],c=!!s&&(a==null?void 0:a.every(e=>!!e.nft_info)),l=N.getTransactionImages(a);return{date:i,direction:s==null?void 0:s.direction,descriptions:o,isAllNFT:c,images:l,status:(n=e.metadata)==null?void 0:n.status,transfers:a,type:(r=e.metadata)==null?void 0:r.operationType}}};Q.styles=J,Y([m()],Q.prototype,`page`,void 0),Y([h()],Q.prototype,`caipAddress`,void 0),Y([h()],Q.prototype,`transactionsByYear`,void 0),Y([h()],Q.prototype,`loading`,void 0),Y([h()],Q.prototype,`empty`,void 0),Y([h()],Q.prototype,`next`,void 0),Q=Y([g(`w3m-activity-list`)],Q);
//# sourceMappingURL=_@reown_w3m-activity-list-6HX-APCH.js.map