import guideMath from './guide.mjs'
import {sunAt,poseAt,VIEW} from './source.mjs'
export {sunAt}
const rad=Math.PI/180, clamp=guideMath.bound
const lerp=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k)
const delta=(a,b)=>a.map((v,i)=>v-b[i])
const len=a=>Math.hypot(...a)
const unit=a=>a.map(x=>x/len(a))
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a]
export const encode=v=>v.map(n=>Math.round((n+20000)*10000))
function ramp(points,x){
 let i=1;while(i<points.length-1&&x>points[i][0])i++
 const [a,v]=points[i-1],[b,w]=points[i]
 return v+clamp((x-a)/(b-a),0,1)*(w-v)
}
const color=(p,x)=>[16,8,0].reduce((c,k)=>c*256+Math.round(ramp(p.map(([a,b])=>[a,(b>>k)&255]),x)),0)
export function light(month,hour){
 const {alt,dir}=sunAt(month,hour),d=alt/rad
 const v=unit([dir[0],Math.max(.02,dir[1]),dir[2]])
 const intensity=ramp([[-1.2,0],[.5,3.2],[5,6.4],[14,7.4],[30,6.4],[60,5.6]],d)
 const ambient=ramp([[-9,.42],[-3,.7],[2,.85],[14,.95],[35,1.45],[60,1.7]],d)
 return [...encode([v[0]*2600,120+v[1]*2600,60+v[2]*2600,intensity,ambient]),
 color([[-2,0xff3512],[2,0xff5a22],[6,0xff8038],[12,0xffa558],[20,0xffcb8c],[35,0xfff0da],[60,0xffffff]],d),
 color([[-9,0x3a55a0],[0,0x7f93d0],[12,0x8fb0e6],[40,0xdcebf6]],d),
 color([[-9,0x17355c],[-4,0x477fb4],[0,0x93a0ba],[5,0xc4b3ac],[12,0xd3c6b6],[22,0xcbd8df],[50,0xc3dcea]],d),
 color([[-9,0x071a3a],[-4,0x0f3a78],[0,0x2f5f9c],[6,0x3f78b6],[16,0x3f82c6],[35,0x2a75c6],[60,0x1f6cc2]],d),
 color([[-9,0x2a3350],[-4,0xd98a5c],[0,0xff7a2c],[6,0xffa04e],[13,0xf2b06c],[24,0x6b5a42],[50,0x2c2c2c]],d),
 ...encode([ramp([[-9,0],[-5,.16],[-1,1],[12,.62],[26,0]],d)*(sunAt(month,hour).az>0?.72:1),ramp([[-6,3000],[4,3300],[16,4800],[40,7000]],d),ramp([[-9,.03],[-2,.12],[3,.34],[12,.72],[30,1]],d)])]
}
function ground(data,x,z){
 const [a,b,w,h]=data.box,[rows,cols]=data.shape,i=Math.floor((x-a)*cols/w),j=Math.floor((z-b)*rows/h)
 return i>=0&&i<cols&&j>=0&&j<rows?Math.max(0,data.height?.[j*cols+i]||0):0
}
function target(data,ids,{side=-210,far=470,up=80},portrait){
 const a=[0,1,2].map(k=>ids.reduce((s,i)=>s+data.spots[i][k],0)/ids.length)
 a[1]-=18
 const x=a[0]+side,z=a[2]-far*(portrait?1.35:1)
 return [x,Math.max(26,a[1]+up,ground(data,x,z)+30),z,...a]
}
export function view(data,id,portrait,month,hour,time=0,arrive=1,hand=[0,0]){
 if(id==='towers')return [-1450,260,-900,-840,110,-60]
 if(id!=='home'){const [names,opts]=VIEW[id];return target(data,names.map(n=>data.crags[n]),opts,portrait)}
 const s=sunAt(month,hour),p=poseAt(s,s.alt/rad,s.az>0,{portrait})
 const far=(.5+.5*Math.cos(Math.PI*arrive))**1.5
 const a=(p[3]+hand[0]*2.6-far*16)*rad,b=(p[4]-hand[1]*1.2+far*1.5)*rad
 const fx=Math.sin(a),fz=-Math.cos(a),side=Math.sin(time*.11)*42+hand[0]*46,dist=-(portrait?270:0)-far*1150
 const x=p[0]-fz*side+fx*dist,z=p[2]+fx*side+fz*dist
 let y=p[1]+(portrait?40:0)+Math.sin(time*.083)*7-hand[1]*12;y+=(46-y)*far
 return [x,y,z,x+fx*1000*Math.cos(b),y+Math.sin(b)*1000,z+fz*1000*Math.cos(b)]
}
export function interpolate(a,b,t){
 if(t<=0)return a;if(t>=1)return b
 const k=guideMath.ease(t),v=lerp(a,b,k)
 v[1]+=Math.sin(k*Math.PI)*Math.min(160,len(delta(a,b).slice(0,3))*.12)
 return v
}
export async function start(canvas){
 const [{connect},data,buffer]=await Promise.all([import('./main.js'),fetch('targets.json').then(r=>r.json()),fetch('height.bin').then(r=>r.arrayBuffer())])
 data.height=new Float32Array(buffer)
 let visible=false
 let w,h,portrait,fov,position,flight=null,explore=false,paused=false,paint=()=>{},last=0,time=0,arrive=0,month=6,hour=12,lighting=true,offset=[0,0],hand=[0,0]
 function size(){w=canvas.parentElement.clientWidth;h=canvas.parentElement.clientHeight;portrait=w<h*.8;fov=portrait?46:36}
 size()
 const home=()=>view(data,'home',portrait,month,hour,time,arrive,hand)
 position=home()
 function move(b,sec=2.6){flight={a:position,b,t:0,sec};if(!sec){position=b;flight=null}}
 function tick(app,ms){
  if(paused)return false
  const dt=Math.min(.05,(ms-last)/1000||.016);last=ms;visible=canvas.parentElement.classList.contains("live");if(visible)time+=dt
  app.push(92,encode([7*Math.sin(time*.51),.18*Math.sin(time*1.7),12*Math.sin(time*.35)]))
  if(lighting){app.push(91,light(month,hour));lighting=false}
  if(flight){
   flight.t+=dt/flight.sec;position=interpolate(flight.a,flight.b,flight.t)
   if(flight.t>=1)flight=null
  }else if(!explore && visible){arrive=Math.min(1,arrive+dt/2.6);position=home()}
  app.push(90,encode([...position,fov,w,h,...offset]));paint();return true
 }
 function project(id){
  const v=delta(data.spots[id],position),front=unit(delta(position.slice(3),position)),right=unit(cross(front,[0,1,0])),up=cross(right,front)
  const depth=dot(v,front),k=h/2/Math.tan(fov*rad/2)/depth
  const x=w*(.5-offset[0])+k*dot(v,right),y=h*(.5-offset[1])-k*dot(v,up)
  return {x,y,d:len(v),on:depth>4&&x>-.025*w&&x<w*1.025&&y>-.025*h&&y<h*1.025}
 }
 let drag
 function orbit(dx,dy,scale=1){
  const a=position.slice(3),v=delta(position.slice(0,3),a),r=len(v),theta=Math.atan2(v[0],v[2])-dx*.006,phi=clamp(Math.acos(v[1]/r)-dy*.006,.5,1.5),d=clamp(r*scale,110,1500)
  const x=a[0]+Math.sin(theta)*Math.sin(phi)*d,z=a[2]+Math.cos(theta)*Math.sin(phi)*d
  position=[x,Math.max(8,a[1]+Math.cos(phi)*d,ground(data,x,z)+14),z,...a];flight=null
 }
 canvas.addEventListener('pointerdown',e=>{if(explore){drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)}})
 canvas.addEventListener('pointermove',e=>{if(explore&&drag){orbit(e.clientX-drag[0],e.clientY-drag[1]);drag=[e.clientX,e.clientY]}})
 canvas.addEventListener('lostpointercapture',()=>drag=null)
 canvas.addEventListener('wheel',e=>{if(explore){e.preventDefault();orbit(0,0,Math.exp(e.deltaY*.001))}},{passive:false})
 const begin=await connect(tick)
 new ResizeObserver(size).observe(canvas.parentElement)
 return {begin,project,size,sunAt,onpaint:f=>paint=f,pause:b=>paused=b,hand:(x,y)=>hand=[x,y],offset:(x=0,y=0)=>offset=[x,y],
  setSun(m,t){month=m;hour=t;lighting=true;return sunAt(m,t)},
  explore(on){explore=on;if(!on){arrive=1;move(home(),2.2)}},
  go(ids,opts={}){move(target(data,ids,opts,portrait),opts.sec)},
  look(p,a,sec){move([...p,...a],sec)}}
}
