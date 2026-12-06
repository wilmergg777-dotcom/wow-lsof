import{t as e}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var t=`logDepthVertex`,n=`#ifdef LOGARITHMICDEPTH
vertexOutputs.vFragmentDepth=1.0+vertexOutputs.position.w;vertexOutputs.position.z=log2(max(0.000001,vertexOutputs.vFragmentDepth))*uniforms.logarithmicDepthConstant;
#endif
`;e.IncludesShadersStoreWGSL[t]=n;
//# sourceMappingURL=_@babylonjs_logDepthVertex-CGPXQJXB.js.map