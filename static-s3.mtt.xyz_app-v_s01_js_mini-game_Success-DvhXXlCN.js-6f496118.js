import{s as e}from"./_rolldown-runtime-BcKkbAw3.js";import{n as t}from"./precache__antd_fs-antd-context-leaf-CMNFhDag.js";import{Ep as n}from"./precache_shared_fs-shared-Bdz8dDmY.js";import{ir as r,or as i}from"./precache__@babel_fs-tiny-shared-C3tsQ9RG.js";import{j as a}from"./precache__react-dom_fs-react-CURr6IY9.js";import{n as o}from"./mini-game_context-CBuEfem1.js";var s=e(t()),c=e(r()),l=a(),u=5,d=3,f=({autoClose:e=!0,message:t,description:n,icon:r,onClose:a,onRemove:o,variant:c=`success`})=>{let u=(0,s.useRef)(a),d=(0,s.useRef)(o);return u.current=a,d.current=o,(0,s.useEffect)(()=>{if(!e)return;let t=setTimeout(()=>{var e;(e=u.current)==null||e.call(u),d.current()},3e3);return()=>clearTimeout(t)},[e]),(0,l.jsxs)(`div`,{className:i(`rollbit-notification-item tw-relative tw-overflow-hidden tw-rounded-[10px] tw-bg-[#272727] tw-p-[10px_10px_16px] tw-shadow-[0_3px_6px_rgba(0,0,0,0.5)] tw-w-[304px]`,`mobile:tw-w-full`),children:[(0,l.jsx)(`button`,{type:`button`,onClick:e=>{var t;e.preventDefault(),e.stopPropagation(),(t=u.current)==null||t.call(u),d.current()},className:`tw-pointer-events-auto tw-absolute tw-right-6 tw-top-6 tw-z-50 tw-flex tw-size-32 tw-cursor-pointer tw-items-center tw-justify-center tw-border-0 tw-bg-transparent tw-p-0 tw-text-28 tw-font-light tw-leading-[24px] tw-text-white/80 tw-transition-colors pc:hover:tw-text-white`,children:`×`}),(0,l.jsxs)(`div`,{className:`tw-pointer-events-none tw-z-10 tw-grid tw-grid-cols-[48px_minmax(0,1fr)] tw-items-start tw-gap-x-10`,children:[r&&(0,l.jsx)(`div`,{className:`tw-col-start-1 tw-col-end-2 tw-row-start-1 tw-row-end-3 tw-flex tw-size-48 tw-items-center tw-justify-center tw-overflow-hidden tw-rounded-full [&_img]:!tw-size-48`,children:r}),(0,l.jsxs)(`div`,{className:i(`tw-flex tw-min-w-0 tw-flex-col tw-gap-4`,r?`tw-col-start-2 tw-col-end-3`:`tw-col-start-1 tw-col-end-3`),children:[t&&(0,l.jsx)(`div`,{className:i(`tw-break-words tw-pr-24 tw-text-18 tw-font-semibold tw-leading-[21px] mobile:tw-text-16`,c===`danger`?`tw-text-[#FF425E]`:`tw-text-[#00A670]`),children:t}),n&&(0,l.jsx)(`div`,{className:i(`rollbit-notification-description tw-min-w-0 tw-break-words tw-text-14 tw-leading-[1.3] mobile:tw-text-12`,c===`success`&&`rollbit-notification-description-success`,c===`danger`&&`rollbit-notification-description-danger`),children:n})]})]}),c===`success`&&e&&(0,l.jsx)(`div`,{className:`tw-pointer-events-none tw-absolute tw-bottom-0 tw-left-0 tw-z-30 tw-h-3 tw-overflow-hidden tw-w-[277px]`,children:(0,l.jsx)(`div`,{className:`rollbitNotificationCountdown tw-h-full tw-origin-left tw-bg-[#16B682]`})})]})},p=new Set,m=()=>{p.forEach(e=>e())},h=[],g=()=>{let e=o(e=>e.isInView),t=o(e=>e.currentSymbol),[r,a]=(0,s.useState)([]);if((0,s.useEffect)(()=>{if(!e){let e=h.filter(e=>(!e.symbol||e.symbol===t)&&e.autoClose!==!1);e.length>0&&(e.forEach(e=>{var t;(t=e.onClose)==null||t.call(e);let n=h.findIndex(t=>t.key===e.key);n>-1&&h.splice(n,1)}),m())}},[e,t]),(0,s.useEffect)(()=>{let e=()=>{let e=h.filter(e=>!e.symbol||e.symbol===t);a(e)};return e(),p.add(e),()=>{p.delete(e)}},[t]),(0,s.useEffect)(()=>{let e=()=>{n.updateIsMobile(),v(),m()};return window.addEventListener(`resize`,e),()=>{window.removeEventListener(`resize`,e)}},[]),!e||r.length===0)return null;let u=document.getElementById(`global-modal-container`)||document.body;return(0,c.createPortal)((0,l.jsxs)(`div`,{className:i(`tw-pointer-events-none tw-fixed tw-top-[90px] tw-z-[9999] tw-flex tw-flex-col tw-gap-12`,n.isMobile?`mobile using-unit-375 keep-pc-unit tw-left-16 tw-right-16`:`pc keep-pc-unit tw-right-[24px]`),children:[(0,l.jsx)(`style`,{children:`
        @keyframes rollbitNotificationSlideIn {
          from {
            opacity: 0;
            transform: translate3d(50px, 0, 0);
          }
          to {
            opacity: 1;
            transform: translate3d(0, 0, 0);
          }
        }
        .rollbit-notification-item {
          animation: rollbitNotificationSlideIn 0.25s cubic-bezier(0.21, 1.02, 0.43, 1.01) forwards;
        }
        @keyframes rollbitNotificationCountdown {
          from {
            transform: scaleX(1);
          }
          to {
            transform: scaleX(0);
          }
        }
        .rollbitNotificationCountdown {
          animation: rollbitNotificationCountdown 3000ms linear forwards;
          will-change: transform;
        }
        @keyframes rollbitNotificationMobileSlideIn {
          from {
            opacity: 0;
            transform: translate3d(0, -12px, 0);
          }
          to {
            opacity: 1;
            transform: translate3d(0, 0, 0);
          }
        }
        .mobile .rollbit-notification-item {
          animation-name: rollbitNotificationMobileSlideIn;
        }
        .rollbit-notification-description > div {
          display: grid !important;
          grid-template-columns: 48px 64px 72px 40px !important;
          column-gap: 0 !important;
          row-gap: 0 !important;
          width: 100% !important;
        }
        .rollbit-notification-description-success > div {
          grid-template-columns: 48px 72px 40px minmax(0, 1fr) !important;
        }
        .rollbit-notification-description-danger > div {
          grid-template-columns: 48px 72px 40px minmax(0, 1fr) !important;
        }
        .rollbit-notification-description > div > div {
          display: flex !important;
          min-width: 0 !important;
          grid-template-columns: none !important;
          flex-direction: column !important;
          align-items: flex-start !important;
          justify-content: flex-start !important;
          gap: 0 !important;
        }
        .rollbit-notification-description > div > div > span:first-child {
          max-width: 100%;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .rollbit-notification-description > div > div > span:nth-child(2) {
          display: flex;
          align-items: center;
          min-height: 18px;
          max-width: 100%;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .rollbit-notification-description > div > div > span:nth-child(2) > span {
          min-width: 0;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .mobile .rollbit-notification-description > div {
          grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
        }
      `}),(0,l.jsx)(`div`,{className:`tw-pointer-events-auto tw-flex tw-flex-col tw-gap-12`,children:r.map(e=>(0,l.jsx)(f,{...e,onRemove:()=>y.remove(e.key)},e.key))})]}),u)},_=()=>n.isMobile?d:u,v=()=>{let e=h.length-_();e<=0||h.splice(0,e).forEach(e=>{var t;return(t=e.onClose)==null?void 0:t.call(e)})},y=new class{info(e){let t=e.key||Math.random().toString(36).substring(2,9),n=h.findIndex(e=>e.key===t),r={...e,key:t};return n>-1?h[n]=r:h.push(r),v(),m(),t}remove(e){let t=h.findIndex(t=>t.key===e);t>-1&&(h.splice(t,1),m())}destroy(){h.length=0,m()}},b=()=>y;export{y as n,b as r,g as t};
//# sourceMappingURL=mini-game_Success-DvhXXlCN.js.map