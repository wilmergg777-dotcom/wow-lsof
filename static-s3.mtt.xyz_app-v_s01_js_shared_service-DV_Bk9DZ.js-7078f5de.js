const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["js/_html2canvas_html2canvas-Ci0i3BNZ.js","js/_rolldown-runtime-BcKkbAw3.js"])))=>i.map(i=>d[i]);
import{r as e,s as t}from"./_rolldown-runtime-BcKkbAw3.js";import{Bb as n,Gg as r,J_ as i,K_ as a,Ly as o,Wd as s,jy as c,lx as l,wy as u}from"./precache_grpc_fs-grpc-BMnOWQnS.js";import{Kf as d,cf as f}from"./precache_shared_fs-shared-Bdz8dDmY.js";import{t as p}from"./shared_oss-C6wl2NvH.js";import{t as m}from"./shared_escapeHtml-CojI5nk1.js";var h={html2canvas:null};async function g(){return h.html2canvas||=await l(()=>import(`./_html2canvas_html2canvas-Ci0i3BNZ.js`).then(e=>t(e.default)).then(e=>e.default),__vite__mapDeps([0,1])),h.html2canvas}var _=`https://cdn-web.mtt.xyz/static/frame.png`,v=`<!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <meta name="description"
        content="Welcome to MTT Sports! Texas Hold'em competitions right to your fingertips."
        />
      \${metaStr}
      <meta property='og:type' content='article' />
  
    </head>
    <body>
         <script>

         function isCrawler(userAgent) {
    const crawlers = [
        /facebookexternalhit/i,
        /facebookcatalog/i,
        /googlebot/i,
        /bingbot/i,
        /slackbot/i,
        /baiduspider/i,
        /yandex/i,
        /crawl/i,
        /spider/i,
        /bot/i,
        /archive.org/i,
        // more robot User-Agent
    ];
    return crawlers.some(crawler => crawler.test(userAgent));
}
          (function () {
          setTimeout(()=>{
            if(!isCrawler(navigator.userAgent)){
            
            window.location.href = "\${url}";
            }
          },300)
          })()
      <\/script>
    </body>
    </html>
    `,y=(e,t,n,r=`property`)=>`${e} <meta ${r}='${t}' content='${m(n??``)}' />\n`,b=e=>{let{ogType:t=`article`,ogTitle:n=`MTT Sports`,ogUrl:r,ogImage:i=_,ogDescription:a=`Welcome to MTT Sports! Texas Hold'em competitions right to your fingertips.`,twitterCard:o=`summary_large_image`}=e??{},s=``;s=y(s,`og:type`,t),s=y(s,`og:title`,n),s=y(s,`og:url`,r),s=y(s,`og:image`,i),s=y(s,`og:description`,a),s=y(s,`twitter:card`,o,`name`),s=y(s,`twitter:title`,n,`name`),s=y(s,`twitter:site`,r,`name`),s=y(s,`twitter:url`,r),s=y(s,`twitter:image`,i,`name`),s=y(s,`twitter:image`,i),s=y(s,`twitter:description`,a,`name`);let c={metaStr:s,url:r};return v.replace(/\${(.*?)}/g,(e,t)=>c.hasOwnProperty(t)?c[t]:e)},x=e({brushColorList:()=>C,brushSizeList:()=>S,convertShareUrl:()=>A,finalizeAppShareUrl:()=>w,genInvitationUrl:()=>E,genShareUrl:()=>T}),S=[{code:3},{code:6},{code:9}],C=[{code:`#FF0F00`},{code:`#1A9BFF`},{code:`#1AAD19`},{code:`#FFFFFF`}];function w(e){return n()?r(e):e}var T=(e,t)=>f.getInvitationCode().then(n=>{let r={};n&&(r.i=n),t&&(r.referer=t);let i=e;if(!i)i=`https://${window.location.hostname}`;else{let e=new URL(i);c||(o===`prod`?(e.hostname=a.PROD,e.protocol=`https`,e.port=``):o===`branch`?(e.hostname=a.DEV,e.protocol=`https`,e.port=``):o===`local-test`&&(e.hostname=a.TEST,e.protocol=`https`,e.port=``)),i=e.toString()}return Object.keys(r).length>0?w(d(i,r)):w(i)}),E=(e,t)=>f.getInvitationCode().then(n=>{let r={};n&&(r.i=n),t&&(r.referer=t);let i=e||`https://${u}`;return Object.keys(r).length>0?w(d(i,r)):w(i)}),D=new Map,O=new Map;function k(e,t,n){let r=``;if(n)try{r=JSON.stringify(n,Object.keys(n).sort())}catch{r=String(n)}return`${e}\n${t}\n${r}`}var A=async(e,t,n)=>{let r=w(e),a=k(r,t,n),o=D.get(a);if(o)return o;let c=O.get(a);if(c)return c;let l=(async()=>{let{ogTitle:e,ogDescription:o,ogImage:c,ogUrl:l}=n??{},u=b({...n,ogTitle:e??t,ogUrl:w(l??r),ogDescription:o??t}),{blob:d,shortName:m,contentType:h,bizPrefix:g,pathPrefix:_}=await p.beforePutShareHtml(u),v=`${g}${_}/${m}`,y=`${location.protocol}//${i}/r/${m}`;return f.isLogin?await p.putShareHtmlContent(u):await s.uploadOssSmallFile({content:new Uint8Array(await d.arrayBuffer()),contentType:h,objectKey:v}),D.set(a,y),y})();O.set(a,l);try{return await l}finally{O.delete(a)}};export{E as a,g as c,w as i,S as n,T as o,A as r,x as s,C as t};
//# sourceMappingURL=shared_service-DV_Bk9DZ.js.map