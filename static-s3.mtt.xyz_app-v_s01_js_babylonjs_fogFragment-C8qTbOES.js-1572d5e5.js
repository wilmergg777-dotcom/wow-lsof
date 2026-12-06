import{t as e}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var t=`fogFragment`,n=`#ifdef FOG
float fog=CalcFogFactor();
#ifdef PBR
fog=toLinearSpace(fog);
#endif
color.rgb=mix(vFogColor,color.rgb,fog);
#endif
`;e.IncludesShadersStore[t]=n;
//# sourceMappingURL=_@babylonjs_fogFragment-C8qTbOES.js.map