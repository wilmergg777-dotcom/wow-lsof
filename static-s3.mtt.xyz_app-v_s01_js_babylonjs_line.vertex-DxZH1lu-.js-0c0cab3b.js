import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_clipPlaneVertex-BkRM7QOg.js";import"./_@babylonjs_clipPlaneVertexDeclaration-DRsUfP7c.js";import"./_@babylonjs_sceneUboDeclaration-DzVk3TA5.js";import"./_@babylonjs_logDepthDeclaration-4rphxIH-.js";import"./_@babylonjs_instancesDeclaration-B6y1xc2O.js";import"./_@babylonjs_instancesVertex-KGexGm0i.js";import"./_@babylonjs_logDepthVertex-BDTD33fW.js";import"./_@babylonjs_meshUboDeclaration-CFELeKf7.js";var n=`lineVertexDeclaration`,r=`uniform mat4 viewProjection;
#define ADDITIONAL_VERTEX_DECLARATION
`;t.IncludesShadersStore[n]=r;var i=`lineUboDeclaration`,a=`layout(std140,column_major) uniform;
#include<sceneUboDeclaration>
#include<meshUboDeclaration>
`;t.IncludesShadersStore[i]=a;var o=e({lineVertexShader:()=>l}),s=`lineVertexShader`,c=`#include<__decl__lineVertex>
#include<instancesDeclaration>
#include<clipPlaneVertexDeclaration>
attribute vec3 position;attribute vec4 normal;uniform float width;uniform float aspectRatio;
#include<logDepthDeclaration>
#define CUSTOM_VERTEX_DEFINITIONS
void main(void) {
#define CUSTOM_VERTEX_MAIN_BEGIN
#include<instancesVertex>
mat4 worldViewProjection=viewProjection*finalWorld;vec4 viewPosition=worldViewProjection*vec4(position,1.0);vec4 viewPositionNext=worldViewProjection*vec4(normal.xyz,1.0);vec2 currentScreen=viewPosition.xy/viewPosition.w;vec2 nextScreen=viewPositionNext.xy/viewPositionNext.w;currentScreen.x*=aspectRatio;nextScreen.x*=aspectRatio;vec2 dir=normalize(nextScreen-currentScreen);vec2 normalDir=vec2(-dir.y,dir.x);normalDir*=width/2.0;normalDir.x/=aspectRatio;vec4 offset=vec4(normalDir*normal.w,0.0,0.0);gl_Position=viewPosition+offset;
#if defined(CLIPPLANE) || defined(CLIPPLANE2) || defined(CLIPPLANE3) || defined(CLIPPLANE4) || defined(CLIPPLANE5) || defined(CLIPPLANE6)
vec4 worldPos=finalWorld*vec4(position,1.0);
#include<clipPlaneVertex>
#endif
#include<logDepthVertex>
#define CUSTOM_VERTEX_MAIN_END
}`;t.ShadersStore[s]=c;var l={name:s,shader:c};export{o as n,l as t};
//# sourceMappingURL=_@babylonjs_line.vertex-DxZH1lu-.js.map