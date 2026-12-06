import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";import"./_@babylonjs_boundingBoxRendererUboDeclaration-BTf2Q76Z.js";var n=`boundingBoxRendererFragmentDeclaration`,r=`uniform vec4 color;
`;t.IncludesShadersStore[n]=r;var i=e({boundingBoxRendererPixelShader:()=>s}),a=`boundingBoxRendererPixelShader`,o=`#include<__decl__boundingBoxRendererFragment>
#define CUSTOM_FRAGMENT_DEFINITIONS
void main(void) {
#define CUSTOM_FRAGMENT_MAIN_BEGIN
gl_FragColor=color;
#define CUSTOM_FRAGMENT_MAIN_END
}`;t.ShadersStore[a]=o;var s={name:a,shader:o};export{i as n,s as t};
//# sourceMappingURL=_@babylonjs_boundingBoxRenderer.fragment-Du41F0j3.js.map