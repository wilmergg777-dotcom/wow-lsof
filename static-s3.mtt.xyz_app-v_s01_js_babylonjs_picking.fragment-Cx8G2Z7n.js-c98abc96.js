import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var n=e({pickingPixelShader:()=>a}),r=`pickingPixelShader`,i=`#if defined(INSTANCES)
varying vec4 vMeshID;
#else
uniform vec4 meshID;
#endif
void main(void) {
#if defined(INSTANCES)
gl_FragColor=vMeshID;
#else
gl_FragColor=meshID;
#endif
}`;t.ShadersStore[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_picking.fragment-Cx8G2Z7n.js.map