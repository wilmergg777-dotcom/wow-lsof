import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_bonesDeclaration-_J-KNlHf.js";import"./_@babylonjs_bakedVertexAnimation-nyx07Yyg.js";import"./_@babylonjs_morphTargetsVertexGlobalDeclaration-DgLCu3He.js";import"./_@babylonjs_morphTargetsVertexDeclaration-CPcm9h2z.js";import"./_@babylonjs_morphTargetsVertexGlobal-BHVfVXVJ.js";import"./_@babylonjs_morphTargetsVertex-BOujQF2y.js";import"./_@babylonjs_bonesVertex-Cb48GJdY.js";import"./_@babylonjs_clipPlaneVertex-BkRM7QOg.js";import"./_@babylonjs_clipPlaneVertexDeclaration-DRsUfP7c.js";import"./_@babylonjs_logDepthDeclaration-4rphxIH-.js";import"./_@babylonjs_instancesDeclaration-B6y1xc2O.js";import"./_@babylonjs_instancesVertex-KGexGm0i.js";import"./_@babylonjs_logDepthVertex-BDTD33fW.js";var n=e({outlineVertexShader:()=>a}),r=`outlineVertexShader`,i=`attribute vec3 position;attribute vec3 normal;
#include<bonesDeclaration>
#include<bakedVertexAnimationDeclaration>
#include<morphTargetsVertexGlobalDeclaration>
#include<morphTargetsVertexDeclaration>[0..maxSimultaneousMorphTargets]
#include<clipPlaneVertexDeclaration>
uniform float offset;
#include<instancesDeclaration>
uniform mat4 viewProjection;
#ifdef ALPHATEST
varying vec2 vUV;uniform mat4 diffuseMatrix;
#ifdef UV1
attribute vec2 uv;
#endif
#ifdef UV2
attribute vec2 uv2;
#endif
#endif
#include<logDepthDeclaration>
#define CUSTOM_VERTEX_DEFINITIONS
void main(void)
{vec3 positionUpdated=position;vec3 normalUpdated=normal;
#ifdef UV1
vec2 uvUpdated=uv;
#endif
#ifdef UV2
vec2 uv2Updated=uv2;
#endif
#include<morphTargetsVertexGlobal>
#include<morphTargetsVertex>[0..maxSimultaneousMorphTargets]
vec3 offsetPosition=positionUpdated+(normalUpdated*offset);
#include<instancesVertex>
#include<bonesVertex>
#include<bakedVertexAnimation>
vec4 worldPos=finalWorld*vec4(offsetPosition,1.0);gl_Position=viewProjection*worldPos;
#ifdef ALPHATEST
#ifdef UV1
vUV=vec2(diffuseMatrix*vec4(uvUpdated,1.0,0.0));
#endif
#ifdef UV2
vUV=vec2(diffuseMatrix*vec4(uv2Updated,1.0,0.0));
#endif
#endif
#include<clipPlaneVertex>
#include<logDepthVertex>
}
`;t.ShadersStore[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_outline.vertex-BOZJ-NwK.js.map