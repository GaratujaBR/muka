import { useEffect, useRef, useState } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

const processingSteps = [
  'Extracting vocal units',
  'Grouping syllables', 
  'Estimating stress',
  'Mapping vowel openness',
  'Building structure'
];

export default function ProcessingSection() {
  const sectionRef = useRef<HTMLElement>(null);
  const contentRef = useRef<HTMLDivElement>(null);
  const bgRef = useRef<HTMLDivElement>(null);
  const progressRef = useRef<HTMLDivElement>(null);
  const progressFillRef = useRef<HTMLDivElement>(null);
  const statusRef = useRef<HTMLParagraphElement>(null);
  const [currentStep, setCurrentStep] = useState(0);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const section = sectionRef.current;
    const content = contentRef.current;
    const bg = bgRef.current;
    const progressEl = progressRef.current;
    const progressFill = progressFillRef.current;
    const status = statusRef.current;

    if (!section || !content || !bg || !progressEl || !progressFill || !status) return;

    const ctx = gsap.context(() => {
      // Scroll-driven animation timeline
      const scrollTl = gsap.timeline({
        scrollTrigger: {
          trigger: section,
          start: 'top top',
          end: '+=130%',
          pin: true,
          scrub: 0.6,
          onUpdate: (self) => {
            // Update progress based on scroll position within settle phase
            const settleProgress = Math.max(0, Math.min(1, (self.progress - 0.3) / 0.4));
            setProgress(Math.round(settleProgress * 100));
            setCurrentStep(Math.min(Math.floor(settleProgress * processingSteps.length), processingSteps.length - 1));
          }
        }
      });

      // ENTRANCE (0-30%)
      scrollTl.fromTo(bg, 
        { x: '12vw', scale: 1.10, opacity: 0.6 }, 
        { x: 0, scale: 1, opacity: 1, ease: 'none' }, 
        0
      );

      scrollTl.fromTo(content, 
        { x: '18vw', opacity: 0 }, 
        { x: 0, opacity: 1, ease: 'none' }, 
        0
      );

      scrollTl.fromTo(progressEl, 
        { scaleX: 0, opacity: 0 }, 
        { scaleX: 1, opacity: 1, ease: 'none' }, 
        0.1
      );

      scrollTl.fromTo(status, 
        { y: 10, opacity: 0 }, 
        { y: 0, opacity: 1, ease: 'none' }, 
        0.15
      );

      // SETTLE (30-70%): Progress fills
      scrollTl.fromTo(progressFill, 
        { scaleX: 0 }, 
        { scaleX: 1, ease: 'none' }, 
        0.30
      );

      // EXIT (70-100%)
      scrollTl.fromTo(content, 
        { x: 0, opacity: 1 }, 
        { x: '-10vw', opacity: 0, ease: 'power2.in' }, 
        0.70
      );

      scrollTl.fromTo(progressEl, 
        { opacity: 1 }, 
        { opacity: 0, ease: 'power2.in' }, 
        0.75
      );

      scrollTl.fromTo(bg, 
        { scale: 1, y: 0 }, 
        { scale: 1.06, y: '-6vh', ease: 'power2.in' }, 
        0.70
      );

    }, section);

    return () => ctx.revert();
  }, []);

  return (
    <section ref={sectionRef} className="section-pinned z-20">
      {/* Background Image */}
      <div 
        ref={bgRef}
        className="absolute inset-0 w-full h-full"
        style={{ willChange: 'transform, opacity' }}
      >
        <img 
          src="/processing_texture.jpg" 
          alt="Processing texture" 
          className="w-full h-full object-cover"
        />
        <div className="absolute inset-0 gradient-overlay-right" />
        
        {/* Subtle Grid Overlay */}
        <div 
          className="absolute inset-0 opacity-[0.06]"
          style={{
            backgroundImage: `
              linear-gradient(rgba(244,246,255,0.3) 1px, transparent 1px),
              linear-gradient(90deg, rgba(244,246,255,0.3) 1px, transparent 1px)
            `,
            backgroundSize: '44px 44px'
          }}
        />
      </div>

      {/* Content */}
      <div 
        ref={contentRef}
        className="absolute left-[52vw] top-1/2 -translate-y-1/2 w-[40vw] max-w-[560px]"
        style={{ willChange: 'transform, opacity' }}
      >
        {/* Headline */}
        <h2 className="text-[clamp(34px,4vw,56px)] font-extrabold text-[#F4F6FF] mb-6 leading-[1.05]">
          Analyzing<br />structure.
        </h2>

        {/* Body */}
        <p className="text-lg text-[#A7B0C8] mb-10 leading-relaxed">
          We map timing, stress, and energy—so every syllable you sang becomes a word that fits.
        </p>

        {/* Progress Bar */}
        <div ref={progressRef} className="progress-bar mb-4" style={{ transformOrigin: 'left' }}>
          <div 
            ref={progressFillRef}
            className="progress-fill"
            style={{ 
              width: '100%', 
              transform: 'scaleX(0)',
              transformOrigin: 'left',
              willChange: 'transform'
            }}
          />
        </div>

        {/* Status Line */}
        <p ref={statusRef} className="font-mono text-sm text-[#A7B0C8] mb-3">
          {processingSteps[currentStep]}
        </p>

        {/* Progress Percentage */}
        <div className="flex items-center justify-between">
          <span className="font-mono text-xs text-[#A7B0C8]/60">
            Takes 10–30 seconds depending on length
          </span>
          <span className="font-mono text-sm text-[#B6FF2E]">
            {progress}%
          </span>
        </div>
      </div>
    </section>
  );
}
