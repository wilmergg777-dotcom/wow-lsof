import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var n=e({shadowMapFragmentSoftTransparentShadowWGSL:()=>a}),r=`shadowMapFragmentSoftTransparentShadow`,i=`#if SM_SOFTTRANSPARENTSHADOW==1
if ((bayerDither8(floor(((fragmentInputs.position.xy)%(8.0)))))/64.0>=uniforms.softTransparentShadowSM.x*alpha) {discard;}
#endif
`;t.IncludesShadersStoreWGSL[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_shadowMapFragmentSoftTransparentShadow-Cvvsivrl.js.map