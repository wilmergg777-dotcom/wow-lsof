import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_bonesDeclaration-_J-KNlHf.js";import"./_@babylonjs_bakedVertexAnimation-nyx07Yyg.js";import"./_@babylonjs_morphTargetsVertexGlobalDeclaration-DgLCu3He.js";import"./_@babylonjs_morphTargetsVertexDeclaration-CPcm9h2z.js";import"./_@babylonjs_morphTargetsVertexGlobal-BHVfVXVJ.js";import"./_@babylonjs_morphTargetsVertex-BOujQF2y.js";import"./_@babylonjs_bonesVertex-Cb48GJdY.js";import"./_@babylonjs_instancesDeclaration-B6y1xc2O.js";import"./_@babylonjs_instancesVertex-KGexGm0i.js";var n=e({pickingVertexShader:()=>a}),r=`pickingVertexShader`,i=`attribute vec3 position;
#if defined(INSTANCES)
attribute vec4 instanceMeshID;
#endif
#include<bonesDeclaration>
#include<bakedVertexAnimationDeclaration>
#include<morphTargetsVertexGlobalDeclaration>
#include<morphTargetsVertexDeclaration>[0..maxSimultaneousMorphTargets]
#include<instancesDeclaration>
uniform mat4 viewProjection;
#if defined(INSTANCES)
varying vec4 vMeshID;
#endif
void main(void) {
#include<morphTargetsVertexGlobal>
#include<morphTargetsVertex>[0..maxSimultaneousMorphTargets]
#include<instancesVertex>
#include<bonesVertex>
#include<bakedVertexAnimation>
vec4 worldPos=finalWorld*vec4(position,1.0);gl_Position=viewProjection*worldPos;
#if defined(INSTANCES)
vMeshID=instanceMeshID;
#endif
}`;t.ShadersStore[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_picking.vertex-BPPDEJ2n.js.map