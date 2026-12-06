import{t as e}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var t=`fogVertex`,n=`#ifdef FOG
#ifdef SCENE_UBO
vertexOutputs.vFogDistance=(scene.view*worldPos).xyz;
#else
vertexOutputs.vFogDistance=(uniforms.view*worldPos).xyz;
#endif
#endif
`;e.IncludesShadersStoreWGSL[t]=n;
//# sourceMappingURL=_@babylonjs_fogVertex-Bh-WpWWL.js.map