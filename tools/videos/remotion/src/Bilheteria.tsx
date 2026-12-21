import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
const OURO = '#E8B53A', VERM = '#D63A2F', CREME = '#F4E9D2';
const fmt = (n: number) => Math.round(n).toLocaleString('pt-BR');
const Barra: React.FC<{x: number; valor: number; max: number; cor: string; rot: string; atraso: number; contaAte: number}> = ({x, valor, max, cor, rot, atraso, contaAte}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const s = spring({frame: f - atraso, fps, config: {damping: 14, stiffness: 70, mass: 1.1}});
  const h = 760 * (valor / max) * s;
  const n = interpolate(f, [atraso, atraso + 40], [0, contaAte], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const brilho = interpolate(Math.sin((f - atraso) / 8), [-1, 1], [0.55, 1]);
  return (
    <div style={{position: 'absolute', left: x, bottom: 560, width: 300, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <div style={{fontFamily: 'DejaVu Sans', fontWeight: 800, fontSize: 72, whiteSpace: 'nowrap', color: cor, marginBottom: 18, opacity: s, transform: `translateY(${(1 - s) * 40}px)`}}>US$ {fmt(n)} MI</div>
      <div style={{width: 260, height: h, borderRadius: '18px 18px 4px 4px', background: `linear-gradient(180deg, ${cor} 0%, ${cor}88 100%)`, boxShadow: `0 0 ${60 * brilho}px ${cor}66`}}/>
      <div style={{fontFamily: 'DejaVu Sans', fontSize: 46, letterSpacing: 4, color: CREME, marginTop: 24, opacity: s}}>{rot}</div>
    </div>
  );
};
export const Bilheteria: React.FC = () => {
  const f = useCurrentFrame();
  const zoom = interpolate(f, [0, 180], [1.0, 1.06]);
  const queda = f > 105 ? spring({frame: f - 105, fps: 30, config: {damping: 9, stiffness: 160}}) : 0;
  const poeira = Array.from({length: 40}, (_, i) => {
    const px = (i * 263) % 1080, vy = 0.6 + (i % 7) * 0.25, py = (1920 - ((f * vy * 3 + i * 97) % 1920));
    return <div key={i} style={{position: 'absolute', left: px, top: py, width: 4 + (i % 3) * 2, height: 4 + (i % 3) * 2, borderRadius: 99, background: OURO, opacity: 0.12 + (i % 5) * 0.04}}/>;
  });
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 35%, #3a2a14 0%, #160f08 55%, #070504 100%)', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${zoom})`}}>
        {poeira}
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 520, height: 6, background: `${OURO}55`}}/>
        <Barra x={150} valor={120} max={120} cor={OURO} rot="CUSTO" atraso={10} contaAte={120}/>
        <Barra x={630} valor={14} max={120} cor={VERM} rot="BILHETERIA" atraso={55} contaAte={14}/>
        <div style={{position: 'absolute', left: 430, width: 560, top: 700, textAlign: 'center', fontFamily: 'DejaVu Sans', fontWeight: 900, fontSize: 104, color: VERM,
          transform: `scale(${2.4 - 1.4 * queda}) rotate(${-8 * queda}deg)`, opacity: queda, textShadow: '0 8px 30px #000'}}>−106 MI</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
