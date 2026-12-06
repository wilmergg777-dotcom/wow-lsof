import{r as e}from"./_rolldown-runtime-BcKkbAw3.js";import{t}from"./_@babylonjs_shaderStore-D-XQlhUT.js";var n=e({iblVoxelGridVertexShaderWGSL:()=>a}),r=`iblVoxelGridVertexShader`,i=`attribute position: vec3f;attribute normal: vec3f;varying vNormalizedPosition: vec3f;uniform world: mat4x4f;uniform invWorldScale: mat4x4f;uniform viewMatrix: mat4x4f;@vertex
fn main(input : VertexInputs)->FragmentInputs {vertexOutputs.position=uniforms.viewMatrix*uniforms.invWorldScale*uniforms.world* vec4f(input.position,1.);vertexOutputs.vNormalizedPosition=vertexOutputs.position.xyz*0.5+0.5;
#ifdef IS_NDC_HALF_ZRANGE
vertexOutputs.position=vec4f(vertexOutputs.position.x,vertexOutputs.position.y,vertexOutputs.position.z*0.5+0.5,vertexOutputs.position.w);
#endif
}`;t.ShadersStoreWGSL[r]=i;var a={name:r,shader:i};export{n,a as t};
//# sourceMappingURL=_@babylonjs_iblVoxelGrid.vertex-D9_-vi7k.js.map