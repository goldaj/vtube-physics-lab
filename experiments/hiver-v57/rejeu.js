/* Integrate the installed Cubism framework at explicit times. The headless
   harness hosts the same core as Jade. No DOM events, audio or tracking. */
(() => {
  const insist=(condition,msg)=>{if(!condition)throw Error(msg);};
  const Engine=system.physics.constructor;
  function simulator(model,track,outputs) {
    const core=model.internalModel.coreModel;
    const par=core.getModel().parameters;
    const at=k=>{
      const i=par.ids.indexOf(k);
      insist(i>=0,"Missing parameter "+k);
      return i;
    };
    const input=track.ids.map(at), out=outputs.map(at);
    const rest=par.defaultValues.slice(), v=par.values;
    rest[at("ParamJadeOutfit")]=3;
    rest[at("ParamJadeHairStyle")]=0;
    for(const row of track.x) for(let j=0;j<input.length;j++) {
      const i=input[j];
      insist(Number.isFinite(row[j])&&row[j]>=par.minimumValues[i]-.0001&&row[j]<=par.maximumValues[i]+.0001,
        "Input outside the rig "+par.ids[i]+" "+row[j]);
    }
    return physics=>{
      const p=Engine.create(physics);
      let prev=-(track.t[1]??1/60);
      const rows=[];
      for(let f=0;f<track.t.length;f++){
        const dt=track.t[f]-prev;
        insist(dt>0,"Non-monotonic clock");
        prev=track.t[f];
        v.set(rest);
        for(let j=0;j<input.length;j++)v[input[j]]=track.x[f][j];
        p.evaluate(core,dt);
        const row=out.map(i=>v[i]);
        insist(row.every(Number.isFinite),"Non-finite physics output");
        rows.push(row);
      }
      p.release?.();
      return rows;
    };
  }
  window.sweep=({test,settings,outputs})=>{
    const sim=simulator(master,test,outputs);
    return settings.map(phys=>sim(phys).map(r=>r[0]));
  };
  window.replay=({test,phys,variant})=>{
    const obj=variant==="A0"?master:window.candidate;
    const ids=obj.internalModel.coreModel.getModel().parameters.ids;
    return {ids:Array.from(ids),rows:simulator(obj,test,ids)(phys)};
  };
  window.series=({test,conditions})=>{
    const data={}, meta={};
    for (const [variant,phys] of Object.entries(conditions)){
      const {rows,ids}=window.replay({test,phys,variant});
      const raw=new Uint8Array(new Float32Array(rows.flat()).buffer);
      let bin="";
      for(let i=0;i<raw.length;i+=16384) bin+=String.fromCharCode(...raw.subarray(i,i+16384));
      meta[variant]=ids;
      data[variant]=btoa(bin);
    }
    return {data,meta};
  };
  window.checkRig=()=>{
    const positions=[];
    for(const w of [.2,-.75,.6]){
      const points=[];
      for(const m of [master,candidate]){
        const c=m.internalModel.coreModel;
        const {parameters:p,drawables:d}=c.getModel();
        p.values.set(p.defaultValues);
        p.values[p.ids.indexOf("ParamJadeWeightShift")]=w;
        p.values[p.ids.indexOf("ParamJadeOutfit")]=3;
        c.update();
        const i=d.ids.indexOf("JAD_R21_HIVER_MANCHE_L");
        insist(i>=0,"Missing sleeve");
        points.push(d.vertexPositions[i][0]*3840);
      }
      insist(Math.abs(points[0]-points[1])<.001,"Inconsistent geometry");
      positions.push(points[0]);
    }
    insist(Math.max(...positions)-Math.min(...positions)>100,"Frozen geometry");
    return positions;
  };
  window.loadRig=async(url)=>{
    const config=await (await fetch(url)).json();
    config.url=new URL(url,location.href).href;
    // assembler.py requires byte-identical textures 00..03. Reuse their
    // GPU storage in the local harness, keep both distinct wardrobe pages.
    config.FileReferences.Textures.slice(0,4).forEach((rel,i)=>{
      PIXI.Texture.addToCache(master.textures[i],new URL(rel,config.url).href);
    });
    window.candidate=await PIXI.live2d.Live2DModel.from(config,{
      autoUpdate:false, autoInteract:false, motionPreload:"NONE"});
    candidate.autoUpdate=false;
    candidate.anchor.set(.5,.5);
    PIXI.Ticker.shared.stop();
    stageApp.stop();
    const core=candidate.internalModel.coreModel;
    const m=core.getModel();
    // Same compatibility adapter as mountModel in Jade's avatar.js.
    if(!core.getDrawableRenderOrders()) {
      insist(m.getRenderOrders?.()?.length===core.getDrawableCount(),"Incompatible draw order");
      core.getDrawableRenderOrders=()=>m.getRenderOrders();
    }
    checkRig();
    return {ids:Array.from(m.parameters.ids),meshes:m.drawables.ids.length,
            motion:!!candidate.internalModel.motionManager,physics:!!candidate.internalModel.physics};
  };
})();
