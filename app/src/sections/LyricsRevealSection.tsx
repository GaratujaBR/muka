import { useEffect, useRef, useState } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Copy, Check } from 'lucide-react';

gsap.registerPlugin(ScrollTrigger);

const lyricsVariants = {
  A: [
    'Silver lanes under streetlit rain',
    'You hum the loop I can\'t unmake',
    'Call it chance—call it chemistry',
    'I\'ll say it plain: you feel like home to me'
  ],
  B: [
    'Neon ghosts on midnight streets',
    'Your echo stays, repeats, repeats',
    'Magnetic pull, gravity',
    'In your atmosphere is where I want to be'
  ],
  C: [
    'City lights blur into one',
    'The melody has just begun',
    'Serendipity or fate',
    'With you, the world feels right, it feels complete'
  ]
};

export default function LyricsRevealSection() {
  const sectionRef = useRef<HTMLElement>(null);
  const cardRef = useRef<HTMLDivElement>(null);
  const bgRef = useRef<HTMLDivElement>(null);
  const chipsRef = useRef<HTMLDivElement>(null);
  const linesRef = useRef<HTMLDivElement>(null);
  const [activeVariant, setActiveVariant] = useState<'A' | 'B' | 'C'>('A');
  const [copied, setCopied] = useState(false);

  const currentLyrics = lyricsVariants[activeVariant];

  const handleCopy = () => {
    navigator.clipboard.writeText(currentLyrics.join('\n'));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  useEffect(() => {
    const section = sectionRef.current;
    const card = cardRef.current;
    const bg = bgRef.current;
    const chips = chipsRef.current;
    const lines = linesRef.current;

    if (!section || !card || !bg || !chips || !lines) return;

    const lineElements = lines.querySelectorAll('.lyric-line');

    const ctx = gsap.context(() => {
      // Scroll-driven animation timeline
      const scrollTl = gsap.timeline({
        scrollTrigger: {
          trigger: section,
          start: 'top top',
          end: '+=140%',
          pin: true,
          scrub: 0.6
        }
      });

      // ENTRANCE (0-30%)
      scrollTl.fromTo(bg, 
        { x: '-10vw', scale: 1.08, opacity: 0.7 }, 
        { x: 0, scale: 1, opacity: 1, ease: 'none' }, 
        0
      );

      scrollTl.fromTo(card, 
        { x: '-18vw', y: '6vh', opacity: 0, rotate: -1.5 }, 
        { x: 0, y: 0, opacity: 1, rotate: 0, ease: 'none' }, 
        0
      );

      scrollTl.fromTo(lineElements, 
        { x: '-6vw', opacity: 0 }, 
        { x: 0, opacity: 1, stagger: 0.02, ease: 'none' }, 
        0.1
      );

      scrollTl.fromTo(chips, 
        { x: '10vw', opacity: 0 }, 
        { x: 0, opacity: 1, ease: 'none' }, 
        0.15
      );

      // SETTLE (30-70%): Subtle background drift
      scrollTl.fromTo(bg, 
        { x: 0 }, 
        { x: '1.5vw', ease: 'none' }, 
        0.30
      );

      // EXIT (70-100%)
      scrollTl.fromTo(card, 
        { y: 0, opacity: 1 }, 
        { y: '-12vh', opacity: 0, ease: 'power2.in' }, 
        0.70
      );

      scrollTl.fromTo(chips, 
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

  // Animate lyric lines when variant changes
  useEffect(() => {
    const lines = linesRef.current;
    if (!lines) return;
    
    const lineElements = lines.querySelectorAll('.lyric-line');
    gsap.fromTo(lineElements, 
      { opacity: 0, x: -20 }, 
      { opacity: 1, x: 0, stagger: 0.08, duration: 0.4, ease: 'power2.out' }
    );
  }, [activeVariant]);

  return (
    <section ref={sectionRef} className="section-pinned z-30">
      {/* Background Image */}
      <div 
        ref={bgRef}
        className="absolute inset-0 w-full h-full"
        style={{ willChange: 'transform, opacity' }}
      >
        <img 
          src="/reveal_neon_city.jpg" 
          alt="Neon city" 
          className="w-full h-full object-cover"
        />
        <div className="absolute inset-0 gradient-overlay-left" />
      </div>

      {/* Lyrics Card */}
      <div 
        ref={cardRef}
        className="absolute left-[8vw] top-1/2 -translate-y-1/2 w-[46vw] max-w-[640px] min-h-[38vh] lyrics-card rounded-[28px] p-7"
        style={{ willChange: 'transform, opacity' }}
      >
        {/* Card Header */}
        <div className="mb-6">
          <span className="font-mono text-xs uppercase tracking-[0.14em] text-[#A7B0C8] mb-2 block">
            Generated Lyrics
          </span>
          <h3 className="text-2xl font-bold text-[#F4F6FF]">
            Midnight Echo
          </h3>
        </div>

        {/* Lyrics Lines */}
        <div ref={linesRef} className="space-y-3 mb-8">
          {currentLyrics.map((line, index) => (
            <p 
              key={`${activeVariant}-${index}`}
              className="lyric-line text-lg text-[#F4F6FF] leading-relaxed font-medium"
            >
              {line}
            </p>
          ))}
        </div>

        {/* Copy Button */}
        <div className="flex justify-end">
          <button 
            onClick={handleCopy}
            className="flex items-center gap-2 px-4 py-2 rounded-[14px] border border-[#B6FF2E]/50 text-[#B6FF2E] text-sm font-medium transition-all duration-300 hover:bg-[#B6FF2E] hover:text-[#05060B]"
          >
            {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
            {copied ? 'Copied!' : 'Copy lyrics'}
          </button>
        </div>
      </div>

      {/* Variant Chips */}
      <div 
        ref={chipsRef}
        className="absolute right-[6vw] top-[46vh] flex flex-col gap-3"
        style={{ willChange: 'transform, opacity' }}
      >
        {(Object.keys(lyricsVariants) as Array<'A' | 'B' | 'C'>).map((variant) => (
          <button
            key={variant}
            onClick={() => setActiveVariant(variant)}
            className={`variant-chip ${activeVariant === variant ? 'active' : ''}`}
          >
            Variant {variant}
          </button>
        ))}
      </div>
    </section>
  );
}
