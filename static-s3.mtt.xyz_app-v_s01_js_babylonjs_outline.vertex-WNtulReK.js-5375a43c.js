import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_bonesDeclaration-ByZaTB0p.js";import"./_@babylonjs_bonesVertex-D8lCvh8L.js";import"./_@babylonjs_clipPlaneVertex-C5F6zr5V.js";import"./_@babylonjs_clipPlaneVertexDeclaration-_QetgKLE.js";import"./_@babylonjs_morphTargetsVertex-gZQdBEMp.js";import"./_@babylonjs_morphTargetsVertexDeclaration-CHL0k1id.js";import"./_@babylonjs_morphTargetsVertexGlobal-kA9IsC9x.js";import"./_@babylonjs_morphTargetsVertexGlobalDeclaration-D_hSvjO6.js";import"./_@babylonjs_logDepthDeclaration-tvTOYke2.js";import"./_@babylonjs_bakedVertexAnimation-oW-1tTcL.js";import"./_@babylonjs_instancesDeclaration-CzMWp-bf.js";import"./_@babylonjs_instancesVertex-DdB3XIf2.js";import"./_@babylonjs_logDepthVertex-CGPXQJXB.js";var n=e({outlineVertexShaderWGSL:()=>a}),r=`outlineVertexShader`,i=`attribute position: vec3f;attribute normal: vec3f;
#include<bonesDeclaration>
#include<bakedVertexAnimationDeclaration>
#include<morphTargetsVertexGlobalDeclaration>
#include<morphTargetsVertexDeclaration>[0..maxSimultaneousMorphTargets]
#include<clipPlaneVertexDeclaration>
uniform offset: f32;
#include<instancesDeclaration>
uniform viewProjection: mat4x4f;
#ifdef ALPHATEST
varying vUV: vec2f;uniform diffuseMatrix: mat4x4f; 
#ifdef UV1
attribute uv: vec2f;
#endif
#ifdef UV2
attribute uv2: vec2f;
#endif
#endif
#include<logDepthDeclaration>
#define CUSTOM_VERTEX_DEFINITIONS
@vertex
fn main(input: VertexInputs)->FragmentInputs {var positionUpdated: vec3f=vertexInputs.position;var normalUpdated: vec3f=vertexInputs.normal;
#ifdef UV1
var uvUpdated: vec2f=vertexInputs.uv;
#endif
#ifdef UV2
var uv2Updated: vec2f=vertexInputs.uv2;
#endif
#include<morphTargetsVertexGlobal>
#include<morphTargetsVertex>[0..maxSimultaneousMorphTargets]
var offsetPosition: vec3f=positionUpdated+(normalUpdated*uniforms.offset);
#include<instancesVertex>
#include<bonesVertex>
#include<bakedVertexAnimation>
var worldPos: vec4f=finalWorld*vec4f(offsetPosition,1.0);vertexOutputs.position=uniforms.viewProjection*worldPos;
#ifdef ALPHATEST
#ifdef UV1
vertexOutputs.vUV=(uniforms.diffuseMatrix*vec4f(uvUpdated,1.0,0.0)).xy;
#endif
#ifdef UV2
vertexOutputs.vUV=(uniforms.diffuseMatrix*vec4f(uv2Updated,1.0,0.0)).xy;
#endif
#endif
#include<clipPlaneVertex>
#include<logDepthVertex>
}
`;t.ShadersStoreWGSL[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_outline.vertex-WNtulReK.js.map