// The only file to change. build() makes the scene once; update(t) sets everything from t (seconds, 0 to 10).
import * as THREE from 'three';
import {M,mesh} from '/kit.js';
export async function build(renderer){
  const scene=new THREE.Scene();scene.background=new THREE.Color('#1b2433');
  const camera=new THREE.PerspectiveCamera(40,9/16,.05,500);camera.position.set(0,1.6,6);camera.lookAt(0,1.2,0);
  scene.add(new THREE.HemisphereLight('#cfe4ff','#554433',1.5));
  const cube=mesh(new THREE.BoxGeometry(1,1,1),M('#c0392b'),0,1.2,0);scene.add(cube);
  return {scene,camera,update(t){cube.rotation.y=t}};
}
