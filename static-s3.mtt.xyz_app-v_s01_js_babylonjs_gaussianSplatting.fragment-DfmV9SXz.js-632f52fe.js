import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_clipPlaneFragment-DEGVT9yW.js";import"./_@babylonjs_clipPlaneFragmentDeclaration-Bgnxi2Fk.js";import"./_@babylonjs_fogFragmentDeclaration-DQH393VV.js";import"./_@babylonjs_logDepthDeclaration-tvTOYke2.js";import"./_@babylonjs_logDepthFragment-Bv4ZnWOs.js";import"./_@babylonjs_fogFragment-CEAj3dYL.js";var n=`gaussianSplattingFragmentDeclaration`,r=`fn gaussianColor(inColor: vec4f,inPosition: vec2f)->vec4f
{var A : f32=-dot(inPosition,inPosition);if (A>-4.0)
{var B: f32=exp(A)*inColor.a;
#include<logDepthFragment>
var color: vec3f=inColor.rgb;
#ifdef FOG
#include<fogFragment>
#endif
return vec4f(color,B);} else {return vec4f(0.0);}}
`;t.IncludesShadersStoreWGSL[n]=r;var i=e({gaussianSplattingPixelShaderWGSL:()=>s}),a=`gaussianSplattingPixelShader`,o=`#include<clipPlaneFragmentDeclaration>
#include<logDepthDeclaration>
#include<fogFragmentDeclaration>
varying vColor: vec4f;varying vPosition: vec2f;
#include<gaussianSplattingFragmentDeclaration>
@fragment
fn main(input: FragmentInputs)->FragmentOutputs {
#include<clipPlaneFragment>
fragmentOutputs.color=gaussianColor(input.vColor,input.vPosition);}
`;t.ShadersStoreWGSL[a]=o;var s={name:a,shader:o};export{i as t};
//# sourceMappingURL=_@babylonjs_gaussianSplatting.fragment-DfmV9SXz.js.map