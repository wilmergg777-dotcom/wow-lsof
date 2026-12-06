import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_clipPlaneFragment-DUnf3M8H.js";import"./_@babylonjs_clipPlaneFragmentDeclaration-Bs_gxK8T.js";import"./_@babylonjs_fogFragmentDeclaration-CDq78p4l.js";import"./_@babylonjs_logDepthDeclaration-4rphxIH-.js";import"./_@babylonjs_logDepthFragment-B7liCUs4.js";import"./_@babylonjs_fogFragment-C8qTbOES.js";var n=`gaussianSplattingFragmentDeclaration`,r=`vec4 gaussianColor(vec4 inColor)
{float A=-dot(vPosition,vPosition);if (A<-4.0) discard;float B=exp(A)*inColor.a;
#include<logDepthFragment>
vec3 color=inColor.rgb;
#ifdef FOG
#include<fogFragment>
#endif
return vec4(color,B);}
`;t.IncludesShadersStore[n]=r;var i=e({gaussianSplattingPixelShader:()=>s}),a=`gaussianSplattingPixelShader`,o=`#include<clipPlaneFragmentDeclaration>
#include<logDepthDeclaration>
#include<fogFragmentDeclaration>
varying vec4 vColor;varying vec2 vPosition;
#include<gaussianSplattingFragmentDeclaration>
void main () { 
#include<clipPlaneFragment>
gl_FragColor=gaussianColor(vColor);}
`;t.ShadersStore[a]=o;var s={name:a,shader:o};export{i as t};
//# sourceMappingURL=_@babylonjs_gaussianSplatting.fragment-UQ_CZMn0.js.map