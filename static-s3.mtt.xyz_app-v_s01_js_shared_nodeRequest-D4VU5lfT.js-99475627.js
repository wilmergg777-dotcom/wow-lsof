import"./_rolldown-runtime-BcKkbAw3.js";import{Df as e,Ey as t,my as n}from"./precache_grpc_fs-grpc-BMnOWQnS.js";import{_r as r}from"./precache__fs-vendor-DCeMHgtA.js";import{Bc as i}from"./precache_shared_fs-shared-Bdz8dDmY.js";r();var a=(t=!1)=>{let n=i(),r={"x-user-id":String((n==null?void 0:n.uid)??``),Authorization:String((n==null?void 0:n.token)??``),"Client-Language":localStorage.getItem(e.Language)??`en`};return t||(r[`Content-Type`]=`application/json`),r},o=async(e,n,r,i=!1)=>{let o=await(await fetch(`${t.http}/mtt.cms.node.server${n}`,{method:e,headers:a(i),body:i?r:r===void 0?void 0:JSON.stringify(r)})).text();return o?JSON.parse(o):void 0},s=(e,t)=>{if(!t)return e;let n=new URLSearchParams(Object.entries(t).filter(([,e])=>e!=null)).toString();return n?e.includes(`?`)?`${e}&${n}`:`${e}?${n}`:e},c=()=>({get:async(e,t)=>({data:await o(`GET`,s(e,t==null?void 0:t.params))})}),l=(e,t)=>o(`GET`,s(e,t)).catch(r=>{throw n(`请求CMS接口失败
url=[${e}]
请求参数:
${JSON.stringify(t)}
错误原因:`,r),r}),u=(e,t)=>o(`PATCH`,e,t).catch(r=>{throw n(`请求CMS接口失败
url=[${e}]
请求参数:
${JSON.stringify(t)}
错误原因:`,r),r});export{l as n,u as r,c as t};
//# sourceMappingURL=shared_nodeRequest-D4VU5lfT.js.map