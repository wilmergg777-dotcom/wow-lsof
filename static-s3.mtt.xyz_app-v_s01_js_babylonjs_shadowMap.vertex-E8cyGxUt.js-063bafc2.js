import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_bonesDeclaration-_J-KNlHf.js";import"./_@babylonjs_bakedVertexAnimation-nyx07Yyg.js";import"./_@babylonjs_morphTargetsVertexGlobalDeclaration-DgLCu3He.js";import"./_@babylonjs_morphTargetsVertexDeclaration-CPcm9h2z.js";import"./_@babylonjs_morphTargetsVertexGlobal-BHVfVXVJ.js";import"./_@babylonjs_morphTargetsVertex-BOujQF2y.js";import"./_@babylonjs_bonesVertex-Cb48GJdY.js";import"./_@babylonjs_clipPlaneVertex-BkRM7QOg.js";import"./_@babylonjs_clipPlaneVertexDeclaration-DRsUfP7c.js";import"./_@babylonjs_helperFunctions-BtHRwqKx.js";import"./_@babylonjs_shadowMapVertexMetric-DPJZTFkg.js";import"./_@babylonjs_sceneUboDeclaration-DzVk3TA5.js";import"./_@babylonjs_instancesVertex-KGexGm0i.js";import"./_@babylonjs_meshUboDeclaration-CFELeKf7.js";var n=`sceneVertexDeclaration`,r=`uniform mat4 viewProjection;
#ifdef MULTIVIEW
uniform mat4 viewProjectionR;
#endif
uniform mat4 view;uniform mat4 projection;uniform vec4 vEyePosition;
`;t.IncludesShadersStore[n]=r;var i=`meshVertexDeclaration`,a=`uniform mat4 world;uniform float visibility;
`;t.IncludesShadersStore[i]=a;var o=`shadowMapVertexDeclaration`,s=`#include<sceneVertexDeclaration>
#include<meshVertexDeclaration>
`;t.IncludesShadersStore[o]=s;var c=`shadowMapUboDeclaration`,l=`layout(std140,column_major) uniform;
#include<sceneUboDeclaration>
#include<meshUboDeclaration>
`;t.IncludesShadersStore[c]=l;var u=`shadowMapVertexExtraDeclaration`,d=`#if SM_NORMALBIAS==1
uniform vec3 lightDataSM;
#endif
uniform vec3 biasAndScaleSM;uniform vec2 depthValuesSM;varying float vDepthMetricSM;
#if SM_USEDISTANCE==1
varying vec3 vPositionWSM;
#endif
#if defined(SM_DEPTHCLAMP) && SM_DEPTHCLAMP==1
varying float zSM;
#endif
`;t.IncludesShadersStore[u]=d;var f=`shadowMapVertexNormalBias`,p=`#if SM_NORMALBIAS==1
#if SM_DIRECTIONINLIGHTDATA==1
vec3 worldLightDirSM=normalize(-lightDataSM.xyz);
#else
vec3 directionToLightSM=lightDataSM.xyz-worldPos.xyz;vec3 worldLightDirSM=normalize(directionToLightSM);
#endif
float ndlSM=dot(vNormalW,worldLightDirSM);float sinNLSM=sqrt(1.0-ndlSM*ndlSM);float normalBiasSM=biasAndScaleSM.y*sinNLSM;worldPos.xyz-=vNormalW*normalBiasSM;
#endif
`;t.IncludesShadersStore[f]=p;var m=e({shadowMapVertexShader:()=>_}),h=`shadowMapVertexShader`,g=`attribute vec3 position;
#ifdef NORMAL
attribute vec3 normal;
#endif
#include<bonesDeclaration>
#include<bakedVertexAnimationDeclaration>
#include<morphTargetsVertexGlobalDeclaration>
#include<morphTargetsVertexDeclaration>[0..maxSimultaneousMorphTargets]
#ifdef INSTANCES
attribute vec4 world0;attribute vec4 world1;attribute vec4 world2;attribute vec4 world3;
#endif
#include<helperFunctions>
#include<__decl__shadowMapVertex>
#ifdef ALPHATEXTURE
varying vec2 vUV;uniform mat4 diffuseMatrix;
#ifdef UV1
attribute vec2 uv;
#endif
#ifdef UV2
attribute vec2 uv2;
#endif
#endif
#include<shadowMapVertexExtraDeclaration>
#include<clipPlaneVertexDeclaration>
#define CUSTOM_VERTEX_DEFINITIONS
void main(void)
{vec3 positionUpdated=position;
#ifdef UV1
vec2 uvUpdated=uv;
#endif
#ifdef UV2
vec2 uv2Updated=uv2;
#endif
#ifdef NORMAL
vec3 normalUpdated=normal;
#endif
#include<morphTargetsVertexGlobal>
#include<morphTargetsVertex>[0..maxSimultaneousMorphTargets]
#include<instancesVertex>
#include<bonesVertex>
#include<bakedVertexAnimation>
vec4 worldPos=finalWorld*vec4(positionUpdated,1.0);
#ifdef NORMAL
mat3 normWorldSM=mat3(finalWorld);
#if defined(INSTANCES) && defined(THIN_INSTANCES)
vec3 vNormalW=normalUpdated/vec3(dot(normWorldSM[0],normWorldSM[0]),dot(normWorldSM[1],normWorldSM[1]),dot(normWorldSM[2],normWorldSM[2]));vNormalW=normalize(normWorldSM*vNormalW);
#else
#ifdef NONUNIFORMSCALING
normWorldSM=transposeMat3(inverseMat3(normWorldSM));
#endif
vec3 vNormalW=normalize(normWorldSM*normalUpdated);
#endif
#endif
#include<shadowMapVertexNormalBias>
gl_Position=viewProjection*worldPos;
#include<shadowMapVertexMetric>
#ifdef ALPHATEXTURE
#ifdef UV1
vUV=vec2(diffuseMatrix*vec4(uvUpdated,1.0,0.0));
#endif
#ifdef UV2
vUV=vec2(diffuseMatrix*vec4(uv2Updated,1.0,0.0));
#endif
#endif
#include<clipPlaneVertex>
}`;t.ShadersStore[h]=g;var _={name:h,shader:g};export{m as n,_ as t};
//# sourceMappingURL=_@babylonjs_shadowMap.vertex-E8cyGxUt.js.map