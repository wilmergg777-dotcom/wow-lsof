import{t as e}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var t=`vertexColorMixing`,n=`#if defined(VERTEXCOLOR) || defined(INSTANCESCOLOR) && defined(INSTANCES)
vColor=vec4(1.0);
#ifdef VERTEXCOLOR
#ifdef VERTEXALPHA
vColor*=color;
#else
vColor.rgb*=color.rgb;
#endif
#endif
#ifdef INSTANCESCOLOR
vColor*=instanceColor;
#endif
#endif
`;e.IncludesShadersStore[t]=n;
//# sourceMappingURL=_@babylonjs_vertexColorMixing-BGp8TIzL.js.map