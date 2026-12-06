import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var n=e({meshUVSpaceRendererPixelShader:()=>a}),r=`meshUVSpaceRendererPixelShader`,i=`precision highp float;varying vec2 vDecalTC;uniform sampler2D textureSampler;void main(void) {if (vDecalTC.x<0. || vDecalTC.x>1. || vDecalTC.y<0. || vDecalTC.y>1.) {discard;}
gl_FragColor=texture2D(textureSampler,vDecalTC);}
`;t.ShadersStore[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_meshUVSpaceRenderer.fragment-CW-4-I4Y.js.map