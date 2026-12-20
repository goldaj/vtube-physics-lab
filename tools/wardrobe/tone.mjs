/** Piecewise linear RGB curves with a soft colour key and optional strength by source row. */
const check = (v, msg) => {if(!v) throw new Error(msg);};
const unit = x => Math.min(1,Math.max(0,x));
const smooth = x => x*x*(3-2*x);

function curve(points, maximum) {
  check(Array.isArray(points) && points.length>=2 && points.every((p,i)=>
    Array.isArray(p) && p.length===2 && p.every(Number.isFinite) &&
    p[1]>=0 && p[1]<=maximum && (!i || (p[0]>points[i-1][0] &&
    (maximum===1 || p[1]>=points[i-1][1])))), 'Invalid tone curve');
  if(maximum===255) check(points[0][0]===0 && points.at(-1)[0]===255, 'Incomplete RGB domain');
  return x=>{
    let i=1;
    while(i<points.length-1 && x>points[i][0]) i++;
    const [xa,a]=points[i-1], [xb,b]=points[i];
    return a+(b-a)*unit((x-xa)/(xb-xa));
  };
}

export function toneTransform(spec) {
  if(spec===undefined) return null;
  check(spec && Array.isArray(spec.key) && spec.key.length===5 && spec.key.every(Number.isFinite)
    && spec.key[3]<spec.key[4],'Invalid tone key');
  const [cr,cg,cb,low,high]=spec.key;
  const amount=spec.strength===undefined ? ()=>1 : curve(spec.strength,1);
  const tables=[spec.red,spec.green,spec.blue].map(points=>{
    const f=curve(points,255);
    return Float64Array.from({length:256},(_,c)=>f(c)-c);
  });
  return (pixels,p,y)=>{
    const score=cr*pixels[p]+cg*pixels[p+1]+cb*pixels[p+2];
    if(score<=low) return;
    const gain=amount(y)*smooth(unit((score-low)/(high-low)));
    for(let i=0;i<3;i++) {
      const c=pixels[p+i];
      pixels[p+i]=Math.round(c+tables[i][c]*gain);
    }
  };
}

export function tonePanel(image, top, adjust) {
  if(!adjust) return;
  for(let y=0;y<image.height;y++) for(let x=0;x<image.width;x++) {
    const p=(y*image.width+x)*4;
    if(image.data[p+3]) adjust(image.data,p,y+top);
  }
}
