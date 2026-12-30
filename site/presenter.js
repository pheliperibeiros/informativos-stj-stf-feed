import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const BASE='https://qwlxzrzihrezzkchqfnf.supabase.co/storage/v1/object/public/media/models/';
const MODELS={'João':'joao.glb','Paulo':'paulo.glb','Julia':'julia.glb','Malu':'malu.glb'};
const VISEME={PP:{mouthClose:.9,jawOpen:0},FF:{mouthFunnel:.5,jawOpen:.15},TH:{jawOpen:.3},DD:{jawOpen:.35},kk:{jawOpen:.4},CH:{mouthFunnel:.7,jawOpen:.25},SS:{mouthStretchLeft:.4,mouthStretchRight:.4,jawOpen:.15},nn:{jawOpen:.25},RR:{mouthFunnel:.4,jawOpen:.3},aa:{jawOpen:.85,mouthOpen:.6},E:{jawOpen:.5,mouthStretchLeft:.3,mouthStretchRight:.3},I:{jawOpen:.3,mouthStretchLeft:.5,mouthStretchRight:.5},O:{jawOpen:.6,mouthFunnel:.8},U:{jawOpen:.35,mouthPucker:.8},sil:{jawOpen:0}};
const isIOS=/iPad|iPhone|iPod/.test(navigator.userAgent);
export function presenterName(p){return (p.persona||'').split(',')[0].trim()}
export function stageHTML(p){
 const name=presenterName(p);
 if(MODELS[name]) return `<div class="stage" data-model="${MODELS[name]}"><img class="stage-bg" src="${p.posterUrl||''}" alt=""><canvas></canvas><button class="play" aria-label="Ouvir ${name}">▶ ${name} explica</button><video class="voice" playsinline preload="metadata" src="${p.videoUrl}"></video></div>`;
 if(name==='Lívia'||name==='Caio'){const female=name==='Lívia';return `<div class="stage whiteboard"><svg viewBox="0 0 300 360"><rect width="300" height="360" fill="#fdfdf8"/><circle cx="150" cy="130" r="70" fill="${female?'#f2c9a0':'#e8b88a'}" stroke="#222" stroke-width="4"/>${female?'<path d="M80 130 Q70 40 150 45 Q230 40 220 150 L200 90 Q150 60 100 90 Z" fill="#5b3a1e"/>':'<path d="M85 110 Q90 55 150 55 Q215 55 215 110 Q180 75 150 80 Q115 75 85 110Z" fill="#222"/>'}<circle cx="125" cy="125" r="6"/><circle cx="175" cy="125" r="6"/><ellipse class="mouth" cx="150" cy="165" rx="18" ry="4" fill="#7a2e2e"/><path d="M70 360 Q80 240 150 235 Q220 240 230 360Z" fill="${female?'#7c3aed':'#1b3a5f'}"/></svg><button class="play">▶ ${name} explica</button><video class="voice" playsinline preload="metadata" src="${p.videoUrl}"></video></div>`}
 return `<video controls playsinline preload="metadata" poster="${p.posterUrl||''}" src="${p.videoUrl}"></video>`;
}
export function initStages(posts){
 document.querySelectorAll('.stage').forEach((stage,i)=>{
  const post=posts[i]; if(!post) return;
  const video=stage.querySelector('.voice'),btn=stage.querySelector('.play');
  let mouth=stage.querySelector('.mouth'),morphs=[],raf;
  const plan=post.phonemePlan||[];
  function currentViseme(t){const x=plan.find(v=>t>=v.start&&t<v.end);return x?x.viseme:'sil'}
  function animate(){
   const t=video.currentTime,shape=VISEME[currentViseme(t)]||{};
   if(mouth) mouth.setAttribute('ry',String(3+(shape.jawOpen||0)*16));
   morphs.forEach(m=>{for(const k in m.dict){const target=shape[k]||0;m.mesh.morphTargetInfluences[m.dict[k]]+=(target-m.mesh.morphTargetInfluences[m.dict[k]])*.45}});
   if(!video.paused&&!video.ended) raf=requestAnimationFrame(animate);
  }
  btn.onclick=async()=>{
   if(!video.paused){video.pause();btn.textContent='▶ Continuar';cancelAnimationFrame(raf);return}
   if(stage.dataset.model&&!stage.dataset.loaded){btn.textContent='Carregando personagem…';await loadModel(stage,m=>morphs=m);stage.dataset.loaded=1}
   await video.play();btn.textContent='⏸ Pausar';animate();
  };
  video.onended=()=>btn.textContent='▶ Ouvir de novo';
 });
}
async function loadModel(stage,setMorphs){
 const canvas=stage.querySelector('canvas');
 const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));
 renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;
 renderer.toneMappingExposure=isIOS?1.28:1.18;
 const scene=new THREE.Scene();
 scene.add(new THREE.AmbientLight(0xffffff,isIOS?1.15:.5));
 const key=new THREE.DirectionalLight(0xffe0b8,6.2);key.position.set(-2,2,3);scene.add(key);
 const fill=new THREE.SpotLight(0xc9d2ec,13,0,.6,.5);fill.position.set(2,1,3);scene.add(fill);
 const rim=new THREE.SpotLight(0x8888aa,26,0,.7,.5);rim.position.set(1.5,2,-2);scene.add(rim);
 const camera=new THREE.PerspectiveCamera(28,3/4,.1,100);camera.position.set(0,1.55,2.2);camera.lookAt(0,1.45,0);
 const gltf=await new GLTFLoader().loadAsync(BASE+stage.dataset.model);
 const model=gltf.scene;scene.add(model);
 const morphs=[];
 model.traverse(o=>{
  if(o.isMesh&&o.morphTargetDictionary){morphs.push({mesh:o,dict:o.morphTargetDictionary});
   if(/lash|cilio/i.test(o.name))o.visible=false;
   if(o.material){o.material.side=THREE.DoubleSide}}
 });
 setMorphs(morphs);
 function resize(){const w=stage.clientWidth,h=stage.clientHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}
 resize();addEventListener('resize',resize);
 (function loop(){requestAnimationFrame(loop);model.rotation.y=Math.sin(performance.now()/4000)*.04;renderer.render(scene,camera)})();
}
