import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var n=e({clipPlaneFragmentDeclarationWGSL:()=>a}),r=`clipPlaneFragmentDeclaration`,i=`#ifdef CLIPPLANE
varying fClipDistance: f32;
#endif
#ifdef CLIPPLANE2
varying fClipDistance2: f32;
#endif
#ifdef CLIPPLANE3
varying fClipDistance3: f32;
#endif
#ifdef CLIPPLANE4
varying fClipDistance4: f32;
#endif
#ifdef CLIPPLANE5
varying fClipDistance5: f32;
#endif
#ifdef CLIPPLANE6
varying fClipDistance6: f32;
#endif
`;t.IncludesShadersStoreWGSL[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_clipPlaneFragmentDeclaration-Bgnxi2Fk.js.map