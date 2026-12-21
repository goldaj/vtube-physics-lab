/** Prepare real Cubism layers. Coordinates are in the registered winter illustration. */
import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module';
import {build, hash, spanAt} from '../../tools/wardrobe/layers.mjs';

const require = createRequire(new URL('../../tools/wardrobe/package.json', import.meta.url));
const {PNG} = require('pngjs');
const clamp = t => Math.max(0, Math.min(1, t));
const smooth = t => clamp(t)**2 * (3 - 2*clamp(t));
const mix = (a,b,f) => a+(b-a)*f;
const requireOK = (ok,reason) => {if (!ok) throw Error(reason);};
function load(file, checksum) {
  const b = fs.readFileSync(file);
  if (checksum) requireOK(hash(b)===checksum, 'Changed input '+path.basename(file));
  return b;
}
const png = im => PNG.sync.write(im);

function detach(source, back, tie, side) {
  const {width:w, height:h, data:src}=source;
  const cut = new PNG({width:w,height:h});
  const top = tie.rows[0][0], tip = tie.rows.at(-1)[0];
  const index = (x,y) => (y*w+x)*4;
  const color = (x,y,c) => src[index(Math.round(x),y)+c];
  let maxError=0, area=0;
  // Move the existing dark contact fringe with the ribbon. Do not copy
  // an opaque rectangle of tartan. At rest C = alpha*F + (1-alpha)*B.
  for(let y=top; y<=tip+14; y++) {
    const [l,r] = spanAt(tie.rows, Math.min(tip-4,y));
    const a=Math.floor(l)-6, b=Math.ceil(r)+6;
    for(let x=a; x<=b; x++) {
      const t=(x-a)/(b-a), p=index(x,y);
      const distance=Math.min(x-l, r-x, tip-y);
      const pin=smooth((y-top)/12);
      const replace=pin * smooth(Math.min(x-a,b-x)/4) * smooth((tip+14-y)/7);
      if (replace===0) continue;
      const under=[];
      for(let c=0;c<3;c++) {
        // Preserve the phase of horizontal stripes on the newly exposed area.
        const av=(u)=>[0,1,2].reduce((s,i)=>s+color(u+i*(u===a?-1:1),y,c)/3,0);
        const fine=color(x+side*22,y,c)-(color(x+side*22-2,y,c)+color(x+side*22+2,y,c))/2;
        const cloth=mix(av(a),av(b),t)+0.4*fine;
        const value = Math.round(mix(src[p+c],cloth,replace));
        under[c]=Math.max(0,Math.min(255,value));
        back.data[p+c]=under[c];
      }
      let alpha=pin * smooth((distance+1.6)/2.6);
      for(let c=0;c<3;c++) {
        const d=src[p+c]-under[c];
        if(d!==0) alpha=Math.max(alpha,d>0?d/(255-under[c]):-d/under[c]);
      }
      if(alpha<=0) continue;
      requireOK(cut.data[p+3]===0,'Overlapping extraction');
      alpha=Math.ceil(255*clamp(alpha))/255;
      cut.data[p+3]=Math.round(255*alpha);
      for(let c=0;c<3;c++) {
        cut.data[p+c]=Math.max(0,Math.min(255,Math.round(under[c]+(src[p+c]-under[c])/alpha)));
        maxError=Math.max(maxError,Math.abs(mix(under[c],cut.data[p+c],alpha)-src[p+c]));
      }
      area+=alpha;
    }
  }
  requireOK(maxError<0.501 && area>1000,'Bad separation');
  return {cut, diagnostic:{area:Math.round(area),maxChannelError:+maxError.toFixed(5)}};
}

// Follow the knit/waffle and knit/tartan boundaries on the source, including
// the dark one-pixel seam. Colour is used inside two narrow registered bands only.
function openingAt(source) {
  const edge=[];
  const inside = (x,y) => {
    const p=(y*source.width+x)*4;
    return source.data[p+3]>100 && source.data[p+1]>source.data[p];
  };
  for(let y=184;y<=998;y++) {
    let l=355,r=421;
    while(l>250 && !inside(l,y)) l--;
    while(r<530 && !inside(r,y)) r++;
    requireOK(l>250 && r<530, 'Missing border at '+y);
    edge.push([y,l+1.6,r-1.6]);
  }
  return edge.map(([y],i)=>[y,...[1,2].map(j=>{
    const v=[edge[i-1]??edge[i],edge[i],edge[i+1]??edge[i]].map(r=>r[j]);
    return (.25*v[0]+.5*v[1]+.25*v[2]);
  })]);
}

function separatePanels(im,source,opening,knit,waist,sheet,material,cfg) {
  const w=im.width, s=source.data, idx=(x,y)=>(y*w+x)*4;
  const fresh=()=>{const p=new PNG({width:w,height:im.height});p.data.set(s);return p;};
  const front=fresh(), shirt=fresh(), bow=new PNG({width:w,height:im.height});
  const fixed=(id,art,rows,order,cell=10)=>({id,art:material(id,art),rows,
      alpha:[0,255],feather:1,rig:{part:waist.rig.part,donor:waist.rig.donor,
                                  show:waist.rig.show,order,cell}});
  // Shorter under-panel at the collar and full coverage at the waist.
  for(const [y,l,r] of opening) {
    for(let x=130;x<=650;x++) {
      const p=idx(x,y), dx=Math.min(x-l,r-x), left=x<390;
      if(y<591) {
        if(dx<0) {
          const u=idx(Math.round(left?l+2:r-2),y);
          for(let c=0;c<3;c++) shirt.data[p+c]=s[u+c];
          if(y>=278) shirt.data[p+3]=255;
        }
        // Keep the gathered cream hem on the shirt, with the brown waist behind it.
        const h=interpolate([[320,581],[351,576],[364,580],[395,578],[432,584],[456,583]],x);
        shirt.data[p+3]*=smooth((h+1.5-y)/2.5);
        if(y>=544 && y<h+1) {
          const u=idx(Math.max(330,Math.min(446,x)),Math.ceil(h+3));
          for(let c=0;c<3;c++) im.data[p+c]=Math.round(mix(im.data[p+c],s[u+c],smooth((h+1-y)/1.5)));
        }
      }
      if(y<585 || dx>=3) continue;
      // Extend the interior stripe across the moving cut by more than the maximum
      // stroke, without repeating the green seam. Transition into matching trouser
      // material below the pocket instead of copying a single constant row.
      const k=Math.max(0,3-dx), side=left?1:-1;
      const ux=Math.round((left?l:r)+side*(3+Math.min(37,k*.65)));
      const v=idx(ux, y<661 ? Math.round(666+.5*(y-585)) : y);
      const under=idx(x,Math.round(1000+(999-y)*.51));
      const vertical=Math.max(smooth((k-27)/24),smooth((y-957)/42)*smooth(k/15));
      const f=smooth((3-dx)/3);
      for(let c=0;c<3;c++) {
        const horiz=mix(im.data[v+c],im.data[idx(ux+side,y)+c],.3);
        im.data[p+c]=Math.round(mix(im.data[p+c],mix(horiz,s[under+c],vertical),f));
      }
      if(y>=801 && x>=169 && x<=597) im.data[p+3]=255;
    }
  }
  // Recover the lower contour from the last green pixel along each column.
  // This removes rectangular pieces of trousers from the underside of the ribbing.
  for(let x=144;x<=632;x++) {
    if(x>303 && x<478) continue;
    let last=998;
    while(last>937) {
      const p=idx(x,last);
      if(s[p+3]>125 && s[p+1]>s[p]) break;
      last--;
    }
    for(let y=last+1;y<=1000;y++) {
      const p=idx(x,y);
      front.data[p+3]*=smooth((last+1.5-y)/1.4);
    }
  }
  // The static knot is distinct from both the waistband and the two free ends.
  // Extract its arch over a continuation of the flannel. The antialiased edge
  // is recomposited against that continuation, even on the two small loops.
  for(let y=585;y<=662;y++) for(let x=326;x<=452;x++) {
    const p=idx(x,y), u=idx(x,668+Math.round(.28*(662-y)));
    const shape=spanAt([[585,391,392],[590,365,417],[597,358,422],[605,346,437],
                        [624,332,449],[640,331,449],[653,337,444],[662,354,433]],y);
    const dist=Math.min(x-shape[0],shape[1]-x,y-589,657-y,
      Math.max(Math.abs(x-391)-29,642-y));
    const a=smooth((dist+3.5)/4);
    if(a<=0) continue;
    bow.data[p+3]=Math.ceil(255*a);
    for(let c=0;c<3;c++) {
      bow.data[p+c]=im.data[p+c];
      if(a===1) im.data[p+c]=im.data[u+c];
    }
  }
  const plaid=material('Fond',im);
  waist.art=plaid;
  waist.rows=[[551,289,494],[650,286,494],[856,252,522]];
  for(const p of sheet.pieces) {
    if(p.id.includes('_FLANELLE_')) {
      p.art=plaid;
      const left=p.id.endsWith('_L');
      const top=left?[[808,259,416],[900,236,414],[940,207,409],[968,177,403],[977,169,402],[995,169,399]]:
                     [[808,359,517],[900,358,540],[940,362,568],[968,366,593],[977,367,597],[995,373,597]];
      p.rows=[...top,...p.rows.filter(r=>r[0]>=1003)];
    }
  }
  // The hem remains one connected mesh, with the two edges following the same
  // response. The ivory shirt has its own layer behind it.
  knit.art=material('Bordure',front);
  // The sleeve and the body separate at the wrist. The original drawing
  // has two green islands here. Keep the cuff on its own arm, not on the hip.
  knit.rows=[...knit.rows.filter(r=>r[0]<=834),...cfg.pocketEdge,
             ...knit.rows.filter(r=>r[0]>880)];
  knit.holes=[[[181,308,470],...opening,[1000,263,522]]];
  return [
    fixed(cfg.shirt,shirt,[[179,284,495],[222,286,496],[261,298,486],[313,316,474],
      [391,326,459],[480,321,455],[550,316,457],[589,314,459]],502,13),
    fixed(cfg.knot,bow,[[583,324,454],[664,324,454]],503,6)
  ];
}

function interpolate(rows,x) {
  return spanAt(rows.map(([u,v])=>[u,v,v]),Math.min(rows.at(-1)[0],Math.max(rows[0][0],x)))[0];
}

function main(root,profile,out) {
  const cfg=JSON.parse(load(profile));
  const recipe=JSON.parse(load(path.join(root,cfg.pattern),cfg.hashes.pattern));
  const dir=path.dirname(path.resolve(root,cfg.pattern));
  const sheet=recipe.sheets.find(s=>s.id===cfg.sheet);
  const bytes=load(path.join(dir,sheet.file),sheet.sha256);
  const source=PNG.sync.read(bytes), back=PNG.sync.read(bytes);
  const waist=sheet.pieces.find(p=>p.id===cfg.waist), knit=sheet.pieces.find(p=>p.id===cfg.knit);
  requireOK(waist.rig.sway.parameter===knit.rig.sway.parameter,'Baseline changed');
  const control=waist.rig.sway.parameter;
  const masks={}, scratch=path.resolve(out,'reserves');
  requireOK(!fs.existsSync(out),'Choose a new working directory');
  fs.mkdirSync(scratch,{recursive:true});
  function material(id, im) {
    const buf=png(im), file=path.join(scratch,id+'.png');
    fs.writeFileSync(file,buf,{flag:'wx'});
    return {file,sha256:hash(buf)};
  }
  delete waist.rig.sway;
  const newParts=cfg.ties.map((tie,i)=>{
    const {cut,diagnostic}=detach(source,back,tie,i===0?-1:1);
    masks[tie.id]=diagnostic;
    const left=Math.floor(Math.min(...tie.rows.map(r=>r[1])))-10;
    const right=Math.ceil(Math.max(...tie.rows.map(r=>r[2])))+10;
    return {id:tie.id,art:material(tie.id,cut),alpha:[0,255],feather:1,
      rows:[[tie.rows[0][0]-2,left,right],[tie.rows.at(-1)[0]+16,left,right]],
      rig:{part:waist.rig.part,donor:waist.rig.donor,show:waist.rig.show,
           order:waist.rig.order+2,cell:4,
           sway:{parameter:control,zones:[{x:[1660,1780,2070,2190],y:[2030,2228,2270,2380],delta:[42,0]}]}}};
  });
  const panels=separatePanels(back,source,openingAt(source),knit,waist,sheet,material,cfg);
  waist.rig.order=501;
  knit.rig.order=505;
  for(const [i,z] of knit.rig.sway.zones.entries()) {
    z.x=i===0?[1080,1290,1710,1855]:[1985,2120,2540,2760];
    z.y=[1990,2685,2760,2890];
    z.delta=[44,(i===0?1:-1)*5.5];
  }
  sheet.pieces.splice(sheet.pieces.indexOf(knit),0,...panels,...newParts);
  const result=build(recipe,dir,path.join(out,'layers'));
  const info={masks,panels:result.layers.length,page:result.atlas.size,controls:control,
    ids:result.layers.filter(r=>r.sheet===cfg.sheet).map(r=>r.id)};
  fs.writeFileSync(path.join(out,'separation.json'),JSON.stringify(info,null,2)+'\n');
  console.log(JSON.stringify(info));
}
if(process.argv.length!==5) throw Error('node decoupe.mjs JADE PROFIL NOUVEAU_DOSSIER');
main(...process.argv.slice(2));
