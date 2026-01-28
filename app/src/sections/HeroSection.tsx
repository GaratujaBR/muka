import { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Upload } from 'lucide-react';

gsap.registerPlugin(ScrollTrigger);

export default function HeroSection() {
  const sectionRef = useRef<HTMLElement>(null);
  const contentRef = useRef<HTMLDivElement>(null);
  const bgRef = useRef<HTMLDivElement>(null);
  const labelRef = useRef<HTMLSpanElement>(null);
  const headlineRef = useRef<HTMLHeadingElement>(null);
  const bodyRef = useRef<HTMLParagraphElement>(null);
  const ctaRef = useRef<HTMLDivElement>(null);
  const helperRef = useRef<HTMLParagraphElement>(null);
  const waveRef = useRef<SVGPathElement>(null);

  useEffect(() => {
    const section = sectionRef.current;
    const content = contentRef.current;
    const bg = bgRef.current;
    const label = labelRef.current;
    const headline = headlineRef.current;
    const body = bodyRef.current;
    const cta = ctaRef.current;
    const helper = helperRef.current;
    const wave = waveRef.current;

    if (!section || !content || !bg || !label || !headline || !body || !cta || !helper || !wave) return;

    const ctx = gsap.context(() => {
      // Initial state - all hidden
      gsap.set([label, body, cta, helper], { opacity: 0, y: 20 });
      gsap.set(headline, { opacity: 0 });
      gsap.set(headline.querySelectorAll('.word'), { opacity: 0, y: 40 });
      gsap.set(bg, { opacity: 0, scale: 1.06 });
      gsap.set(wave, { strokeDashoffset: 1000 });

      // Auto-play entrance animation
      const entranceTl = gsap.timeline({ delay: 0.2 });

      entranceTl
        .to(bg, { opacity: 1, scale: 1, duration: 1.2, ease: 'power2.out' })
        .to(label, { opacity: 1, y: 0, duration: 0.6, ease: 'power2.out' }, '-=0.8')
        .to(headline.querySelectorAll('.word'), { 
          opacity: 1, 
          y: 0, 
          duration: 0.7, 
          stagger: 0.05, 
          ease: 'power2.out' 
        }, '-=0.5')
        .to(headline, { opacity: 1, duration: 0.1 }, '-=0.7')
        .to(body, { opacity: 1, y: 0, duration: 0.6, ease: 'power2.out' }, '-=0.4')
        .to(cta, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: 'power2.out' }, '-=0.3')
        .to(helper, { opacity: 1, y: 0, duration: 0.5, ease: 'power2.out' }, '-=0.2')
        .to(wave, { strokeDashoffset: 0, duration: 0.9, ease: 'power2.inOut' }, '-=0.8');

      // Scroll-driven exit animation
      const scrollTl = gsap.timeline({
        scrollTrigger: {
          trigger: section,
          start: 'top top',
          end: '+=130%',
          pin: true,
          scrub: 0.6,
          onLeaveBack: () => {
            // Reset all elements to visible when scrolling back to top
            gsap.to([label, body, cta, helper], { opacity: 1, x: 0, y: 0, duration: 0.3 });
            gsap.to(headline.querySelectorAll('.word'), { opacity: 1, x: 0, duration: 0.3 });
            gsap.to(bg, { scale: 1, y: 0, duration: 0.3 });
          }
        }
      });

      // SETTLE phase (0-70%): subtle background scale
      scrollTl.fromTo(bg, 
        { scale: 1 }, 
        { scale: 1.03, ease: 'none' }, 
        0
      );

      // EXIT phase (70-100%)
      scrollTl.fromTo(content, 
        { x: 0, opacity: 1 }, 
        { x: '-18vw', opacity: 0, ease: 'power2.in' }, 
        0.70
      );

      scrollTl.fromTo(bg, 
        { scale: 1.03, y: 0 }, 
        { scale: 1.08, y: '-6vh', ease: 'power2.in' }, 
        0.70
      );

    }, section);

    return () => ctx.revert();
  }, []);

  return (
    <section ref={sectionRef} className="section-pinned z-10">
      {/* Background Image */}
      <div 
        ref={bgRef}
        className="absolute inset-0 w-full h-full"
        style={{ willChange: 'transform, opacity' }}
      >
        <img 
          src="/hero_singer.jpg" 
          alt="Singer performing" 
          className="w-full h-full object-cover"
        />
        <div className="absolute inset-0 gradient-overlay-left" />
      </div>

      {/* Sound Wave SVG */}
      <svg 
        className="absolute left-[8vw] top-[38vh] w-[40vw] h-[80px] pointer-events-none"
        viewBox="0 0 600 80"
        preserveAspectRatio="none"
      >
        <path
          ref={waveRef}
          className="sound-wave"
          strokeDasharray="1000"
          strokeDashoffset="1000"
          d="M0,40 Q30,10 60,40 T120,40 T180,40 T240,40 T300,40 T360,40 T420,40 T480,40 T540,40 T600,40 M0,40 Q30,70 60,40 T120,40 T180,40 T240,40 T300,40 T360,40 T420,40 T480,40 T540,40 T600,40"
        />
      </svg>

      {/* Content */}
      <div 
        ref={contentRef}
        className="absolute left-[8vw] top-1/2 -translate-y-1/2 w-[44vw] max-w-[640px]"
        style={{ willChange: 'transform, opacity' }}
      >
        {/* Micro Label */}
        <span 
          ref={labelRef}
          className="font-mono text-xs uppercase tracking-[0.14em] text-[#A7B0C8] mb-6 block"
        >
          Vocal-to-Lyrics System
        </span>

        {/* Headline */}
        <h1 
          ref={headlineRef}
          className="text-[clamp(44px,6vw,84px)] font-extrabold text-[#F4F6FF] mb-6 leading-[0.95]"
        >
          <span className="word inline-block">Turn</span>{' '}
          <span className="word inline-block">voice</span>{' '}
          <span className="word inline-block">into</span>{' '}
          <span className="word inline-block text-[#B6FF2E]">words.</span>
        </h1>

        {/* Body */}
        <p 
          ref={bodyRef}
          className="text-lg text-[#A7B0C8] mb-8 leading-relaxed max-w-[480px]"
        >
          Upload a vocal take. We translate its rhythm, stress, and feel into lyrics that fit—without changing your melody.
        </p>

        {/* CTA */}
        <div ref={ctaRef} className="flex items-center gap-4 mb-4">
          <button className="btn-primary flex items-center gap-2">
            <Upload className="w-4 h-4" />
            Upload audio
          </button>
        </div>

        {/* Helper */}
        <p 
          ref={helperRef}
          className="font-mono text-xs text-[#A7B0C8] tracking-wide"
        >
          MP3 / WAV · Up to 10 minutes · Private processing
        </p>
      </div>

      {/* Beta Pill */}
      <div className="absolute right-[6vw] top-[18vh] px-4 py-2 rounded-full bg-[#0B0E1A] border border-[#B6FF2E]/30">
        <span className="font-mono text-xs uppercase tracking-wider text-[#B6FF2E]">Beta</span>
      </div>
    </section>
  );
}
