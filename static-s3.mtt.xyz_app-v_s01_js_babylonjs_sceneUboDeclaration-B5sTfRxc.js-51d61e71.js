import{t as e}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var t=`sceneUboDeclaration`,n=`struct Scene {viewProjection : mat4x4<f32>,
#ifdef MULTIVIEW
viewProjectionR : mat4x4<f32>,
#endif 
view : mat4x4<f32>,
projection : mat4x4<f32>,
vEyePosition : vec4<f32>,};
#define SCENE_UBO
var<uniform> scene : Scene;
`;e.IncludesShadersStoreWGSL[t]=n;
//# sourceMappingURL=_@babylonjs_sceneUboDeclaration-B5sTfRxc.js.map