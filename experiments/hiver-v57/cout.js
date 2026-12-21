/* Chronométrage exploratoire. Les modèles et textures sont déjà chargés.
   Une lecture de pixel force l'attente de la file WebGL pour chaque image. */
window.measureCost=({test,conditions})=>{
  const renderer=stageApp.renderer, gl=renderer.gl;
  renderer.resize(720,1280);
  const bytes=new Uint8Array(4), keys=["A0","A1","A2","B"];
  const series={}, warm=32, count=120, batch=128, blocks=16;
  for(const key of keys)series[key]={imageMs:[],inputAndPhysicsUs:[]};
  const source=test.x.map(values=>Float32Array.from(values));
  const Engine=system.physics.constructor;
  for(let turn=0;turn<4;turn++){
    // The four passes balance order and immediate predecessors.
    for(const i of [0,1,3,2]){
      const key=keys[(i+turn)%4], model=key==="A0"?master:candidate;
      const c=model.internalModel.coreModel, par=c.getModel().parameters;
      const reset=par.defaultValues.slice(), values=par.values;
      reset[par.ids.indexOf("ParamJadeOutfit")]=3;
      reset[par.ids.indexOf("ParamJadeHairStyle")]=0;
      const indices=test.ids.map(k=>par.ids.indexOf(k));
      if(indices.some(v=>v<0))throw Error("Unknown driver");
      model.position.set(360,640);
      model.scale.set(.248);
      const physics=Engine.create(conditions[key]);
      function step(idx){
        values.set(reset);
        const row=source[idx%source.length];
        for(let j=0;j<indices.length;j++)values[indices[j]]=row[j];
        physics.evaluate(c,1/60);
      }
      const times=series[key];
      for(let f=0;f<count+warm;f++){
        const start=performance.now();
        step(f);
        c.update();
        model.deltaTime=0;
        renderer.render(model,{clear:true});
        gl.readPixels(360,700,1,1,gl.RGBA,gl.UNSIGNED_BYTE,bytes);
        const elapsed=performance.now()-start;
        if(!bytes[3])throw Error("Missing pixel in central control");
        if(f>=warm)times.imageMs.push(elapsed);
      }
      if(gl.getError()!==gl.NO_ERROR)throw Error("WebGL error");
      for(let k=0;k<blocks;k++){
        const start=performance.now();
        for(let j=0;j<batch;j++)step(k*batch+j);
        times.inputAndPhysicsUs.push(1000*(performance.now()-start)/batch);
      }
      physics.release?.();
    }
  }
  return {warm,count,batch,blocks,passes:4,series,webgl:gl.getParameter(gl.VERSION)};
};
