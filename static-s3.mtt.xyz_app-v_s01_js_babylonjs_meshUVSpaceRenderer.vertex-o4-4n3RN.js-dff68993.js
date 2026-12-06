import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_bonesDeclaration-ByZaTB0p.js";import"./_@babylonjs_bonesVertex-D8lCvh8L.js";import"./_@babylonjs_morphTargetsVertex-gZQdBEMp.js";import"./_@babylonjs_morphTargetsVertexDeclaration-CHL0k1id.js";import"./_@babylonjs_morphTargetsVertexGlobal-kA9IsC9x.js";import"./_@babylonjs_morphTargetsVertexGlobalDeclaration-D_hSvjO6.js";import"./_@babylonjs_bakedVertexAnimation-oW-1tTcL.js";import"./_@babylonjs_instancesDeclaration-CzMWp-bf.js";import"./_@babylonjs_instancesVertex-DdB3XIf2.js";var n=e({meshUVSpaceRendererVertexShaderWGSL:()=>a}),r=`meshUVSpaceRendererVertexShader`,i=`attribute position: vec3f;attribute normal: vec3f;attribute uv: vec2f;uniform projMatrix: mat4x4f;varying vDecalTC: vec2f;
#include<bonesDeclaration>
#include<bakedVertexAnimationDeclaration>
#include<morphTargetsVertexGlobalDeclaration>
#include<morphTargetsVertexDeclaration>[0..maxSimultaneousMorphTargets]
#include<instancesDeclaration>
@vertex
fn main(input : VertexInputs)->FragmentInputs {var positionUpdated: vec3f=input.position;var normalUpdated: vec3f=input.normal;
#include<morphTargetsVertexGlobal>
#include<morphTargetsVertex>[0..maxSimultaneousMorphTargets]
#include<instancesVertex>
#include<bonesVertex>
#include<bakedVertexAnimation>
var worldPos: vec4f=finalWorld* vec4f(positionUpdated,1.0);var normWorldSM: mat3x3f= mat3x3f(finalWorld[0].xyz,finalWorld[1].xyz,finalWorld[2].xyz);var vNormalW: vec3f;
#if defined(INSTANCES) && defined(THIN_INSTANCES)
vNormalW=normalUpdated/ vec3f(dot(normWorldSM[0],normWorldSM[0]),dot(normWorldSM[1],normWorldSM[1]),dot(normWorldSM[2],normWorldSM[2]));vNormalW=normalize(normWorldSM*vNormalW);
#else
#ifdef NONUNIFORMSCALING
normWorldSM=transposeMat3(inverseMat3(normWorldSM));
#endif
vNormalW=normalize(normWorldSM*normalUpdated);
#endif
var normalView: vec3f=normalize((uniforms.projMatrix* vec4f(vNormalW,0.0)).xyz);var decalTC: vec3f=(uniforms.projMatrix*worldPos).xyz;vertexOutputs.vDecalTC=decalTC.xy;vertexOutputs.position=vec4f(input.uv*2.0-1.0,select(decalTC.z,2.,normalView.z>0.0),1.0);}`;t.ShadersStoreWGSL[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_meshUVSpaceRenderer.vertex-o4-4n3RN.js.map