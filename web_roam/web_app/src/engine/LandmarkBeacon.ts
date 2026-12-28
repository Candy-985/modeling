import * as THREE from 'three';

export class LandmarkBeacon {
  readonly group = new THREE.Group();
  private readonly ring: THREE.Mesh<THREE.RingGeometry, THREE.MeshBasicMaterial>;
  private readonly beam: THREE.Mesh<THREE.CylinderGeometry, THREE.MeshBasicMaterial>;
  private active = false;
  private opacity = 0;
  private radius = 1;
  private time = 0;

  constructor() {
    const ringGeometry = new THREE.RingGeometry(0.84, 1, 48);
    ringGeometry.rotateX(-Math.PI / 2);
    this.ring = new THREE.Mesh(ringGeometry, new THREE.MeshBasicMaterial({
      color: '#ffd172',
      transparent: true,
      opacity: 0,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    }));

    const beamGeometry = new THREE.CylinderGeometry(0.06, 0.19, 1, 12, 1, true);
    beamGeometry.translate(0, 0.5, 0);
    const vertices = beamGeometry.getAttribute('position');
    const colors = new Float32Array(vertices.count * 4);
    colors.fill(1);
    for (let i = 0; i < vertices.count; i += 1) colors[i * 4 + 3] = 1 - vertices.getY(i);
    beamGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 4));
    this.beam = new THREE.Mesh(beamGeometry, new THREE.MeshBasicMaterial({
      color: '#ffb952',
      vertexColors: true,
      transparent: true,
      opacity: 0,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    }));

    this.group.name = 'LandmarkBeacon';
    this.group.visible = false;
    this.group.add(this.ring, this.beam);
  }

  show(x: number, groundY: number, z: number, landmarkHeight: number): void {
    this.radius = THREE.MathUtils.clamp(3.5 + landmarkHeight, 3.5, 15);
    this.beam.scale.y = Math.max(9, landmarkHeight * 2 + 5);
    this.group.position.set(x, groundY + 0.12, z);
    this.active = true;
    this.group.visible = true;
  }

  hide(): void {
    this.active = false;
  }

  update(dt: number): void {
    if (!this.group.visible) return;
    this.opacity = THREE.MathUtils.damp(this.opacity, this.active ? 1 : 0, 9, dt);
    if (!this.active && this.opacity < 0.01) {
      this.opacity = 0;
      this.group.visible = false;
      return;
    }

    this.time += dt;
    const pulse = 0.5 + 0.5 * Math.sin(this.time * 2);
    this.ring.scale.setScalar(this.radius * (1 + pulse * 0.065));
    this.ring.material.opacity = this.opacity * (0.40 + 0.23 * pulse);
    this.beam.material.opacity = this.opacity * (0.26 + 0.15 * pulse);
  }

  dispose(): void {
    this.group.removeFromParent();
    this.ring.geometry.dispose();
    this.ring.material.dispose();
    this.beam.geometry.dispose();
    this.beam.material.dispose();
  }
}
