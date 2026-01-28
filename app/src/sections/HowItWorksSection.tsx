import { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Mic, Layers, Sparkles } from 'lucide-react';

gsap.registerPlugin(ScrollTrigger);

const steps = [
  {
    number: '1',
    title: 'Capture the voice',
    description: 'Upload any vocal—words, mumbles, or melody. We preserve timing and energy first.',
    icon: Mic
  },
  {
    number: '2',
    title: 'Build the structure',
    description: 'We group units into syllables, estimate stress, and map vowel openness—no language assumptions.',
    icon: Layers
  },
  {
    number: '3',
    title: 'Generate lyrics',
    description: 'An LLM writes under strict constraints: same syllable count, same stress pattern, same feel.',
    icon: Sparkles
  }
];

export default function HowItWorksSection() {
  const sectionRef = useRef<HTMLElement>(null);
  const headerRef = useRef<HTMLDivElement>(null);
  const cardsRef = useRef<HTMLDivElement>(null);
  const watermarkRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const section = sectionRef.current;
    const header = headerRef.current;
    const cards = cardsRef.current;
    const watermark = watermarkRef.current;

    if (!section || !header || !cards || !watermark) return;

    const cardElements = cards.querySelectorAll('.step-card');

    const ctx = gsap.context(() => {
      // Header animation
      gsap.fromTo(header,
        { y: 24, opacity: 0 },
        {
          y: 0,
          opacity: 1,
          duration: 0.8,
          ease: 'power2.out',
          scrollTrigger: {
            trigger: header,
            start: 'top 80%',
            end: 'top 55%',
            scrub: 0.4
          }
        }
      );

      // Watermark parallax
      gsap.fromTo(watermark,
        { y: 0 },
        {
          y: -30,
          ease: 'none',
          scrollTrigger: {
            trigger: section,
            start: 'top bottom',
            end: 'bottom top',
            scrub: true
          }
        }
      );

      // Cards animation
      cardElements.forEach((card) => {
        gsap.fromTo(card,
          { y: '10vh', opacity: 0, rotate: -1 },
          {
            y: 0,
            opacity: 1,
            rotate: 0,
            duration: 0.8,
            ease: 'power2.out',
            scrollTrigger: {
              trigger: card,
              start: 'top 80%',
              end: 'top 45%',
              scrub: 0.4
            }
          }
        );
      });

      // Connector line animation
      const connector = cards.querySelector('.connector-line');
      if (connector) {
        gsap.fromTo(connector,
          { scaleX: 0 },
          {
            scaleX: 1,
            ease: 'none',
            scrollTrigger: {
              trigger: cards,
              start: 'top 70%',
              end: 'top 30%',
              scrub: 0.4
            }
          }
        );
      }

    }, section);

    return () => ctx.revert();
  }, []);

  return (
    <section
      ref={sectionRef}
      className="relative py-[10vh] px-[6vw] bg-[#05060B] overflow-hidden"
    >
      {/* Watermark */}
      <div
        ref={watermarkRef}
        className="absolute top-[10vh] left-1/2 -translate-x-1/2 pointer-events-none select-none"
      >
        <span
          className="text-[22vw] font-extrabold tracking-tighter"
          style={{
            WebkitTextStroke: '1px rgba(244, 246, 255, 0.06)',
            WebkitTextFillColor: 'transparent'
          }}
        >
          VMAL
        </span>
      </div>

      {/* Content Container */}
      <div className="relative max-w-[1100px] mx-auto">
        {/* Header */}
        <div ref={headerRef} className="text-center mb-16">
          <h2 className="text-[clamp(34px,4vw,56px)] font-extrabold text-[#F4F6FF] mb-4">
            How it works
          </h2>
          <p className="text-lg text-[#A7B0C8] max-w-[500px] mx-auto">
            A pipeline built for singers, not speech recognition.
          </p>
        </div>

        {/* Steps Grid */}
        <div ref={cardsRef} className="relative">
          {/* Connector Line (desktop only) */}
          <div
            className="connector-line hidden lg:block absolute top-[60px] left-[16.67%] right-[16.67%] h-[2px] bg-gradient-to-r from-transparent via-[#B6FF2E]/30 to-transparent"
            style={{ transformOrigin: 'left', transform: 'scaleX(0)' }}
          />

          <div className="grid grid-cols-1 md:grid-cols-3 gap-[clamp(16px,2.2vw,28px)]">
            {steps.map((step) => {
              const Icon = step.icon;
              return (
                <div
                  key={step.number}
                  className="step-card min-h-[260px] flex flex-col"
                >
                  {/* Icon & Number */}
                  <div className="flex items-center justify-between mb-6">
                    <div className="w-12 h-12 rounded-xl bg-[#B6FF2E]/10 flex items-center justify-center">
                      <Icon className="w-5 h-5 text-[#B6FF2E]" />
                    </div>
                    <span className="font-mono text-4xl font-bold text-[#B6FF2E]/20">
                      {step.number}
                    </span>
                  </div>

                  {/* Content */}
                  <h3 className="text-xl font-bold text-[#F4F6FF] mb-3">
                    {step.title}
                  </h3>
                  <p className="text-[#A7B0C8] leading-relaxed flex-grow">
                    {step.description}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
}
