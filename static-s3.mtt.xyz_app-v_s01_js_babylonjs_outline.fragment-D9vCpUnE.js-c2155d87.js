import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_clipPlaneFragment-DUnf3M8H.js";import"./_@babylonjs_clipPlaneFragmentDeclaration-Bs_gxK8T.js";import"./_@babylonjs_logDepthDeclaration-4rphxIH-.js";import"./_@babylonjs_logDepthFragment-B7liCUs4.js";var n=e({outlinePixelShader:()=>a}),r=`outlinePixelShader`,i=`#ifdef LOGARITHMICDEPTH
#extension GL_EXT_frag_depth : enable
#endif
uniform vec4 color;
#ifdef ALPHATEST
varying vec2 vUV;uniform sampler2D diffuseSampler;
#endif
#include<clipPlaneFragmentDeclaration>
#include<logDepthDeclaration>
#define CUSTOM_FRAGMENT_DEFINITIONS
void main(void) {
#define CUSTOM_FRAGMENT_MAIN_BEGIN
#include<clipPlaneFragment>
#ifdef ALPHATEST
if (texture2D(diffuseSampler,vUV).a<0.4)
discard;
#endif
#include<logDepthFragment>
gl_FragColor=color;
#define CUSTOM_FRAGMENT_MAIN_END
}`;t.ShadersStore[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_outline.fragment-D9vCpUnE.js.map