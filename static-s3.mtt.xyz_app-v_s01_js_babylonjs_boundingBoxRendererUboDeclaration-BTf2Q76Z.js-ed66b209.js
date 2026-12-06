import{t as e}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var t=`boundingBoxRendererUboDeclaration`,n=`#ifdef WEBGL2
uniform vec4 color;uniform mat4 world;uniform mat4 viewProjection;
#ifdef MULTIVIEW
uniform mat4 viewProjectionR;
#endif
#else
layout(std140,column_major) uniform;uniform BoundingBoxRenderer {vec4 color;mat4 world;mat4 viewProjection;mat4 viewProjectionR;};
#endif
`;e.IncludesShadersStore[t]=n;
//# sourceMappingURL=_@babylonjs_boundingBoxRendererUboDeclaration-BTf2Q76Z.js.map