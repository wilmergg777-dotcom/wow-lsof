import{t as e}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var t=`meshUboDeclaration`,n=`#ifdef WEBGL2
uniform mat4 world;uniform float visibility;
#else
layout(std140,column_major) uniform;uniform Mesh
{mat4 world;float visibility;};
#endif
#define WORLD_UBO
`;e.IncludesShadersStore[t]=n;
//# sourceMappingURL=_@babylonjs_meshUboDeclaration-CFELeKf7.js.map