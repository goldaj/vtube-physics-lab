/* Studio hors ligne. Les mouvements viennent uniquement des MOC3 et des
   traces. Le cadrage se définit par un centre et une échelle en px/canevas. */
(() => {
  const make=(w,h)=>Object.assign(document.createElement("canvas"),{width:w,height:h});
  const paper="#f6f2e9", ink="#163e37", red="#862e38", grey="#50645e";
  const names=["Actuel · v57","Mouvement lié","Ruban libre","Brins séparés"];
  const codes=["A0","A1","A2","B"];
  const scene=document.getElementById("portrait-bedroom");
  const frames={}, images=new Map();
  let view,g,chapters,board=false,lastSize="",written=0;
  let previousMotion=0;
  function setText(ctx,style,size,color,align="left",family="Segoe UI"){
    ctx.font=style+" "+size+'px "'+family+'",sans-serif';
    ctx.fillStyle=color;ctx.textAlign=align;ctx.textBaseline="alphabetic";
  }
  function roundBox(ctx,x,y,w,h,r){
    ctx.beginPath();ctx.roundRect(x,y,w,h,r);
  }
  function rule(ctx,x0,y0,x1,y1,color,thickness=1){
    ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=thickness;
    ctx.moveTo(x0,y0);ctx.lineTo(x1,y1);ctx.stroke();
  }
  function leaf(ctx,x,y,a,scale){
    ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.scale(scale,scale);
    ctx.beginPath();ctx.moveTo(0,0);ctx.bezierCurveTo(-15,-9,-11,-24,0,-34);
    ctx.bezierCurveTo(10,-22,13,-8,0,0);
    ctx.fillStyle=ink;ctx.fill();
    rule(ctx,0,1,-1,-24,paper,1.2);
    ctx.restore();
  }
  function heading(ctx,ch,id){
    ctx.save();
    leaf(ctx,64,69,-.48,1);
    leaf(ctx,67,66,.73,.85);
    for(const [x,y] of [[61,76],[74,76],[69,86]]) {
      ctx.beginPath();ctx.arc(x,y,5.6,0,2*Math.PI);ctx.fillStyle=red;ctx.fill();
    }
    setText(ctx,"italic",53,ink,"left","Georgia");ctx.fillText("Jade",100,80);
    rule(ctx,238,34,238,90,"#b8bbae",1.4);
    setText(ctx,"400",48,ink,"left","Georgia");ctx.fillText(ch.title,269,79);
    const speed=ch.rate===.5?"0,5×":"1×";
    setText(ctx,"600",28,red,"right");ctx.fillText(speed,1871,75);
    rule(ctx,1787,47,1787,84,"#b8bbae",1.4);
    setText(ctx,"500",26,grey,"right");ctx.fillText(ch.cue,1757,74);
    ctx.restore();
  }
  function sceneBack(w,h,type){
    const tag=type+"-"+w+"-"+h;
    if(images.has(tag))return images.get(tag);
    const cv=make(w,h), c=cv.getContext("2d",{alpha:false});
    c.fillStyle="#ede1d4";c.fillRect(0,0,w,h);
    if(type==="bust" || type==="full"){
      const k=type==="full"?1.055:1.55;
      const s=k*Math.max(w/scene.naturalWidth,h/scene.naturalHeight);
      const W=s*scene.naturalWidth,H=s*scene.naturalHeight;
      c.filter=(type==="full"?"blur(4px)":"blur(8px)")+" saturate(65%)";
      c.drawImage(scene,(w-W)*.5,(h-H)*(type==="bust"?.35:.5),W,H);
      c.filter="none";
      c.fillStyle=type==="full"?"#f7ebd52a":"#f7ebd53b";
      c.fillRect(0,0,w,h);
      if(type==="full"){
        c.save();c.translate(w*.5,h*.953);c.scale(1,.129);
        const grad=c.createRadialGradient(0,0,0,0,0,w*.294);
        grad.addColorStop(0,"#3d252092");grad.addColorStop(1,"#49261b00");
        c.fillStyle=grad;c.fillRect(-w,-w,w*2,w*2);c.restore();
      }
    } else {
      const grad=c.createRadialGradient(w/2,h*.46,0,w/2,h*.52,w*.75);
      grad.addColorStop(0,"#efe6d9");grad.addColorStop(1,"#d1c5b7");
      c.fillStyle=grad;c.fillRect(0,0,w,h);
    }
    images.set(tag,cv);
    return cv;
  }
  function caption(ctx,x,y,w,idx){
    const title=names[idx], mark=codes[idx];
    setText(ctx,"600",30,ink);
    const line=ctx.measureText(title).width;
    const start=x+(w-line-84)*.5;
    setText(ctx,"bold",29,idx?ink:red,"left","Georgia");
    ctx.fillText(mark,start+(mark==="B"?13:0),y+11);
    rule(ctx,start+58,y-16,start+58,y+16,"#bbbcae",1.5);
    setText(ctx,"600",30,ink);
    ctx.fillText(title,start+81,y+11);
  }
  function apply(model,row){
    const c=model.internalModel.coreModel,m=c.getModel();
    const p=m.parameters;
    if(row.length!==p.ids.length)throw Error("Parameter count");
    p.values.set(row);
    c.update();
    model.deltaTime=0;
    return m.drawables;
  }
  function draw(model,x,y,w,h,cx,cy,scale,sampling){
    const renderer=stageApp.renderer;
    const rw=Math.ceil(w*sampling),rh=Math.ceil(h*sampling);
    if(lastSize!==rw+"/"+rh){
      renderer.resize(rw,rh);
      lastSize=rw+"/"+rh;
    }
    const s=scale*sampling;
    model.scale.set(s);
    model.position.set(rw*.5+(1920-cx)*s,rh*.5+(2500-cy)*s);
    model.deltaTime=0;
    renderer.render(model,{clear:true});
    g.drawImage(renderer.view,x,y,w,h);
  }
  window.sequence=(key,{common,signals,center,arm,armIndex})=>{
    frames[key]={common,signals,center,arm,armIndex};
    if(common.length!==arm.length)throw Error("Incomplete trace");
  };
  window.startStudio=(settings)=>{
    board=settings.board; chapters=settings.chapters;
    view=make(settings.width,settings.height);
    g=view.getContext("2d",{alpha:false,willReadFrequently:true});
    g.imageSmoothingEnabled=true;
    g.imageSmoothingQuality="high";
    const gl=stageApp.renderer.gl;
    return {size:[view.width,view.height],registered:checkRig(),gl:gl.getParameter(gl.VERSION)};
  };
  function compose(chapter,local){
    const ch=chapters[chapter], n=ch.models.length;
    const idx=ch.at+local*(ch.rate===1?2:1);
    const trace=frames[ch.track], common=trace.common[idx];
    const center=trace.center[idx];
    const x0=board?0:44,y0=board?0:120,margin=board?0:16;
    const cols=board?2:n, rows=board?2:1;
    const w=(view.width-2*x0-(cols-1)*margin)/cols;
    const h=board?view.height/2:844;
    if(!board){
      g.fillStyle=paper;g.fillRect(0,0,view.width,view.height);
      heading(g,ch,chapter);
    }
    const bg=sceneBack(w,h,ch.kind);
    const cx=ch.lock?center[0]:1920,cy=ch.lock?center[1]+ch.y:ch.y;
    for(let i=0;i<n;i++){
      const k=ch.models[i],m=k===0?master:candidate;
      const row=k===0?common:common.concat(trace.signals[idx][k-1]);
      const d=apply(m,row);
      // The reference is measured independently in the locally installed native
      // Core. Check a material point on each sleeve *after* the Web Core update.
      const id=d.ids.indexOf("JAD_R21_HIVER_MANCHE_L");
      const x=1920+d.vertexPositions[id][trace.armIndex*2]*3840;
      if(!(Math.abs(x-trace.arm[idx])<.1))throw Error("Désynchronisation "+[idx,k,x,trace.arm[idx]]);
      if(k===0)previousMotion=x;
      if(k>0 && ch.models[0]===0 && Math.abs(x-previousMotion)>.01)throw Error("Frame mismatch");
      const left=x0+(i%cols)*(w+margin),top=y0+Math.floor(i/cols)*h;
      g.save();
      if(!board){roundBox(g,left,top,w,h,13);g.clip();}
      g.drawImage(bg,left,top);
      draw(m,left,top,w,h,cx,cy,ch.scale,ch.sampling);
      g.restore();
      if(!board)caption(g,left,1015,w,k);
    }
    if(!board) {
      // Continuous chapter progress at the bottom, away from the silhouettes.
      const L=view.width-88,step=(L+8)/chapters.length;
      for(let j=0;j<chapters.length;j++){
        const x=44+j*step;
        g.fillStyle="#dedfd3";g.fillRect(x,1063,step-8,3);
        if(j<=chapter){
          g.fillStyle=j===chapter?red:"#627e6c";
          g.fillRect(x,1063,(step-8)*(j===chapter?(local+1)/ch.count:1),3);
        }
      }
    }
  }
  window.still=({chapter,local})=>{
    compose(chapter,local);
    return view.toDataURL("image/png");
  };
  window.sendFrames=async({chapter,first,count})=>{
    let time=performance.now();
    for(let f=first;f<first+count;f++){
      compose(chapter,f);
      const pixels=g.getImageData(0,0,view.width,view.height).data;
      const response=await fetch("/rgba",{method:"POST",body:new Blob([pixels]),
          headers:{"Content-Type":"application/octet-stream","X-Frame":String(written)}});
      if(!response.ok)throw Error("Encoder "+response.status);
      written++;
    }
    return [written,(performance.now()-time)/count];
  };
})();
