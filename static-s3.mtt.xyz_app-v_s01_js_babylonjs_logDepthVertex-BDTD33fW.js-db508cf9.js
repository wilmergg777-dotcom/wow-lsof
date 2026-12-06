import{t as e}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var t=`logDepthVertex`,n=`#ifdef LOGARITHMICDEPTH
vFragmentDepth=1.0+gl_Position.w;gl_Position.z=log2(max(0.000001,vFragmentDepth))*logarithmicDepthConstant;
#endif
`;e.IncludesShadersStore[t]=n;
//# sourceMappingURL=_@babylonjs_logDepthVertex-BDTD33fW.js.map